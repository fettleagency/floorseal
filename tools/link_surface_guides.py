#!/usr/bin/env python3
"""
Fills each surface collection's "Guides" list (collection metafield custom.guides, shown in the
Guides section of the surface page) from the guides tagged with that surface.

Where the link comes from: the guides' surface tags, which tools/import_guides.py set from the
WordPress material tags (docs/surface-mapping-rules.csv). A tag is the surface's name exactly as
in tools/surfaces.py ("Indian sandstone"). Nothing is guessed beyond that.

    python3 tools/link_surface_guides.py            what would be set, per surface (reads only)
    python3 tools/link_surface_guides.py --apply    write it to the store

Rules
- Published guides in the "guides" blog only, newest first.
- A sub-surface (or Roofs, Wood & decking): the guides tagged with its name.
- A group (Patio & paving, Driveways...): the guides tagged with the group's name or with any of
  its sub-surfaces' names.
- A surface no guide is tagged with is left empty; the Guides section then shows its group's
  list (sections/fs-guides.liquid).
- A surface whose list is already filled in is left alone (it may have been chosen by hand).
  Nothing is ever cleared. Run it again after new guides are tagged to add them; to refresh a
  list, empty it in the admin first.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402
from surfaces import GROUPS, handle  # noqa: E402

BLOG_HANDLE = 'guides'

ARTICLES = '''query($c: String) { articles(first: 100, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { id title tags isPublished publishedAt blog { handle } } } }'''
COLLECTION = '''query($h: String!) { collectionByHandle(handle: $h) { id title
  guides: metafield(namespace: "custom", key: "guides") { value } } }'''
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

    def tagged(*names):
        return [g for g in guides if set(names) & set(g['tags'])]

    surfaces = []
    for group, children in GROUPS:
        surfaces.append((group, tagged(group, *children)))
        surfaces += [(child, tagged(child)) for child in children]

    to_set, kept, empty, missing = [], [], [], []
    for name, chosen in surfaces:
        collection = graphql(COLLECTION, {'h': handle(name)})['collectionByHandle']
        if not collection:
            missing.append(name)
        elif collection['guides'] and json.loads(collection['guides']['value'] or '[]'):
            kept.append(name)
        elif not chosen:
            empty.append(name)
        else:
            to_set.append((collection, chosen))

    for collection, chosen in to_set:
        print('%s (%d)' % (collection['title'], len(chosen)))
        for guide in chosen:
            print('    %s' % guide['title'])
    print()
    print('To set: %d surfaces. Already chosen, left alone: %d%s. No tagged guides: %d%s.%s' % (
        len(to_set), len(kept), (' (' + ', '.join(kept) + ')') if kept else '',
        len(empty), (' (' + ', '.join(empty) + ')') if empty else '',
        (' Not in the store: ' + ', '.join(missing)) if missing else ''))

    if not apply:
        print('Read only. Run again with --apply to write these lists.')
        return

    failed = 0
    for i in range(0, len(to_set), 25):
        fields = [{'ownerId': collection['id'], 'namespace': 'custom', 'key': 'guides',
                   'type': 'list.article_reference', 'value': json.dumps([g['id'] for g in chosen])}
                  for collection, chosen in to_set[i:i + 25]]
        errors = graphql(SET, {'fields': fields})['metafieldsSet']['userErrors']
        for error in errors:
            print('  FAILED %s: %s' % (error['field'], error['message']))
        failed += len(errors)
    print('Written: %d surfaces%s.' % (len(to_set), ', with %d errors' % failed if failed else ''))


if __name__ == '__main__':
    main()
