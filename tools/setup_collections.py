#!/usr/bin/env python3
"""
Creates the Floorseal collections in the Shopify store. All are automated: products join by
rule, nobody adds them by hand.

    python3 tools/setup_collections.py            create any that are missing
    python3 tools/setup_collections.py --dry-run  list what would be created, change nothing

1. The three main collections: Cleaners, Sealers and Accessories. One rule each: the product's
   type equals the collection's name. A product has one type, so it is in exactly one of the
   three, which is what the breadcrumb relies on.

2. The 32 surface collections (the list is in surfaces.py), filled from the product's
   Surfaces field (custom.surface):
   - a sub-surface (Indian sandstone) holds products tagged with that surface;
   - a group (Patio & paving) holds products tagged with any of its sub-surfaces;
   - Roofs and Wood & decking have no sub-surfaces and hold products tagged with their own name.
   A collection's handle is its name the way Liquid's handleize writes it, so the theme can
   find a surface's collection from the surface's name.

Safe to run again: a collection whose handle already exists is left alone.
(A collection cannot be switched between automated and hand-picked after it is made.)
"""

import sys

from shopify_admin import graphql
from surfaces import GROUPS, handle, values

MAIN = ['Cleaners', 'Sealers', 'Accessories']

CREATE = '''
mutation($input: CollectionInput!) {
  collectionCreate(input: $input) {
    collection { id handle title }
    userErrors { field message }
  }
}'''


def surface_definition_id():
    nodes = graphql('''{ metafieldDefinitions(first: 5, ownerType: PRODUCT, namespace: "custom", key: "surface") {
        nodes { id } } }''')['metafieldDefinitions']['nodes']
    if not nodes:
        sys.exit('The product Surfaces field does not exist yet. Run tools/setup_fields.py first.')
    return nodes[0]['id']


def create(title, collection_handle, rules, any_rule, dry_run, note):
    found = graphql('query($h: String!) { collectionByHandle(handle: $h) { id } }', {'h': collection_handle})['collectionByHandle']
    if found:
        print('  exists    %-26s' % title)
        return
    if dry_run:
        print('  would add %-26s /collections/%-26s %s' % (title, collection_handle, note))
        return
    result = graphql(CREATE, {'input': {
        'title': title,
        'handle': collection_handle,
        'ruleSet': {'appliedDisjunctively': any_rule, 'rules': rules},
    }})['collectionCreate']
    if result['userErrors']:
        print('  FAILED    %-26s %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
    else:
        print('  added     %-26s /collections/%s' % (title, result['collection']['handle']))


def main():
    dry_run = '--dry-run' in sys.argv

    print('Main collections')
    for title in MAIN:
        create(title, title.lower(), [{'column': 'TYPE', 'relation': 'EQUALS', 'condition': title}], False,
               dry_run, 'product type equals "%s"' % title)

    print('\nSurface collections')
    definition = surface_definition_id()

    def surface_rule(value):
        return {'column': 'PRODUCT_METAFIELD_DEFINITION', 'relation': 'EQUALS', 'condition': value,
                'conditionObjectId': definition}

    for group, children in GROUPS:
        members = values(group, children)
        create(group, handle(group), [surface_rule(v) for v in members], True, dry_run,
               'surface is any of %d' % len(members) if children else 'surface equals "%s"' % group)
        for child in children:
            create(child, handle(child), [surface_rule(child)], False, dry_run, 'surface equals "%s"' % child)

    if not dry_run:
        print('\nNot done by this script: publishing to the Online Store.')


if __name__ == '__main__':
    main()
