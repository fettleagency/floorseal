#!/usr/bin/env python3
"""
Puts the product fields in the Shopify admin in the order the product page shows them.

    python3 tools/order_fields.py --dry-run  list the order now and the order after, change nothing
    python3 tools/order_fields.py            set the order

It changes only where each field sits on the product's admin page. No field, no product and
nothing a customer sees is changed.

How Shopify orders them: each pinned field has a position, and the admin lists the highest
position first. A field pinned now goes to the top. So this unpins every field in ORDER, then
pins them from the last to the first. Safe to run again.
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
    'faqs',
    'faq_entries',           # FAQs as one entry per question, on trial
    'faq_text_trial',        # FAQs as one text box written with "Q:" and "A:", on trial
    'guides',                # how-to guides; pinned here for the first time
    'location',              # the Location filter; not shown on the page
    'coverage',              # not shown on the page
]

LIST = '''{ metafieldDefinitions(first: 100, ownerType: PRODUCT, namespace: "custom") {
  nodes { id key name pinnedPosition } } }'''
UNPIN = '''mutation($id: ID!) { metafieldDefinitionUnpin(definitionId: $id) {
  userErrors { message } } }'''
PIN = '''mutation($id: ID!) { metafieldDefinitionPin(definitionId: $id) {
  pinnedDefinition { pinnedPosition } userErrors { message } } }'''


def fields():
    return {node['key']: node for node in graphql(LIST)['metafieldDefinitions']['nodes']}


def shown(have):
    """The pinned fields as the admin lists them: highest position first."""
    pinned = [node for node in have.values() if node['pinnedPosition'] is not None]
    return [node['key'] for node in sorted(pinned, key=lambda node: -node['pinnedPosition'])]


def main():
    dry_run = '--dry-run' in sys.argv
    have = fields()
    missing = [key for key in ORDER if key not in have]
    if missing:
        sys.exit('Stopped: no such field: ' + ', '.join(missing))
    now = shown(have)
    left_out = [key for key in now if key not in ORDER]
    if left_out:
        sys.exit('Stopped: pinned in the store but not in ORDER: ' + ', '.join(left_out))

    print('Dry run: nothing will be changed.\n' if dry_run else 'Setting the order.\n')
    print('     %-34s %s' % ('In the admin now', 'After'))
    for row in range(max(len(now), len(ORDER))):
        before = have[now[row]]['name'] if row < len(now) else ''
        after = have[ORDER[row]]['name'] if row < len(ORDER) else ''
        print('%3d  %-34s %s' % (row + 1, before, after))
    if now == ORDER:
        print('\nAlready in this order.')
        return
    if dry_run:
        print('\nWould unpin %d fields, then pin %d.' % (len(now), len(ORDER)))
        return

    for key in now:
        errors = graphql(UNPIN, {'id': have[key]['id']})['metafieldDefinitionUnpin']['userErrors']
        if errors:
            sys.exit('Stopped unpinning %s: %s' % (key, '; '.join(e['message'] for e in errors)))
    for key in reversed(ORDER):
        errors = graphql(PIN, {'id': have[key]['id']})['metafieldDefinitionPin']['userErrors']
        if errors:
            sys.exit('Stopped pinning %s: %s. Run again to finish.' % (key, '; '.join(e['message'] for e in errors)))

    after = shown(fields())
    print('\nDone. The admin now lists: ' + ', '.join(have[key]['name'] for key in after))
    if after != ORDER:
        sys.exit('The order in the store does not match ORDER. Run again.')


if __name__ == '__main__':
    main()
