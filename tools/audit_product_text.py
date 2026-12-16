#!/usr/bin/env python3
"""
Audits the text every live product would get on the new site: the same mapping as the product
import (tools/import_products.py), read field by field and checked for things to fix or confirm.
Read-only: it reads the export and never contacts the store.

    python3 tools/audit_product_text.py                    every product: summary on screen
    python3 tools/audit_product_text.py --only "Stone Pro" one product, every finding

It writes data/product-text-audit.csv (one row per finding: product, field, check, what was
found) and data/product-text-words.csv (words not in the dictionary, with where they appear).

The wording is Floorseal's, so nothing here changes it: findings are for review.

The checks
  wording       a word typed twice, a stray capital glued to a word ("SFloorseal"), double
                spaces, a space before punctuation, HTML left in the text, unbalanced brackets
  apostrophes   "patio's" and the like, where a plural may have been meant
  spelling      US spellings (color, mold...), and words in no dictionary (listed once, across
                all products, in product-text-words.csv)
  units         how the product writes square metres and litres, when it mixes forms
  old site      text that points at the old site: click here, links highlighted in blue, the
                tab or video below, the website address, prices, delivery promises, reviews
  other product another product's name in the product's own summary, key points or intro
                heading, or in an FAQ question: possibly copied from it
  figures       coverage (m² per litre) and dilution (1:n) figures that differ between fields of
                the same product
  shape         summary length, key points count and ending, intro heading ending in a full
                stop, FAQs that aren't questions or have no answer, a How to use that only
                points at the data sheet, a field written in capitals
"""

import collections
import csv
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import import_products as ip  # noqa: E402
from wp_data import DEFAULT, ROOT, load  # noqa: E402

REPORT = os.path.join(ROOT, 'data', 'product-text-audit.csv')
WORDS = os.path.join(ROOT, 'data', 'product-text-words.csv')
DICTIONARY = '/usr/share/dict/words'

# The fields in page order, with their names on the product page
FIELDS = [
    ('summary', 'Summary'),
    ('key_points', 'Key points'),
    ('after_key_points', 'After the key points'),
    ('intro_heading', 'Intro heading'),
    ('description', 'Intro text'),
    ('what_it_does', 'What it does'),
    ('where_to_use', 'Where to use it'),
    ('how_to_use', 'How to use'),
    ('faqs', 'FAQs'),
    ('coverage', 'Coverage'),
    ('seo_description', 'Search description'),
]
OWN_DESCRIPTION = {'summary', 'key_points', 'after_key_points', 'intro_heading', 'description', 'what_it_does', 'where_to_use'}

US_SPELLINGS = {'color': 'colour', 'colors': 'colours', 'colored': 'coloured', 'mold': 'mould', 'molds': 'moulds',
                'moldy': 'mouldy', 'gray': 'grey', 'center': 'centre', 'favorite': 'favourite', 'behavior': 'behaviour',
                'labor': 'labour', 'neighbor': 'neighbour', 'odor': 'odour', 'odors': 'odours', 'fiber': 'fibre',
                'liter': 'litre', 'liters': 'litres', 'meter': 'metre', 'meters': 'metres', 'aluminum': 'aluminium',
                'tire': 'tyre', 'tires': 'tyres', 'gage': 'gauge', 'catalog': 'catalogue', 'program': 'programme'}
# Nouns where "'s" is more likely a plural typed with an apostrophe than a possessive
PLURAL_NOUNS = {'patio', 'slab', 'tile', 'paver', 'driveway', 'surface', 'floor', 'stone', 'sealer', 'cleaner',
                'product', 'step', 'wall', 'roof', 'joint', 'mullion', 'headstone', 'brick', 'litre', 'area',
                'customer', 'deposit', 'stain', 'mark', 'sample', 'size', 'coat', 'hour', 'minute', 'day',
                'year', 'm2', 'paving', 'flag', 'flagstone', 'decking', 'panel', 'window', 'conservatory'}
OLD_SITE = [
    (r'\bclick (?:here|on)\b', 'click here'),
    (r'highlighted in blue|in blue\b', 'links highlighted in blue'),
    (r'\b(?:see|watch|view)(?: the| our)? video\b|video (?:below|above)', 'a video on the page'),
    (r'\b(?:below|above)\b(?! (?:\d|freezing|zero|0|5|10))', 'below / above'),
    (r'\btab\b', 'a tab'),
    (r'www\.|(?<![@.\w])floorseal\.co\.uk|\bour website\b|\bthis website\b|\bthis page\b', 'the website'),
    (r'£\s?\d', 'a price'),
    (r'free (?:uk )?delivery|next[- ]day|express delivery|dispatch(?:ed)? (?:same|within)', 'a delivery promise'),
    (r'trustpilot|amazon|5 star reviews|five star', 'reviews elsewhere'),
    (r'\bdownload\b', 'download'),
    (r'safety data sheet|\bSDS\b|\bMSDS\b', 'the safety data sheet (requested, not linked, on the new site)'),
    (r'\b(?:20[12]\d)\b', 'a year'),
    (r'\bnew(?:ly)? (?:improved|formula|product)\b|\bnow available\b', 'new or now'),
]


def blocks(kind, value):
    """The field as a list of (block type, text): paragraphs, headings, list items, lines."""
    if value in (None, ''):
        return []
    if kind == 'rich_text_field':
        found = []

        def words_of(node):
            return ''.join(child.get('value', '') if 'value' in child else words_of(child)
                           for child in node.get('children', []))

        def walk(node):
            for child in node.get('children', []):
                if child['type'] in ('paragraph', 'heading', 'list-item'):
                    found.append((child['type'], ' '.join(words_of(child).split())))
                else:
                    walk(child)
        walk(json.loads(value))
        return [(t, text) for t, text in found if text]
    if kind.startswith('list.'):
        return [('item', item) for item in json.loads(value)]
    return [('line', line.strip()) for line in str(value).split('\n') if line.strip()]


def html_blocks(value):
    text = re.sub(r'<(?:/p|br\s*/?|/h\d|/li)>', '\n', value or '', flags=re.I)
    text = html.unescape(re.sub(r'<[^>]+>', '', text))
    return [('line', ' '.join(line.split())) for line in text.split('\n') if line.strip()]


def product_fields(item):
    fields = {}
    for key, _ in FIELDS:
        if key == 'description':
            fields[key] = html_blocks(item['description'])
        elif key == 'seo_description':
            fields[key] = [('line', item['seo_description'])] if item.get('seo_description') else []
        elif key == 'faqs':
            # One entry per question in the store (tools/faq_entries.py); read here as the question
            # followed by its answer, which is how the checks below take them
            fields[key] = [found for question, answer in item['faqs']
                           for found in [('heading', ' '.join(question.split()))]
                           + blocks('rich_text_field', ip.document(answer))]
        elif key in item['fields']:
            kind, value = item['fields'][key]
            fields[key] = blocks(kind, value)
        else:
            fields[key] = []
    return fields


def excerpt(text, start, end, width=50):
    a, b = max(0, start - width), min(len(text), end + width)
    return ('…' if a else '') + text[a:b] + ('…' if b < len(text) else '')


class Audit:
    def __init__(self, site):
        self.site = site
        self.rows = []
        self.words = collections.defaultdict(list)   # unknown word -> [(product, field)]
        self.dictionary = self._dictionary()
        live = [p for p in site.of_type('product') if p['post_status'] == 'publish']
        self.titles = {html.unescape(p['post_title']): p for p in live}

    def _dictionary(self):
        words = set()
        if os.path.exists(DICTIONARY):
            with open(DICTIONARY, encoding='utf-8') as handle:
                words = {line.strip().lower() for line in handle}
        # British spellings and the trade's own words the US dictionary lacks
        words |= {'colour', 'colours', 'coloured', 'mould', 'moulds', 'mouldy', 'grey', 'centre', 'litre', 'litres',
                  'metre', 'metres', 'aluminium', 'tyre', 'tyres', 'odour', 'odours', 'fibre', 'favour', 'behaviour',
                  'neighbour', 'catalogue', 'programme', 'whilst', 'sealer', 'sealers', 'pavers', 'paver', 'grout',
                  'efflorescence', 'travertine', 'terrazzo', 'terracotta', 'porcelain', 'yorkstone', 'flagstone',
                  'flagstones', 'microfibre', 'upvc', 'pvc', 'ppe', 'tds', 'sds', 'diy', 'uv', 'ph', 'eco', 'algae',
                  'lichen', 'lichens', 'mullion', 'mullions', 'headstone', 'headstones', 'gravestone', 'gravestones',
                  'floorseal', 'resin', 'decking', 'tarmac', 'impregnating', 'oleophobic', 'hydrophobic', 'recoat',
                  'unsealed', 'resealing', 'reapply', 'reapplication', 'pre', 'non', 'ml', 'ltr', 'ltrs', 'kg', 'mm',
                  'm2', 'm²', 'sqm', 'antislip', 'organisation', 'realise', 'recognise', 'minimise', 'maximise',
                  'optimise', 'neutralise', 'neutralises', 'neutralising', 'stabilise', 'stabilising', 'stabilises',
                  'saturate', 'enquiry', 'enquiries', 'tiled', 'tiling', 'hoovering', 'hoover', 'jetwash', 'sandstone',
                  'limestone', 'patios', 'grouting', 'degreaser', 'caravan', 'motorhome', 'motorhomes', 'caravans'}
        return words

    def add(self, product, field, check, found):
        self.rows.append({'product': product, 'field': field, 'check': check, 'found': found})

    # ----- checks -----
    def audit(self, item):
        product, fields = item['title'], product_fields(item)
        figures = collections.defaultdict(set)
        names = dict(FIELDS)
        for key, items in fields.items():
            field = names[key]
            for kind, text in items:
                self.wording(product, field, text)
                self.spelling(product, field, text)
                self.old_site(product, field, text, key)
                if key in ('summary', 'key_points', 'intro_heading') or (key == 'faqs' and kind == 'heading'):
                    self.other_product(product, field, text)
                for match in re.finditer(r'(\d+(?:\.\d+)?(?:\s*(?:-|–|to)\s*\d+(?:\.\d+)?)?)\s*(?:m2|m²|sqm|square met(?:re|er)s?)'
                                         r'\s*(?:per|/|a|each)\s*(?:litre|ltr|l)\b', text, flags=re.I):
                    figures['coverage'].add((re.sub(r'\s*(?:-|–|to)\s*', '–', match.group(1)), field))
                for match in re.finditer(r'\b1\s*:\s*(\d+)\b', text):
                    figures['dilution'].add((match.group(1), field))
            self.units(product, field, ' '.join(text for _, text in items))
        self.shape(product, fields)
        for what, found in figures.items():
            fields_of = collections.defaultdict(set)
            for value, field in found:
                fields_of[value].add(field)
            agreed = [value for value, where in fields_of.items() if len(where) > 1]
            for value, where in fields_of.items():
                if len(where) == 1 and agreed:
                    unit = ' m² per litre' if what == 'coverage' else ''
                    prefix = '' if what == 'coverage' else '1:'
                    self.add(product, next(iter(where)), 'figures: a %s only this field gives' % what,
                             '%s%s%s here; %s elsewhere' % (prefix, value, unit,
                                                            ', '.join('%s%s (%s)' % (prefix, v, ', '.join(sorted(fields_of[v])))
                                                                      for v in agreed)))

    def wording(self, product, field, text):
        for match in re.finditer(r'\b(\w+)\s+\1\b', text, flags=re.I):
            if match.group(1).lower() not in ('that', 'had', 'is', 'very', 'bye'):
                self.add(product, field, 'wording: a word typed twice', excerpt(text, match.start(), match.end()))
        for match in re.finditer(r'\b([A-Z])([A-Z][a-z]{3,})\b', text):
            self.add(product, field, 'wording: a stray capital', excerpt(text, match.start(), match.end()))
        for match in re.finditer(r'\S {2,}\S', text):
            self.add(product, field, 'wording: double space', excerpt(text, match.start(), match.end()))
        for match in re.finditer(r'\w \s*[,.;:!?](?!\d)', text):
            if not re.match(r'\w \.\.\.', text[match.start():]):
                self.add(product, field, 'wording: a space before punctuation', excerpt(text, match.start(), match.end()))
        if re.search(r'</?\w+[^>]*>|&(?:nbsp|amp|#\d+);', text):
            self.add(product, field, 'wording: HTML left in the text', excerpt(text, 0, 0, 80))
        for opening, closing in ('()', '[]'):
            if text.count(opening) != text.count(closing):
                self.add(product, field, 'wording: unbalanced brackets', excerpt(text, 0, 0, 80))
        for match in re.finditer(r"\b(\w+)'s\b", text):
            if match.group(1).lower() in PLURAL_NOUNS:
                self.add(product, field, "apostrophes: plural or possessive?", excerpt(text, match.start(), match.end()))

    def spelling(self, product, field, text):
        # Leave out email addresses and the endings of 2nd, 3rd, 21st
        text = re.sub(r'\S+@\S+', ' ', text)
        text = re.sub(r'(?<=\d)(?:st|nd|rd|th)\b', ' ', text)
        for word in re.findall(r"[A-Za-z][A-Za-z'’-]*[A-Za-z]|[A-Za-z]", text):
            lower = word.lower().replace('’', "'")
            if lower in US_SPELLINGS:
                self.add(product, field, 'spelling: US spelling', '%s (British: %s)' % (word, US_SPELLINGS[lower]))
                continue
            parts = [part for part in re.split(r"[-']", lower) if part and part != 's']
            if any(part not in self.dictionary and not self._known_form(part) for part in parts):
                if word[0].isupper() and lower not in self.dictionary and any(word in title for title in self.titles):
                    continue  # part of a product name
                self.words[lower].append((product, field))

    def _known_form(self, word):
        for ending, base in (('s', ''), ('es', ''), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e'), ('ly', ''),
                             ('er', ''), ('ers', ''), ('ies', 'y'), ('ied', 'y')):
            if word.endswith(ending) and word[:-len(ending)] + base in self.dictionary:
                return True
        return word.isdigit()

    def units(self, product, field, text):
        area = set()
        for form in re.findall(r'\d\s*(m2|m²|sqm|sq\.? ?m|square met(?:re|er)s?)', text, flags=re.I):
            area.add(form.lower().replace(' ', ''))
        volume = set()
        for form in re.findall(r'\d\s*(ltrs?|litres?|liters?|l)\b', text, flags=re.I):
            volume.add(form.lower().rstrip('s') if form.lower() != 'l' else 'l')
        if len(area) > 1:
            self.add(product, field, 'units: square metres written several ways', ', '.join(sorted(area)))
        if len(volume) > 1:
            self.add(product, field, 'units: litres written several ways', ', '.join(sorted(volume)))

    def old_site(self, product, field, text, key):
        for pattern, label in OLD_SITE:
            if label == 'below / above' and re.search(r'\bsizes?\b', text, flags=re.I):
                continue  # the size picker: still below the points on the new page
            for match in re.finditer(pattern, text, flags=re.I):
                self.add(product, field, 'old site: %s' % label, excerpt(text, match.start(), match.end()))
                break

    def other_product(self, product, field, text):
        longer = [t for t in self.titles if re.search(r'\b%s\b' % re.escape(t), text, flags=re.I)]
        for title in self.titles:
            if title == product or len(title) < 8 or title in product:
                continue
            if any(title != other and title.lower() in other.lower() for other in longer):
                continue  # only part of a longer product name
            if re.search(r'\b%s\b' % re.escape(title), text, flags=re.I):
                start = text.lower().index(title.lower())
                self.add(product, field, 'other product: names %s' % title, excerpt(text, start, start + len(title)))

    def shape(self, product, fields):
        summary = ' '.join(text for _, text in fields['summary'])
        if not summary:
            self.add(product, 'Summary', 'shape: empty', '')
        elif len(summary) > 450:
            self.add(product, 'Summary', 'shape: long (%d characters)' % len(summary), summary[:80] + '…')
        elif len(summary) < 60:
            self.add(product, 'Summary', 'shape: short (%d characters)' % len(summary), summary)
        points = [text for _, text in fields['key_points']]
        if len(points) > 8:
            self.add(product, 'Key points', 'shape: more points than the design\'s 8', '%d points' % len(points))
        if points:
            stops = {p.rstrip().endswith('.') for p in points}
            if len(stops) > 1:
                self.add(product, 'Key points', 'shape: some points end in a full stop, some don\'t', '')
            for p in points:
                if len(p) > 120:
                    self.add(product, 'Key points', 'shape: a long point (%d characters)' % len(p), p[:80] + '…')
        for _, text in fields['intro_heading']:
            if text.endswith('.'):
                self.add(product, 'Intro heading', 'shape: ends in a full stop', text)
        faq = fields['faqs']
        for index, (kind, text) in enumerate(faq):
            if kind == 'heading':
                if not text.rstrip().endswith('?'):
                    self.add(product, 'FAQs', 'shape: a question without a question mark', text)
                if index + 1 >= len(faq) or faq[index + 1][0] == 'heading':
                    self.add(product, 'FAQs', 'shape: a question with no answer', text)
        questions = [text.lower().strip(' ?') for kind, text in faq if kind == 'heading']
        for question, count in collections.Counter(questions).items():
            if count > 1:
                self.add(product, 'FAQs', 'shape: a question asked %d times' % count, question)
        how = ' '.join(text for _, text in fields['how_to_use'])
        if how and len(how) < 200 and re.search(r'data sheet|TDS', how, flags=re.I):
            self.add(product, 'How to use', 'shape: only points at the data sheet', how)
        for key, label in FIELDS:
            for _, text in fields[key]:
                letters = [c for c in text if c.isalpha()]
                if len(letters) > 12 and sum(c.isupper() for c in letters) / len(letters) > 0.6:
                    self.add(product, label, 'shape: written in capitals', text[:80])


def write(audit):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, ['product', 'field', 'check', 'found'])
        writer.writeheader()
        writer.writerows(audit.rows)
    with open(WORDS, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['word', 'times', 'products'])
        for word, where in sorted(audit.words.items(), key=lambda pair: (-len(pair[1]), pair[0])):
            writer.writerow([word, len(where), '; '.join(sorted({p for p, _ in where}))])


def argument(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv and sys.argv.index(flag) + 1 < len(sys.argv) else None


def main():
    site = load(argument('--export') or DEFAULT)
    surfaces = ip.surface_rows()
    posts = [p for p in site.of_type('product') if p['post_status'] == 'publish']
    if argument('--only'):
        wanted = argument('--only').lower()
        posts = [p for p in posts if html.unescape(p['post_title']).lower() == wanted or p['post_name'] == wanted]
        if not posts:
            sys.exit('No live product called "%s".' % argument('--only'))
    audit = Audit(site)
    for post in sorted(posts, key=lambda p: html.unescape(p['post_title'])):
        audit.audit(ip.map_product(site, post, surfaces))
    write(audit)

    if argument('--only'):
        for row in audit.rows:
            print('%-16s %-48s %s' % (row['field'], row['check'], row['found']))
        return
    checks = collections.Counter(row['check'].split(':')[0] for row in audit.rows)
    detail = collections.Counter(row['check'] for row in audit.rows)
    products = collections.defaultdict(set)
    for row in audit.rows:
        products[row['check']].add(row['product'])
    print('%d products, %d findings\n' % (len(posts), len(audit.rows)))
    for group, count in checks.most_common():
        print('%-14s %d' % (group, count))
        for check, n in detail.most_common():
            if check.split(':')[0] == group:
                print('    %-62s %3d in %d products' % (check.split(':', 1)[1].strip(), n, len(products[check])))
    rare = [w for w, where in audit.words.items() if len(where) <= 2]
    print('\nWords in no dictionary: %d (%d seen once or twice, the likeliest typos)' % (len(audit.words), len(rare)))
    print('Report: data/product-text-audit.csv; words: data/product-text-words.csv')


if __name__ == '__main__':
    main()
