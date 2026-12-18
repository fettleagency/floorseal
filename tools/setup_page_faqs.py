#!/usr/bin/env python3
"""
Turns the store's FAQs page into FAQ entries, so the page can show them as a list that opens
(templates/page.faqs.json, sections/fs-page-faqs.liquid).

    python3 tools/setup_page_faqs.py --dry-run   list what would be done, change nothing
    python3 tools/setup_page_faqs.py             create the field and the entries
    python3 tools/setup_page_faqs.py --template  switch the page to the "faqs" template

The page (/pages/faqs) is written in the Shopify editor as a heading for each question with
its answer underneath. Entries are the same kind a product's FAQs use (tools/faq_entries.py):
a Question (one line) and an Answer (rich text).

What a run does, in order:
1. Adds the page field custom.faq_entries, named "FAQs" and pinned, if the store lacks it.
2. Reads the page as it is at that moment and makes one entry per heading, in page order,
   named faqs-page-faq-01, -02 and so on. The words are the page's own, unchanged.
3. Lists the entries on the page, in that field.
4. Reads the entries back and compares them with the page.

What it never does: it does not change or empty the page's own text (the template shows it
again if the entries are ever removed), it does not touch any product or any entry that
exists, and it does nothing at all to a page that already lists entries. So it is safe to
run again.

--template is a separate run, for after the theme with the template is live: it only
switches the page to the "faqs" template.
"""

import re
import sys

from faq_entries import all_entries, create, delete, in_the_way, list_on, same
from richtext import from_html
from setup_fields import create_field, existing
from shopify_admin import graphql

HANDLE = 'faqs'
NAME = 'faqs-page'
TEMPLATE = 'faqs'

PAGE = '''
query($query: String!) {
  pages(first: 5, query: $query) { nodes {
    id handle title templateSuffix body
    entries: metafield(namespace: "custom", key: "faq_entries") {
      references(first: 100) { nodes { ... on Metaobject {
        id handle
        question: field(key: "question") { value }
        answer: field(key: "answer") { value }
      } } }
    }
  } }
  metaobjectDefinitionByType(type: "faq") { id }
}'''

UPDATE = '''
mutation($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) { page { id templateSuffix } userErrors { field message } }
}'''


def read():
    data = graphql(PAGE, {'query': 'handle:' + HANDLE})
    data = data.get('data', data)
    pages = [page for page in data['pages']['nodes'] if page['handle'] == HANDLE]
    if not pages:
        raise SystemExit('There is no page with the handle "%s".' % HANDLE)
    return pages[0], (data['metaobjectDefinitionByType'] or {}).get('id')


def pairs_from_page(body):
    """[(question, answer blocks)] from the page's text: each Heading 2 is a question and what
    follows it, up to the next heading, is its answer. Stops if the page is not laid out that
    way, so nothing is guessed."""
    body = body or ''
    if re.search(r'<h[13-6]\b', body):
        raise SystemExit('The page has headings that are not Heading 2. Nothing was changed.')
    parts = re.split(r'<h2\b[^>]*>(.*?)</h2>', body, flags=re.S)
    if parts[0].strip():
        raise SystemExit('The page has text before its first question. Nothing was changed.')
    pairs = []
    for question, answer in zip(parts[1::2], parts[2::2]):
        question = re.sub(r'<[^>]+>', '', question)
        question = re.sub(r'\s+', ' ', _unescape(question)).strip()
        blocks = from_html(answer, min_level=4, line_breaks=True)
        if not question or not blocks:
            raise SystemExit('A question or its answer is empty ("%s"). Nothing was changed.' % question[:60])
        pairs.append((question, blocks))
    if not pairs:
        raise SystemExit('The page has no questions. Nothing was changed.')
    return pairs


def _unescape(text):
    import html
    return html.unescape(text)


def _plain(blocks):
    words = []

    def walk(node):
        if node.get('type') == 'text':
            words.append(node.get('value', ''))
        for child in node.get('children', []):
            walk(child)
    for block in blocks:
        walk(block)
    return re.sub(r'\s+', ' ', ''.join(words)).strip()


def _links(blocks):
    found = []

    def walk(node):
        if node.get('type') == 'link':
            found.append(node.get('url'))
        for child in node.get('children', []):
            walk(child)
    for block in blocks:
        walk(block)
    return found


def switch_template(dry_run):
    page, _ = read()
    if (page['templateSuffix'] or None) == TEMPLATE:
        print('The page is already on the "%s" template.' % TEMPLATE)
        return
    if dry_run:
        print('Would switch /pages/%s from the %s template to "%s".' % (HANDLE, page['templateSuffix'] or 'default', TEMPLATE))
        return
    result = graphql(UPDATE, {'id': page['id'], 'page': {'templateSuffix': TEMPLATE}})
    errors = result.get('data', result)['pageUpdate']['userErrors']
    if errors:
        raise SystemExit('The page could not be switched: ' + '; '.join(e['message'] for e in errors))
    print('Switched /pages/%s to the "%s" template.' % (HANDLE, TEMPLATE))


def main():
    dry_run = '--dry-run' in sys.argv
    print('Dry run: nothing will be changed.\n' if dry_run else '')
    if '--template' in sys.argv:
        switch_template(dry_run)
        return

    page, faq_type = read()
    if not faq_type:
        raise SystemExit('The store has no "faq" content type. Run tools/setup_fields.py first.')
    print('Page: %s (/pages/%s), template %s, %d characters of text.'
          % (page['title'], page['handle'], page['templateSuffix'] or 'default', len(page['body'] or '')))

    listed_now = [node for node in (page['entries']['references']['nodes'] if page['entries'] else []) if node]
    if listed_now:
        print('The page already lists %d FAQ entries. Nothing to do.' % len(listed_now))
        return

    print('\nField:')
    create_field('PAGE', 'faq_entries', 'FAQs', 'list.metaobject_reference',
                 'One entry for each question, with its answer, in the order shown on the page. To add one, '
                 'click the plus, then Add entry. Do not tick questions in the list: it shows every product\'s.',
                 {'validations': [{'name': 'metaobject_definition_id', 'value': faq_type}]},
                 dry_run, existing('PAGE'))

    pairs = pairs_from_page(page['body'])
    print('\nEntries (%d), from the page as it is now:' % len(pairs))
    for number, (question, blocks) in enumerate(pairs, 1):
        answer = _plain(blocks)
        links = _links(blocks)
        print('  %s-faq-%02d  %s' % (NAME, number, question))
        print('      answer: %d characters, %d paragraph(s)%s: %s%s'
              % (len(answer), len(blocks), ', links to ' + ', '.join(links) if links else '',
                 answer[:90], '…' if len(answer) > 90 else ''))

    taken = in_the_way(NAME, len(pairs), all_entries())
    if taken:
        raise SystemExit('\nThese entry names are already in the store: %s. Nothing was changed.' % ', '.join(taken))

    if dry_run:
        print('\nWould create these %d entries and list them on the page, in this order.' % len(pairs))
        print('Would leave alone: the page\'s own text, its template, every product and every entry that exists.')
        return

    ids = create(NAME, pairs)
    errors = list_on(page['id'], ids)
    if errors:
        left = delete(ids)
        raise SystemExit('The entries could not be listed on the page: %s\nThe %d entries were deleted again%s.'
                         % ('; '.join(e['message'] for e in errors), len(ids), '' if not left else ', except %d' % len(left)))
    print('\nCreated %d entries and listed them on the page.' % len(ids))

    # Read back: the page's entries must read the same as the page's text
    import json
    after, _ = read()
    entries = []
    for node in after['entries']['references']['nodes']:
        answer = (node['answer'] or {}).get('value')
        entries.append({'question': (node['question'] or {}).get('value') or '',
                        'answer': json.loads(answer)['children'] if answer else []})
    print('Read back: %d entries on the page; %s.'
          % (len(entries), 'they match the page\'s text' if same(entries, pairs) else 'THEY DO NOT MATCH the page\'s text'))


if __name__ == '__main__':
    main()
