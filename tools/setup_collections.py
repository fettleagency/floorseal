#!/usr/bin/env python3
"""
Creates the three main collections in the Shopify store: Cleaners, Sealers and Accessories.

    python3 tools/setup_collections.py            create any that are missing
    python3 tools/setup_collections.py --dry-run  list what would be created, change nothing

Each is an automated collection with one rule: the product's type equals the collection's
name. Set a product's type to "Cleaners" and it joins Cleaners by itself. A product has one
type, so it is in exactly one of the three, which is what the breadcrumb relies on.

Safe to run again: a collection whose handle already exists is left alone.
(A collection cannot be switched between automated and hand-picked after it is made.)
"""

import sys

from shopify_admin import graphql

MAIN = ['Cleaners', 'Sealers', 'Accessories']

CREATE = '''
mutation($input: CollectionInput!) {
  collectionCreate(input: $input) {
    collection { id handle title productsCount { count } }
    userErrors { field message }
  }
}'''


def main():
    dry_run = '--dry-run' in sys.argv
    for title in MAIN:
        handle = title.lower()
        found = graphql('query($h: String!) { collectionByHandle(handle: $h) { id } }', {'h': handle})['collectionByHandle']
        if found:
            print('  exists    %s' % title)
            continue
        if dry_run:
            print('  would add %s (product type equals "%s")' % (title, title))
            continue
        result = graphql(CREATE, {'input': {
            'title': title,
            'handle': handle,
            'ruleSet': {
                'appliedDisjunctively': False,
                'rules': [{'column': 'TYPE', 'relation': 'EQUALS', 'condition': title}],
            },
        }})['collectionCreate']
        if result['userErrors']:
            print('  FAILED    %s  %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
        else:
            print('  added     %s  /collections/%s' % (title, result['collection']['handle']))
    if not dry_run:
        print('\nNot done by this script: publishing. Tick "Online Store" on each collection in the Shopify\n'
              'admin (or give the app the publications permission) so the storefront can show them.')


if __name__ == '__main__':
    main()
