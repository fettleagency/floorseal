#!/usr/bin/env python3
"""
Fills a surface collection's text from the sanitised WordPress export, plus the fields WordPress
never had, which were drafted in docs/surfaces/<handle>.json for Floorseal to approve.

    python3 tools/import_surfaces.py                    every surface: summary on screen
    python3 tools/import_surfaces.py --only "<surface>" one surface in full
    python3 tools/import_surfaces.py --import           fill every surface that has no text yet
    python3 tools/import_surfaces.py --import --dry-run read the store, say what would be written

It only fills a surface that has none of its own text. A surface with a description, or with any
of the fields below, is never changed: the export of 8 December 2026 was the last, and from
14 December 2026 the store holds the correct content, edited in the Shopify admin (Charlie's
decision, as for products in tools/import_products.py). Such a surface is reported as kept, and
--dry-run lists where it differs from the export, for information only. Nothing is cleared: an
empty field on a kept surface may have been emptied on purpose (a short name, for example).

The 37 surfaces are the list in tools/surfaces.py (changed on 15 December 2026). The six added
then have no WordPress text and no draft, so the import has nothing for them.

Copied from WordPress (each surface's product tag; the tag is in SOURCE below), text unchanged,
links rewritten by tools/links.py:
  the tag's intro text (before the first heading)   -> the collection description
  the tag's three bullets                           -> Surface: hero points
  the "Looking for ... cleaning products?" section  -> Surface: more about (left column)
  the "... seal ..." section                        -> Surface: more about (right column)
  any other section                                 -> the right column if the tag has no seal
                                                       section (the last one), otherwise added to
                                                       the left column, so nothing is dropped
  the tag's "Related Blogs" guides                  -> custom.problems (kept, but no page shows it
                                                       since 10 December 2026: "Common problems"
                                                       is the same fixed tiles on every surface)

Drafted (docs/surfaces/<handle>.json, {"value": ..., "from": ...}):
  short_name, clean_text, seal_text on every surface; and, for a surface WordPress has no tag
  text for, description and hero_points. A copied value always wins over a drafted one.

Left alone: the photo and the hero colours (design), and any field not listed above.
A sub-surface with an empty field shows its group's (see the surface sections).
"""

import html
import json
import os
import re
import sys

import wp_data
from links import Links
from richtext import document, from_html, heading, plain, to_html
from shopify_admin import graphql
from surfaces import GROUPS, handle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAFTS = os.path.join(ROOT, 'docs', 'surfaces')
BLOG_HANDLE = 'guides'

# surface -> WordPress product tag slug (the rules sheet, docs/surface-mapping-rules.csv; the patio
# tag page is the Patio & paving group). Surfaces not listed have no tag text. The names are
# today's (tools/surfaces.py). Porcelain & ceramic tile is the old Indoor porcelain, which Ceramic
# was merged into, so it keeps the porcelain tag; the ceramic tag is no longer used.
SOURCE = {
    'Patio & paving': 'patio',
    'Sandstone': 'sandstone', 'Limestone paving': 'limestone', 'Black limestone': 'black-limestone',
    'Slate paving': 'slate', 'Yorkstone & flagstone': 'yorkstone', 'Granite paving': 'granite',
    'Exterior porcelain': 'porcelain',
    'Block paving': 'block-paving', 'Tarmac': 'tarmac', 'Concrete': 'concrete',
    'Natural stone floors': 'natural-stone', 'Travertine tile': 'travertine', 'Limestone tile': 'limestone',
    'Slate tile': 'slate', 'Victorian tile': 'victorian-tile', 'Quarry tile': 'quarry-tile',
    'Terracotta': 'terracotta', 'Marble': 'marble', 'Terrazzo': 'terrazzo',
    'Vinyl': 'vinyl', 'Porcelain & ceramic tile': 'porcelain',
    'Exterior brick': 'brick', 'Interior brick': 'brick', 'Render & masonry': 'render-and-masonry',
    'Roofs': 'roofs', 'Wood': 'wood',
}

# The drafts were written on 9 December 2026, before the surfaces were renamed, and stay as they
# were written: a renamed surface's draft is the file under its old name (the renames are in
# tools/restructure_surfaces.py). docs/surfaces/ceramic.json is the merged-away Ceramic's.
DRAFTED_AS = {
    'Sandstone': 'Indian sandstone', 'Granite paving': 'Granite pavers',
    'Exterior porcelain': 'Outdoor porcelain', 'Travertine tile': 'Travertine tiles',
    'Limestone tile': 'Limestone tiles', 'Slate tile': 'Slate tiles', 'Victorian tile': 'Victorian tiles',
    'Quarry tile': 'Quarry tiles', 'Porcelain & ceramic tile': 'Indoor porcelain',
    'Interior brick': 'Interior exposed brick', 'Wood': 'Wood & decking',
}

# Said for a surface that already has text in the store, which the import does not change
KEPT = ('Surfaces marked KEPT have text in the store, so they are left as they are: from 14 December 2026 '
        'the store holds the correct content and the import only fills a surface that has none.')

FIELDS = [  # (key, type) written by this import
    ('short_name', 'single_line_text_field'),
    ('hero_points', 'list.single_line_text_field'),
    ('clean_text', 'multi_line_text_field'),
    ('seal_text', 'multi_line_text_field'),
    ('problems', 'list.article_reference'),
    ('more_about_cleaning', 'rich_text_field'),
    ('more_about_sealing', 'rich_text_field'),
]


def read_tags(path=wp_data.DEFAULT):
    """{product tag slug: {'description', 'meta'}} straight from the export's term tables."""
    import sanitise_wp_dump as dump
    columns, terms, taxonomy, meta = {}, {}, {}, []

    def text(raw):
        value = dump.value(raw)
        if isinstance(value, str):
            try:
                return value.encode('latin-1').decode('utf-8')
            except (UnicodeEncodeError, UnicodeDecodeError):
                return value
        return value

    with dump.open_text(path, 'r') as source:
        for kind, table, statement in dump.statements(source):
            if kind == 'create':
                columns[table] = dump.create_columns(statement)
            elif kind == 'insert' and table.endswith(('_terms', '_term_taxonomy', '_termmeta')):
                _, names, rows = dump.insert_parts(statement)
                for row in rows:
                    record = {n: text(v) for n, v in zip(names or columns[table], row)}
                    if table.endswith('_terms'):
                        terms[str(record['term_id'])] = record
                    elif table.endswith('_term_taxonomy'):
                        taxonomy[str(record['term_id'])] = record
                    else:
                        meta.append(record)
    tags = {}
    for term_id, row in taxonomy.items():
        if row['taxonomy'] == 'product_tag' and term_id in terms:
            tags[terms[term_id]['slug']] = {'description': row['description'] or '', 'meta': {}, 'id': term_id}
    by_id = {tag['id']: tag for tag in tags.values()}
    for row in meta:
        tag = by_id.get(str(row['term_id']))
        if tag:
            tag['meta'][row['meta_key']] = row['meta_value']
    return tags


def bullets(description):
    return [html.unescape(re.sub(r'<[^>]+>', '', item)).strip()
            for item in re.findall(r'<(?:li|div)[^>]*>(.*?)</(?:li|div)>', description or '', re.S)
            if re.sub(r'<[^>]+>', '', item).strip()]


def related_guides(site, shortcode):
    """Slugs of the posts an Elementor "Related Blogs" template lists, in its order."""
    found = re.search(r'id="(\d+)"', shortcode or '')
    if not found:
        return []
    data = site.meta.get(found.group(1), {}).get('_elementor_data') or ''
    ids = re.findall(r'"repeater_specific_posts":\s*"(\d+)"', data.replace('\\"', '"'))
    return [site.posts[i]['post_name'] for i in ids if i in site.posts]


def column(title, body, links, where):
    return [heading(title, 3)] + from_html(links.rewrite(body, where=where), min_level=4, line_breaks=True)


def read_draft(name):
    path = os.path.join(DRAFTS, handle(DRAFTED_AS.get(name, name)) + '.json')
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as source:
        return {key: entry['value'] for key, entry in json.load(source).items() if isinstance(entry, dict)}


def map_surface(name, group, tags, site, links):
    item = {'name': name, 'handle': handle(name), 'group': group, 'source': SOURCE.get(name),
            'description': '', 'hero_points': [], 'cleaning': [], 'sealing': [], 'problems': [],
            'drafted': []}
    tag = tags.get(item['source']) if item['source'] else None
    if tag:
        item['hero_points'] = bullets(tag['description'])
        text = tag['meta'].get('tag_extras_tag_descriptive_text') or ''
        cleaning = sealing = None
        extra = []
        for title, body in wp_data.split_sections(text):
            if title is None:
                if plain(body).strip():
                    item['description'] = to_html(from_html(links.rewrite(body, where=name), line_breaks=True))
            elif not title:
                continue  # an empty heading in the source
            elif cleaning is None and re.search(r'clean', title, re.I):
                cleaning = (title, body)
            elif sealing is None and re.search(r'seal', title, re.I):
                sealing = (title, body)
            else:
                extra.append((title, body))
        if cleaning:
            item['cleaning'] = column(*cleaning, links, name)
        if sealing:
            item['sealing'] = column(*sealing, links, name)
        if extra and not sealing:
            item['sealing'] = column(*extra.pop(), links, name)  # the last one takes the empty right column
        for title, body in extra:
            item['cleaning'] += column(title, body, links, name)
        item['problems'] = related_guides(site, tag['meta'].get('tag_extras_tag_related_blogs'))
    draft = read_draft(name)
    for key in ('description', 'hero_points'):
        if not item[key] and draft.get(key):
            item[key] = draft[key] if key == 'hero_points' else to_html(from_html(draft[key]))
            item['drafted'].append(key)
    for key in ('short_name', 'clean_text', 'seal_text'):
        item[key] = draft.get(key, '')
        if item[key]:
            item['drafted'].append(key)
    return item


def all_surfaces(export=wp_data.DEFAULT):
    site = wp_data.load(export)
    tags = read_tags(export)
    links = Links(site)
    items = [map_surface(name, group if name != group else None, tags, site, links)
             for group, children in GROUPS for name in [group] + children]
    return items, links


def show(item, full=False):
    words = lambda blocks: len(plain(to_html(blocks)).split())  # noqa: E731
    print('%-26s %-18s desc %3dw  points %d  left %3dw  right %3dw  guides %d  drafted: %s' % (
        item['name'], item['source'] or '-', len(plain(item['description']).split()), len(item['hero_points']),
        words(item['cleaning']), words(item['sealing']), len(item['problems']), ', '.join(item['drafted']) or '-'))
    if full:
        print('\nshort name: %s\n\ndescription:\n%s\n\npoints:' % (item['short_name'], item['description']))
        for point in item['hero_points']:
            print('  - ' + point)
        print('\nclean text: %s\nseal text: %s\n' % (item['clean_text'], item['seal_text']))
        print('more about (left):\n%s\n\nmore about (right):\n%s\n' % (to_html(item['cleaning']), to_html(item['sealing'])))
        print('common problems: %s' % ', '.join(item['problems']))


COLLECTION = '''query($h: String!) { collectionByHandle(handle: $h) { id descriptionHtml
  metafields(first: 30, namespace: "custom") { nodes { id key value } } } }'''
ARTICLES = '''query($c: String) { articles(first: 250, after: $c) { pageInfo { hasNextPage endCursor }
  nodes { id handle blog { handle } } } }'''
UPDATE = '''mutation($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { id } userErrors { field message } } }'''
SET = '''mutation($fields: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $fields) {
  metafields { id } userErrors { field message } } }'''

def article_ids():
    found, cursor = {}, None
    while True:
        page = graphql(ARTICLES, {'c': cursor})['articles']
        found.update({n['handle']: n['id'] for n in page['nodes'] if n['blog']['handle'] == BLOG_HANDLE})
        if not page['pageInfo']['hasNextPage']:
            return found
        cursor = page['pageInfo']['endCursor']


def values_for(item, articles):
    missing = [slug for slug in item['problems'] if slug not in articles]
    if missing:
        print('  %s: guides not in the store, left out: %s' % (item['name'], ', '.join(missing)))
    problems = [articles[slug] for slug in item['problems'] if slug in articles][:4]
    return {
        'short_name': item['short_name'],
        'hero_points': json.dumps(item['hero_points'][:3], ensure_ascii=False) if item['hero_points'] else '',
        'clean_text': item['clean_text'],
        'seal_text': item['seal_text'],
        'problems': json.dumps(problems) if problems else '',
        'more_about_cleaning': document(item['cleaning']) if item['cleaning'] else '',
        'more_about_sealing': document(item['sealing']) if item['sealing'] else '',
    }


def same(a, b):
    """The same value: Shopify spaces a list's or a rich text's JSON its own way."""
    try:
        return json.loads(a) == json.loads(b)
    except (TypeError, ValueError):
        return a == b


def write(item, articles, dry_run):
    """Fills a surface that has no text of its own. One that has any (a description, or any of
    FIELDS) is kept as it is, and only compared with the export on a dry run. Nothing is cleared."""
    found = graphql(COLLECTION, {'h': item['handle']})['collectionByHandle']
    if not found:
        print('  MISSING  %s: no collection. Run tools/setup_collections.py first.' % item['name'])
        return False
    have = {n['key']: n['value'] for n in found['metafields']['nodes'] if n['value']}
    description = (found['descriptionHtml'] or '').strip()
    values = values_for(item, articles)
    values['description'] = item['description']
    have_text = {key: have[key] for key, _ in FIELDS if key in have}
    if description:
        have_text['description'] = description
    if have_text:
        print('  KEPT     %s' % item['name'])
        if dry_run:
            noted = False
            keys = ['description'] + [key for key, _ in FIELDS]
            for label, test in (
                    ('differs from the export', lambda k: k in have_text and values[k] and not same(have_text[k], values[k])),
                    ('only in the store', lambda k: k in have_text and not values[k]),
                    ('empty in the store', lambda k: k not in have_text and values[k])):
                listed = [key for key in keys if test(key)]
                if listed:
                    noted = print('             %s: %s' % (label, ', '.join(listed))) or True
            if not noted:
                print('             the same as the export')
        return True
    to_set = [{'ownerId': found['id'], 'namespace': 'custom', 'key': key, 'type': kind, 'value': values[key]}
              for key, kind in FIELDS if values[key]]
    if not to_set and not item['description']:
        print('  NOTHING  %s: no text in the store, and none in the export or the drafts' % item['name'])
        return True
    summary = '%s: %d field%s%s' % (item['name'], len(to_set), '' if len(to_set) == 1 else 's',
                                    ', description' if item['description'] else '')
    if dry_run:
        print('  would fill ' + summary)
        return True
    errors = []
    if item['description']:
        errors += graphql(UPDATE, {'input': {'id': found['id'], 'descriptionHtml': item['description']}})[
            'collectionUpdate']['userErrors']
    if to_set:
        errors += graphql(SET, {'fields': to_set})['metafieldsSet']['userErrors']
    print('  %-8s %s%s' % ('FAILED' if errors else 'filled', summary,
                           ': ' + '; '.join(e['message'] for e in errors) if errors else ''))
    return not errors


def main():
    args = sys.argv[1:]
    only = args[args.index('--only') + 1] if '--only' in args else None
    items, links = all_surfaces()
    if only:
        items = [i for i in items if only.lower() in (i['name'].lower(), i['handle'])]
        if not items:
            sys.exit('No surface "%s".' % only)
    if '--import' not in args:
        for item in items:
            show(item, full=bool(only))
        for where, old, why in links.problems:
            print('link  %s: %s (%s)' % (where, old, why))
        return
    articles = article_ids()
    print(KEPT)
    ok = all([write(item, articles, '--dry-run' in args) for item in items])
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
