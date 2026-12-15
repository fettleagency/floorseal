#!/usr/bin/env python3
"""
Creates the Floorseal custom field definitions in the Shopify store.

    python3 tools/setup_fields.py            create anything that is missing
    python3 tools/setup_fields.py --dry-run  list what would be created, change nothing

Safe to run again: a definition that already exists is left alone. It only adds empty fields
(and the Aftercare content type, or a field that type is missing); it never changes or removes
content.

The field list here is the single record of the product data model. The help text on each
field is what an admin sees beside it in Shopify, so the writing rules live there.
"""

import json
import sys

from shopify_admin import graphql
from surfaces import SURFACES

IMAGE_ONLY = [{'name': 'file_type_options', 'value': json.dumps(['Image'])}]

# (key, name, type, help text, extra) in the order they should appear on the product
PRODUCT_FIELDS = [
    ('strapline', 'Strapline', 'single_line_text_field',
     'A few words shown above the product name on product cards, e.g. "Removes black spot lichen".', {}),
    ('summary', 'Summary', 'multi_line_text_field',
     'The short paragraph under the product title.', {}),
    ('key_points', 'Key points', 'list.single_line_text_field',
     'The bullet points under the summary. One point per entry.', {}),
    ('after_key_points', 'After the key points', 'rich_text_field',
     'Text shown under the key points, copied from the old short description (sizes, guide links, '
     'warnings). Keep any warning here.', {}),
    ('user_guide', 'User guide', 'article_reference',
     'The how-to guide for this product. Feeds every "user guide" button on the page.', {}),
    ('technical_data_sheet', 'Technical data sheet', 'file_reference',
     'The technical data sheet PDF. Feeds both download buttons on the page.', {}),
    ('surface', 'Surfaces', 'list.single_line_text_field',
     'Every surface this product suits. Drives the Surface filter, the surface pages and "Suitable for".',
     {'validations': [{'name': 'choices', 'value': json.dumps(SURFACES)}], 'collection_condition': True}),
    ('location', 'Location', 'list.single_line_text_field',
     'Where the product is used. Drives the Location filter.',
     {'validations': [{'name': 'choices', 'value': json.dumps(['Exterior', 'Interior'])}], 'collection_condition': True}),
    ('quick_facts', 'Quick facts', 'list.single_line_text_field',
     'Up to three facts, one per entry, written "Label: value", e.g. "Coverage: ~4 m² per litre".', {}),
    ('coverage', 'Coverage', 'multi_line_text_field',
     'How far the product goes, in a sentence or two, e.g. "Approximately 4m² per litre (use undiluted)."', {}),
    ('intro_heading', 'Intro heading', 'single_line_text_field',
     'The heading above the product description.', {}),
    ('what_it_does', 'What it does: text', 'rich_text_field',
     'First detail block. Start with a heading, then a paragraph, then bullet points if needed.', {}),
    ('what_it_does_image', 'What it does: image', 'file_reference',
     'Photo for the first detail block (or the "after" photo). Left empty, a gallery image is used.',
     {'validations': IMAGE_ONLY}),
    ('what_it_does_before', 'What it does: before image', 'file_reference',
     'Optional "before" photo. Adding it turns the image into a before and after slider.',
     {'validations': IMAGE_ONLY}),
    ('where_to_use', 'Where to use it: text', 'rich_text_field',
     'Second detail block. Start with a heading, then a paragraph, then bullet points if needed.', {}),
    ('where_to_use_image', 'Where to use it: image', 'file_reference',
     'Photo for the second detail block (or the "after" photo). Left empty, a gallery image is used.',
     {'validations': IMAGE_ONLY}),
    ('where_to_use_before', 'Where to use it: before image', 'file_reference',
     'Optional "before" photo. Adding it turns the image into a before and after slider.',
     {'validations': IMAGE_ONLY}),
    ('how_to_use', 'How to use', 'rich_text_field',
     'Directions for use. A bullet list shows as bullets. For the numbered-steps layout write an intro '
     'paragraph, then a numbered list of steps, then a closing note.', {}),
    ('faqs', 'FAQs', 'rich_text_field',
     'Write each question as a heading, with its answer as normal text underneath.', {}),
    # Optional overrides: left blank, the product uses its collection's default
    ('guides', 'Guides (override)', 'list.article_reference',
     'Optional. Guides to show on this product. Left empty, the collection\'s guides are used.', {'pin': False}),
    ('primary_collection', 'Primary collection (override)', 'collection_reference',
     'Optional. The collection shown in the breadcrumb. Left empty, it is Cleaners, Sealers or Accessories.',
     {'pin': False}),
]

# Defaults set once on Cleaners, Sealers and Accessories; a product can override each of them
COLLECTION_FIELDS = [
    ('aftercare', 'Aftercare (default)', 'metaobject_reference',
     'The aftercare panel shown on products in this collection that have none of their own.', {'aftercare': True}),
    ('guides', 'Guides (default)', 'list.article_reference',
     'Guides shown on products in this collection that have none of their own.', {}),
    ('complete_the_job', 'The complete job (default)', 'list.product_reference',
     'Products shown under "The complete job" on products in this collection that have no '
     'complementary products of their own.', {}),
    # The guides slider on a collection's own page (sections/fs-guides.liquid). Set on Cleaners
    # ("Cleaning") and Sealers ("Sealing") by tools/set_guide_tags.py.
    ('guide_tag', 'Guides: tag', 'single_line_text_field',
     'The guide tag this collection\'s page shows guides from, e.g. "Cleaning" on Cleaners. '
     'Left empty, guides of every tag are shown.', {'pin': False}),
    # Surface pages (the 32 surface collections). A sub-surface with a field left empty uses
    # its group's, so most of these only need filling in on the six groups.
    ('short_name', 'Surface: short name', 'single_line_text_field',
     'How the surface is named inside headings, e.g. "patio" gives "Clean your patio". '
     'Left empty, the collection title is used.', {'pin': False}),
    ('surface_colour', 'Surface: hero colour', 'color',
     'The colour behind the title on the surface page.', {'pin': False}),
    ('surface_tint', 'Surface: hero tint', 'color',
     'The lighter colour behind the photo on the surface page.', {'pin': False}),
    ('hero_points', 'Surface: hero points', 'list.single_line_text_field',
     'Up to three short points with ticks, shown under the description on desktop.', {'pin': False}),
    ('clean_text', 'Surface: step 1 text (clean)', 'multi_line_text_field',
     'The line of advice above the cleaners.', {'pin': False}),
    ('seal_text', 'Surface: step 2 text (seal)', 'multi_line_text_field',
     'The line of advice above the sealers.', {'pin': False}),
    ('problems', 'Surface: common problems', 'list.article_reference',
     'Up to four guides shown as "Common problems" tiles.', {'pin': False}),
    ('more_about_cleaning', 'Surface: more about (left column)', 'rich_text_field',
     'Start with a heading, then paragraphs.', {'pin': False}),
    ('more_about_sealing', 'Surface: more about (right column)', 'rich_text_field',
     'Start with a heading, then paragraphs.', {'pin': False}),
]

VARIANT_FIELDS = [
    ('coverage', 'Coverage', 'single_line_text_field',
     'Optional. Shown under this size on the product page, e.g. "covers 20–25 m²".', {}),
]

AFTERCARE = {
    'type': 'aftercare',
    'name': 'Aftercare',
    'displayNameKey': 'heading',
    'access': {'storefront': 'PUBLIC_READ'},
    'fieldDefinitions': [
        {'key': 'heading', 'name': 'Heading', 'type': 'single_line_text_field'},
        {'key': 'text', 'name': 'Text', 'type': 'multi_line_text_field'},
        {'key': 'link_label', 'name': 'Link label', 'type': 'single_line_text_field'},
        {'key': 'collection', 'name': 'Link to collection', 'type': 'collection_reference'},
        {'key': 'photo', 'name': 'Photo', 'type': 'file_reference', 'validations': IMAGE_ONLY},
        {'key': 'cutout_image', 'name': 'Product cut-out image', 'type': 'file_reference', 'validations': IMAGE_ONLY},
        # Added 15 December 2026. On a type that already exists a missing field is added at the end.
        {'key': 'label', 'name': 'Label', 'type': 'single_line_text_field',
         'description': 'The small label above the heading, e.g. "Before you seal". Left empty, it reads "Aftercare".'},
        {'key': 'products', 'name': 'Related products', 'type': 'list.product_reference',
         'description': 'Optional. Each product is shown as a link to its page, under the text.'},
    ],
}

# Guides are blog articles. A guide's surfaces and whether it is about cleaning or sealing are
# article tags (see sections/fs-blog-listing.liquid), not fields.
ARTICLE_FIELDS = [
    ('category', 'Guide type', 'single_line_text_field',
     'The label on the guide\'s photo, e.g. "Surface guide", "Cleaning guide" or "Product guide".', {}),
    ('products', 'Products used in this guide', 'list.product_reference',
     'Shown as product cards under the guide. Up to four.', {}),
    ('related_guides', 'Related guides', 'list.article_reference',
     'Optional. Left empty, other guides that share a tag with this one are shown.', {}),
]

CREATE_FIELD = '''
mutation($definition: MetafieldDefinitionInput!) {
  metafieldDefinitionCreate(definition: $definition) {
    createdDefinition { id }
    userErrors { field message code }
  }
}'''

ADD_TYPE_FIELD = '''
mutation($id: ID!, $definition: MetaobjectDefinitionUpdateInput!) {
  metaobjectDefinitionUpdate(id: $id, definition: $definition) {
    metaobjectDefinition { id }
    userErrors { field message code }
  }
}'''

CREATE_TYPE = '''
mutation($definition: MetaobjectDefinitionCreateInput!) {
  metaobjectDefinitionCreate(definition: $definition) {
    metaobjectDefinition { id }
    userErrors { field message code }
  }
}'''


def existing(owner_type):
    data = graphql('''
        query($owner: MetafieldOwnerType!) {
          metafieldDefinitions(first: 250, ownerType: $owner, namespace: "custom") { nodes { key } }
        }''', {'owner': owner_type})
    return {node['key'] for node in data['metafieldDefinitions']['nodes']}


def create_field(owner_type, key, name, kind, description, extra, dry_run, have):
    label = '%-8s custom.%-22s %s' % (owner_type.lower(), key, kind)
    if key in have:
        print('  exists   ' + label)
        return
    if dry_run:
        print('  would add ' + label)
        return
    definition = {
        'ownerType': owner_type, 'namespace': 'custom', 'key': key, 'name': name, 'type': kind,
        'description': description, 'pin': extra.get('pin', True),
    }
    if extra.get('validations'):
        definition['validations'] = extra['validations']
    if extra.get('collection_condition'):
        definition['capabilities'] = {'smartCollectionCondition': {'enabled': True}}
    result = graphql(CREATE_FIELD, {'definition': definition})['metafieldDefinitionCreate']
    if result['userErrors'] and definition.get('pin'):
        # Shopify pins a limited number of fields per type; an unpinned field still works
        definition['pin'] = False
        result = graphql(CREATE_FIELD, {'definition': definition})['metafieldDefinitionCreate']
        if not result['userErrors']:
            label += '  (not pinned)'
    if result['userErrors']:
        print('  FAILED   %s  %s' % (label, '; '.join(e['message'] for e in result['userErrors'])))
    else:
        print('  added    ' + label)


def aftercare_type(dry_run):
    data = graphql('{ metaobjectDefinitionByType(type: "aftercare") { id fieldDefinitions { key } } }')
    found = data['metaobjectDefinitionByType']
    if found:
        print('  exists   content type: Aftercare')
        # A field this file lists and the store's type lacks is added, one at a time. Fields the
        # type already has are never changed, and no entry is touched.
        have = {field['key'] for field in found['fieldDefinitions']}
        for field in AFTERCARE['fieldDefinitions']:
            label = 'aftercare field: %-14s %s' % (field['key'], field['type'])
            if field['key'] in have:
                print('  exists   ' + label)
            elif dry_run:
                print('  would add ' + label)
            else:
                result = graphql(ADD_TYPE_FIELD, {
                    'id': found['id'], 'definition': {'fieldDefinitions': [{'create': field}]},
                })['metaobjectDefinitionUpdate']
                if result['userErrors']:
                    print('  FAILED   %s  %s' % (label, '; '.join(e['message'] for e in result['userErrors'])))
                else:
                    print('  added    ' + label)
        return found['id']
    if dry_run:
        print('  would add content type: Aftercare')
        return None
    result = graphql(CREATE_TYPE, {'definition': AFTERCARE})['metaobjectDefinitionCreate']
    if result['userErrors']:
        print('  FAILED   content type: Aftercare  ' + '; '.join(e['message'] for e in result['userErrors']))
        return None
    print('  added    content type: Aftercare')
    return result['metaobjectDefinition']['id']


def main():
    dry_run = '--dry-run' in sys.argv
    print('Dry run: nothing will be changed.\n' if dry_run else 'Creating missing definitions.\n')

    aftercare_id = aftercare_type(dry_run)

    have = existing('PRODUCT')
    for key, name, kind, description, extra in PRODUCT_FIELDS:
        create_field('PRODUCT', key, name, kind, description, extra, dry_run, have)
    if aftercare_id or dry_run:
        extra = {'pin': False}
        if aftercare_id:
            extra['validations'] = [{'name': 'metaobject_definition_id', 'value': aftercare_id}]
        create_field('PRODUCT', 'aftercare', 'Aftercare (override)', 'metaobject_reference',
                     'Optional. The aftercare panel for this product. Left empty, the collection\'s is used.',
                     extra, dry_run, have)

    have = existing('COLLECTION')
    for key, name, kind, description, extra in COLLECTION_FIELDS:
        extra = dict(extra)
        if extra.pop('aftercare', False):
            if not aftercare_id and not dry_run:
                continue
            if aftercare_id:
                extra['validations'] = [{'name': 'metaobject_definition_id', 'value': aftercare_id}]
        create_field('COLLECTION', key, name, kind, description, extra, dry_run, have)

    have = existing('PRODUCTVARIANT')
    for key, name, kind, description, extra in VARIANT_FIELDS:
        create_field('PRODUCTVARIANT', key, name, kind, description, extra, dry_run, have)

    have = existing('ARTICLE')
    for key, name, kind, description, extra in ARTICLE_FIELDS:
        create_field('ARTICLE', key, name, kind, description, extra, dry_run, have)


if __name__ == '__main__':
    main()
