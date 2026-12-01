#!/usr/bin/env python3
"""
Fills the Patio & paving surface collection with the content from the static build
(source/assets/static/surface.html), so the surface page template can be checked against it.

    python3 tools/create_test_surface.py --dry-run   show what would be sent, change nothing
    python3 tools/create_test_surface.py             write it

It sets, on the Patio & paving collection: the description, a placeholder photo, and the
surface fields (short name, the two colours, the three points, the clean and seal text and the
two "More about" columns). It gives each patio sub-surface a placeholder photo for its tile.
Everything here is placeholder content, to be replaced by the real content.
Not set: the problems list, which needs guide articles.
"""

import json
import sys

from richtext import document, from_html
from shopify_admin import graphql
from surfaces import GROUPS, handle

GROUP = 'Patio & paving'
HERO_IMAGE = 'https://placehold.co/1040x906/D9DBE0/6B7380.png'
TILE_IMAGE = 'https://placehold.co/800x948/D9DBE0/6B7380.png'

DESCRIPTION = ('<p>Professional grade patio cleaning and patio sealing products for natural stone, '
               'porcelain and concrete patios.</p>')

CLEANING = '''<h3>Looking for the best patio cleaning products?</h3>
<p>Floorseal has the best range of patio cleaners to suit all your patio cleaning requirements. For general and deep cleaning of your patio we recommend Floorseal Patio Cleaner Plus. For additional cleaning power and the removal of ingrained black spot use Floorseal Black Spot Remover Plus.</p>
<p>For general annual maintenance of any type of patio, particularly the removal of algae or any green organic matter, use Floorseal Green Remover Concentrate. It can be sprayed on and left to work over days, weeks or months, and keeps working for up to a year after application.</p>'''

SEALING = '''<h3>What’s the best way to seal a patio?</h3>
<p>There are various types of sealer for different types of patio. Natural Stone Sealer Breathe retains an unaltered natural appearance on sandstones and porous stone. Indian Sandstone Sealer &amp; Colour Intensifier seals and enhances naturally colourful sandstones. Porcelain Tile Sealer for Patios applies a protective top coat to modern porcelain patios.</p>
<p>We have a wide range of patio sealers in our sealers section to choose from.</p>'''

FIELDS = [
    ('short_name', 'single_line_text_field', 'patio'),
    ('surface_colour', 'color', '#756C61'),
    ('surface_tint', 'color', '#E5E3E0'),
    ('hero_points', 'list.single_line_text_field',
     json.dumps(['Clean patio surfaces', 'Clean patio surfaces', 'Clean patio surfaces'])),
    ('clean_text', 'multi_line_text_field',
     'For general and deep cleaning use Patio Cleaner Plus. For ingrained black spot use Black Spot Remover Plus. '
     'For annual maintenance and green growth, Green Remover Concentrate keeps working for up to a year.'),
    ('seal_text', 'multi_line_text_field',
     'Natural Stone Sealer Breathe keeps an unaltered natural look on sandstone and porous stone. Indian Sandstone '
     'Sealer & Colour Intensifier enhances colourful sandstones. Porcelain Tile Sealer for Patios adds a protective '
     'top coat to porcelain.'),
    ('more_about_cleaning', 'rich_text_field', document(from_html(CLEANING))),
    ('more_about_sealing', 'rich_text_field', document(from_html(SEALING))),
]

UPDATE = '''
mutation($input: CollectionInput!) {
  collectionUpdate(input: $input) {
    collection { id }
    userErrors { field message }
  }
}'''


def find(collection_handle):
    found = graphql('query($h: String!) { collectionByHandle(handle: $h) { id image { url } } }',
                    {'h': collection_handle})['collectionByHandle']
    if not found:
        sys.exit('No collection "%s". Run tools/setup_collections.py first.' % collection_handle)
    return found


def update(title, values, dry_run):
    if dry_run:
        print('  would update %-24s %s' % (title, ', '.join(k for k in values if k != 'id')))
        return
    errors = graphql(UPDATE, {'input': values})['collectionUpdate']['userErrors']
    print('  %-8s %s%s' % ('FAILED' if errors else 'updated', title,
                           ': ' + '; '.join(e['message'] for e in errors) if errors else ''))


def main():
    dry_run = '--dry-run' in sys.argv
    children = dict(GROUPS)[GROUP]

    group = find(handle(GROUP))
    values = {
        'id': group['id'],
        'descriptionHtml': DESCRIPTION,
        'metafields': [{'namespace': 'custom', 'key': key, 'type': kind, 'value': value}
                       for key, kind, value in FIELDS],
    }
    if not group['image']:
        values['image'] = {'src': HERO_IMAGE, 'altText': ''}
    update(GROUP, values, dry_run)

    for child in children:
        found = find(handle(child))
        if found['image']:
            print('  has photo %s' % child)
            continue
        update(child, {'id': found['id'], 'image': {'src': TILE_IMAGE, 'altText': ''}}, dry_run)


if __name__ == '__main__':
    main()
