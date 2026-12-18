#!/usr/bin/env python3
"""
The new address for every address on the current site (floorseal.co.uk), following "Links and
old addresses" in the structure document. Used to rewrite links in imported text and to make the
redirects (tools/redirects.py), so the two always agree.

    from links import Links
    links = Links(site)
    new_html = links.rewrite(html, where='How to seal a slate patio')
    links.address('https://floorseal.co.uk/product-tag/sandstone/')   # '/collections/patio-paving'
    links.problems     # [(where, old address, why)] for anything that couldn't be matched

    /product/<slug>/                 -> /products/<slug>     (a live product. For any other slug:
                                                              the live product a link's text
                                                              names, else the product WordPress
                                                              redirects an old slug to, else None:
                                                              a link is taken out, its text kept)
    /product-category/<name>/        -> /collections/<name>  (cleaners, sealers, accessories; the
                                                              two location categories go to every
                                                              product with the Location filter set)
    /product-tag/<tag>/              -> /collections/<surface> (a tag that splits by location goes
                                                              to the outdoor surface's group page)
    /blog/<slug>/                    -> /blogs/guides/<slug> (a guide that moves across; a
                                                              customer review post goes home)
    /blog/category/<...>/cleaning/   -> /blogs/guides?tag=Cleaning (Sealing the same)
    /blog/tag/<tag>/                 -> /blogs/guides?tag=<surface>,<surface> (each surface the
                                                              tag becomes, by today's name;
                                                              "patio" lists that group's surfaces)
    a page                           -> PAGES below
    floorseal.co.uk/                 -> /

Links to other sites and email links are left as they are. A link to "#" is taken out and its
text kept.
"""

import csv
import html
import os
import re
import urllib.parse

from surfaces import GROUPS, SURFACES, current, handle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = os.path.join(ROOT, 'docs', 'surface-mapping-rules.csv')
SITE = re.compile(r'^(?:https?:)?//(?:www\.)?floorseal\.co\.uk', re.I)
CATEGORIES = {'cleaners', 'sealers', 'accessories'}
LOCATION_CATEGORIES = {'suitable-for-external-use': 'Exterior', 'suitable-for-internal-use': 'Interior'}
REVIEWS = 'Customer Reviews'
ALL_PRODUCTS = '/collections/all'
GUIDES = '/blogs/guides'

# The current site's pages (their path without slashes) and where each one goes, from "Pages" in
# the structure document, with the page handles the store's menus use (decided by Charlie,
# 8 December 2026; tools/import_pages.py makes them). A page Shopify doesn't have yet is still
# listed: tools/redirects.py waits for it to exist.
PAGES = {
    'welcome': '/',
    'about-us': '/pages/about',
    'all-products': ALL_PRODUCTS,
    'basket-2': '/cart',
    'checkout': '/cart',
    'complaints-procedure': '/pages/complaints',
    'cookie-policy-uk': '/policies/privacy-policy',
    'delivery-charges': '/pages/delivery',
    'help-and-advice': '/pages/help-advice',
    'help-and-advice/contact-us': '/pages/contact',
    'help-and-advice/frequently-asked-questions': '/pages/faqs',
    'help-and-advice/subscribe': '/',
    'help-and-advice/upload-a-photo': '/pages/upload-a-photo',
    'how-to-guides': GUIDES,
    'late-missing-deliveries': '/pages/late-and-missing-deliveries',
    'maintenance': '/',
    'my-account': '/account',
    'privacy-policy': '/policies/privacy-policy',
    'refund-policy': '/pages/returns',
    'sds-library': '/pages/request-sds',
    'shop': ALL_PRODUCTS,
    'shop/shop-by-location': ALL_PRODUCTS,
    'shop/shop-by-product': ALL_PRODUCTS,
    'shop/shop-by-surface': '/collections',
    'terms-and-conditions': '/policies/terms-of-service',
    'thank-you': '/',
}
# Old pages that need no redirect: Shopify has its own page not found
NO_REDIRECT = {'404-2'}

# Old slugs WordPress sends to the wrong place (left from duplicating a product or guide and
# renaming the copy), and the live one with the same name they go to instead
OLD_SLUG_FIXES = {
    ('product', 'patio-black-spot-remover-plus'): 'black-spot-remover-plus',     # WordPress: Roof Cleaner Rapid
    ('product', 'ph-neutral-floor-cleaner-5ltr'): 'ph-neutral-floor-cleaner',    # Hard Floor Cleaner & Degreaser
    ('product', 'natural-stone-sealer-wetlook'): 'natural-stone-sealer-wet-look',  # Sandstone Wet Look Sealer
    ('post', 'how-to-use-floorseal-natural-stone-sealer-breathe'): 'how-to-apply-floorseal-natural-stone-sealer-breathe',
    ('post', 'how-to-apply-floorseal-concrete-penetrating-sealer-copy'): 'how-to-apply-floorseal-concrete-penetrating-sealer',
}

# Tag names not on the rules sheet that mean one that is
TAG_ALIASES = {'quarry': 'Quarry Tile', 'flagstone': 'Yorkstone', 'block': 'Block Paving',
               'render': 'Render & Masonry', 'masonry': 'Render & Masonry', 'natural stones': 'Natural Stone'}


def tag_rules():
    """{material tag: (outside surface or None, inside surface or None)} from the rules sheet.

    The sheet has the names from before 15 December 2026, so each is read as what it is called
    now. A group counts too: the sheet's "Wood & decking" is the group Wood today.
    """
    rules = {}
    names = set(SURFACES) | {group for group, _ in GROUPS}
    with open(RULES, encoding='utf-8-sig') as handle_:
        for row in csv.DictReader(handle_):
            tag = row['Current material tag']
            if tag.startswith('('):
                continue
            pick = lambda value: current(value) if current(value) in names else None  # noqa: E731
            rules[tag] = (pick(row['If the product is exterior']), pick(row['If the product is interior']))
    return rules


def group_of(surface):
    for group, children in GROUPS:
        if surface == group or surface in children:
            return group
    return None


def guides_moving(site):
    """Slugs of the blog posts that move across: every published post but the customer reviews."""
    return {post['post_name'] for post in site.of_type('post')
            if post['post_status'] == 'publish' and REVIEWS not in site.term_names(post['ID'], 'category')}


def term_slugs(site, taxonomy):
    """{slug: name} for a taxonomy's terms."""
    return {site.terms[row['term_id']]['slug']: html.unescape(site.terms[row['term_id']]['name'])
            for row in site.taxonomy.values() if row['taxonomy'] == taxonomy and row['term_id'] in site.terms}


class Links:
    def __init__(self, site):
        self.products = {p['post_name'] for p in site.of_type('product') if p['post_status'] == 'publish'}
        self.titles = {html.unescape(p['post_title']).lower(): p['post_name']
                       for p in site.of_type('product') if p['post_status'] == 'publish'}
        self.drafts = {p['post_name'] for p in site.of_type('product') if p['post_status'] != 'publish'}
        self.guides = guides_moving(site)
        self.reviews = {p['post_name'] for p in site.of_type('post')
                        if p['post_status'] == 'publish' and p['post_name'] not in self.guides}
        self.renamed = {}
        for old, post_id in site.old_slugs.items():
            post = site.posts.get(post_id)
            if post and post['post_type'] in ('product', 'post') and post['post_name'] != old:
                self.renamed[(post['post_type'], old)] = post
        for (kind, old), slug in OLD_SLUG_FIXES.items():
            post = next((p for p in site.of_type(kind) if p['post_name'] == slug and p['post_status'] == 'publish'), None)
            if post:
                self.renamed[(kind, old)] = post
        self.rules = {name.lower(): rule for name, rule in tag_rules().items()}
        self.product_tags = term_slugs(site, 'product_tag')
        self.post_tags = term_slugs(site, 'post_tag')
        self.problems = []

    # ----- addresses -----
    def address(self, url, where='', text=''):
        """The new address for a link, the link as it is when it isn't to the current site, or
        None when it goes nowhere on the new site."""
        url = html.unescape(url or '').strip()
        if not url or url.startswith(('mailto:', 'tel:')):
            return url
        if not SITE.match(url) and not url.startswith('/'):
            return url
        path = SITE.sub('', url) or '/'
        path, _, fragment = path.partition('#')
        path, _, query = path.partition('?')
        parts = [part for part in path.split('/') if part]
        new = self._path(parts, url, where, text)
        if new is None:
            return None
        return new + ('#' + fragment if fragment and new != '/' else '')

    def rule(self, name):
        """(outside, inside) surfaces for a tag name, or None."""
        name = (name or '').lower()
        return self.rules.get(name) or self.rules.get(TAG_ALIASES.get(name, '').lower())

    def _path(self, parts, url, where, text=''):
        if not parts:
            return '/'
        first, rest = parts[0], parts[1:]
        if first == 'product' and rest:
            return self._product(rest[0], url, where, text)
        if first == 'product-category' and rest:
            if rest[-1] in CATEGORIES:
                return '/collections/%s' % rest[-1]
            if rest[-1] in LOCATION_CATEGORIES:
                return '%s?%s' % (ALL_PRODUCTS, urllib.parse.urlencode({'filter.p.m.custom.location': LOCATION_CATEGORIES[rest[-1]]}))
            self.problems.append((where, url, 'a product category with no collection'))
            return ALL_PRODUCTS
        if first == 'product-tag' and rest:
            return self._product_tag(rest[0], url, where)
        if first == 'blog':
            return self._blog(rest, url, where)
        joined = '/'.join(parts)
        if joined in PAGES:
            return PAGES[joined]
        if first == 'how-to-guides':
            return GUIDES
        if first == 'help-and-advice':
            return PAGES['help-and-advice']
        self.problems.append((where, url, 'a page with no new address yet'))
        return url

    def _product(self, slug, url, where, text):
        named = sorted((title for title in self.titles if title in text.lower()), key=len, reverse=True)
        if slug not in self.products and named:
            self.problems.append((where, url, 'not in the shop; linked to /products/%s, the product its text names'
                                  % self.titles[named[0]]))
            return '/products/%s' % self.titles[named[0]]
        renamed = self.renamed.get(('product', slug))
        if slug not in self.products and renamed and renamed['post_name'] in self.products:
            if ('product', slug) in OLD_SLUG_FIXES:
                why = 'an old address, sent to /products/%s, the live product with the same name (OLD_SLUG_FIXES)'
            else:
                why = 'an old address the current site sends to /product/%s/ (%s); check it fits'
            self.problems.append((where, url, why % ((renamed['post_name'],) if '%s/ (' not in why else
                                                     (renamed['post_name'], html.unescape(renamed['post_title'])))))
            return '/products/%s' % renamed['post_name']
        if slug not in self.products:
            self.problems.append((where, url, 'a product that is %s; the link is taken out and its text kept'
                                  % ('a draft' if slug in self.drafts else 'not in the shop')))
            return None
        return '/products/%s' % slug

    def _product_tag(self, slug, url, where):
        if slug in CATEGORIES:
            return '/collections/%s' % slug
        rule = self.rule(self.product_tags.get(slug) or slug.replace('-and-', ' & ').replace('-', ' '))
        if not rule:
            self.problems.append((where, url, 'a tag that is not a surface'))
            return ALL_PRODUCTS
        outside, inside = rule
        if outside and inside and outside != inside:
            return '/collections/%s' % handle(group_of(outside))
        if outside or inside:
            return '/collections/%s' % handle(outside or inside)
        if slug == 'patio':
            # "Patio" names no one surface: its group page
            return '/collections/%s' % handle('Patio & paving')
        return ALL_PRODUCTS

    def _blog(self, rest, url, where):
        if not rest:
            return GUIDES
        if rest[0] == 'category':
            jobs = [job for job, words in (('Cleaning', ('cleaning',)), ('Sealing', ('sealing', 'sealer')))
                    if rest[-1] in words]
            return GUIDES + ('?' + urllib.parse.urlencode({'tag': jobs[0]}) if jobs else '')
        if rest[0] == 'tag' and len(rest) > 1:
            name = self.post_tags.get(rest[1]) or rest[1]
            rule = self.rule(name)
            if rule:
                surfaces = [s for s in dict.fromkeys(rule) if s]
                if not surfaces and name.lower() == 'patio':
                    # "Patio" names no one surface. The guides filter has a box for each surface
                    # and none for a group, so the address lists the group's surfaces; a guide
                    # tagged with the group itself shows under each of them.
                    surfaces = dict(GROUPS)['Patio & paving']
                if surfaces:
                    # One value, comma separated: a redirect keeps only one value per name
                    return GUIDES + '?' + urllib.parse.urlencode({'tag': ','.join(surfaces)})
            return GUIDES
        slug = rest[0]
        renamed = self.renamed.get(('post', slug))
        if slug not in self.guides and renamed and renamed['post_name'] in self.guides:
            return '%s/%s' % (GUIDES, renamed['post_name'])
        if slug in self.reviews:
            return '/'
        if slug not in self.guides:
            self.problems.append((where, url, 'a blog post that does not move across'))
            return GUIDES
        return '%s/%s' % (GUIDES, slug)

    # ----- text -----
    def rewrite(self, text, where=''):
        """Every href in some HTML rewritten; links to "#" taken out with their text kept."""
        text = re.sub(r'<a\b[^>]*\bhref="#"[^>]*>(.*?)</a>', r'\1', text or '', flags=re.S | re.I)

        def one(match):
            words = html.unescape(re.sub(r'<[^>]+>', '', match.group(4)))
            new = self.address(match.group(2), where, words)
            if new is None:
                return match.group(4)
            return match.group(1) + html.escape(new, quote=True) + match.group(3) + match.group(4) + '</a>'
        return re.sub(r'(<a\b[^>]*\bhref=")([^"]*)("[^>]*>)(.*?)</a>', one, text, flags=re.S | re.I)
