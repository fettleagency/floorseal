#!/usr/bin/env python3
"""
Sets the guide tag (collection field custom.guide_tag, "Guides: show only this tag") on Cleaners and Sealers,
so each page's guides slider shows guides of its own kind: cleaning guides on Cleaners, sealing
guides on Sealers. The theme reads it in sections/fs-guides.liquid.

    python3 tools/set_guide_tags.py            dry run: say what would be set, change nothing
    python3 tools/set_guide_tags.py --apply    set it

It only fills an empty field. A collection that already has a guide tag, whatever it says, is
left alone, so a value changed in the admin is never put back. Each collection is read again
just before it is written. Nothing else on the collection is touched.

Run tools/setup_fields.py first: it creates the field.
"""

import sys

from shopify_admin import graphql

TAGS = [('cleaners', 'Cleaning'), ('sealers', 'Sealing')]

READ = '''
query($handle: String!) {
  collectionByIdentifier(identifier: {handle: $handle}) {
    id title
    metafield(namespace: "custom", key: "guide_tag") { value }
  }
}'''

SET = '''
mutation($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) {
    metafields { id value }
    userErrors { field message }
  }
}'''


def main():
    apply = '--apply' in sys.argv
    print('Setting guide tags.\n' if apply else 'Dry run: nothing will be changed.\n')

    have = graphql('''{ metafieldDefinitions(first: 5, ownerType: COLLECTION, namespace: "custom", key: "guide_tag") {
        nodes { id } } }''')['metafieldDefinitions']['nodes']
    if not have:
        print('The field custom.guide_tag does not exist yet. Run tools/setup_fields.py first.')
        if apply:
            sys.exit(1)

    for handle, tag in TAGS:
        found = graphql(READ, {'handle': handle})['collectionByIdentifier']
        if not found:
            print('  MISSING  no collection with the handle "%s"' % handle)
            continue
        current = (found['metafield'] or {}).get('value')
        if current:
            print('  kept     %-12s already says "%s"' % (found['title'], current))
            continue
        if not apply:
            print('  would set %-12s guide tag "%s"' % (found['title'], tag))
            continue
        result = graphql(SET, {'metafields': [{
            'ownerId': found['id'], 'namespace': 'custom', 'key': 'guide_tag',
            'type': 'single_line_text_field', 'value': tag,
        }]})['metafieldsSet']
        if result['userErrors']:
            print('  FAILED   %-12s %s' % (found['title'], '; '.join(e['message'] for e in result['userErrors'])))
        else:
            print('  set      %-12s guide tag "%s"' % (found['title'], tag))


if __name__ == '__main__':
    main()
