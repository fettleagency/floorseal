#!/usr/bin/env python3
"""
Creates the Floorseal custom field definitions in the Shopify store.

    python3 tools/setup_fields.py            create anything that is missing
    python3 tools/setup_fields.py --dry-run  list what would be created, change nothing

Safe to run again: a definition that already exists is left alone. It only adds empty fields
(and the Aftercare and Problem content types, or a field one of them is missing); it never
changes or removes content. The one thing it changes on a definition that exists is the label
and help text of the fields listed in RELABEL.

The field list here is the single record of the product data model. The help text on each
field is what an admin sees beside it in Shopify, so the writing rules live there.
"""

import json
import sys

from shopify_admin import graphql
from surfaces import SURFACES

IMAGE_ONLY = [{'name': 'file_type_options', 'value': json.dumps(['Image'])}]

# The icons a quick fact can use. Each name here is matched, in lower case, by
# sections/fs-product-quick-facts.liquid: a new icon is added in both places, and to the
# choices of the three fields in the store.
FACT_ICONS = ['Coverage', 'Application', 'Clock']
FACT_ICON_CHOICES = [{'name': 'choices', 'value': json.dumps(FACT_ICONS)}]
FACT_ICON_HELP = ('The icon beside the %s entry in Quick facts. Left empty, a Coverage, Application or '
                  'Dwell time fact uses its own icon, and any other fact is not shown.')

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
    # The icon of each quick fact, chosen from the set in FACT_ICONS. The first icon belongs to
    # the first entry in Quick facts, and so on. Floorseal asked for these on 14 December 2026
    # (tracker no. 44). tools/order_fields.py puts them straight under Quick facts.
    ('quick_fact_1_icon', 'Quick fact 1: icon', 'single_line_text_field', FACT_ICON_HELP % 'first',
     {'validations': FACT_ICON_CHOICES}),
    ('quick_fact_2_icon', 'Quick fact 2: icon', 'single_line_text_field', FACT_ICON_HELP % 'second',
     {'validations': FACT_ICON_CHOICES}),
    ('quick_fact_3_icon', 'Quick fact 3: icon', 'single_line_text_field', FACT_ICON_HELP % 'third',
     {'validations': FACT_ICON_CHOICES}),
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
    # ("Cleaning") and Sealers ("Sealing") by tools/set_guide_tags.py. It is a filter, not a list
    # of guides: the list is "Guides (default)" above. Renamed from "Guides: tag" on
    # 16 December 2026, because the two were being confused.
    ('guide_tag', 'Guides: show only this tag (Cleaners and Sealers)', 'single_line_text_field',
     'For listing pages such as Cleaners and Sealers. Type one guide tag, e.g. "Cleaning", and '
     'the page shows only guides with that tag. Leave empty on surface pages.', {}),
    # Surface pages (the 32 surface collections). A sub-surface with a field left empty uses
    # its group's, so most of these only need filling in on the six groups.
    # Every field a page reads is pinned (16 December 2026), so it is on the collection screen
    # without "View all". Their order on that screen is set by tools/order_fields.py.
    ('short_name', 'Surface: short name', 'single_line_text_field',
     'How the surface is named inside headings, e.g. "patio" gives "Clean your patio". '
     'Left empty, the collection title is used.', {}),
    ('banner_image', 'Surface: banner photo', 'file_reference',
     'The wide photo across the top of the surface page, on computers. At least 2880 x 800; '
     'the middle of the photo is kept. Not the square photo on the surface tiles, which is the '
     'collection image.', {'validations': IMAGE_ONLY}),
    ('surface_colour', 'Surface: hero colour', 'color',
     'The colour behind the title on the surface page.', {}),
    # custom.surface_tint ("Surface: hero tint") was the lighter colour behind the photo in the old
    # two-column hero. The banner hero of 18 December 2026 does not use it, and the field was
    # removed from the store. Its only value was #E5E3E0 on Patio & paving. Do not add it back.
    ('hero_points', 'Surface: hero points', 'list.single_line_text_field',
     'Up to three short points with ticks, shown under the description on desktop.', {}),
    ('clean_text', 'Surface: step 1 text (clean)', 'multi_line_text_field',
     'The line of advice above the cleaners.', {}),
    ('seal_text', 'Surface: step 2 text (seal)', 'multi_line_text_field',
     'The line of advice above the sealers.', {}),
    # The "Common problems" tiles (sections/fs-surface-problems.liquid): a list of Problem
    # entries, added 16 December 2026 after Floorseal's note on tracker no. 60. A surface with
    # none shows its group's, and a group with none shows the four set in the theme.
    ('problem_tiles', 'Surface: common problems', 'list.metaobject_reference',
     'The problems shown as tiles on this surface\'s page, in this order. Left empty, the page '
     'shows its group\'s problems, or the standard four.', {'content_type': 'problem'}),
    # The old list of guides imported from WordPress (custom.problems, "Surface: common problems
    # (old, not shown)") is gone: no page had read it since 10 December 2026, and Charlie had it
    # deleted from the store on 17 December 2026. Its values on 22 surfaces are kept in
    # data/backups/collection-problems-old-field-2026-12-17.json. Do not add it back here.
    ('more_about_cleaning', 'Surface: more about (left column)', 'rich_text_field',
     'Start with a heading, then paragraphs.', {}),
    ('more_about_sealing', 'Surface: more about (right column)', 'rich_text_field',
     'Start with a heading, then paragraphs.', {}),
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

# A problem tile on a surface page: photo, name, a line of description and a link. One entry
# can be chosen on any number of surfaces (collection field custom.problem_tiles).
PROBLEM = {
    'type': 'problem',
    'name': 'Problem',
    'displayNameKey': 'name',
    'access': {'storefront': 'PUBLIC_READ'},
    'fieldDefinitions': [
        {'key': 'name', 'name': 'Name', 'type': 'single_line_text_field',
         'description': 'The name on the tile, e.g. "Black spot".'},
        {'key': 'text', 'name': 'Description', 'type': 'single_line_text_field',
         'description': 'One short line under the name.'},
        {'key': 'photo', 'name': 'Photo', 'type': 'file_reference', 'validations': IMAGE_ONLY,
         'description': 'Landscape, at least 640 x 480.'},
        {'key': 'guide', 'name': 'Link to a guide', 'type': 'article_reference',
         'description': 'The guide that fixes the problem. The tile links to it.'},
        {'key': 'product', 'name': 'Link to a product', 'type': 'product_reference',
         'description': 'Optional. Used when no guide is chosen: the tile links to this product.'},
    ],
}

# One question and its answer, on a product (product field custom.faq_entries, "FAQs"). The
# product page lists a product's entries in the order the field holds them (tracker no. 45).
# Until 16 December 2026 the FAQs were one rich text box, custom.faqs, split at its headings;
# its 617 questions were copied into entries and the box was removed.
FAQ = {
    'type': 'faq',
    'name': 'FAQ',
    'displayNameKey': 'question',
    'access': {'storefront': 'PUBLIC_READ'},
    'fieldDefinitions': [
        {'key': 'question', 'name': 'Question', 'type': 'single_line_text_field',
         'description': 'The question, as it reads on the product page.'},
        {'key': 'answer', 'name': 'Answer', 'type': 'rich_text_field',
         'description': 'The answer shown when the question is opened. Bold, links and lists are kept.'},
    ],
}

# Fields whose label and help text follow this file even when the definition already exists:
# (owner type, key). Nothing else about them, and no value, is changed.
RELABEL = [('COLLECTION', 'guide_tag')]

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

RELABEL_FIELD = '''
mutation($definition: MetafieldDefinitionUpdateInput!) {
  metafieldDefinitionUpdate(definition: $definition) {
    updatedDefinition { id }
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


def content_type(spec, dry_run):
    """Creates the content type if the store lacks it, or adds the fields it lacks. Returns its id."""
    kind, title = spec['type'], spec['name']
    data = graphql('query($type: String!) { metaobjectDefinitionByType(type: $type) { id fieldDefinitions { key } } }',
                   {'type': kind})
    found = data['metaobjectDefinitionByType']
    if found:
        print('  exists   content type: ' + title)
        # A field this file lists and the store's type lacks is added, one at a time. Fields the
        # type already has are never changed, and no entry is touched.
        have = {field['key'] for field in found['fieldDefinitions']}
        for field in spec['fieldDefinitions']:
            label = '%s field: %-14s %s' % (kind, field['key'], field['type'])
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
        print('  would add content type: %s (%s)' % (title, ', '.join(f['key'] for f in spec['fieldDefinitions'])))
        return None
    result = graphql(CREATE_TYPE, {'definition': spec})['metaobjectDefinitionCreate']
    if result['userErrors']:
        print('  FAILED   content type: %s  %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
        return None
    print('  added    content type: ' + title)
    return result['metaobjectDefinition']['id']


def relabel(fields_by_owner, dry_run):
    """Brings the label and help text of the RELABEL fields in line with this file."""
    for owner_type, key in RELABEL:
        wanted = next((f for f in fields_by_owner[owner_type] if f[0] == key), None)
        data = graphql('''
            query($owner: MetafieldOwnerType!, $key: String!) {
              metafieldDefinitions(first: 1, ownerType: $owner, namespace: "custom", key: $key) {
                nodes { name description }
              }
            }''', {'owner': owner_type, 'key': key})
        nodes = data['metafieldDefinitions']['nodes']
        if not wanted or not nodes:
            continue
        label = '%-8s custom.%-22s label "%s"' % (owner_type.lower(), key, wanted[1])
        if nodes[0]['name'] == wanted[1] and (nodes[0]['description'] or '') == wanted[3]:
            print('  label ok  ' + label)
        elif dry_run:
            print('  would relabel %s (now "%s")' % (label, nodes[0]['name']))
        else:
            result = graphql(RELABEL_FIELD, {'definition': {
                'ownerType': owner_type, 'namespace': 'custom', 'key': key,
                'name': wanted[1], 'description': wanted[3],
            }})['metafieldDefinitionUpdate']
            if result['userErrors']:
                print('  FAILED   %s  %s' % (label, '; '.join(e['message'] for e in result['userErrors'])))
            else:
                print('  relabelled ' + label)


def main():
    dry_run = '--dry-run' in sys.argv
    print('Dry run: nothing will be changed.\n' if dry_run else 'Creating missing definitions.\n')

    aftercare_id = content_type(AFTERCARE, dry_run)
    problem_id = content_type(PROBLEM, dry_run)
    faq_id = content_type(FAQ, dry_run)

    # Labels first, so a new field never shares a label with the old field it replaces
    relabel({'PRODUCT': PRODUCT_FIELDS, 'COLLECTION': COLLECTION_FIELDS,
             'PRODUCTVARIANT': VARIANT_FIELDS, 'ARTICLE': ARTICLE_FIELDS}, dry_run)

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

    if faq_id or dry_run:
        extra = {}
        if faq_id:
            extra['validations'] = [{'name': 'metaobject_definition_id', 'value': faq_id}]
        create_field('PRODUCT', 'faq_entries', 'FAQs', 'list.metaobject_reference',
                     'One entry for each question, with its answer. To add one, click the plus, then Add entry. '
                     'Do not tick questions in the list: it shows every product\'s.',
                     extra, dry_run, have)

    have = existing('COLLECTION')
    for key, name, kind, description, extra in COLLECTION_FIELDS:
        extra = dict(extra)
        if extra.pop('aftercare', False):
            if not aftercare_id and not dry_run:
                continue
            if aftercare_id:
                extra['validations'] = [{'name': 'metaobject_definition_id', 'value': aftercare_id}]
        if extra.pop('content_type', None) == 'problem':
            if not problem_id and not dry_run:
                continue
            if problem_id:
                extra['validations'] = [{'name': 'metaobject_definition_id', 'value': problem_id}]
        create_field('COLLECTION', key, name, kind, description, extra, dry_run, have)

    have = existing('PRODUCTVARIANT')
    for key, name, kind, description, extra in VARIANT_FIELDS:
        create_field('PRODUCTVARIANT', key, name, kind, description, extra, dry_run, have)

    have = existing('ARTICLE')
    for key, name, kind, description, extra in ARTICLE_FIELDS:
        create_field('ARTICLE', key, name, kind, description, extra, dry_run, have)


if __name__ == '__main__':
    main()
