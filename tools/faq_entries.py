#!/usr/bin/env python3
"""
A product's FAQs in the store: one entry per question.

    from faq_entries import pairs_from, entries_of, same, in_the_way, create, delete_made_for

Each question is an entry of the content type "faq" (Question: one line of text, Answer: rich
text). A product lists its entries, in page order, in the field custom.faq_entries, named "FAQs"
in the admin (tools/setup_fields.py). The product page reads nothing else.

Until 16 December 2026 the FAQs were one rich text box, custom.faqs, with each question as a
heading. That box is gone from the store, so a script that still wrote to it would leave a new
product with no FAQs on its page and no error.

Entries made by a script are named <product handle>-faq-01, -02 and so on, so they can be told
from ones added by hand in the admin. Nothing here ever changes an entry that exists: a
product's entries are created with the product and edited in the admin after that.
"""

import json
import re

from richtext import from_html

FIELD = ('custom', 'faq_entries', 'list.metaobject_reference')

ENTRIES = '''
query($id: ID!) {
  product(id: $id) {
    entries: metafield(namespace: "custom", key: "faq_entries") {
      references(first: 100) { nodes { ... on Metaobject {
        id handle
        question: field(key: "question") { value }
        answer: field(key: "answer") { value }
      } } }
    }
  }
}'''

HANDLES = '''
query($cursor: String) {
  metaobjects(type: "faq", first: 250, after: $cursor) { pageInfo { hasNextPage endCursor } nodes { id handle } }
}'''

CREATE = '''
mutation($metaobject: MetaobjectCreateInput!) {
  metaobjectCreate(metaobject: $metaobject) { metaobject { id handle } userErrors { field message code } }
}'''

DELETE = 'mutation($id: ID!) { metaobjectDelete(id: $id) { deletedId userErrors { message } } }'

SET = '''
mutation($fields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $fields) { userErrors { field message } }
}'''


def _graphql(query, variables=None):
    from shopify_admin import graphql
    return graphql(query, variables)


def pairs_from(faqs, rewrite=lambda html: html, line_breaks=True):
    """[(question, answer blocks)] from the export's FAQ repeater, a list of (question, answer
    HTML). The words are the export's own. An entry's question is one line of text, so a line
    break inside a question becomes a space. rewrite: what tools/links.py does to the links."""
    pairs = []
    for question, answer in faqs:
        question = re.sub(r'\s*[\r\n]+\s*', ' ', question).strip()
        if question:
            pairs.append((question, from_html(rewrite(answer), min_level=4, line_breaks=line_breaks)))
    return pairs


def entry_name(handle, number):
    return '%s-faq-%02d' % (handle, number)


def entries_of(product_id):
    """The entries the product lists, in order: [{id, handle, question, answer blocks}]."""
    field = _graphql(ENTRIES, {'id': product_id})['product']['entries']
    found = []
    for node in (field['references']['nodes'] if field else []):
        if not node:
            continue
        answer = (node['answer'] or {}).get('value')
        found.append({'id': node['id'], 'handle': node['handle'],
                      'question': (node['question'] or {}).get('value') or '',
                      'answer': json.loads(answer)['children'] if answer else []})
    return found


def same(entries, pairs):
    """Whether the store's entries read the same as the pairs: questions, answers and order."""
    return [(entry['question'], entry['answer']) for entry in entries] == [(q, a) for q, a in pairs]


def all_entries():
    """{handle: id} for every FAQ entry in the store."""
    found, cursor = {}, None
    while True:
        page = _graphql(HANDLES, {'cursor': cursor})['metaobjects']
        found.update((node['handle'], node['id']) for node in page['nodes'])
        if not page['pageInfo']['hasNextPage']:
            return found
        cursor = page['pageInfo']['endCursor']


def in_the_way(handle, count, taken=None):
    """The entry names this product would need that are already in the store. They are left from
    an earlier product with the same handle (deleting a product leaves its entries behind)."""
    taken = all_entries() if taken is None else taken
    return [entry_name(handle, number) for number in range(1, count + 1) if entry_name(handle, number) in taken]


def delete(ids):
    """Deletes these entries. Returns the ids that could not be deleted."""
    failed = []
    for entry_id in ids:
        if _graphql(DELETE, {'id': entry_id})['metaobjectDelete']['userErrors']:
            failed.append(entry_id)
    return failed


def create(handle, pairs):
    """Creates one entry per pair, named after the product's handle, and returns their ids in
    order. The entries are on no product yet: the caller lists them, either in the product it is
    about to create (see listed) or with list_on. If any entry cannot be made, the ones made so
    far are deleted again and the run stops, so no product is left with half its questions."""
    ids = []
    try:
        for number, (question, answer) in enumerate(pairs, 1):
            fields = [{'key': 'question', 'value': question}]
            if answer:
                fields.append({'key': 'answer', 'value': json.dumps({'type': 'root', 'children': answer}, ensure_ascii=False)})
            result = _graphql(CREATE, {'metaobject': {'type': 'faq', 'handle': entry_name(handle, number),
                                                       'fields': fields}})['metaobjectCreate']
            if result['userErrors']:
                raise SystemExit('FAQ %d ("%s") could not be created: %s'
                                 % (number, question[:50], '; '.join(e['message'] for e in result['userErrors'])))
            if result['metaobject']['handle'] != entry_name(handle, number):
                ids.append(result['metaobject']['id'])
                raise SystemExit('FAQ %d was given the name %s, not %s: that name is already in use.'
                                 % (number, result['metaobject']['handle'], entry_name(handle, number)))
            ids.append(result['metaobject']['id'])
    except SystemExit as stopped:
        left = delete(ids)
        raise SystemExit('%s\nThe %d FAQ entries made for %s were deleted again%s.'
                         % (stopped, len(ids), handle, '' if not left else ', except %d: %s' % (len(left), ', '.join(left))))
    return ids


def listed(ids):
    """The product field that lists these entries, as productCreate takes it."""
    namespace, key, kind = FIELD
    return {'namespace': namespace, 'key': key, 'type': kind, 'value': json.dumps(ids)}


def list_on(product_id, ids):
    """Lists the entries on a product that exists. Returns the errors, if any."""
    return _graphql(SET, {'fields': [dict(listed(ids), ownerId=product_id)]})['metafieldsSet']['userErrors']


def delete_made_for(handle, dry_run=False):
    """Deletes every entry named <handle>-faq-NN: the ones a script made for the product with
    this handle. Entries added by hand have other names and are left. Returns (names, failed)."""
    made = {name: entry_id for name, entry_id in all_entries().items()
            if re.fullmatch(re.escape(handle) + r'-faq-\d+', name)}
    failed = [] if dry_run else delete(list(made.values()))
    return sorted(made), failed
