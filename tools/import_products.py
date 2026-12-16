#!/usr/bin/env python3
"""
Maps every product in the sanitised WooCommerce export onto the Floorseal Shopify fields and
reports what each product would get. It is a dry run: it reads the export and writes a report,
and it never contacts the store.

    python3 tools/import_products.py                        every live product: summary on screen
    python3 tools/import_products.py --only "Stone Pro"     one product in full
    python3 tools/import_products.py --include-drafts       include draft products
    python3 tools/import_products.py --export path/to.sql   a different sanitised export

Each run also writes data/import-report.csv (one row per product; data/ is git-ignored).

When a new export arrives: sanitise it (tools/sanitise_wp_dump.py), run this, and read the
"Needs a decision" list. The rules below are the only place the mapping is written down, so a
change to how the content is split is a change here.

The mapping
  title, slug                -> title, handle (the same slug, so old URLs can redirect)
  category                   -> product type: Cleaners, Sealers or Accessories
  short description          -> custom.summary (the text) and custom.key_points (the bullets);
                                any text after the bullets -> custom.after_key_points, shown under them
  long description           -> placed sentence by sentence, as docs/adapted/<handle>.json says
                                ("description_split", see placed_description):
                                  first heading              -> custom.intro_heading
                                  what the product is        -> description, its first paragraph
                                  what it does, where to use -> custom.what_it_does, custom.where_to_use,
                                                                each under a heading; left empty when
                                                                the text has too little on the subject
                                  application, background,
                                  other products, the
                                  closing lines              -> description, after the first paragraph
                                                                (behind "Read more" on the page)
                                Description text shows only in the intro and the two detail blocks,
                                never in How to use (decided by Charlie, 10 December 2026).
                                A product with no split in docs/adapted is split at its headings:
                                first heading and its text -> custom.intro_heading, description; the
                                next section -> custom.what_it_does; any others -> custom.where_to_use.
  directions for use         -> custom.how_to_use
  FAQ repeater               -> one FAQ entry per question (Question, Answer), listed on the
                                product in custom.faq_entries ("FAQs" in the admin); see
                                tools/faq_entries.py
  coverage                   -> custom.coverage (on the product; no page shows it yet)
  technical data sheet link  -> custom.technical_data_sheet (the PDF is uploaded to Files)
  location                   -> custom.location
  surfaces                   -> custom.surface, from docs/surface-mapping.csv by product title
  YouTube link               -> a video in the product's media
  main image and gallery     -> product media, with their alt text
  variations                 -> sizes: name, price, SKU, barcode, weight, in stock or not
  SEO description            -> search engine description
  "You may also like" (upsells) -> "The complete job" and the basket's "Complete the job": the
                                product's complementary products (Search & Discovery's field),
                                a size mapped to its product, drafts left out
  links in the text          -> rewritten to their new address by tools/links.py (the same rules
                                as the guides and the redirects); a link to a product that won't
                                be in the shop is taken out and its text kept. Each one is noted.

Not in the export, so not filled in: strapline, quick facts, the coverage line on each size,
the user guide, the before/after and detail block images (the last two are named in docs/adapted).
Not imported: the safety data sheet link (customers request it through the Request SDS page).

Adapted text: what has no field of its own in the export (strapline, quick facts, the coverage
of each size) is adapted from the product's own text and kept in docs/adapted/<handle>.json,
each value with the text it came from, so it can be reviewed. The same file places the long
description on the page ("description_split": sentence numbers from tools/description_units.py;
the wording is the product's own and every sentence must be used once), names the photo shown
beside each detail block ("detail_images": file names, found among the product's images in the
store, then in Files, then in data/detail-images/, from where a new one is added to Files; a
"<block>_before" photo turns the block's photo into a before and after slider; a block with no
photo shows the product's main image) and can sort the How To
Use bullets into an intro, numbered steps and notes ("how_to_use": bullet numbers, see
sorted_directions); the wording is the product's own and every bullet must be used once.

Writing to the store. A run creates a product that is not in the store yet. It never updates a
real product that is already there: the export of 8 December 2026 was the last, and from
14 December 2026 the store holds the correct product content, edited by Floorseal in the admin
(Charlie's decision). A product in the store is reported as kept, and --dry-run lists where it
differs from the export, for information only. A TEST copy (--apply) is still updated.
    python3 tools/import_products.py --only "Black Spot Remover Plus" --apply    the TEST copy
    python3 tools/import_products.py --only "Black Spot Remover Plus" --delete   remove the TEST copy
    python3 tools/import_products.py --only "Black Spot Remover Plus" --import   the real product
    python3 tools/import_products.py --all --import --dry-run                    every live product
The TEST copy is titled "TEST full – …", with handle test-full-… and SKUs prefixed TEST-.
The real product has the export's title, handle (so old URLs redirect cleanly) and SKUs.
Creating adds everything mapped, the adapted text, the FAQ entries, images (Shopify fetches the
current site's, or see --images), the video, data sheet, sizes and prices, with stock not tracked (a size sold
out on the current site is tracked with none in stock, so it shows as sold out). Updating
(a TEST copy only) refreshes the text, fields, prices, SKUs, barcodes, weights and size coverage, adds missing
sizes and the video, and deletes nothing: anything in Shopify the source lacks is reported and
left. One exception: when docs/adapted places the description and gives a product no "What it
does" or "Where to use it", that field is cleared in the store, because its old text now shows
elsewhere on the page. Status and stock settings are only set when a product is created. A data sheet already in
Files under the same file name is reused, not uploaded again.

FAQs are only ever created, with the product: its entries are named <handle>-faq-01, -02 and so
on. Entries a product already lists are never changed, on a real product or a TEST copy; where
they read differently from the export, that is reported. A TEST copy that lists none gets them.
--delete removes the TEST copy's entries with it. If entries with a product's names are already
in the store (left behind when a product with that handle was deleted), the product is not
created and they are listed, so they can be looked at and removed first.

"The complete job" points at other products, so it can only hold the ones already in the store.
--import --all sets it again on the products that run created, once every product is written. The collection defaults (the products chosen most often across each of Cleaners, Sealers and
Accessories) are shown by a summary run and written with --defaults (add --dry-run to check):
    python3 tools/import_products.py --defaults --dry-run

Images from a delivered folder (docs/image-delivery.md) in place of the current site's:
    python3 tools/import_products.py --only "Black Spot Remover Plus" --images DIR            show the plan
    python3 tools/import_products.py --only "Black Spot Remover Plus" --images DIR --apply    use them
Each size gets its own packshot as its image; the gallery photos follow, with captions from
captions.csv. On an update the folder's images replace the product's (the old ones are detached,
not deleted from Files). A product the folder has nothing for keeps the images it has, or, when
created, gets the current site's.
"""

import collections
import copy
import csv
import json
import os
import re
import sys
import time
import urllib.parse

import faq_entries
from description_units import checksum, units_of
from richtext import document, from_html, heading, plain, text, to_html
from wp_data import DEFAULT, ROOT, load, split_sections

from surfaces import SURFACES

TYPES = ('Cleaners', 'Sealers', 'Accessories')
LOCATIONS = ('Exterior', 'Interior')
CATEGORY_LOCATIONS = {'Suitable for External Use': 'Exterior', 'Suitable for Internal Use': 'Interior'}
SURFACE_CSV = os.path.join(ROOT, 'docs', 'surface-mapping.csv')
REPORT = os.path.join(ROOT, 'data', 'import-report.csv')
ADAPTED = os.path.join(ROOT, 'docs', 'adapted')
TEST_TITLE = 'TEST full – %s'
TEST_HANDLE = 'test-full-%s'
DETAIL_KEYS = ('what_it_does', 'where_to_use')

# Said for a real product that is already in the store, which the import no longer updates
KEPT = ('In the store, so left as it is: from 14 December 2026 the store holds the correct product '
        'content and the import only creates products.')

# Fields the theme shows that the export has no source for
NO_SOURCE = ('strapline', 'quick_facts', 'coverage on each size')


def surface_rows():
    with open(SURFACE_CSV, encoding='utf-8-sig') as handle:
        return {row['Product']: row for row in csv.DictReader(handle)}


def link_in(value):
    """The URL inside a data sheet field, which holds a link's HTML, a bare URL or "N/A"."""
    found = re.search(r'href="([^"]+)"', value or '')
    if found:
        return found.group(1)
    value = (value or '').strip()
    return value if value.startswith('http') else None


def youtube_id(url):
    found = re.search(r'(?:youtu\.be/|v=|embed/|shorts/)([\w-]{6,})', url or '')
    return found.group(1) if found else None


def is_sample(name):
    return 'sample' in name.lower()


def images(site, meta):
    ids = [meta.get('_thumbnail_id')] + (meta.get('_product_image_gallery') or '').split(',')
    out, seen = [], set()
    for attachment_id in ids:
        attachment = site.posts.get(str(attachment_id or '').strip())
        if not attachment or attachment['ID'] in seen:
            continue
        seen.add(attachment['ID'])
        out.append({'url': attachment['guid'], 'alt': site.meta[attachment['ID']].get('_wp_attachment_image_alt') or ''})
    return out


def sizes(site, post, meta):
    rows = []
    for variation in site.variations(post['ID']):
        variation_meta = site.meta[variation['ID']]
        rows.append({
            'name': variation['post_title'].split(' - ')[-1].strip(),
            'price': variation_meta.get('_price') or '',
            'sku': variation_meta.get('_sku') or '',
            'barcode': variation_meta.get('_woosea_gtin') or '',
            'weight_kg': variation_meta.get('_weight') or '',
            'in_stock': variation_meta.get('_stock_status') != 'outofstock',
        })
    if not rows:
        # A product sold in one size: Shopify gives it a single default size
        rows.append({
            'name': '', 'price': meta.get('_price') or '', 'sku': meta.get('_sku') or '', 'barcode': '',
            'weight_kg': meta.get('_weight') or '', 'in_stock': meta.get('_stock_status') != 'outofstock',
        })
    return rows


def linked_products(site, value, own):
    """Product handles from a WooCommerce upsell or cross-sell list (a PHP array of ids), in its
    order: a size counts as its product, and the product itself and repeats are skipped. Also
    returns what was left out because it isn't a live product."""
    handles, left_out = [], []
    for post_id in re.findall(r'i:\d+;i:(\d+);', value or ''):
        post = site.posts.get(post_id)
        if post and post['post_type'] == 'product_variation':
            post = site.posts.get(post['post_parent'])
        if not post or post['post_type'] != 'product' or post['post_status'] != 'publish':
            left_out.append('%s (%s)' % (post['post_title'], post['post_status']) if post else 'id %s (not in the export)' % post_id)
        elif post['post_name'] != own and post['post_name'] not in handles:
            handles.append(post['post_name'])
    return handles, left_out


def map_product(site, post, surfaces):
    """One product as it would go into Shopify, with the things someone should look at."""
    meta = site.meta[post['ID']]
    title = post['post_title']
    notes = []       # needs a decision or a fix in the source
    general = []     # true of the source as a whole, not a fault in this product
    fields = {}

    def field(key, kind, value):
        if value not in ('', None, [], '[]'):
            fields[key] = (kind, value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))

    # Type and location
    categories = site.term_names(post['ID'], 'product_cat')
    types = [name for name in TYPES if name in categories]
    if len(types) != 1:
        notes.append('category: expected one of Cleaners, Sealers or Accessories, found %s' % (types or 'none'))
    locations = [name for name in LOCATIONS if name in site.term_names(post['ID'], 'location')]
    from_categories = [CATEGORY_LOCATIONS[name] for name in categories if name in CATEGORY_LOCATIONS]
    from_categories = [name for name in LOCATIONS if name in from_categories]
    if not locations:
        locations = from_categories
    elif from_categories and from_categories != locations:
        notes.append('location: the Location field says %s but the categories say %s'
                     % (' + '.join(locations), ' + '.join(from_categories)))
    if not locations:
        notes.append('location: none set')
    field('location', 'list.single_line_text_field', locations)

    # Surfaces, from the reviewed mapping
    row = surfaces.get(title)
    if row is None:
        notes.append('surfaces: no row for this product in docs/surface-mapping.csv')
    else:
        chosen = [name for name in row['Proposed surfaces'].split('; ') if name]
        unknown = [name for name in chosen if name not in SURFACES]
        if unknown:
            notes.append('surfaces: not on the surface list: %s' % ', '.join(unknown))
        if not chosen:
            notes.append('surfaces: none proposed')
        if row['Needs review'].strip():
            notes.append('surfaces: flagged for review in the mapping')
        field('surface', 'list.single_line_text_field', [name for name in chosen if name in SURFACES])

    # Links in the text point at the new site (see tools/links.py)
    links = links_for(site)
    before = len(links.problems)

    def rewrite(text):
        return links.rewrite(text or '', where=title)

    # Short description: a paragraph, then bullets
    excerpt = post['post_excerpt'] or ''
    summary = plain(excerpt.split('<ul')[0])
    points = [plain(item) for item in re.findall(r'<li[^>]*>(.*?)</li>', excerpt, re.S)]
    points = [point for point in points if point]
    if not summary:
        notes.append('summary: the short description has no paragraph before its bullets')
    if not points:
        notes.append('key points: the short description has no bullet list')
    field('summary', 'multi_line_text_field', summary)
    field('key_points', 'list.single_line_text_field', points)
    # Decided by Charlie, 8 December 2026: the text is copied exactly as it is, so what follows
    # the bullets (sizes, guide links, warnings) is kept, with its bold and links, under them
    after = re.sub(r'<ul\b.*?</ul>', '', excerpt[len(excerpt.split('<ul')[0]):], flags=re.S | re.I)
    if '<ul' in excerpt and plain(after):
        field('after_key_points', 'rich_text_field', document(from_html(rewrite(after), line_breaks=True)))

    # Long description: placed sentence by sentence where docs/adapted has a split for it,
    # otherwise split at its headings
    content = rewrite(post['post_content'])
    placing = adapted_for(post['post_name']).get('description_split')
    description = ''
    if placing and plain(content):
        placed = placed_description(content, placing, title)
        if not placed['intro_heading']:
            notes.append('description: starts with text, not a heading, so there is no intro heading')
        field('intro_heading', 'single_line_text_field', placed['intro_heading'])
        description = placed['description']
        for key in DETAIL_KEYS:
            if placed[key]:
                field(key, 'rich_text_field', document(placed[key]))
        general.append('description: placed sentence by sentence (docs/adapted)')
        if not any(placed[key] for key in DETAIL_KEYS):
            general.append('detail blocks: neither filled (too little text on either subject)')
        for unused in placed['unused_headings']:
            notes.append('description: the heading "%s" is not used anywhere' % unused)
    else:
        sections = split_sections(content)
        if not sections:
            notes.append('description: empty')
        else:
            intro_heading, intro_body = sections[0]
            if intro_heading is None:
                notes.append('description: starts with text, not a heading, so there is no intro heading')
            field('intro_heading', 'single_line_text_field', intro_heading or '')
            # Clean paragraphs, as WordPress shows them: its line breaks kept, old styles dropped
            description = to_html(from_html(intro_body, line_breaks=True))
            # Decided by Charlie, 8 December 2026: nothing is left out, so any section after the
            # second detail block goes on in that block, under its own heading
            details = [part for part in (sections[1:2], sections[2:]) if part]
            for key, parts in zip(DETAIL_KEYS, details):
                blocks = []
                for detail_heading, body in parts:
                    blocks += [heading(detail_heading, 3)] + from_html(body, min_level=4, line_breaks=True)
                    if not plain(body):
                        notes.append('%s: the heading "%s" has no text under it' % (key, detail_heading))
                field(key, 'rich_text_field', document(blocks))
            if len(details) == 1:
                # Decided by Charlie, 3 December 2026: one section fills "What it does"; "Where to
                # use it" is left empty and the page hides it.
                general.append('detail blocks: one section after the intro, so "Where to use it" is left empty')
            elif not details:
                notes.append('detail blocks: neither filled (the description has no headed section after the intro)')
            extra = sections[3:]
            if extra:
                notes.append('description: %d further section%s added to "Where to use it": %s'
                             % (len(extra), '' if len(extra) == 1 else 's', '; '.join('"%s"' % name for name, _ in extra)))
    if re.search(r'<(table|img|iframe|video)\b|\[[a-z_]+[ \]]', post['post_content'] or ''):
        notes.append('description: contains a table, image, embed or shortcode that rich text cannot hold')

    # Guidance
    directions = rewrite(meta.get('directions_for_use'))
    sorting = adapted_for(post['post_name']).get('how_to_use')
    if not plain(directions):
        notes.append('how to use: empty')
    elif sorting:
        general.append('how to use: sorted into intro, steps and notes (docs/adapted)')
        directions = sorted_directions(directions, sorting, title)
    elif '<ol' not in directions:
        general.append('how to use: no numbered list, so it shows as text and bullets, not as numbered steps')
    # Only the product's own directions: description text never goes here (see the top of the file)
    how_to_use = from_html(directions, line_breaks=True) if plain(directions) else []
    field('how_to_use', 'rich_text_field', document(how_to_use) if how_to_use else '')

    # FAQs: one entry per question, not a field value (see tools/faq_entries.py)
    faqs = faq_entries.pairs_from(site.faqs(post['ID']), rewrite)
    for question, answer in faqs:
        if not answer:
            notes.append('faqs: "%s" has no answer' % question)
    if not faqs:
        notes.append('faqs: none')

    coverage = plain(meta.get('product_coverage'))
    if not coverage or coverage.upper() == 'N/A':
        coverage = ''
        if types != ['Accessories']:
            notes.append('coverage: none')
    field('coverage', 'multi_line_text_field', coverage)

    # Files and media
    data_sheet = link_in(meta.get('product_technical_data_sheet'))
    if not data_sheet and types != ['Accessories']:
        notes.append('technical data sheet: none')
    media = images(site, meta)
    if not media:
        notes.append('images: none')
    video = meta.get('product_video_youtube_link') or ''
    if video and not youtube_id(video):
        notes.append('video: not a YouTube link that can be read: %s' % video)

    # Sizes
    size_rows = sizes(site, post, meta)
    for size in size_rows:
        label = size['name'] or 'the product'
        if not size['price']:
            notes.append('sizes: %s has no price' % label)
        if not size['sku']:
            notes.append('sizes: %s has no SKU' % label)
    names = [size['name'] for size in size_rows]
    if len(set(names)) != len(names):
        notes.append('sizes: two sizes share a name')
    if len(size_rows) > 4:
        notes.append('sizes: %d sizes (the size picker is designed for up to three, four is undesigned)' % len(size_rows))

    seo = meta.get('_yoast_wpseo_metadesc') or ''

    # The complete job: "You may also like", a size mapped to its product
    complete_job, left_out = linked_products(site, meta.get('_upsell_ids'), post['post_name'])
    if left_out:
        notes.append('complete job: left out of "You may also like": %s' % ', '.join(left_out))
    basket, _ = linked_products(site, meta.get('_crosssell_ids'), post['post_name'])
    if set(basket) != set(complete_job):
        differences = ['basket adds %s' % ', '.join(h for h in basket if h not in complete_job)] if set(basket) - set(complete_job) else []
        if set(complete_job) - set(basket):
            differences.append('basket lacks %s' % ', '.join(h for h in complete_job if h not in basket))
        notes.append('complete job: the basket cross-sells differ from "You may also like" (%s); '
                     '"You may also like" is used for both' % '; '.join(differences))

    found = collections.Counter('%s: %s' % (old, why) for _, old, why in links.problems[before:])
    for text, count in sorted(found.items()):
        notes.append('link to %s%s' % (text, ' (%d times)' % count if count > 1 else ''))

    return {
        'title': title,
        'handle': post['post_name'],
        'status': 'ACTIVE' if post['post_status'] == 'publish' else 'DRAFT',
        'type': types[0] if len(types) == 1 else '',
        'description': description,
        'fields': fields,
        'faqs': faqs,
        'sizes': size_rows,
        'images': media,
        'video': 'https://youtu.be/%s' % youtube_id(video) if youtube_id(video) else '',
        'technical_data_sheet': data_sheet or '',
        'safety_data_sheet': link_in(meta.get('product_safety_data')) or '',
        'seo_description': seo,
        'user_guide': user_guide_handle(site, post),
        'complete_job': complete_job,
        'notes': notes,
        'general': general,
    }


def show(item):
    """One product in full."""
    print('%s  (/products/%s, %s, %s)' % (item['title'], item['handle'], item['type'] or 'no type', item['status']))
    print('  description: %d characters' % len(plain(item['description'])))
    for key, (kind, value) in item['fields'].items():
        if kind == 'rich_text_field':
            value = '%d blocks: %s' % (len(json.loads(value)['children']), plain_rich(value))
        print('  custom.%-14s %s' % (key, value if len(value) <= 110 else value[:110] + '…'))
    questions = '; '.join(question for question, _ in item['faqs'])
    print('  FAQs: %s' % ('%d entries: %s' % (len(item['faqs']), questions if len(questions) <= 110 else questions[:110] + '…')
                          if item['faqs'] else 'none'))
    for size in item['sizes']:
        print('  size: %-16s £%-7s %-12s %-14s %s%s' % (
            size['name'] or '(one size)', size['price'], size['sku'], size['barcode'],
            'in stock' if size['in_stock'] else 'SOLD OUT', '  (sample)' if is_sample(size['name']) else ''))
    print('  images: %d (%d without alt text)' % (len(item['images']), sum(1 for image in item['images'] if not image['alt'])))
    print('  video: %s' % (item['video'] or 'none'))
    print('  technical data sheet: %s' % (item['technical_data_sheet'] or 'none'))
    print('  search description: %s' % (item['seo_description'] or 'none'))
    print('  user guide: %s' % ('/blogs/guides/%s' % item['user_guide'] if item['user_guide'] else 'none in the export'))
    print('  the complete job: %s' % (', '.join(item['complete_job']) or 'none'))
    print('  no source in the export: %s' % ', '.join(NO_SOURCE))
    print('  to look at:' if item['notes'] else '  nothing to look at')
    for note in item['notes']:
        print('    - ' + note)
    for note in item['general']:
        print('  across the export: ' + note)


def plain_rich(value):
    """The first words of a rich text value, for the screen."""
    words = []

    def walk(node):
        if 'value' in node:
            words.append(node['value'])
        for child in node.get('children', []):
            walk(child)

    walk(json.loads(value))
    return ' '.join(' '.join(words).split())


REPORTED = ('summary', 'key_points', 'after_key_points', 'intro_heading', 'what_it_does', 'where_to_use', 'how_to_use',
            'faq_entries', 'coverage', 'surface', 'location')


def filled(item, key):
    """Whether the export gives the product something for this field."""
    return bool(item['faqs']) if key == 'faq_entries' else key in item['fields']


def write_report(items):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    keys = list(REPORTED)
    with open(REPORT, 'w', newline='', encoding='utf-8-sig') as handle:
        writer = csv.writer(handle)
        writer.writerow(['Product', 'Handle', 'Status', 'Type'] + keys
                        + ['Sizes', 'Images', 'Video', 'Technical data sheet', 'The complete job', 'Things to look at', 'Notes'])
        for item in items:
            writer.writerow(
                [item['title'], item['handle'], item['status'], item['type']]
                + ['yes' if filled(item, key) else '' for key in keys]
                + [len(item['sizes']), len(item['images']), 'yes' if item['video'] else '',
                   'yes' if item['technical_data_sheet'] else '', '; '.join(item['complete_job']),
                   len(item['notes']), ' | '.join(item['notes'])])


def summary(items):
    print('%d products mapped.\n' % len(items))
    print('By type: ' + ', '.join('%s %d' % pair for pair in collections.Counter(i['type'] or 'no type' for i in items).items()))
    print('Sizes: %d in all (%d samples, %d sold out). Images: %d (%d without alt text). Videos: %d. Data sheets: %d.\n' % (
        sum(len(i['sizes']) for i in items),
        sum(1 for i in items for s in i['sizes'] if is_sample(s['name'])),
        sum(1 for i in items for s in i['sizes'] if not s['in_stock']),
        sum(len(i['images']) for i in items),
        sum(1 for i in items for image in i['images'] if not image['alt']),
        sum(1 for i in items if i['video']),
        sum(1 for i in items if i['technical_data_sheet'])))

    print('Fields filled in, out of %d products:' % len(items))
    for key in REPORTED:
        print('  %3d  custom.%s' % (sum(1 for i in items if filled(i, key)), key))
    print('    0  %s  (no source in the export)\n' % ', '.join(NO_SOURCE))

    # The same kind of note across products, counted once
    kinds = collections.defaultdict(list)
    for item in items:
        for note in item['notes']:
            kind = note if note.startswith('detail blocks') else re.sub(r'"[^"]*"', '"…"', note)
            kind = re.sub(r'^(description|sizes): \d+', r'\1: N', kind)
            kinds[kind.split(': http')[0]].append(item['title'])
    print('Needs a decision or a fix in the source (products affected):')
    for kind, titles in sorted(kinds.items(), key=lambda pair: (-len(pair[1]), pair[0])):
        names = '' if len(titles) > 4 else '  [%s]' % '; '.join(sorted(set(titles)))
        print('  %3d  %s%s' % (len(set(titles)), kind, names))
    print('\nTrue of the source as a whole:')
    for kind, count in collections.Counter(note for item in items for note in item['general']).items():
        print('  %3d  %s' % (count, kind))
    print('\nThe complete job: set on %d products. Collection defaults (the products chosen most often, '
          'written with --defaults):' % sum(1 for i in items if i['complete_job']))
    for collection, handles in collection_defaults(items).items():
        print('  %-12s %s' % (collection, ', '.join(handles)))
    clean = [item['title'] for item in items if not item['notes']]
    print('\n%d products have nothing to look at.' % len(clean))
    print('Full list: %s' % os.path.relpath(REPORT, ROOT))


def argument(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv and sys.argv.index(flag) + 1 < len(sys.argv) else None


def adapted_for(handle):
    """The text adapted by hand to fit the new layout (docs/adapted/<handle>.json), or {}."""
    path = os.path.join(ADAPTED, handle + '.json')
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as handle_file:
        return {key: entry['value'] for key, entry in json.load(handle_file).items() if isinstance(entry, dict)}


def placed_description(content, placing, title):
    """The long description placed on the page as docs/adapted says ("description_split").

    The description is numbered by tools/description_units.py: each heading, each sentence of a
    paragraph and each bullet is one unit. `placing` gives unit numbers: "lead" (what the
    product is: the description's first paragraph, which the page always shows), "what_it_does"
    and "where_to_use" (each {"heading", "heading_from", "units"}; a heading is one of the
    description's own, or words from one of its sentences), "more" and "closing" (the rest of
    the description, behind "Read more") and "unused_headings". There is no "how_to_use": the
    description shows only in the intro and the two detail blocks. Units keep their wording, bold
    and links. Sentences from one original paragraph that are placed together stay one paragraph;
    in "more", which can be long, a new paragraph starts wherever sentences were taken out.
    Every unit must be used exactly once, and the text must be the text the split was made for.

    Returns intro_heading, description (HTML), what_it_does and where_to_use (rich
    text blocks, [] when there are none) and unused_headings (their text)."""
    units = units_of(content)
    by = {unit['n']: unit for unit in units}
    if placing.get('units', {}).get('checksum') != checksum(units):
        sys.exit('Description for %s: its text has changed since it was split in docs/adapted, so the split '
                 'needs redoing (python3 tools/description_units.py <handle> shows the new numbering).' % title)
    if 'how_to_use' in placing:
        sys.exit('Description for %s: docs/adapted places sentences in How to use. Description text shows only '
                 'in the intro and the two detail blocks, so move them to "more", "what_it_does" or "where_to_use".' % title)
    blocks_in = [key for key in DETAIL_KEYS if key in placing]
    used = [1] if units[0]['kind'] == 'H' else []
    used += placing['lead'] + placing.get('more', []) + placing.get('closing', []) + placing.get('unused_headings', [])
    for key in blocks_in:
        used += placing[key]['units'] + [n for name, n in (placing[key]['heading_from'] or {}).items() if name == 'old_heading']
    counts = collections.Counter(used)
    missing = [n for n in by if not counts[n]]
    twice = sorted(n for n, count in counts.items() if count > 1)
    unknown = sorted(n for n in counts if n not in by)
    if missing or twice or unknown:
        sys.exit('Description for %s: units not used %s, used twice %s, not in the text %s (it has %d).'
                 % (title, missing, twice, unknown, len(units)))

    def blocks(numbers, one_paragraph=False, break_at_gaps=False):
        out = []
        last = None
        before = None
        for n in numbers:
            if break_at_gaps and before is not None and n != before + 1 and last and last[0] == 'S':
                last = None     # a new paragraph; bullets of one list stay one list
            before = n
            unit = by[n]
            inline = copy.deepcopy(unit['inline'])
            if unit['kind'] == 'H':
                out.append({'type': 'heading', 'level': 3, 'children': inline})
                last = None
            elif unit['kind'] == 'L':
                if last != ('L', unit['para']):
                    out.append({'type': 'list', 'listType': 'ordered' if unit['ordered'] else 'unordered', 'children': []})
                out[-1]['children'].append({'type': 'list-item', 'children': inline})
                last = ('L', unit['para'])
            else:
                if out and out[-1]['type'] == 'paragraph' and (one_paragraph or last == ('S', unit['para'])):
                    out[-1]['children'] += [text(' ')] + inline
                else:
                    out.append({'type': 'paragraph', 'children': inline})
                last = ('S', unit['para'])
        return out

    placed = {'intro_heading': by[1]['text'] if units[0]['kind'] == 'H' else '',
              'unused_headings': [by[n]['text'] for n in placing.get('unused_headings', [])]}
    for key in DETAIL_KEYS:
        placed[key] = []
        if key not in placing:
            continue
        title_of = placing[key]['heading']
        source = placing[key]['heading_from'] or {}
        if 'sentence' in source and title_of not in by[source['sentence']]['text']:
            sys.exit('Description for %s: the %s heading "%s" is not in sentence %d.' % (title, key, title_of, source['sentence']))
        if 'old_heading' in source:
            title_of = by[source['old_heading']]['text']
        placed[key] = ([heading(title_of, 3)] if title_of else []) + blocks(placing[key]['units'])
    # The page shows the first paragraph and puts the rest behind "Read more", so the lead is
    # one paragraph
    placed['description'] = to_html(blocks(placing['lead'], one_paragraph=True)
                                    + blocks(placing.get('more', []), break_at_gaps=True) + blocks(placing.get('closing', [])))
    return placed


def sorted_directions(directions, sorting, title):
    """The How To Use bullet list rebuilt as an intro paragraph, numbered steps and a notes
    paragraph, the shape the How to use section shows as steps. `sorting` (docs/adapted) gives
    bullet numbers, counted from 1: "intro", "steps" (a list of lists), "notes" and "button" (the
    user guide link, which is a button and not text). The bullets keep their wording and bold is
    dropped (links are already rewritten by map_product). Every bullet must be used exactly once."""
    bullets = [item.strip() for item in re.findall(r'<li[^>]*>(.*?)</li>', directions, re.S)]
    used = (sorting.get('intro', []) + [n for step in sorting['steps'] for n in step]
            + sorting.get('notes', []) + sorting.get('button', []))
    counts = collections.Counter(used)
    missing = [n for n in range(1, len(bullets) + 1) if not counts[n]]
    twice = sorted(n for n, count in counts.items() if count > 1)
    unknown = sorted(n for n in counts if not 1 <= n <= len(bullets))
    if missing or twice or unknown:
        sys.exit('How to use for %s: bullets not used %s, used twice %s, not in the list %s (it has %d).'
                 % (title, missing, twice, unknown, len(bullets)))

    def join(numbers):
        text = ' '.join(bullets[n - 1] for n in numbers)
        return re.sub(r'</?(?:strong|b)\b[^>]*>', '', text)

    html_out = ''
    if sorting.get('intro'):
        html_out += '<p>%s</p>' % join(sorting['intro'])
    html_out += '<ol>%s</ol>' % ''.join('<li>%s</li>' % join(step) for step in sorting['steps'])
    if sorting.get('notes'):
        html_out += '<p>%s</p>' % join(sorting['notes'])
    return html_out


def test_copy(item):
    from shopify_admin import graphql
    data = graphql('query($q: String!) { products(first: 5, query: $q) { nodes { id title handle } } }',
                   {'q': 'handle:%s' % (TEST_HANDLE % item['handle'])})
    return [node for node in data['products']['nodes'] if node['handle'] == TEST_HANDLE % item['handle']]


_PRODUCT_GUIDES = {}
_LINKS = {}


def links_for(site):
    """One tools/links.py Links for the export, shared by every product."""
    if site not in _LINKS:
        from links import Links
        _LINKS.clear()
        _LINKS[site] = Links(site)
    return _LINKS[site]


def user_guide_handle(site, post):
    """The handle of the product's own guide ("How to use Floorseal ..."), as the guides
    importer matches them (tools/import_guides.py), or None."""
    if site not in _PRODUCT_GUIDES:
        from import_guides import product_guides
        _PRODUCT_GUIDES.clear()
        _PRODUCT_GUIDES[site] = product_guides(site)
    return _PRODUCT_GUIDES[site].get(post['post_name'])


def user_guide(handle):
    """The id of the product's guide in the guides blog, if it has been imported."""
    from import_guides import in_store as guide_in_store
    article = guide_in_store(handle) if handle else None
    return article['id'] if article else None


def image_plan(item, folder):
    """The product's images from a delivered folder, each (path, alt, sku or None), or []."""
    from images import Delivery, media_for
    return media_for(Delivery(folder), item['title'], item['sizes'], is_sample)


def show_image_plan(item, plan):
    if not plan:
        print('images: nothing in the folder for this product, so the current site\'s are used')
        return
    print('images from the folder, in page order:')
    for path, alt, sku in plan:
        print('  %-48s %-14s %s' % (os.path.basename(path), ('size ' + sku) if sku else 'gallery', alt))
    missing = [size['name'] or 'the one size' for size in item['sizes']
               if size['sku'] not in {sku for _, _, sku in plan}]
    if missing:
        print('  no packshot for: %s' % ', '.join(missing))


def wait_for_media(product_id, timeout=180):
    """The product's media ids in order, once Shopify has processed them all."""
    from shopify_admin import graphql
    deadline = time.time() + timeout
    while True:
        nodes = graphql('query($id: ID!) { product(id: $id) { media(first: 100) { nodes { id status mediaContentType } } } }',
                        {'id': product_id})['product']['media']['nodes']
        if all(node['status'] in ('READY', 'FAILED') for node in nodes) or time.time() > deadline:
            failed = [node['id'] for node in nodes if node['status'] == 'FAILED']
            if failed:
                print('Shopify could not process %d image%s.' % (len(failed), '' if len(failed) == 1 else 's'))
            return nodes
        time.sleep(3)


IMPORTED_FIELDS = ('summary', 'key_points', 'after_key_points', 'intro_heading', 'what_it_does', 'where_to_use', 'how_to_use',
                   'faq_entries', 'coverage', 'surface', 'location', 'strapline', 'quick_facts', 'technical_data_sheet',
                   'user_guide')

STORE_PRODUCT = '''
query($q: String!) {
  products(first: 5, query: $q) { nodes {
    id handle title status descriptionHtml productType seo { description }
    media(first: 100) { nodes { id mediaContentType ... on MediaImage { image { url } } } }
    variants(first: 100) { nodes { id sku price barcode selectedOptions { name value } } }
    metafields(first: 50, namespace: "custom") { nodes { key type value
      reference { ... on GenericFile { url } ... on Article { id } } } }
  } }
}'''

UPDATE = '''
mutation($product: ProductUpdateInput!, $media: [CreateMediaInput!]) {
  productUpdate(product: $product, media: $media) { product { id } userErrors { field message } }
}'''

CREATE = '''
mutation($product: ProductCreateInput!, $media: [CreateMediaInput!]) {
  productCreate(product: $product, media: $media) {
    product { id variants(first: 1) { nodes { id } } }
    userErrors { field message }
  }
}'''

DETACH = '''
mutation($files: [FileUpdateInput!]!) { fileUpdate(files: $files) { userErrors { field message } } }'''

REORDER = '''
mutation($id: ID!, $moves: [MoveInput!]!) {
  productReorderMedia(id: $id, moves: $moves) { job { id } userErrors: mediaUserErrors { field message } }
}'''

SIZES_UPDATE = '''
mutation($id: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $id, variants: $variants) { userErrors { field message } }
}'''

SIZES_CREATE = '''
mutation($id: ID!, $variants: [ProductVariantsBulkInput!]!, $strategy: ProductVariantsBulkCreateStrategy) {
  productVariantsBulkCreate(productId: $id, variants: $variants, strategy: $strategy) { userErrors { field message } }
}'''


def names(item, test):
    """Title, handle and a SKU function: the real ones, or the TEST copy's."""
    if test:
        return TEST_TITLE % item['title'], TEST_HANDLE % item['handle'], lambda sku: 'TEST-' + sku if sku else ''
    return item['title'], item['handle'], lambda sku: sku


def in_store(handle):
    """The product with this handle as Shopify has it, or None."""
    from shopify_admin import graphql
    nodes = graphql(STORE_PRODUCT, {'q': 'handle:%s' % handle})['products']['nodes']
    return next((node for node in nodes if node['handle'] == handle), None)


FIND_FILE = '''query($q: String!) { files(first: 10, query: $q) { nodes { id
  ... on MediaImage { image { url } } } } }'''
DETAIL_FOLDER = os.path.join(ROOT, 'data', 'detail-images')


def detail_photo(name, dry_run):
    """The id of a detail block photo that is not one of the product's own images: the file of
    that name in Files, or the one in data/detail-images/, which is added to Files first. On a
    dry run a file that would be added gives 'upload'. None when it is in neither place."""
    from shopify_admin import graphql
    for node in graphql(FIND_FILE, {'q': 'filename:%s*' % name})['files']['nodes']:
        url = (node.get('image') or {}).get('url')
        if url and os.path.splitext(file_name(url))[0].lower() == name.lower():
            return node['id']
    local = [f for f in (os.listdir(DETAIL_FOLDER) if os.path.isdir(DETAIL_FOLDER) else [])
             if os.path.splitext(f)[0].lower() == name.lower()]
    if not local:
        return None
    if dry_run:
        return 'upload'
    from shopify_files import upload_local
    return upload_local(os.path.join(DETAIL_FOLDER, local[0]), alt='')[0]


def file_name(url):
    """The file name in a URL, without the _<uuid> Shopify adds when a name is already taken."""
    name = os.path.basename(urllib.parse.urlparse(url or '').path)
    return re.sub(r'_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?=\.[^.]+$)', '', name)


def data_sheet(url, dry_run):
    """The Files id for a data sheet: the one already in Files with the same file name, else a
    new upload. A dry run returns the existing id or 'new', and uploads nothing."""
    from shopify_admin import graphql
    name = file_name(url)
    nodes = graphql('query($q: String!) { files(first: 10, query: $q) { nodes { id ... on GenericFile { url } } } }',
                    {'q': 'filename:%s*' % os.path.splitext(name)[0]})['files']['nodes']
    found = next((node['id'] for node in nodes if file_name(node.get('url')) == name), None)
    if found or dry_run:
        return found or 'new'
    from shopify_files import upload_from_url
    print('  uploading the data sheet %s' % name)
    return upload_from_url(url)


def same_html(value):
    """HTML with its spacing evened out, for comparing: Shopify stores a description with its
    own spacing between tags (a list comes back with a space between its items)."""
    return re.sub(r'>\s+<', '><', re.sub(r'\s+', ' ', value or '')).strip()


def same_value(kind, a, b):
    if kind.startswith('list.') or kind == 'rich_text_field':
        try:
            return json.loads(a or 'null') == json.loads(b or 'null')
        except ValueError:
            pass
    return (a or '').strip() == (b or '').strip()


def size_rows(item, sku_for, adapted, packshot_media, existing, fresh=False):
    """Variant rows for each size, split into new sizes and sizes already in the store (matched
    on the size name). New sizes have stock untracked, except a size sold out on the current site,
    which is tracked with none in stock so it can't be bought; existing ones keep their stock
    settings. fresh: the product was just created, so its one placeholder size is new too."""
    coverage = adapted.get('size_coverage') or {}
    creates, updates = [], []
    for size in item['sizes']:
        row = {'price': size['price'] or '0.00', 'inventoryItem': {}}
        if size['sku']:
            row['inventoryItem']['sku'] = sku_for(size['sku'])
        if size['weight_kg']:
            row['inventoryItem']['measurement'] = {'weight': {'value': float(size['weight_kg']), 'unit': 'KILOGRAMS'}}
        if size['barcode']:
            row['barcode'] = size['barcode']
        if packshot_media.get(size['sku']):
            row['mediaId'] = packshot_media[size['sku']]
        if coverage.get(size['name']):
            row['metafields'] = [{'namespace': 'custom', 'key': 'coverage', 'type': 'single_line_text_field',
                                  'value': coverage[size['name']]}]
        variant = existing.get(size['name'] or '')
        if not variant or fresh:
            # Decided by Charlie, 8 December 2026: a size sold out on the current site stays sold out
            row['inventoryItem']['tracked'] = not size['in_stock']
            if not size['in_stock']:
                row['inventoryPolicy'] = 'DENY'
        if variant:
            row['id'] = variant['id']
            updates.append(row)
        else:
            if size['name']:
                row['optionValues'] = [{'optionName': 'Size', 'name': size['name']}]
            creates.append(row)
    return creates, updates


def check(result, what):
    if result['userErrors']:
        sys.exit('%s failed: %s' % (what, json.dumps(result['userErrors'], indent=2)))
    return result


COMPLETE_JOB = ('shopify--discovery--product_recommendation', 'complementary_products')
PRODUCT_IDS = 'query($q: String!) { products(first: 250, query: $q) { nodes { id handle } } }'
COMPLETE_JOB_NOW = '''
query($q: String!) {
  products(first: 5, query: $q) { nodes { id handle
    metafield(namespace: "shopify--discovery--product_recommendation", key: "complementary_products") { value } } }
}'''
SET_FIELDS = '''
mutation($fields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $fields) { metafields { id } userErrors { field message } }
}'''
CLEAR_FIELDS = '''
mutation($fields: [MetafieldIdentifierInput!]!) {
  metafieldsDelete(metafields: $fields) { deletedMetafields { key } userErrors { field message } }
}'''
COLLECTION_DEFAULT = '''
query($q: String!) {
  collections(first: 5, query: $q) { nodes { id handle metafield(namespace: "custom", key: "complete_the_job") { value } } }
}'''


def product_ids(handles, test=False):
    """{handle: id} for those of these products in the store. For a TEST product, the TEST copy of
    each where there is one."""
    from shopify_admin import graphql
    found = {}
    # A TEST product's copies: test-full-… (this script's --apply), then test-… (create_test_product.py)
    copies = (TEST_HANDLE, 'test-%s') if test else ()
    wanted = list(handles) + [copy % h for copy in copies for h in handles]
    for start in range(0, len(wanted), 40):
        query = ' OR '.join('handle:%s' % h for h in wanted[start:start + 40])
        for node in graphql(PRODUCT_IDS, {'q': query})['products']['nodes']:
            found[node['handle']] = node['id']
    out = {}
    for h in handles:
        match = next((found[c % h] for c in copies if c % h in found), None) or found.get(h)
        if match:
            out[h] = match
    return out


def set_complete_job(item, test=False, dry_run=False, quiet=False, kept=False):
    """Writes the product's complementary products: those of item['complete_job'] in the store,
    in order. Reports the rest. quiet: say nothing when nothing changes. kept: a real product in
    the store on a dry run, which is compared and never written."""
    from shopify_admin import graphql
    handle = TEST_HANDLE % item['handle'] if test else item['handle']
    nodes = graphql(COMPLETE_JOB_NOW, {'q': 'handle:%s' % handle})['products']['nodes']
    product = next((n for n in nodes if n['handle'] == handle), None)
    if not product or not item['complete_job']:
        return
    ids = product_ids(item['complete_job'], test)
    value = json.dumps([ids[h] for h in item['complete_job'] if h in ids])
    waiting = [h for h in item['complete_job'] if h not in ids]
    now = (product['metafield'] or {}).get('value')
    same = now is not None and json.loads(now) == json.loads(value)
    if quiet and (same or not ids):
        return
    print('  the complete job: %d of %d in the store%s%s' % (
        len(ids), len(item['complete_job']), ' (not yet: %s)' % ', '.join(waiting) if waiting else '',
        '' if not ids else ', unchanged' if same else ', differs' if kept else ', to set' if dry_run else ', set'))
    if same or not ids or dry_run:
        return
    namespace, key = COMPLETE_JOB
    result = graphql(SET_FIELDS, {'fields': [{'ownerId': product['id'], 'namespace': namespace, 'key': key,
                                               'type': 'list.product_reference', 'value': value}]})['metafieldsSet']
    check(result, 'Setting the complete job')


def collection_defaults(items, size=4):
    """{collection handle: product handles}: for Cleaners, Sealers and Accessories, the products
    their products choose most often for the complete job (ties in name order)."""
    defaults = {}
    for kind in TYPES:
        counts = collections.Counter(h for item in items if item['type'] == kind for h in item['complete_job'])
        defaults[kind.lower()] = [h for h, _ in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:size]]
    return defaults


def write_defaults(items, dry_run=False):
    """Sets custom.complete_the_job on Cleaners, Sealers and Accessories, for a product that has no
    complete job of its own (a new product, say)."""
    from shopify_admin import graphql
    for handle, handles in collection_defaults(items).items():
        collection = next((n for n in graphql(COLLECTION_DEFAULT, {'q': 'handle:%s' % handle})['collections']['nodes']
                           if n['handle'] == handle), None)
        if not collection:
            print('  %-12s no collection with this handle' % handle)
            continue
        ids = product_ids(handles)
        value = json.dumps([ids[h] for h in handles if h in ids])
        now = (collection['metafield'] or {}).get('value')
        same = now is not None and json.loads(now) == json.loads(value)
        waiting = [h for h in handles if h not in ids]
        print('  %-12s %s%s: %s' % (handle, ', '.join(handles),
                                    ' (not in the store yet: %s)' % ', '.join(waiting) if waiting else '',
                                    'unchanged' if same else 'nothing to set yet' if not ids else 'to set' if dry_run else 'set'))
        if same or not ids or dry_run:
            continue
        check(graphql(SET_FIELDS, {'fields': [{'ownerId': collection['id'], 'namespace': 'custom', 'key': 'complete_the_job',
                                                'type': 'list.product_reference', 'value': value}]})['metafieldsSet'],
              'Setting the collection default')


def write_product(item, folder=None, test=False, dry_run=False):
    """Creates the product. A TEST copy already in the store is updated; a real product already
    in the store is kept as it is (see KEPT) and only compared with the export on a dry run.
    Returns True when the product was written.

    Creating: everything the import maps, its adapted text, its FAQ entries, its images and its
    sizes (stock not tracked; the status the source has, or active for the TEST copy).
    Updating (a TEST copy): the text, fields, prices, SKUs, barcodes, weights and size coverage are refreshed
    from the export; sizes the store lacks are added; the video is added if missing. Nothing is
    deleted: a size or field in Shopify that the source doesn't have is reported and left (but a
    detail block the description split no longer fills is cleared, see `cleared` below). FAQ
    entries the copy lists are never changed; a copy that lists none gets the export's. The
    images are replaced only when an image folder is given and has something for the product
    (the old ones are detached from the product, not deleted from Files). Status and stock
    settings are never changed on an update.
    dry_run: read the store and print what would change (for a real product in the store, where
    it differs from the export), write nothing.
    test: the TEST copy (title "TEST full – …", handle test-full-…, SKUs TEST-…)."""
    from shopify_admin import graphql
    from shopify_publish import publish

    title, handle, sku_for = names(item, test)
    store = in_store(handle)
    adapted = adapted_for(item['handle'])
    plan = image_plan(item, folder) if folder else []
    kept = bool(store) and not test
    print('%s %s  (/products/%s)%s' % ('KEPT' if kept else 'UPDATE' if store else 'CREATE', title, handle,
                                       '  [dry run]' if dry_run else ''))
    if kept:
        print('  %s' % KEPT)
        if not dry_run:
            return False
        print('  Where the store differs from the export, for information:')

    # FAQs: entries are only ever created. 'create' for a product that lists none; entries it
    # already lists are compared with the export and left as they are.
    faqs_now = faq_entries.entries_of(store['id']) if store else []
    faqs_plan = None
    if item['faqs'] and not faqs_now:
        faqs_plan = 'create'
        blocking = faq_entries.in_the_way(handle, len(item['faqs']))
        if blocking and not kept:
            print('  NOT %s: FAQ entries with this product\'s names are already in the store, left from an earlier\n'
                  '  product with this handle: %s%s.\n  Look at them in Content, Metaobjects, FAQ. Once they are '
                  'removed, run this again.' % ('UPDATED' if store else 'CREATED', ', '.join(blocking[:3]),
                                                ' and %d more' % (len(blocking) - 3) if len(blocking) > 3 else ''))
            return False

    # Fields
    fields = dict(item['fields'])
    if adapted.get('strapline'):
        fields['strapline'] = ('single_line_text_field', adapted['strapline'])
    if adapted.get('quick_facts'):
        fields['quick_facts'] = ('list.single_line_text_field', json.dumps(adapted['quick_facts'], ensure_ascii=False))
    current = {node['key']: node for node in (store['metafields']['nodes'] if store else [])}
    if item['technical_data_sheet']:
        now = current.get('technical_data_sheet')
        if now and file_name((now.get('reference') or {}).get('url')) == file_name(item['technical_data_sheet']):
            fields['technical_data_sheet'] = ('file_reference', now['value'])
        else:
            fields['technical_data_sheet'] = ('file_reference', data_sheet(item['technical_data_sheet'], dry_run))
    guide = user_guide(item['user_guide'])
    if guide:
        fields['user_guide'] = ('article_reference', guide)

    # The photo beside each detail block: the photo docs/adapted names for it, found by file name
    # among the images the product has in the store, then in Files, then in data/detail-images/
    # (from where it is added to Files). "<block>_before" names a second photo: with it the page
    # shows a before and after slider, the block's own photo being the "after". A new product
    # gets its gallery photos on the next run, once its images are there.
    detail_images = adapted.get('detail_images') or {}
    not_found = []
    to_upload = []
    with_photo = set()
    if store and not plan:
        in_gallery = {os.path.splitext(file_name(node['image']['url']))[0].lower(): node['id']
                      for node in store['media']['nodes'] if node['mediaContentType'] == 'IMAGE' and node.get('image')}
        for key in DETAIL_KEYS:
            if key not in fields:
                continue
            for field_key, name in ((key + '_image', detail_images.get(key)),
                                    (key + '_before', detail_images.get(key + '_before'))):
                if not name:
                    continue
                if field_key.endswith('_before') and key not in with_photo:
                    not_found.append('%s (no "after" photo to pair it with)' % name)
                    continue
                found = in_gallery.get(name.lower()) or detail_photo(name, dry_run)
                if found:
                    with_photo.add(key)
                if found == 'upload':
                    to_upload.append(name)
                elif found:
                    fields[field_key] = ('file_reference', found)
                else:
                    not_found.append(name)

    changed = [key for key, (kind, value) in fields.items()
               if key not in current or not same_value(kind, current[key]['value'], value)]
    metafields = [{'namespace': 'custom', 'key': key, 'type': kind, 'value': value}
                  for key, (kind, value) in fields.items() if key in changed]
    # Where docs/adapted places the description, a detail block exists only when the split gives
    # it text. One the store still holds from the old split at headings repeats sentences that
    # now show elsewhere on the page, so it is cleared.
    cleared = [key for key in DETAIL_KEYS
               if store and adapted.get('description_split') and key in current and key not in fields]
    product = {'title': title, 'descriptionHtml': item['description'], 'vendor': 'Floorseal',
               'productType': item['type'], 'metafields': metafields}
    if item['seo_description']:
        product['seo'] = {'description': item['seo_description']}

    # Media
    media = []
    if plan:
        media = [{'path': path, 'alt': alt, 'mediaContentType': 'IMAGE'} for path, alt, _ in plan]
    elif not store:
        media = [{'originalSource': image['url'], 'alt': image['alt'] or item['title'], 'mediaContentType': 'IMAGE'}
                 for image in item['images']]
    has_video = bool(store) and any(node['mediaContentType'] == 'EXTERNAL_VIDEO' for node in store['media']['nodes'])
    if item['video'] and not has_video:
        media.append({'originalSource': item['video'], 'alt': '%s video' % item['title'], 'mediaContentType': 'EXTERNAL_VIDEO'})

    # Sizes in the store, by size name ('' for a product sold in one size)
    existing = {}
    for variant in (store['variants']['nodes'] if store else []):
        value = next((option['value'] for option in variant['selectedOptions'] if option['name'] == 'Size'), '')
        existing[value] = variant
    if store and not any(size['name'] for size in item['sizes']) and len(existing) == 1:
        existing = {'': next(iter(existing.values()))}

    # What will happen
    if store:
        text = []
        if store['title'] != title:
            text.append('title')
        if same_html(store['descriptionHtml']) != same_html(item['description']):
            text.append('description')
        if (store['productType'] or '') != item['type']:
            text.append('type')
        if ((store['seo'] or {}).get('description') or '') != (item['seo_description'] or ''):
            text.append('search description')
        print('  text: %s' % ('%s %s' % (', '.join(text), 'differ' if kept else 'changed') if text else 'unchanged'))
        prices = ['%s £%s → £%s' % (size['name'] or 'one size', existing[size['name'] or '']['price'], size['price'])
                  for size in item['sizes'] if (size['name'] or '') in existing
                  and float(existing[size['name'] or '']['price']) != float(size['price'] or 0)]
        print('  prices: %s' % ('; '.join(prices) if prices else 'unchanged'))
        new_sizes = [size['name'] for size in item['sizes'] if (size['name'] or '') not in existing]
        if new_sizes:
            print('  sizes to add: %s' % ', '.join(new_sizes))
        wanted = {size['name'] or '' for size in item['sizes']}
        extra = sorted(name or 'one size' for name in existing if name not in wanted)
        if extra:
            print('  sizes in Shopify but not in the source, left as they are: %s' % ', '.join(extra))
        left = sorted(key for key in current if key in IMPORTED_FIELDS and key not in fields and key not in cleared
                      and not (key == 'faq_entries' and item['faqs']))
        if left:
            print('  fields in Shopify but empty in the source, left as they are: %s' % ', '.join(left))
        if cleared:
            print('  fields to clear (the description split gives them no text): %s' % ', '.join(cleared))
    print('  fields: %s' % ('%s %s' % (', '.join(changed), 'differ' if kept else 'to update' if store else '')
                            if changed else 'unchanged'))
    if faqs_plan == 'create':
        print('  FAQs: %d entries %s' % (len(item['faqs']), 'in the export, none in the store' if kept else 'to create'))
    elif faqs_now and item['faqs']:
        print('  FAQs: %d entries in the store, %s' % (
            len(faqs_now), 'the same as the export' if faq_entries.same(faqs_now, item['faqs'])
            else 'not the same as the export\'s %d; left as they are' % len(item['faqs'])))
    elif faqs_now:
        print('  FAQs: %d entries in the store, none in the export; left as they are' % len(faqs_now))
    if to_upload:
        print('  detail block photos to add to Files from data/detail-images/ and set: %s' % ', '.join(to_upload))
    if not_found:
        print('  detail block photos not found (the product\'s images, Files, data/detail-images/), so not set: %s'
              % ', '.join(not_found))
    elif detail_images and not (store and not plan):
        print('  detail block photos: set on the next run, once the images are in the store')
    if 'user_guide' not in fields and 'user_guide' not in current:
        print('  %s, so no user guide button' % ('its guide (/blogs/guides/%s) is not in the store yet' % item['user_guide']
                                               if item['user_guide'] else 'no guide of its own in the export'))
    if plan:
        print('  images: %d from the folder%s' % (len(plan), ', replacing the current ones' if store else ''))
    elif not store:
        print('  images: %d from the current site%s' % (len(item['images']), ' (nothing in the folder)' if folder else ''))
    if item['video'] and not has_video:
        print('  video: added')
    sold_out = [size['name'] or 'one size' for size in item['sizes']
                if not size['in_stock'] and (not store or (size['name'] or '') not in existing)]
    if sold_out:
        print('  sold out, so added with none in stock: %s' % ', '.join(sold_out))
    if dry_run:
        if store:
            set_complete_job(item, test, dry_run=True, kept=kept)
        elif item['complete_job']:
            count = len(item['complete_job'])
            print('  the complete job: %d product%s, set once this one exists' % (count, '' if count == 1 else 's'))
        return False

    # Write
    if plan:
        from shopify_files import stage
        print('  uploading %d images…' % len(plan))
        for entry in media:
            if 'path' in entry:
                entry['originalSource'] = stage(entry.pop('path'))
    # The FAQ entries are made first and listed in the same call that writes the product, so a
    # product is never there without its FAQs. If that call fails, the entries are deleted again.
    made = faq_entries.create(handle, item['faqs']) if faqs_plan == 'create' else []
    if made:
        product['metafields'] = product['metafields'] + [faq_entries.listed(made)]
        print('  FAQs: %d entries created' % len(made))
    try:
        product_id, existing = _write(product, store, plan, media, item, handle, test, existing)
    except SystemExit:
        if made:
            left = faq_entries.delete(made)
            print('  The product was not written, so its %d FAQ entries were deleted again%s.'
                  % (len(made), '' if not left else ', except %d' % len(left)))
        raise
    if store and cleared:
        check(graphql(CLEAR_FIELDS, {'fields': [{'ownerId': product_id, 'namespace': 'custom', 'key': key}
                                                for key in cleared]})['metafieldsDelete'], 'Clearing fields')

    packshot_media = {}
    if plan:
        all_media = wait_for_media(product_id)
        nodes = [node for node in all_media if node['mediaContentType'] == 'IMAGE']
        packshot_media = {sku: node['id'] for (_, _, sku), node in zip(plan, nodes) if sku and node['status'] == 'READY'}
        # New images are added after the video; the first image must lead (it is the card image)
        videos = [node['id'] for node in all_media if node['mediaContentType'] != 'IMAGE']
        if videos and all_media[-len(videos):] != [node for node in all_media if node['id'] in videos]:
            moves = [{'id': media_id, 'newPosition': str(len(all_media) - len(videos) + i)} for i, media_id in enumerate(videos)]
            check(graphql(REORDER, {'id': product_id, 'moves': moves})['productReorderMedia'], 'Moving the video last')
    creates, updates = size_rows(item, sku_for, adapted, packshot_media, existing, fresh=not store)
    if updates:
        check(graphql(SIZES_UPDATE, {'id': product_id, 'variants': updates})['productVariantsBulkUpdate'], 'Updating sizes')
    if creates:
        # A new product with sizes replaces the placeholder variant Shopify made with it
        strategy = 'REMOVE_STANDALONE_VARIANT' if not store else None
        check(graphql(SIZES_CREATE, {'id': product_id, 'variants': creates, 'strategy': strategy})['productVariantsBulkCreate'],
              'Adding sizes')
    set_complete_job(item, test)
    print('  done' if publish([product_id]) else '  done, but not published: see above')
    return True


def _write(product, store, plan, media, item, handle, test, existing):
    """Writes the product itself: updates the one in the store, or creates it. Returns its id and
    its sizes by name. Stops (SystemExit) if the store refuses, with the product not written."""
    from shopify_admin import graphql
    if store:
        product_id = store['id']
        old = [node['id'] for node in store['media']['nodes'] if node['mediaContentType'] == 'IMAGE']
        if plan and old:
            check(graphql(DETACH, {'files': [{'id': media_id, 'referencesToRemove': [product_id]} for media_id in old]})['fileUpdate'],
                  'Detaching the old images')
        product['id'] = product_id
        check(graphql(UPDATE, {'product': product, 'media': media or None})['productUpdate'], 'productUpdate')
    else:
        product['handle'] = handle
        product['status'] = 'ACTIVE' if test else item['status']
        named = [size for size in item['sizes'] if size['name']]
        if named:
            product['productOptions'] = [{'name': 'Size', 'values': [{'name': size['name']} for size in named]}]
        created = check(graphql(CREATE, {'product': product, 'media': media})['productCreate'], 'productCreate')
        product_id = created['product']['id']
        if not named:
            # A product sold in one size: Shopify made its one variant, which takes the size's details
            existing = {'': created['product']['variants']['nodes'][0]}
    return product_id, existing


def main():
    if '--defaults' in sys.argv:
        site = load(argument('--export') or DEFAULT)
        surfaces = surface_rows()
        items = [map_product(site, post, surfaces) for post in site.of_type('product') if post['post_status'] == 'publish']
        print('The complete job, collection defaults%s:' % (' [dry run]' if '--dry-run' in sys.argv else ''))
        write_defaults(items, dry_run='--dry-run' in sys.argv)
        return

    writing = [flag for flag in ('--apply', '--import', '--delete') if flag in sys.argv]
    if len(writing) > 1:
        sys.exit('Use one of --apply, --import and --delete at a time.')
    if writing:
        flag = writing[0]
        site = load(argument('--export') or DEFAULT)
        surfaces = surface_rows()
        if flag == '--import' and '--all' in sys.argv:
            wanted = ('publish', 'draft') if '--include-drafts' in sys.argv else ('publish',)
            posts = sorted((post for post in site.of_type('product') if post['post_status'] in wanted),
                           key=lambda post: post['post_title'].lower())
        else:
            only = argument('--only')
            if not only:
                sys.exit('%s needs --only "<title>"%s.' % (flag, ' or --all' if flag == '--import' else ''))
            try:
                posts = [site.product(only)]
            except KeyError:
                sys.exit('No product called "%s" in the export.' % only)
        if flag == '--delete':
            from shopify_admin import graphql
            item = map_product(site, posts[0], surfaces)
            for node in test_copy(item):
                errors = graphql('mutation($id: ID!) { productDelete(input: {id: $id}) { userErrors { message } } }',
                                 {'id': node['id']})['productDelete']['userErrors']
                print('Deleted %s' % node['title'] if not errors else 'FAILED: %s' % errors)
            # Deleting a product leaves its FAQ entries behind, so the TEST copy's go with it:
            # only the ones named test-full-<handle>-faq-NN, which this script made
            names, failed = faq_entries.delete_made_for(TEST_HANDLE % item['handle'])
            if names:
                print('Deleted its %d FAQ entries%s' % (len(names), '' if not failed else ', except %d' % len(failed)))
            return
        written = []
        for number, post in enumerate(posts, 1):
            if len(posts) > 1:
                print('\n[%d/%d]' % (number, len(posts)), end=' ')
            item = map_product(site, post, surfaces)
            if write_product(item, argument('--images'), test=flag == '--apply', dry_run='--dry-run' in sys.argv):
                written.append(item)
        if len(posts) > 1 and written:
            # The complete job again on the products this run wrote, now that every product exists.
            # A product the run kept is not touched.
            print('\nThe complete job, for products written before the ones they point at:')
            for item in written:
                set_complete_job(item, test=flag == '--apply', quiet=True)
        return

    site = load(argument('--export') or DEFAULT)
    surfaces = surface_rows()
    wanted = ('publish', 'draft') if '--include-drafts' in sys.argv else ('publish',)
    posts = sorted((post for post in site.of_type('product') if post['post_status'] in wanted),
                   key=lambda post: post['post_title'].lower())

    only = argument('--only')
    if only:
        posts = [post for post in posts if post['post_title'].lower() == only.lower()]
        if not posts:
            sys.exit('No product called "%s" in the export.' % only)
        item = map_product(site, posts[0], surfaces)
        show(item)
        if argument('--images'):
            show_image_plan(item, image_plan(item, argument('--images')))
        return

    items = [map_product(site, post, surfaces) for post in posts]
    write_report(items)
    summary(items)

    titles = {post['post_title'] for post in posts}
    unused = sorted(title for title in surfaces if title not in titles)
    if unused:
        print('\nIn docs/surface-mapping.csv but not among these products: %s' % '; '.join(unused))


if __name__ == '__main__':
    main()
