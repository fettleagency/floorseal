#!/usr/bin/env python3
"""
Checks tools/faq_entries.py, and how tools/import_products.py creates a product's FAQs, against
a made-up store held in memory. It never contacts the real store.

    python3 tools/test_faq_entries.py
"""

import contextlib
import io
import json
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class Store:
    """A stand-in for the Shopify admin: products, FAQ entries, and a log of every write."""

    def __init__(self):
        self.entries = {}      # id -> {'handle', 'question', 'answer'}
        self.products = {}     # handle -> {'id', 'title', 'metafields': {key: value}}
        self.writes = []       # (what, detail) in order
        self.fail = set()      # 'productCreate', or an entry name that the store refuses
        self.number = 0

    def new_id(self, kind):
        self.number += 1
        return 'gid://shopify/%s/%d' % (kind, self.number)

    def add_entry(self, handle, question='Q', answer=None):
        entry_id = self.new_id('Metaobject')
        self.entries[entry_id] = {'handle': handle, 'question': question, 'answer': answer}
        return entry_id

    def add_product(self, handle, title, entry_ids=()):
        product = {'id': self.new_id('Product'), 'title': title, 'metafields': {}}
        if entry_ids:
            product['metafields']['faq_entries'] = json.dumps(list(entry_ids))
        self.products[handle] = product
        return product

    def graphql(self, query, variables=None):
        v = variables or {}
        if 'metaobjectCreate' in query:
            given = v['metaobject']
            if given['handle'] in self.fail:
                return {'metaobjectCreate': {'metaobject': None, 'userErrors': [{'field': None, 'message': 'refused', 'code': 'X'}]}}
            fields = {f['key']: f['value'] for f in given['fields']}
            entry_id = self.add_entry(given['handle'], fields['question'], fields.get('answer'))
            self.writes.append(('entry', given['handle']))
            return {'metaobjectCreate': {'metaobject': {'id': entry_id, 'handle': given['handle']}, 'userErrors': []}}
        if 'metaobjectDelete' in query:
            self.writes.append(('delete entry', self.entries.pop(v['id'])['handle']))
            return {'metaobjectDelete': {'deletedId': v['id'], 'userErrors': []}}
        if 'metaobjects(type: "faq"' in query:
            return {'metaobjects': {'pageInfo': {'hasNextPage': False, 'endCursor': None},
                                    'nodes': [{'id': i, 'handle': e['handle']} for i, e in self.entries.items()]}}
        if 'productCreate' in query:
            if 'productCreate' in self.fail:
                return {'productCreate': {'product': None, 'userErrors': [{'field': None, 'message': 'refused'}]}}
            given = v['product']
            product = self.add_product(given['handle'], given['title'])
            product['metafields'] = {m['key']: m['value'] for m in given['metafields']}
            self.writes.append(('product', given['handle']))
            return {'productCreate': {'product': {'id': product['id'], 'variants': {'nodes': [{'id': self.new_id('Variant')}]}},
                                      'userErrors': []}}
        if 'productUpdate' in query:
            product = next(p for p in self.products.values() if p['id'] == v['product']['id'])
            product['metafields'].update({m['key']: m['value'] for m in v['product']['metafields']})
            self.writes.append(('update product', v['product']['id']))
            return {'productUpdate': {'product': {'id': product['id']}, 'userErrors': []}}
        if 'productDelete' in query:
            handle = next(h for h, p in self.products.items() if p['id'] == v['id'])
            del self.products[handle]
            self.writes.append(('delete product', handle))
            return {'productDelete': {'userErrors': []}}
        if 'metafieldsSet' in query:
            self.writes.append(('field', v['fields'][0]['key']))
            return {'metafieldsSet': {'metafields': [], 'userErrors': []}}
        if 'productVariantsBulk' in query:
            self.writes.append(('sizes', ''))
            return {name: {'userErrors': []} for name in ('productVariantsBulkCreate', 'productVariantsBulkUpdate')}
        if 'publishablePublish' in query:
            return {'publishablePublish': {'userErrors': []}}
        if 'publications(' in query:
            return {'publications': {'nodes': [{'id': 'gid://shopify/Publication/1', 'name': 'Online Store'}]}}
        if 'entries: metafield' in query:                  # faq_entries.ENTRIES
            product = next(p for p in self.products.values() if p['id'] == v['id'])
            ids = json.loads(product['metafields'].get('faq_entries', '[]'))
            nodes = [{'id': i, 'handle': self.entries[i]['handle'], 'question': {'value': self.entries[i]['question']},
                      'answer': {'value': self.entries[i]['answer']} if self.entries[i]['answer'] else None}
                     for i in ids if i in self.entries]
            return {'product': {'entries': {'references': {'nodes': nodes}} if ids else None}}
        if 'products(' in query:                           # a product, or products, by handle
            wanted = [part.split('handle:')[1].strip() for part in v['q'].split(' OR ')]
            nodes = []
            for handle in wanted:
                if handle in self.products:
                    p = self.products[handle]
                    nodes.append({'id': p['id'], 'handle': handle, 'title': p['title'], 'status': 'ACTIVE',
                                  'descriptionHtml': '', 'productType': 'Cleaners', 'seo': {'description': ''},
                                  'media': {'nodes': []}, 'variants': {'nodes': []}, 'metafield': None,
                                  'metafields': {'nodes': [{'key': k, 'type': 't', 'value': val, 'reference': None}
                                                           for k, val in p['metafields'].items()]}})
            return {'products': {'nodes': nodes}}
        if 'articles(' in query or 'blog' in query:
            return {'articles': {'nodes': []}, 'blogs': {'nodes': []}}
        raise AssertionError('The made-up store was asked something it does not know: %s' % query[:120])


def main():
    store = Store()
    fake = types.ModuleType('shopify_admin')
    fake.graphql = store.graphql
    fake.ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.modules['shopify_admin'] = fake          # before anything imports the real one

    import faq_entries
    import import_products as ip

    passed = []

    def check(condition, what):
        if not condition:
            sys.exit('FAILED: %s' % what)
        passed.append(what)

    def quiet(function, *args, **kwargs):
        """Runs it with its printing kept back. Returns (result or the SystemExit, what it printed)."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                result = function(*args, **kwargs)
            except SystemExit as stopped:
                result = stopped
        return result, out.getvalue()

    # ----- the export's questions and answers, as pairs -----
    pairs = faq_entries.pairs_from([
        ('Is it safe for pets & children?', '<p>Yes, <strong>when dry</strong>.</p><ul><li>One</li><li>Two</li></ul>'),
        ('A question\nover two lines?', 'First line\nSecond line'),
        ('   ', '<p>An answer with no question</p>'),
        ('A question with no answer?', ''),
    ])
    check([q for q, _ in pairs] == ['Is it safe for pets & children?', 'A question over two lines?', 'A question with no answer?'],
          'questions kept word for word; a line break becomes a space; an answer with no question is left out')
    check(pairs[0][1][0] == {'type': 'paragraph', 'children': [{'type': 'text', 'value': 'Yes, '},
                                                               {'type': 'text', 'value': 'when dry', 'bold': True},
                                                               {'type': 'text', 'value': '.'}]}
          and pairs[0][1][1]['type'] == 'list', 'an answer keeps its bold and its list')
    check(pairs[2][1] == [], 'a question with no answer has no answer blocks')
    rewritten = faq_entries.pairs_from([('Q?', '<a href="/old">here</a>')], rewrite=lambda html: html.replace('/old', '/new'))
    check(rewritten[0][1][0]['children'][0]['url'] == '/new', 'links are rewritten the way the caller asks')

    # ----- creating entries -----
    ids = faq_entries.create('made-up-cleaner', pairs)
    made = [store.entries[i] for i in ids]
    check([e['handle'] for e in made] == ['made-up-cleaner-faq-01', 'made-up-cleaner-faq-02', 'made-up-cleaner-faq-03'],
          'entries are named after the product, in order')
    check(json.loads(made[0]['answer']) == {'type': 'root', 'children': pairs[0][1]} and made[2]['answer'] is None,
          'the answer is stored as rich text; a question with no answer is stored without one')
    check(faq_entries.in_the_way('made-up-cleaner', 5) == ['made-up-cleaner-faq-01', 'made-up-cleaner-faq-02', 'made-up-cleaner-faq-03']
          and faq_entries.in_the_way('made-up-sealer', 5) == [], 'names already in the store are found, for that product only')
    check(json.loads(faq_entries.listed(ids)['value']) == ids and faq_entries.listed(ids)['type'] == 'list.metaobject_reference',
          'the product field lists the entries in order')

    store.fail = {'half-done-faq-03'}
    before = dict(store.entries)
    result, _ = quiet(faq_entries.create, 'half-done', pairs)
    check(isinstance(result, SystemExit) and store.entries == before,
          'if one entry is refused, the ones already made for that product are deleted again')
    store.fail = set()

    # ----- comparing with what a product lists -----
    product = store.add_product('made-up-cleaner', 'Made-up Cleaner', ids)
    now = faq_entries.entries_of(product['id'])
    check(faq_entries.same(now, pairs), 'entries read back from a product are the same as the pairs they were made from')
    check(not faq_entries.same(now, pairs[:2]) and not faq_entries.same(now, [pairs[1], pairs[0], pairs[2]]),
          'a missing question or a different order is not the same')
    store.entries[ids[0]]['question'] = 'Is it safe for pets and children?'
    check(not faq_entries.same(faq_entries.entries_of(product['id']), pairs), 'an entry edited in the admin is not the same')

    # ----- deleting a test product's entries -----
    by_hand = store.add_entry('made-up-cleaner-how-long-does-it-last')
    other = store.add_entry('made-up-cleaner-plus-faq-01')
    names, failed = faq_entries.delete_made_for('made-up-cleaner', dry_run=True)
    check(len(names) == 3 and all(i in store.entries for i in ids), 'a dry run lists the entries and deletes nothing')
    names, failed = faq_entries.delete_made_for('made-up-cleaner')
    check(not failed and not any(i in store.entries for i in ids) and by_hand in store.entries and other in store.entries,
          'only entries named <handle>-faq-NN go: one added by hand and another product\'s are left')

    # ----- the product import -----
    def item(handle, faqs):
        return {'title': handle.replace('-', ' ').title(), 'handle': handle, 'status': 'ACTIVE', 'type': 'Cleaners',
                'description': '<p>Text</p>', 'fields': {'summary': ('multi_line_text_field', 'A summary')}, 'faqs': faqs,
                'sizes': [{'name': '', 'price': '9.99', 'sku': 'X1', 'barcode': '', 'weight_kg': '', 'in_stock': True}],
                'images': [], 'video': '', 'technical_data_sheet': '', 'safety_data_sheet': '', 'seo_description': '',
                'user_guide': None, 'complete_job': [], 'notes': [], 'general': []}

    two = pairs[:2]
    store.writes.clear()
    result, printed = quiet(ip.write_product, item('new-sealer', two), dry_run=True)
    check(result is False and not store.writes and 'FAQs: 2 entries to create' in printed,
          'a dry run of a new product says its FAQ entries would be created, and writes nothing')

    result, printed = quiet(ip.write_product, item('new-sealer', two))
    listed = json.loads(store.products['new-sealer']['metafields']['faq_entries'])
    check(result is True and store.writes[:3] == [('entry', 'new-sealer-faq-01'), ('entry', 'new-sealer-faq-02'), ('product', 'new-sealer')],
          'a new product: its FAQ entries are made first, then the product')
    check([store.entries[i]['question'] for i in listed] == [q for q, _ in two]
          and 'faqs' not in store.products['new-sealer']['metafields'],
          'the new product lists its entries in order, and nothing is written to the old FAQs box')
    check(faq_entries.same(faq_entries.entries_of(store.products['new-sealer']['id']), two),
          'the new product\'s entries read back the same as the export')

    store.writes.clear()
    result, printed = quiet(ip.write_product, item('new-sealer', pairs))
    check(result is False and not store.writes and 'left as it is' in printed,
          'a real product already in the store is kept: nothing is written, its FAQs included')
    result, printed = quiet(ip.write_product, item('new-sealer', pairs), dry_run=True)
    check(not store.writes and 'not the same as the export' in printed and 'left as they are' in printed,
          'a dry run reports where a kept product\'s FAQs differ from the export, for information')
    result, printed = quiet(ip.write_product, item('new-sealer', two), dry_run=True)
    check('2 entries in the store, the same as the export' in printed, 'and says so when they are the same')

    result, printed = quiet(ip.write_product, item('no-faqs-mop', []))
    check(result is True and not any(what == 'entry' for what, _ in store.writes)
          and 'faq_entries' not in store.products['no-faqs-mop']['metafields'],
          'a product with no FAQs in the export is created with no entries and no FAQs field')

    store.fail = {'productCreate'}
    store.writes.clear()
    before = dict(store.entries)
    result, printed = quiet(ip.write_product, item('refused-cleaner', two))
    check(isinstance(result, SystemExit) and store.entries == before and 'refused-cleaner' not in store.products
          and 'deleted again' in printed, 'if the store refuses the product, the entries made for it are deleted again')
    store.fail = set()

    leftover = store.add_entry('come-back-cleaner-faq-02')
    store.writes.clear()
    result, printed = quiet(ip.write_product, item('come-back-cleaner', two))
    check(result is False and not store.writes and 'come-back-cleaner' not in store.products and 'NOT CREATED' in printed
          and leftover in store.entries,
          'entries left behind by a deleted product with the same handle stop the product being created, and are left alone')
    result, printed = quiet(ip.write_product, item('come-back-cleaner', two), dry_run=True)
    check('NOT CREATED' in printed and not store.writes, 'and a dry run says so too')

    # ----- the TEST copy -----
    store.writes.clear()
    result, printed = quiet(ip.write_product, item('new-sealer', two), test=True)
    copy = store.products['test-full-new-sealer']
    check(result is True and [w for w in store.writes if w[0] == 'entry'] == [('entry', 'test-full-new-sealer-faq-01'),
                                                                                ('entry', 'test-full-new-sealer-faq-02')]
          and len(json.loads(copy['metafields']['faq_entries'])) == 2,
          'a TEST copy gets entries of its own, named after the copy, not the real product\'s')
    check(json.loads(store.products['new-sealer']['metafields']['faq_entries']) == listed,
          'the real product\'s entries are untouched by its TEST copy')

    store.writes.clear()
    result, printed = quiet(ip.write_product, item('new-sealer', pairs), test=True)
    check(not any(what in ('entry', 'delete entry') for what, _ in store.writes) and 'left as they are' in printed
          and len(json.loads(copy['metafields']['faq_entries'])) == 2,
          'updating a TEST copy never changes the entries it lists')

    names, failed = faq_entries.delete_made_for('test-full-new-sealer')
    check(len(names) == 2 and not failed and all(i in store.entries for i in listed),
          'deleting a TEST copy\'s entries leaves the real product\'s')

    print('All %d checks passed.' % len(passed))


if __name__ == '__main__':
    main()
