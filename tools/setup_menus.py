#!/usr/bin/env python3
"""
Creates the Surfaces menu in the Shopify store (Online Store > Navigation).

    python3 tools/setup_menus.py            create it if it is missing
    python3 tools/setup_menus.py --dry-run  show what would be created, change nothing

Two levels: the six surface groups, each with its sub-surfaces underneath. Every item links to
that surface's collection. The list comes from surfaces.py.

This menu is the single source of the surface hierarchy. The theme reads it to group the
Surface filter (sections/fs-collection-listing.liquid), and it is what the Surfaces mega menu,
the "Choose your surface" tiles and the product selector are to be built from. Reordering or
re-nesting items in the Shopify admin changes all of those.

Safe to run again: if a menu with the handle "surfaces" exists it is left alone, so edits made
in the admin are never overwritten.
"""

import sys

from shopify_admin import graphql
from surfaces import GROUPS, handle

HANDLE = 'surfaces'


def collection_ids():
    ids, cursor = {}, None
    while True:
        data = graphql('''query($cursor: String) { collections(first: 100, after: $cursor) {
            nodes { id handle } pageInfo { hasNextPage endCursor } } }''', {'cursor': cursor})['collections']
        ids.update({node['handle']: node['id'] for node in data['nodes']})
        if not data['pageInfo']['hasNextPage']:
            return ids
        cursor = data['pageInfo']['endCursor']


def main():
    dry_run = '--dry-run' in sys.argv
    existing = [m for m in graphql('{ menus(first: 50) { nodes { id handle title } } }')['menus']['nodes'] if m['handle'] == HANDLE]
    if existing:
        print('The "%s" menu already exists. Left as it is.' % existing[0]['title'])
        return

    ids = collection_ids()

    def item(name):
        if handle(name) not in ids:
            sys.exit('No collection for "%s". Run tools/setup_collections.py first.' % name)
        return {'title': name, 'type': 'COLLECTION', 'resourceId': ids[handle(name)]}

    items = []
    for group, children in GROUPS:
        entry = item(group)
        entry['items'] = [item(child) for child in children]
        items.append(entry)
        print('  %s%s' % (group, ': ' + ', '.join(children) if children else ''))

    if dry_run:
        print('\nDry run: nothing was created.')
        return

    result = graphql('''
        mutation($title: String!, $handle: String!, $items: [MenuItemCreateInput!]!) {
          menuCreate(title: $title, handle: $handle, items: $items) {
            menu { id handle items { title items { title } } }
            userErrors { field message }
          }
        }''', {'title': 'Surfaces', 'handle': HANDLE, 'items': items})['menuCreate']
    if result['userErrors']:
        sys.exit('menuCreate failed: ' + '; '.join(e['message'] for e in result['userErrors']))
    menu = result['menu']
    print('\nCreated the "%s" menu: %d groups, %d sub-surfaces' % (
        menu['handle'], len(menu['items']), sum(len(i['items']) for i in menu['items'])))


if __name__ == '__main__':
    main()
