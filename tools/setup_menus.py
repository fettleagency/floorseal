#!/usr/bin/env python3
"""
Creates the menus the Floorseal theme reads, in the Shopify store (Online Store > Navigation).

    python3 tools/setup_menus.py            create any that are missing
    python3 tools/setup_menus.py --dry-run  show what would be created, change nothing

1. Surfaces (handle "surfaces"). Two levels: the six surface groups, each with its
   sub-surfaces underneath. Every item links to that surface's collection. The list comes
   from surfaces.py. This menu is the single source of the surface hierarchy: the theme reads
   it for the header's Surfaces panel, the Surface filter's groups, the surface pages, the
   product selector and the footer's Surfaces column.

2. Help & advice (handle "help-advice"). The header's Help & advice panel: its first three
   top-level items are the panel's three columns (snippets/fs-help-menu.liquid).

3. Footer columns (handle "footer-columns"). Each top-level item is a footer column heading,
   the items under it its links (sections/fs-footer.liquid).

4. Footer policies (handle "footer-policies") and 5. Header more (handle "header-more", the
   "More" links at the bottom of the mobile menu).

Menus 2 to 5 are a starting point taken from the static build. Links to the Help & advice
page, the guides blog and the guides filters are real. Everything else points at the address
the page is expected to have (/pages/contact and so on), which is a 404 until that page
exists; the eight problems point at the Help & advice page until each has somewhere to go.

Safe to run again: a menu whose handle exists is left alone, so edits made in the admin are
never overwritten.
"""

import sys

from shopify_admin import graphql
from surfaces import GROUPS, handle

HELP = '/pages/help-advice'
GUIDES = '/blogs/guides'


def link(title, url, items=None):
    entry = {'title': title, 'type': 'HTTP', 'url': url}
    if items:
        entry['items'] = items
    return entry


PROBLEMS = ['Black spot', 'Green growth, moss & algae', 'Rust marks', 'Cement & grout haze', 'Efflorescence',
            'Tyre marks & oil', 'Faded colour', 'Dusty concrete floors']

# handle, title, items
OTHER_MENUS = [
    ('help-advice', 'Help & advice', [
        link('Solve a problem', HELP, [link(name, HELP) for name in PROBLEMS]),
        link('How-to guides', GUIDES, [
            link('Cleaning guides', GUIDES + '?tag=Cleaning'),
            link('Sealing guides', GUIDES + '?tag=Sealing'),
        ]),
        link('Get help', HELP, [
            link('Upload a photo', '/pages/upload-a-photo'),
            link('Technical Datasheets', '/pages/technical-information'),
            link('Frequently asked questions', '/pages/faqs'),
            link('Contact us', '/pages/contact'),
        ]),
    ]),
    ('footer-columns', 'Footer columns', [
        link('Help & advice', HELP, [
            link('How-to guides', GUIDES),
            link('Upload a photo', '/pages/upload-a-photo'),
            link('Technical Datasheets', '/pages/technical-information'),
            link('Request SDS', '/pages/request-sds'),
            link('FAQs', '/pages/faqs'),
            link('Contact', '/pages/contact'),
        ]),
        link('Company', '/pages/about', [
            link('About Floorseal', '/pages/about'),
            link('Trade accounts', '/pages/trade-accounts'),
            link('Delivery', '/pages/delivery'),
            link('Returns', '/pages/returns'),
            link('Complaints', '/pages/complaints'),
        ]),
    ]),
    ('footer-policies', 'Footer policies', [
        link('Privacy policy', '/policies/privacy-policy'),
        # No cookie page yet: the old site's was written by its cookie plugin, so there is no
        # text to carry over. Goes to the privacy policy until Floorseal supplies wording
        # (Charlie, 16 December 2026; tracker no. 27).
        link('Cookie policy', '/policies/privacy-policy'),
        link('Terms & conditions', '/policies/terms-of-service'),
    ]),
    ('header-more', 'Header more', [
        link('Delivery', '/pages/delivery'),
        link('Returns', '/pages/returns'),
        link('About Floorseal', '/pages/about'),
        link('Contact', '/pages/contact'),
    ]),
]

CREATE = '''
mutation($title: String!, $handle: String!, $items: [MenuItemCreateInput!]!) {
  menuCreate(title: $title, handle: $handle, items: $items) {
    menu { id handle items { title items { title } } }
    userErrors { field message }
  }
}'''


def collection_ids():
    ids, cursor = {}, None
    while True:
        data = graphql('''query($cursor: String) { collections(first: 100, after: $cursor) {
            nodes { id handle } pageInfo { hasNextPage endCursor } } }''', {'cursor': cursor})['collections']
        ids.update({node['handle']: node['id'] for node in data['nodes']})
        if not data['pageInfo']['hasNextPage']:
            return ids
        cursor = data['pageInfo']['endCursor']


def surfaces_items():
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
    return items


def create(menu_handle, title, items, have, dry_run):
    if menu_handle in have:
        print('  exists    %-16s (handle "%s")' % (title, menu_handle))
        return
    items = items() if callable(items) else items
    count = sum(len(entry.get('items', [])) for entry in items)
    summary = '%d items%s' % (len(items), ', %d under them' % count if count else '')
    if dry_run:
        print('  would add %-16s (handle "%s"): %s' % (title, menu_handle, summary))
        return
    result = graphql(CREATE, {'title': title, 'handle': menu_handle, 'items': items})['menuCreate']
    if result['userErrors']:
        print('  FAILED    %-16s %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
    else:
        print('  added     %-16s (handle "%s"): %s' % (title, result['menu']['handle'], summary))


def main():
    dry_run = '--dry-run' in sys.argv
    have = {menu['handle'] for menu in graphql('{ menus(first: 50) { nodes { handle } } }')['menus']['nodes']}

    create('surfaces', 'Surfaces', surfaces_items, have, dry_run)
    for menu_handle, title, items in OTHER_MENUS:
        create(menu_handle, title, items, have, dry_run)


if __name__ == '__main__':
    main()
