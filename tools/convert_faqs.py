#!/usr/bin/env python3
"""
Turns a product's FAQs into one entry per question (tracker no. 45).

    python3 tools/convert_faqs.py                     every product: list what would be created, change nothing
    python3 tools/convert_faqs.py stone-pro           the same for one product, question by question
    python3 tools/convert_faqs.py stone-pro --apply   create the entries and list them on the product
    python3 tools/convert_faqs.py --all --apply       the same for every product that has no entries yet
    python3 tools/convert_faqs.py stone-pro --undo           list what would be removed, change nothing
    python3 tools/convert_faqs.py stone-pro --undo --apply   remove the entries and empty the new field

What it reads: the product's old "FAQs" box (custom.faqs), one text box where each heading is a
question and the text under it, up to the next heading, is its answer. It is read fresh, just
before anything is written.

What it writes, with --apply: one FAQ entry per question (Question = the heading's words,
Answer = the text under it, formatting kept), and the product's entries field (custom.faq_entries),
listing those entries in the same order. The product page shows a product's entries when it has
any and the old box when it has none, so the page switches over the moment the field is set.

What it never touches: the old "FAQs" box, any other field, any other product. The wording is
copied exactly. It only ever creates: a product whose entries field already lists entries is left
alone, so questions edited in the admin are not overwritten.

A product is left alone, and listed, if copying it would lose something: a question with bold,
italic or a link in it, a question with a line break, a question with no answer, text above the
first question, or an entry handle that is already in use. If creating a product's entries fails
part way, the ones made for it are deleted again, so no product is left half done.

--undo deletes the entries the product's field lists, but only those whose handle starts with
the product's own handle, and then empties the field.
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


def problems(product, taken):
    """What would be lost or refused if this product's FAQs were copied into entries."""
    found, seen_question = [], False
    for block in json.loads(product['faqs']['value'])['children']:
        if block['type'] != 'heading':
            if not seen_question and words(block).strip():
                found.append('text above the first question: "%s"' % words(block).strip()[:50])
            continue
        seen_question = True
        question = words(block).strip()
        if not question:
            found.append('a heading with no words')
        if '\n' in question:
            found.append('line break in the question "%s"' % question[:50])
        if any(child.get('type') != 'text' or child.get('bold') or child.get('italic')
               for child in block['children']):
            found.append('bold, italic or a link in the question "%s"' % question[:50])
    pairs = split(product['faqs']['value'])
    for question, answer in pairs:
        if not words(answer).strip():
            found.append('no answer under "%s"' % question[:50])
    for number in range(1, len(pairs) + 1):
        if '%s-faq-%02d' % (product['handle'], number) in taken:
            found.append('the entry handle %s-faq-%02d is already in use' % (product['handle'], number))
    return found


def handles_in_use():
    """The handle of every FAQ entry in the store."""
    found, cursor = set(), None
    while True:
        page = graphql('query($c: String) { metaobjects(type: "faq", first: 250, after: $c) { '
                       'pageInfo { hasNextPage endCursor } nodes { handle } } }', {'c': cursor})['metaobjects']
        found.update(node['handle'] for node in page['nodes'])
        if not page['pageInfo']['hasNextPage']:
            return found
        cursor = page['pageInfo']['endCursor']


def create(product, pairs):
    """Creates the entries, lists them on the product and reads back. Returns (done, message)."""
    ids = []
    try:
        for number, (question, answer) in enumerate(pairs, 1):
            result = graphql(CREATE, {'metaobject': {
                'type': 'faq', 'handle': '%s-faq-%02d' % (product['handle'], number),
                'fields': [{'key': 'question', 'value': question},
                           {'key': 'answer', 'value': json.dumps(answer)}],
            }})['metaobjectCreate']
            if result['userErrors']:
                raise SystemExit('question %d: %s' % (number, '; '.join(e['message'] for e in result['userErrors'])))
            ids.append(result['metaobject']['id'])
        errors = graphql(SET, {'metafields': [{
            'ownerId': product['id'], 'namespace': 'custom', 'key': 'faq_entries',
            'type': 'list.metaobject_reference', 'value': json.dumps(ids),
        }]})['metafieldsSet']['userErrors']
        if errors:
            raise SystemExit('listing the entries on the product: ' + '; '.join(e['message'] for e in errors))
    except SystemExit as stopped:
        # Leave nothing half done: the entries made so far are on no product yet
        for made in ids:
            graphql(DELETE_ENTRY, {'id': made})
        return False, 'stopped at %s. The %d entries made for it were deleted again; nothing is changed.' % (stopped, len(ids))

    # Read back and compare with the old box, word for word
    after = read(product['handle'])
    got = [(node['question']['value'], json.loads(node['answer']['value'])) for node in listed(after)]
    if got != split(after['faqs']['value']):
        return False, 'created %d entries, but they DO NOT read back the same as the old box.' % len(ids)
    return True, 'created %d entries; read back the same as the old box, same order.' % len(ids)


def convert(handle, apply):
    product = read(handle)
    if listed(product):
        sys.exit('Stopped: %s already lists %d entries in the new field. Nothing changed.'
                 % (product['title'], len(listed(product))))
    if not product['faqs']:
        sys.exit('Stopped: %s has no FAQs to convert.' % product['title'])
    pairs = split(product['faqs']['value'])
    print('%s: %d questions in the old box (last edited %s).\n'
          % (product['title'], len(pairs), product['faqs']['updatedAt'][:10]))
    for number, (question, answer) in enumerate(pairs, 1):
        print('%3d  %s\n       answer: %d block%s, %d characters'
              % (number, question, len(answer['children']), '' if len(answer['children']) == 1 else 's',
                 len(words(answer))))
    found = problems(product, handles_in_use())
    if found:
        sys.exit('\nStopped: copying this product would lose something. Nothing changed.\n  ' + '\n  '.join(found))
    if not apply:
        print('\nDry run: nothing changed. Would create %d FAQ entries and list them on %s.'
              % (len(pairs), product['title']))
        return
    done, message = create(product, pairs)
    print('\n%s: %s' % (product['title'], message))
    if not done:
        sys.exit(1)


ALL = '''
query($cursor: String) {
  products(first: 50, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id title handle
      faqs: metafield(namespace: "custom", key: "faqs") { value updatedAt }
      entries: metafield(namespace: "custom", key: "faq_entries") { references(first: 100) { nodes { ... on Metaobject { id handle } } } }
    }
  }
}'''


def convert_all(apply):
    found, cursor = [], None
    while True:
        page = graphql(ALL, {'cursor': cursor})['products']
        found += page['nodes']
        if not page['pageInfo']['hasNextPage']:
            break
        cursor = page['pageInfo']['endCursor']
    taken = handles_in_use()
    ready, held, moved, none = [], [], 0, 0
    for product in found:
        if listed(product):
            moved += 1
        elif not product['faqs']:
            none += 1
        else:
            wrong = problems(product, taken)
            count = len(split(product['faqs']['value']))
            print('%-52s %3d questions, last edited %s: %s'
                  % (product['handle'], count, product['faqs']['updatedAt'][:10], 'HELD' if wrong else 'ready'))
            for line in wrong:
                print('      %s' % line)
            (held if wrong else ready).append((product, count))
    print('\nReady: %d products, %d questions. Held: %d. Already on entries: %d. No FAQs: %d. FAQ entries in the store now: %d.'
          % (len(ready), sum(count for _, count in ready), len(held), moved, none, len(taken)))
    if not apply:
        print('Dry run: nothing changed.')
        return
    done, failed = 0, []
    for product, _ in ready:
        fresh = read(product['handle'])       # read again just before writing
        if listed(fresh) or not fresh['faqs']:
            failed.append((product['handle'], 'changed while this ran: it now lists entries or has no FAQs'))
            continue
        wrong = problems(fresh, handles_in_use())
        if wrong:
            failed.append((product['handle'], 'edited while this ran: ' + '; '.join(wrong)))
            continue
        ok, message = create(fresh, split(fresh['faqs']['value']))
        print('%-52s %s' % (product['handle'], message))
        if ok:
            done += 1
        else:
            failed.append((product['handle'], message))
    print('\nMoved to entries: %d products.' % done)
    for handle, reason in failed:
        print('LEFT ALONE %s: %s' % (handle, reason))
    if failed:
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
    flags = {arg for arg in sys.argv[1:] if arg.startswith('--')}
    handles = [arg for arg in sys.argv[1:] if not arg.startswith('--')]
    if flags - {'--apply', '--all', '--undo'} or len(handles) > 1 or (handles and '--all' in flags):
        sys.exit(__doc__)
    if '--undo' in flags:
        if not handles:
            sys.exit(__doc__)
        undo(handles[0], '--apply' in flags)
    elif handles:
        convert(handles[0], '--apply' in flags)
    elif '--apply' in flags and '--all' not in flags:
        sys.exit('Stopped: name a product, or add --all. Nothing changed.')
    else:
        convert_all('--apply' in flags)


if __name__ == '__main__':
    main()
