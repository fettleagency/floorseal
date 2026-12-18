#!/usr/bin/env python3
"""
Puts the product fields and the collection fields in the Shopify admin in the order their
pages show them.

    python3 tools/order_fields.py --dry-run  list the order now and the order after, change nothing
    python3 tools/order_fields.py            set the order

It changes only where each field sits on the product's or the collection's admin page. No
value, no product, no collection and nothing a customer sees is changed. A field in a list
below that is not pinned yet is pinned; a field in neither list stays behind "View all".

How Shopify orders them: each pinned field has a position, and the admin lists the highest
position first. A field pinned now goes to the top. So this unpins every pinned field of the
type, then pins the listed ones from the last to the first. Safe to run again: a type already
in its order is left alone.
"""

import sys

from shopify_admin import graphql

# Top to bottom, following the product page (templates/product.json)
ORDER = [
    'strapline',             # product cards
    'summary',               # buy section
    'key_points',
    'after_key_points',
    'user_guide',
    'quick_facts',           # quick facts
    'quick_fact_1_icon',     # the icon of each quick fact, in the same order
    'quick_fact_2_icon',
    'quick_fact_3_icon',
    'intro_heading',         # intro, above the description
    'technical_data_sheet',
    'surface',               # suitable for
    'what_it_does',          # text-and-image blocks
    'what_it_does_image',
    'what_it_does_before',
    'where_to_use',
    'where_to_use_image',
    'where_to_use_before',
    'how_to_use',
    'faq_entries',           # FAQs: one entry per question
    'guides',                # how-to guides; pinned here for the first time
    'location',              # the Location filter; not shown on the page
    'coverage',              # the full coverage wording; shows at the end of "How to use"
]

# Top to bottom, following the surface page (templates/collection.surface.json), then the
# fields that are defaults for the collection's products. Every collection field is listed.
COLLECTION_ORDER = [
    'short_name',            # [surface] in the headings down the page
    'banner_image',          # hero: the wide photo, then its colour
    'surface_colour',
    'surface_tint',
    'hero_points',
    'clean_text',            # step 1
    'seal_text',             # step 2
    'problem_tiles',         # common problems
    'guides',                # guides slider; also the default for the collection's products
    'guide_tag',             # the guides filter on Cleaners and Sealers
    'more_about_cleaning',   # more about, left and right columns
    'more_about_sealing',
    'complete_the_job',      # defaults for the collection's products
    'aftercare',
]

ORDERS = [('PRODUCT', 'Product fields', ORDER), ('COLLECTION', 'Collection fields', COLLECTION_ORDER)]

LIST = '''query($owner: MetafieldOwnerType!) { metafieldDefinitions(first: 100, ownerType: $owner, namespace: "custom") {
  nodes { id key name pinnedPosition } } }'''
UNPIN = '''mutation($id: ID!) { metafieldDefinitionUnpin(definitionId: $id) {
  userErrors { message } } }'''
PIN = '''mutation($id: ID!) { metafieldDefinitionPin(definitionId: $id) {
  pinnedDefinition { pinnedPosition } userErrors { message } } }'''


def fields(owner):
    return {node['key']: node for node in graphql(LIST, {'owner': owner})['metafieldDefinitions']['nodes']}


def shown(have):
    """The pinned fields as the admin lists them: highest position first."""
    pinned = [node for node in have.values() if node['pinnedPosition'] is not None]
    return [node['key'] for node in sorted(pinned, key=lambda node: -node['pinnedPosition'])]


def order(owner, title, wanted, dry_run):
    have = fields(owner)
    missing = [key for key in wanted if key not in have]
    if missing:
        sys.exit('Stopped: no such %s: %s' % (title.lower()[:-1], ', '.join(missing)))
    now = shown(have)
    left_out = [key for key in now if key not in wanted]
    if left_out:
        sys.exit('Stopped: %s pinned in the store but not in the order: %s' % (title.lower(), ', '.join(left_out)))

    print('%s\n     %-50s %s' % (title, 'In the admin now', 'After'))
    for row in range(max(len(now), len(wanted))):
        before = have[now[row]]['name'] if row < len(now) else ''
        after = have[wanted[row]]['name'] if row < len(wanted) else ''
        print('%3d  %-50s %s' % (row + 1, before, after))
    if now == wanted:
        print('Already in this order.\n')
        return
    if dry_run:
        print('Would unpin %d fields, then pin %d.\n' % (len(now), len(wanted)))
        return

    for key in now:
        errors = graphql(UNPIN, {'id': have[key]['id']})['metafieldDefinitionUnpin']['userErrors']
        if errors:
            sys.exit('Stopped unpinning %s: %s' % (key, '; '.join(e['message'] for e in errors)))
    for key in reversed(wanted):
        errors = graphql(PIN, {'id': have[key]['id']})['metafieldDefinitionPin']['userErrors']
        if errors:
            sys.exit('Stopped pinning %s: %s. Run again to finish.' % (key, '; '.join(e['message'] for e in errors)))

    after = shown(fields(owner))
    print('Done. The admin now lists: %s\n' % ', '.join(have[key]['name'] for key in after))
    if after != wanted:
        sys.exit('The order in the store does not match. Run again.')


def main():
    dry_run = '--dry-run' in sys.argv
    print('Dry run: nothing will be changed.\n' if dry_run else 'Setting the order.\n')
    for owner, title, wanted in ORDERS:
        order(owner, title, wanted, dry_run)


if __name__ == '__main__':
    main()
