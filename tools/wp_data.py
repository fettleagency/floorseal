#!/usr/bin/env python3
"""
Reads the sanitised WordPress / WooCommerce dump (data/floorseal-clean.sql) into memory.

    from wp_data import load
    site = load()
    product = site.product('Black Spot Remover Plus')
    site.meta[product['ID']]['directions_for_use']

Only ever point this at the sanitised dump made by tools/sanitise_wp_dump.py.
"""

import collections
import html
import os
import re

import sanitise_wp_dump as dump

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = os.path.join(ROOT, 'data', 'floorseal-clean.sql')


class Site:
    def __init__(self, tables):
        def table(suffix):
            for name, rows in tables.items():
                if name.endswith(suffix):
                    return rows
            return []

        self.posts = {row['ID']: row for row in table('_posts')}
        self.meta = collections.defaultdict(dict)
        self.old_slugs = {}  # a slug a post had before, which WordPress still redirects -> post ID
        for row in table('_postmeta'):
            self.meta[row['post_id']][row['meta_key']] = row['meta_value']
            if row['meta_key'] == '_wp_old_slug' and row['meta_value']:
                self.old_slugs[row['meta_value']] = row['post_id']
        self.terms = {row['term_id']: row for row in table('_terms')}
        self.taxonomy = {row['term_taxonomy_id']: row for row in table('_term_taxonomy')}
        self.relationships = collections.defaultdict(list)
        for row in table('_term_relationships'):
            self.relationships[row['object_id']].append(row['term_taxonomy_id'])

    def of_type(self, post_type):
        return [post for post in self.posts.values() if post['post_type'] == post_type]

    def product(self, title):
        for post in self.of_type('product'):
            if post['post_title'] == title:
                return post
        raise KeyError('No product called %r in the dump' % title)

    def variations(self, product_id):
        rows = [p for p in self.of_type('product_variation') if p['post_parent'] == product_id]
        return sorted(rows, key=lambda p: int(p['menu_order'] or 0))

    def term_names(self, post_id, taxonomy):
        names = []
        for term_taxonomy_id in self.relationships[post_id]:
            row = self.taxonomy.get(term_taxonomy_id)
            if row and row['taxonomy'] == taxonomy:
                names.append(html.unescape(self.terms[row['term_id']]['name']))
        return sorted(names)

    def faqs(self, product_id):
        """The product's FAQ repeater as a list of (question, answer HTML)."""
        meta = self.meta[product_id]
        count = int(meta.get('faqs') or 0)
        pairs = [(meta.get('faqs_%d_faq_question' % i) or '', meta.get('faqs_%d_faq_answer' % i) or '')
                 for i in range(count)]
        return [(q.strip(), a) for q, a in pairs if q.strip()]


def load(path=DEFAULT):
    if not os.path.exists(path):
        raise SystemExit('%s not found. Make it with tools/sanitise_wp_dump.py first.' % path)
    columns, tables = {}, collections.defaultdict(list)
    with dump.open_text(path, 'r') as handle:
        for kind, table, text in dump.statements(handle):
            if kind == 'create':
                columns[table] = dump.create_columns(text)
            elif kind == 'insert':
                _, insert_columns, rows = dump.insert_parts(text)
                names = insert_columns or columns[table]
                for row in rows:
                    record = {}
                    for name, raw in zip(names, row):
                        value = dump.value(raw)
                        if isinstance(value, str):
                            # the dump is read byte for byte; turn it back into text
                            try:
                                value = value.encode('latin-1').decode('utf-8')
                            except (UnicodeEncodeError, UnicodeDecodeError):
                                pass
                        record[name] = value
                    tables[table].append(record)
    return Site(tables)


def split_sections(content):
    """Splits a product description at its headings: [(heading or None, body HTML), ...]."""
    parts = re.split(r'<h[1-6][^>]*>(.*?)</h[1-6]>', content or '', flags=re.S)
    sections = []
    if parts[0].strip():
        sections.append((None, parts[0]))
    for index in range(1, len(parts), 2):
        title = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', parts[index]))).strip()
        sections.append((title, parts[index + 1] if index + 1 < len(parts) else ''))
    return sections
