#!/usr/bin/env python3
"""
Creates one clearly named test product in the Shopify store, filled with the real
Black Spot Remover Plus content from the sanitised WooCommerce dump.

    python3 tools/create_test_product.py --dry-run   show what would be sent, change nothing
    python3 tools/create_test_product.py             create it (does nothing if it exists)
    python3 tools/create_test_product.py --delete    remove it again

It is the first run of the content mapping the full import will use:
  short description  -> custom.summary and custom.key_points
  long description   -> custom.intro_heading, the product description, and the two detail blocks
  directions for use -> custom.how_to_use
  FAQ repeater       -> one FAQ entry per question, listed in custom.faq_entries ("FAQs" in
                        the admin; see tools/faq_entries.py). --delete removes them again.
  coverage           -> custom.coverage
Test-only extras, not from the dump: a "100ml Sample" size, per-size coverage lines, quick
facts and the strapline (taken from the design mock), and placeholder images.
"""

import csv
import json
import os
import re
import sys

import faq_entries
from richtext import document, from_html, heading, plain
from shopify_admin import ROOT, graphql
from wp_data import load, split_sections

TITLE = 'TEST – Black Spot Remover Plus'
SOURCE = 'Black Spot Remover Plus'
PLACEHOLDER = 'https://placehold.co/1500x1500/D9DBE0/6B7380/png?text=%s'

IMAGES = [
    ('Pack+shot', 'Black Spot Remover Plus, 5 litre container'),
    ('Captioned+1', 'Caption: Removes black spot staining & algae quickly'),
    ('Captioned+2', 'Caption: No need to pressure wash simply hose off'),
    ('Plain+photo', 'Patio after treatment'),
]
# name, price, per-size coverage, sold out
SIZES = [
    ('5 Litre', None, 'covers 20–25 m²', False),
    ('10 Litre', None, 'covers 40–50 m²', False),
    ('20 Litre', None, 'covers 80–100 m²', True),
    ('100ml Sample', '4.95', '', False),
]


def blocks_to_html(blocks):
    """Simple HTML for the standard product description."""
    def inline(nodes):
        out = []
        for node in nodes:
            if node['type'] == 'link':
                out.append('<a href="%s">%s</a>' % (node['url'], inline(node['children'])))
            else:
                value = node['value'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                if node.get('bold'):
                    value = '<strong>%s</strong>' % value
                if node.get('italic'):
                    value = '<em>%s</em>' % value
                out.append(value)
        return ''.join(out)

    html = []
    for block in blocks:
        if block['type'] == 'paragraph':
            html.append('<p>%s</p>' % inline(block['children']))
        elif block['type'] == 'heading':
            html.append('<h%d>%s</h%d>' % (block['level'], inline(block['children']), block['level']))
        elif block['type'] == 'list':
            tag = 'ol' if block['listType'] == 'ordered' else 'ul'
            html.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(i['children']) for i in block['children']), tag))
    return '\n'.join(html)


def surfaces_for(title):
    path = os.path.join(ROOT, 'docs', 'surface-mapping.csv')
    with open(path, encoding='utf-8-sig') as handle:
        for row in csv.DictReader(handle):
            if row['Product'] == title:
                return [s for s in row['Proposed surfaces'].split('; ') if s], \
                       [l for l in ('Exterior', 'Interior') if row[l] == 'Yes']
    return [], []


def build():
    site = load()
    product = site.product(SOURCE)
    meta = site.meta[product['ID']]

    excerpt = product['post_excerpt'] or ''
    summary = plain(excerpt.split('<ul')[0])
    points = [plain(item) for item in re.findall(r'<li[^>]*>(.*?)</li>', excerpt, re.S)]

    sections = split_sections(product['post_content'])
    intro_heading, intro_body = sections[0] if sections else (None, '')
    details = sections[1:3]

    faqs = faq_entries.pairs_from(site.faqs(product['ID']), line_breaks=False)

    surfaces, locations = surfaces_for(SOURCE)

    fields = {
        'strapline': ('single_line_text_field', 'Removes black spot lichen'),
        'summary': ('multi_line_text_field', summary),
        'key_points': ('list.single_line_text_field', json.dumps(points, ensure_ascii=False)),
        'quick_facts': ('list.single_line_text_field', json.dumps([
            'Coverage: ~4 m² per litre', 'Application: Sprayer or watering can', 'Fast acting: Easy to use, deep cleaning',
        ], ensure_ascii=False)),
        'coverage': ('multi_line_text_field', plain(meta.get('product_coverage'))),
        'intro_heading': ('single_line_text_field', intro_heading or ''),
        'how_to_use': ('rich_text_field', document(from_html(meta.get('directions_for_use')))),
        'surface': ('list.single_line_text_field', json.dumps(surfaces, ensure_ascii=False)),
        'location': ('list.single_line_text_field', json.dumps(locations)),
    }
    for key, section in zip(('what_it_does', 'where_to_use'), details):
        fields[key] = ('rich_text_field', document([heading(section[0], 3)] + from_html(section[1], min_level=4)))

    prices = {}
    for variation in site.variations(product['ID']):
        variation_meta = site.meta[variation['ID']]
        name = variation['post_title'].split(' - ')[-1]
        prices[name] = (variation_meta.get('_price'), variation_meta.get('_sku'), variation_meta.get('_woosea_gtin'))

    return {
        'description': blocks_to_html(from_html(intro_body)),
        'fields': {key: value for key, value in fields.items() if value[1] not in ('', '[]', None)},
        'prices': prices,
        'faqs': faqs,
    }


def find_existing():
    data = graphql('query($q: String!) { products(first: 5, query: $q) { nodes { id title handle } } }',
                   {'q': 'title:"%s"' % TITLE})
    return [node for node in data['products']['nodes'] if node['title'] == TITLE]


# The handle Shopify gives the test product, which its FAQ entries are named after
HANDLE = 'test-black-spot-remover-plus'


def main():
    if '--delete' in sys.argv:
        for node in find_existing():
            result = graphql('mutation($id: ID!) { productDelete(input: {id: $id}) { deletedProductId userErrors { message } } }',
                             {'id': node['id']})['productDelete']
            print('Deleted %s' % node['title'] if not result['userErrors'] else 'FAILED: %s' % result['userErrors'])
        # Deleting a product leaves its FAQ entries behind: remove the ones this script made
        names, failed = faq_entries.delete_made_for(HANDLE)
        if names:
            print('Deleted its %d FAQ entries%s' % (len(names), '' if not failed else ', except %d' % len(failed)))
        return

    content = build()
    print('Source: "%s" from the sanitised dump' % SOURCE)
    print('Description: %d characters of HTML' % len(content['description']))
    for key, (kind, value) in content['fields'].items():
        print('  custom.%-16s %-28s %s' % (key, kind, (value[:70] + '…') if len(value) > 70 else value))
    print('FAQs: %d entries, one per question' % len(content['faqs']))
    print('Sizes: ' + ', '.join(
        '%s £%s%s' % (name, price or content['prices'].get(name, ('?',))[0], ' (sold out)' if sold_out else '')
        for name, price, _, sold_out in SIZES))

    if '--dry-run' in sys.argv:
        print('\nDry run: nothing was created.')
        return
    if find_existing():
        print('\n"%s" already exists. Nothing created. Use --delete to remove it first.' % TITLE)
        return
    blocking = faq_entries.in_the_way(HANDLE, len(content['faqs']))
    if blocking:
        print('\nFAQ entries named %s-faq-NN are already in the store (%d of them). Nothing created. '
              'Use --delete to remove them first.' % (HANDLE, len(blocking)))
        return

    # The FAQ entries are made first and listed in the call that creates the product
    made = faq_entries.create(HANDLE, content['faqs'])

    created = graphql('''
        mutation($product: ProductCreateInput!, $media: [CreateMediaInput!]) {
          productCreate(product: $product, media: $media) {
            product { id handle }
            userErrors { field message }
          }
        }''', {
        'product': {
            'title': TITLE,
            'handle': HANDLE,
            'descriptionHtml': content['description'],
            'status': 'ACTIVE',
            'vendor': 'Floorseal',
            'productType': 'Cleaners',
            'productOptions': [{'name': 'Size', 'values': [{'name': name} for name, _, _, _ in SIZES]}],
            'metafields': [{'namespace': 'custom', 'key': key, 'type': kind, 'value': value}
                           for key, (kind, value) in content['fields'].items()]
                          + ([faq_entries.listed(made)] if made else []),
        },
        'media': [{'originalSource': PLACEHOLDER % label, 'alt': alt, 'mediaContentType': 'IMAGE'}
                  for label, alt in IMAGES],
    })['productCreate']
    if created['userErrors']:
        faq_entries.delete(made)
        sys.exit('productCreate failed, so its %d FAQ entries were deleted again: %s'
                 % (len(made), json.dumps(created['userErrors'], indent=2)))
    product_id = created['product']['id']
    print('\nCreated product: /products/%s, with %d FAQ entries' % (created['product']['handle'], len(made)))

    def variants(track_inventory):
        rows = []
        for name, price, coverage, sold_out in SIZES:
            source_price, sku, barcode = content['prices'].get(name, (None, None, None))
            row = {
                'optionValues': [{'optionName': 'Size', 'name': name}],
                'price': price or source_price or '0.00',
            }
            if barcode:
                row['barcode'] = barcode
            # Shopify tracks stock on new variants by default, and a tracked variant with
            # nothing in stock is sold out. So tracking is switched off, except on the one
            # size that is meant to show as sold out.
            row['inventoryItem'] = {'tracked': bool(sold_out and track_inventory)}
            if sku:
                row['inventoryItem']['sku'] = 'TEST-' + sku
            if sold_out and track_inventory:
                row['inventoryPolicy'] = 'DENY'
            if coverage:
                row['metafields'] = [{'namespace': 'custom', 'key': 'coverage', 'type': 'single_line_text_field', 'value': coverage}]
            rows.append(row)
        return rows

    mutation = '''
        mutation($id: ID!, $variants: [ProductVariantsBulkInput!]!) {
          productVariantsBulkCreate(productId: $id, variants: $variants, strategy: REMOVE_STANDALONE_VARIANT) {
            productVariants { title price availableForSale }
            userErrors { field message }
          }
        }'''
    result = graphql(mutation, {'id': product_id, 'variants': variants(True)})['productVariantsBulkCreate']
    if result['userErrors']:
        print('Could not mark a size sold out (%s). Creating the sizes without it.' % result['userErrors'][0]['message'])
        result = graphql(mutation, {'id': product_id, 'variants': variants(False)})['productVariantsBulkCreate']
    if result['userErrors']:
        sys.exit('Creating the sizes failed: ' + json.dumps(result['userErrors'], indent=2))
    for variant in result['productVariants']:
        print('  size: %-14s £%s  %s' % (variant['title'], variant['price'], 'available' if variant['availableForSale'] else 'SOLD OUT'))

    print('\nNot done by this script: publishing to the Online Store. Tick "Online Store" on the product\n'
          'in the Shopify admin (or give the app the publications permission) so the storefront can show it.')


if __name__ == '__main__':
    main()
