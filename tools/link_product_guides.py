#!/usr/bin/env python3
"""
Fills each product's "Guides" list (product metafield custom.guides, shown under "Guides and
advice for this product") from the guides that use it.

Where the link comes from: every guide's "Products used in this guide" (article metafield
custom.products), which tools/import_guides.py copied from the Elementor product grid on the
WordPress post. Turned round, that gives each product the guides it appears in. Nothing is
written or guessed beyond that.

    python3 tools/link_product_guides.py            what would be set, per product (reads only)
    python3 tools/link_product_guides.py --apply    write it to the store

Rules
- Published guides in the "guides" blog only, newest first.
- The product's own user guide (custom.user_guide) is left out of the list: the section always
  shows it first anyway.
- A product whose list is already filled in is left alone (it may have been chosen by hand),
  and so is a product no guide uses. Nothing is ever cleared.
- TEST products (handle starting "test-") are skipped.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402

BLOG_HANDLE = 'guides'

ARTICLES = '''query($c: String) { articles(first: 100, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { id handle title isPublished publishedAt blog { handle }
          products: metafield(namespace: "custom", key: "products") { value } } } }'''
PRODUCTS = '''query($c: String) { products(first: 100, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { id handle title status
          guides: metafield(namespace: "custom", key: "guides") { value }
          userGuide: metafield(namespace: "custom", key: "user_guide") { value } } } }'''
SET = '''mutation($fields: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $fields) {
  metafields { id } userErrors { field message } } }'''


def every(query, key):
    out, cursor = [], None
    while True:
        page = graphql(query, {'c': cursor})[key]
        out += page['nodes']
        if not page['pageInfo']['hasNextPage']:
            return out
        cursor = page['pageInfo']['endCursor']


def main():
    apply = '--apply' in sys.argv[1:]

    guides = [a for a in every(ARTICLES, 'articles')
              if a['blog']['handle'] == BLOG_HANDLE and a['isPublished']]
    guides.sort(key=lambda a: a['publishedAt'] or '', reverse=True)

    used_in = {}
    for guide in guides:
        for product_id in json.loads((guide['products'] or {}).get('value') or '[]'):
            used_in.setdefault(product_id, []).append(guide)

    to_set, kept, none = [], [], []
    for product in every(PRODUCTS, 'products'):
        if product['status'] != 'ACTIVE' or product['handle'].startswith('test-'):
            continue
        if product['guides'] and json.loads(product['guides']['value'] or '[]'):
            kept.append(product)
            continue
        user_guide = (product['userGuide'] or {}).get('value')
        chosen = [g for g in used_in.get(product['id'], []) if g['id'] != user_guide]
        if not chosen:
            none.append(product)
            continue
        to_set.append((product, chosen))

    for product, chosen in to_set:
        print('%s (%d)' % (product['title'], len(chosen)))
        for guide in chosen:
            print('    %s' % guide['title'])
    print()
    print('To set: %d products. Already chosen, left alone: %d. No guide uses them: %d%s' % (
        len(to_set), len(kept), len(none),
        (' (' + ', '.join(p['handle'] for p in none) + ')') if none else ''))

    if not apply:
        print('Read only. Run again with --apply to write these lists.')
        return

    failed = 0
    for i in range(0, len(to_set), 25):
        fields = [{'ownerId': product['id'], 'namespace': 'custom', 'key': 'guides',
                   'type': 'list.article_reference', 'value': json.dumps([g['id'] for g in chosen])}
                  for product, chosen in to_set[i:i + 25]]
        errors = graphql(SET, {'fields': fields})['metafieldsSet']['userErrors']
        for error in errors:
            print('  FAILED %s: %s' % (error['field'], error['message']))
        failed += len(errors)
    print('Written: %d products%s.' % (len(to_set), ', with %d errors' % failed if failed else ''))


if __name__ == '__main__':
    main()
