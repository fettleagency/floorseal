#!/usr/bin/env python3
"""
Turns a product's FAQs into one entry per question (tracker no. 45; on trial from 16 December 2026).

    python3 tools/convert_faqs.py stone-pro           list what would be created, change nothing
    python3 tools/convert_faqs.py stone-pro --apply   create the entries and list them on the product
    python3 tools/convert_faqs.py stone-pro --undo           list what would be removed, change nothing
    python3 tools/convert_faqs.py stone-pro --undo --apply   remove the entries and empty the new field

What it reads: the product's "FAQs" field (custom.faqs), one text box where each heading is a
question and the text under it, up to the next heading, is its answer. It is read fresh, just
before anything is written.

What it writes, with --apply: one FAQ entry per question (Question = the heading's words,
Answer = the text under it, formatting kept), and the product's new field "FAQs (new, on trial)"
(custom.faq_entries), listing those entries in the same order.

What it never touches: the old "FAQs" field, any other field, any other product. The wording is
copied exactly. It only ever creates: a product whose new field already lists entries is left
alone, so questions edited in the admin are not overwritten.

--undo deletes the entries the product's new field lists, but only those whose handle starts
with the product's own handle, and then empties the field.
"""

import json
import sys

from shopify_admin import graphql

READ = '''
query($handle: String!) {
  productByHandle(handle: $handle) {
    id title handle
    faqs: metafield(namespace: "custom", key: "faqs") { value updatedAt }
    entries: metafield(namespace: "custom", key: "faq_entries") {
      references(first: 100) { nodes { ... on Metaobject {
        id handle
        question: field(key: "question") { value }
        answer: field(key: "answer") { value }
      } } }
    }
  }
}'''

CREATE = '''
mutation($metaobject: MetaobjectCreateInput!) {
  metaobjectCreate(metaobject: $metaobject) {
    metaobject { id handle }
    userErrors { field message code }
  }
}'''

SET = '''
mutation($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) { userErrors { field message } }
}'''

DELETE_ENTRY = 'mutation($id: ID!) { metaobjectDelete(id: $id) { deletedId userErrors { message } } }'

CLEAR = '''
mutation($metafields: [MetafieldIdentifierInput!]!) {
  metafieldsDelete(metafields: $metafields) { userErrors { message } }
}'''


def words(node):
    if 'children' in node:
        return ''.join(words(child) for child in node['children'])
    return node.get('value', '')


def split(rich_text):
    """[(question, answer as rich text)] from the one-box FAQs. Text before the first heading is dropped,
    as the product page drops it."""
    pairs = []
    for block in json.loads(rich_text)['children']:
        if block['type'] == 'heading':
            pairs.append((words(block).strip(), []))
        elif pairs:
            pairs[-1][1].append(block)
    return [(question, {'type': 'root', 'children': blocks}) for question, blocks in pairs]


def read(handle):
    product = graphql(READ, {'handle': handle})['productByHandle']
    if not product:
        sys.exit('Stopped: no product with the handle "%s".' % handle)
    return product


def listed(product):
    return product['entries']['references']['nodes'] if product['entries'] else []


def convert(handle, apply):
    product = read(handle)
    if listed(product):
        sys.exit('Stopped: %s already lists %d entries in the new field. Nothing changed.'
                 % (product['title'], len(listed(product))))
    if not product['faqs']:
        sys.exit('Stopped: %s has no FAQs to convert.' % product['title'])
    pairs = split(product['faqs']['value'])
    print('%s: %d questions in the old field (last edited %s).\n'
          % (product['title'], len(pairs), product['faqs']['updatedAt'][:10]))
    for number, (question, answer) in enumerate(pairs, 1):
        print('%3d  %s\n       answer: %d block%s, %d characters'
              % (number, question, len(answer['children']), '' if len(answer['children']) == 1 else 's',
                 len(words(answer))))
    if not apply:
        print('\nDry run: nothing changed. Would create %d FAQ entries and list them on %s.'
              % (len(pairs), product['title']))
        return

    ids = []
    for number, (question, answer) in enumerate(pairs, 1):
        result = graphql(CREATE, {'metaobject': {
            'type': 'faq', 'handle': '%s-faq-%02d' % (handle, number),
            'fields': [{'key': 'question', 'value': question},
                       {'key': 'answer', 'value': json.dumps(answer)}],
        }})['metaobjectCreate']
        if result['userErrors']:
            # Leave nothing half done: the entries made so far are on no product yet
            for made in ids:
                graphql(DELETE_ENTRY, {'id': made})
            sys.exit('Stopped at question %d: %s. The %d entries made before it were deleted again; '
                     'nothing is changed.' % (number, '; '.join(e['message'] for e in result['userErrors']), len(ids)))
        ids.append(result['metaobject']['id'])
    errors = graphql(SET, {'metafields': [{
        'ownerId': product['id'], 'namespace': 'custom', 'key': 'faq_entries',
        'type': 'list.metaobject_reference', 'value': json.dumps(ids),
    }]})['metafieldsSet']['userErrors']
    if errors:
        sys.exit('Stopped listing the entries on the product: ' + '; '.join(e['message'] for e in errors))

    # Read back and compare with the old field, word for word
    after = read(handle)
    got = [(node['question']['value'], json.loads(node['answer']['value'])) for node in listed(after)]
    same = got == split(after['faqs']['value'])
    print('\nCreated %d entries and listed them on %s. Read back: %s.'
          % (len(ids), product['title'], 'same questions and answers, same order' if same else 'DOES NOT MATCH'))
    if not same:
        sys.exit(1)


def undo(handle, apply):
    product = read(handle)
    entries = listed(product)
    ours = [node for node in entries if node['handle'].startswith(handle + '-faq-')]
    print('%s lists %d entries in the new field; %d were made by this script.'
          % (product['title'], len(entries), len(ours)))
    if not apply:
        print('Dry run: nothing changed. Would delete those %d entries and empty the new field.' % len(ours))
        return
    for node in ours:
        errors = graphql(DELETE_ENTRY, {'id': node['id']})['metaobjectDelete']['userErrors']
        if errors:
            sys.exit('Stopped deleting %s: %s' % (node['handle'], '; '.join(e['message'] for e in errors)))
    if len(ours) == len(entries) and product['entries']:
        errors = graphql(CLEAR, {'metafields': [{
            'ownerId': product['id'], 'namespace': 'custom', 'key': 'faq_entries',
        }]})['metafieldsDelete']['userErrors']
        if errors:
            sys.exit('Stopped emptying the field: ' + '; '.join(e['message'] for e in errors))
    print('Deleted %d entries%s. The old FAQs field was not touched.'
          % (len(ours), ' and emptied the new field' if len(ours) == len(entries) else
             '; the field still lists entries made by hand'))


def main():
    handles = [arg for arg in sys.argv[1:] if not arg.startswith('--')]
    if len(handles) != 1:
        sys.exit(__doc__)
    if '--undo' in sys.argv:
        undo(handles[0], '--apply' in sys.argv)
    else:
        convert(handles[0], '--apply' in sys.argv)


if __name__ == '__main__':
    main()
