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
  short description          -> custom.summary (the text) and custom.key_points (the bullets)
  long description           -> split at its headings:
                                  first heading and its text -> custom.intro_heading, description
                                  next two sections          -> custom.what_it_does, custom.where_to_use
                                  (only one: "Where to use it" is left empty, as decided)
                                  any further sections       -> left out and reported
  directions for use         -> custom.how_to_use
  FAQ repeater               -> custom.faqs (each question a heading)
  coverage                   -> custom.coverage (on the product; no page shows it yet)
  technical data sheet link  -> custom.technical_data_sheet (the PDF is uploaded to Files)
  location                   -> custom.location
  surfaces                   -> custom.surface, from docs/surface-mapping.csv by product title
  YouTube link               -> a video in the product's media
  main image and gallery     -> product media, with their alt text
  variations                 -> sizes: name, price, SKU, barcode, weight, in stock or not
  SEO description            -> search engine description

Not in the export, so not filled in: strapline, quick facts, the coverage line on each size,
the user guide, the before/after and detail block images.
Not imported: the safety data sheet link (customers request it through the Request SDS page).

Adapted text: what has no field of its own in the export (strapline, quick facts, the coverage
of each size) is adapted from the product's own text and kept in docs/adapted/<handle>.json,
each value with the text it came from, so it can be reviewed. The same file can sort the How To
Use bullets into an intro, numbered steps and notes ("how_to_use": bullet numbers, see
sorted_directions); the wording is the product's own and every bullet must be used once.

Writing to the store, one product at a time and only as a test copy for now:
    python3 tools/import_products.py --only "Black Spot Remover Plus" --apply    create "TEST full – …"
    python3 tools/import_products.py --only "Black Spot Remover Plus" --delete   remove it again
The copy has the real content, images (fetched by Shopify from the current site), video,
data sheet, sizes and prices; SKUs are prefixed TEST- and stock is not tracked.

Images from a delivered folder (docs/image-delivery.md) in place of the current site's:
    python3 tools/import_products.py --only "Black Spot Remover Plus" --images DIR            show the plan
    python3 tools/import_products.py --only "Black Spot Remover Plus" --images DIR --apply    use them
Each size gets its own packshot as its image; the gallery photos follow, with captions from
captions.csv. A product the folder has nothing for keeps the current site's images.
"""

import collections
import csv
import json
import os
import re
import sys
import time

from richtext import document, from_html, heading, plain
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

# Fields the theme shows that the export has no source for
NO_SOURCE = ('strapline', 'quick_facts', 'user_guide', 'coverage on each size')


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

    # Long description, split at its headings
    sections = split_sections(post['post_content'])
    description = ''
    if not sections:
        notes.append('description: empty')
    else:
        intro_heading, intro_body = sections[0]
        if intro_heading is None:
            notes.append('description: starts with text, not a heading, so there is no intro heading')
        field('intro_heading', 'single_line_text_field', intro_heading or '')
        description = intro_body
        details = sections[1:3]
        for key, (detail_heading, body) in zip(DETAIL_KEYS, details):
            blocks = [heading(detail_heading, 3)] + from_html(body, min_level=4)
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
            notes.append('description: %d further section%s left out: %s'
                         % (len(extra), '' if len(extra) == 1 else 's', '; '.join('"%s"' % name for name, _ in extra)))
        if re.search(r'<(table|img|iframe|video)\b|\[[a-z_]+[ \]]', post['post_content'] or ''):
            notes.append('description: contains a table, image, embed or shortcode that rich text cannot hold')

    # Guidance
    directions = meta.get('directions_for_use') or ''
    sorting = adapted_for(post['post_name']).get('how_to_use')
    if not plain(directions):
        notes.append('how to use: empty')
    elif sorting:
        general.append('how to use: sorted into intro, steps and notes (docs/adapted)')
        directions = sorted_directions(directions, sorting, title)
    elif '<ol' not in directions:
        general.append('how to use: no numbered list, so it shows as text and bullets, not as numbered steps')
    field('how_to_use', 'rich_text_field', document(from_html(directions)) if plain(directions) else '')

    faqs = site.faqs(post['ID'])
    faq_blocks = []
    for question, answer in faqs:
        faq_blocks.append(heading(question, 3))
        faq_blocks.extend(from_html(answer, min_level=4))
        if not plain(answer):
            notes.append('faqs: "%s" has no answer' % question)
    if not faqs:
        notes.append('faqs: none')
    field('faqs', 'rich_text_field', document(faq_blocks) if faq_blocks else '')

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

    return {
        'title': title,
        'handle': post['post_name'],
        'status': 'ACTIVE' if post['post_status'] == 'publish' else 'DRAFT',
        'type': types[0] if len(types) == 1 else '',
        'description': description,
        'fields': fields,
        'sizes': size_rows,
        'images': media,
        'video': 'https://youtu.be/%s' % youtube_id(video) if youtube_id(video) else '',
        'technical_data_sheet': data_sheet or '',
        'safety_data_sheet': link_in(meta.get('product_safety_data')) or '',
        'seo_description': seo,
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
    for size in item['sizes']:
        print('  size: %-16s £%-7s %-12s %-14s %s%s' % (
            size['name'] or '(one size)', size['price'], size['sku'], size['barcode'],
            'in stock' if size['in_stock'] else 'SOLD OUT', '  (sample)' if is_sample(size['name']) else ''))
    print('  images: %d (%d without alt text)' % (len(item['images']), sum(1 for image in item['images'] if not image['alt'])))
    print('  video: %s' % (item['video'] or 'none'))
    print('  technical data sheet: %s' % (item['technical_data_sheet'] or 'none'))
    print('  search description: %s' % (item['seo_description'] or 'none'))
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


def write_report(items):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    keys = ['summary', 'key_points', 'intro_heading', 'what_it_does', 'where_to_use', 'how_to_use', 'faqs',
            'coverage', 'surface', 'location']
    with open(REPORT, 'w', newline='', encoding='utf-8-sig') as handle:
        writer = csv.writer(handle)
        writer.writerow(['Product', 'Handle', 'Status', 'Type'] + keys
                        + ['Sizes', 'Images', 'Video', 'Technical data sheet', 'Things to look at', 'Notes'])
        for item in items:
            writer.writerow(
                [item['title'], item['handle'], item['status'], item['type']]
                + ['yes' if key in item['fields'] else '' for key in keys]
                + [len(item['sizes']), len(item['images']), 'yes' if item['video'] else '',
                   'yes' if item['technical_data_sheet'] else '', len(item['notes']), ' | '.join(item['notes'])])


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
    for key in ('summary', 'key_points', 'intro_heading', 'what_it_does', 'where_to_use', 'how_to_use', 'faqs',
                'coverage', 'surface', 'location'):
        print('  %3d  custom.%s' % (sum(1 for i in items if key in i['fields']), key))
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


def sorted_directions(directions, sorting, title):
    """The How To Use bullet list rebuilt as an intro paragraph, numbered steps and a notes
    paragraph, the shape the How to use section shows as steps. `sorting` (docs/adapted) gives
    bullet numbers, counted from 1: "intro", "steps" (a list of lists), "notes" and "button" (the
    user guide link, which is a button and not text). The bullets keep their wording; bold is
    dropped and product links point at /products/. Every bullet must be used exactly once."""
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
        text = re.sub(r'</?(?:strong|b)\b[^>]*>', '', text)
        return re.sub(r'https?://(?:www\.)?floorseal\.co\.uk/product/([^/"#?]+)/?', r'/products/\1', text)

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


def user_guide(title):
    """The guide "How to use <product>" in the store, if it is there."""
    from shopify_admin import graphql
    wanted = 'How to use %s' % title
    nodes = graphql('query($q: String!) { articles(first: 10, query: $q) { nodes { id title } } }',
                    {'q': 'title:"%s"' % wanted})['articles']['nodes']
    return next((node['id'] for node in nodes if node['title'].lower() == wanted.lower()), None)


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


def apply_test(item, folder=None):
    """Creates the product as a TEST copy (title "TEST full – …", handle test-full-…), with
    everything the import maps plus its adapted text. Real content, real images (Shopify fetches
    them from the current site), real prices; SKUs prefixed TEST- and stock not tracked."""
    from shopify_admin import graphql
    from shopify_files import upload_from_url
    from shopify_publish import publish

    if test_copy(item):
        sys.exit('The test copy of "%s" already exists. Use --delete to remove it first.' % item['title'])

    adapted = adapted_for(item['handle'])
    fields = dict(item['fields'])
    if adapted.get('strapline'):
        fields['strapline'] = ('single_line_text_field', adapted['strapline'])
    if adapted.get('quick_facts'):
        fields['quick_facts'] = ('list.single_line_text_field', json.dumps(adapted['quick_facts'], ensure_ascii=False))
    if item['technical_data_sheet']:
        print('Uploading the technical data sheet…')
        fields['technical_data_sheet'] = ('file_reference', upload_from_url(item['technical_data_sheet']))
    guide = user_guide(item['title'])
    if guide:
        fields['user_guide'] = ('article_reference', guide)
    else:
        print('No guide "How to use %s" in the store yet, so no user guide button.' % item['title'])

    plan = image_plan(item, folder) if folder else []
    if plan:
        from shopify_files import stage
        print('Uploading %d images from the folder…' % len(plan))
        media = [{'originalSource': stage(path), 'alt': alt, 'mediaContentType': 'IMAGE'} for path, alt, _ in plan]
    else:
        if folder:
            print('Nothing in the image folder for this product, so the current site\'s images are used.')
        media = [{'originalSource': image['url'], 'alt': image['alt'], 'mediaContentType': 'IMAGE'} for image in item['images']]
    if item['video']:
        media.append({'originalSource': item['video'], 'alt': '%s video' % item['title'], 'mediaContentType': 'EXTERNAL_VIDEO'})

    product = {
        'title': TEST_TITLE % item['title'],
        'handle': TEST_HANDLE % item['handle'],
        'descriptionHtml': item['description'],
        'status': 'ACTIVE',
        'vendor': 'Floorseal',
        'productType': item['type'],
        'metafields': [{'namespace': 'custom', 'key': key, 'type': kind, 'value': value}
                       for key, (kind, value) in fields.items()],
    }
    if item['seo_description']:
        product['seo'] = {'description': item['seo_description']}
    named = [size for size in item['sizes'] if size['name']]
    if named:
        product['productOptions'] = [{'name': 'Size', 'values': [{'name': size['name']} for size in named]}]

    created = graphql('''
        mutation($product: ProductCreateInput!, $media: [CreateMediaInput!]) {
          productCreate(product: $product, media: $media) {
            product { id handle variants(first: 1) { nodes { id } } }
            userErrors { field message }
          }
        }''', {'product': product, 'media': media})['productCreate']
    if created['userErrors']:
        sys.exit('productCreate failed: ' + json.dumps(created['userErrors'], indent=2))
    product_id = created['product']['id']
    print('Created /products/%s' % created['product']['handle'])

    coverage = adapted.get('size_coverage') or {}
    packshot_media = {}
    if plan:
        nodes = [node for node in wait_for_media(product_id) if node['mediaContentType'] == 'IMAGE']
        packshot_media = {sku: node['id'] for (_, _, sku), node in zip(plan, nodes) if sku and node['status'] == 'READY'}
    rows = []
    for size in item['sizes']:
        row = {'price': size['price'] or '0.00', 'inventoryItem': {'tracked': False}}
        if size['name']:
            row['optionValues'] = [{'optionName': 'Size', 'name': size['name']}]
        if size['sku']:
            row['inventoryItem']['sku'] = 'TEST-' + size['sku']
        if size['weight_kg']:
            row['inventoryItem']['measurement'] = {'weight': {'value': float(size['weight_kg']), 'unit': 'KILOGRAMS'}}
        if size['barcode']:
            row['barcode'] = size['barcode']
        if packshot_media.get(size['sku']):
            row['mediaId'] = packshot_media[size['sku']]
        if coverage.get(size['name']):
            row['metafields'] = [{'namespace': 'custom', 'key': 'coverage', 'type': 'single_line_text_field',
                                  'value': coverage[size['name']]}]
        rows.append(row)
    if named:
        result = graphql('''
            mutation($id: ID!, $variants: [ProductVariantsBulkInput!]!) {
              productVariantsBulkCreate(productId: $id, variants: $variants, strategy: REMOVE_STANDALONE_VARIANT) {
                productVariants { title price }
                userErrors { field message }
              }
            }''', {'id': product_id, 'variants': rows})['productVariantsBulkCreate']
    else:
        rows[0]['id'] = created['product']['variants']['nodes'][0]['id']
        result = graphql('''
            mutation($id: ID!, $variants: [ProductVariantsBulkInput!]!) {
              productVariantsBulkUpdate(productId: $id, variants: $variants) {
                productVariants { title price }
                userErrors { field message }
              }
            }''', {'id': product_id, 'variants': rows})['productVariantsBulkUpdate']
    if result['userErrors']:
        sys.exit('Sizes failed: ' + json.dumps(result['userErrors'], indent=2))
    for variant in result['productVariants']:
        print('  size: %-14s £%s' % (variant['title'], variant['price']))
    print('Published to the Online Store.' if publish([product_id]) else 'Not published: see above.')


def main():
    if '--apply' in sys.argv or '--delete' in sys.argv:
        only = argument('--only')
        if not only:
            sys.exit('--apply and --delete work on one product for now: add --only "<title>".')
        site = load(argument('--export') or DEFAULT)
        post = site.product(only)
        if not post:
            sys.exit('No product called "%s" in the export.' % only)
        item = map_product(site, post, surface_rows())
        if '--delete' in sys.argv:
            from shopify_admin import graphql
            for node in test_copy(item):
                errors = graphql('mutation($id: ID!) { productDelete(input: {id: $id}) { userErrors { message } } }',
                                 {'id': node['id']})['productDelete']['userErrors']
                print('Deleted %s' % node['title'] if not errors else 'FAILED: %s' % errors)
            return
        show(item)
        if argument('--images'):
            show_image_plan(item, image_plan(item, argument('--images')))
        print()
        apply_test(item, argument('--images'))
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
