#!/usr/bin/env python3
"""
Rewrites links to the current site (floorseal.co.uk) to their address on the new one, following
"Links and old addresses" in the structure document.

    from links import Links
    links = Links(site)
    new_html = links.rewrite(html, where='How to seal a slate patio')
    links.problems     # [(where, old address, why)] for anything that couldn't be matched

    /product/<slug>/             -> /products/<slug>        (a live product. For any other slug:
                                                             the live product the link's text
                                                             names, else the product WordPress
                                                             redirects an old slug to, else the
                                                             link is taken out, its text kept,
                                                             and reported)
    /product-category/<name>/    -> /collections/<name>     (cleaners, sealers, accessories)
    /product-tag/<tag>/          -> /collections/<surface>  (a tag that splits by location goes
                                                             to the outdoor surface's group page)
    /blog/<slug>/                -> /blogs/guides/<slug>    (a guide that moves across)
    /blog/, /how-to-guides/...   -> /blogs/guides
    /help-and-advice/contact-us/ -> /pages/contact
    /help-and-advice/            -> /pages/help-advice
    floorseal.co.uk/             -> /

Links to other sites and email links are left as they are. A link to "#" is taken out and its
text kept.
"""

import csv
import html
import os
import re

from surfaces import GROUPS, SURFACES, handle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = os.path.join(ROOT, 'docs', 'surface-mapping-rules.csv')
SITE = re.compile(r'^(?:https?:)?//(?:www\.)?floorseal\.co\.uk', re.I)
CATEGORIES = {'cleaners', 'sealers', 'accessories'}
REVIEWS = 'Customer Reviews'


def tag_rules():
    """{material tag: (outside surface or None, inside surface or None)} from the rules sheet."""
    rules = {}
    with open(RULES, encoding='utf-8-sig') as handle_:
        for row in csv.DictReader(handle_):
            tag = row['Current material tag']
            if tag.startswith('('):
                continue
            pick = lambda value: value if value in SURFACES else None  # noqa: E731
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


class Links:
    def __init__(self, site):
        self.products = {p['post_name'] for p in site.of_type('product') if p['post_status'] == 'publish'}
        self.titles = {html.unescape(p['post_title']).lower(): p['post_name']
                       for p in site.of_type('product') if p['post_status'] == 'publish'}
        self.drafts = {p['post_name'] for p in site.of_type('product') if p['post_status'] != 'publish'}
        self.guides = guides_moving(site)
        self.renamed = {}
        for old, post_id in site.old_slugs.items():
            post = site.posts.get(post_id)
            if post and post['post_type'] in ('product', 'post') and post['post_name'] != old:
                self.renamed[(post['post_type'], old)] = post
        # The tag's address spells "&" as "and" (render-and-masonry)
        self.tags = {handle(tag.replace('&', 'and')): rule for tag, rule in tag_rules().items()}
        self.problems = []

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

    def _path(self, parts, url, where, text=''):
        if not parts:
            return '/'
        first, rest = parts[0], parts[1:]
        if first == 'product' and rest:
            slug = rest[0]
            named = sorted((title for title in self.titles if title in text.lower()), key=len, reverse=True)
            if slug not in self.products and named:
                self.problems.append((where, url, 'not in the shop; linked to /products/%s, the product its text names'
                                      % self.titles[named[0]]))
                return '/products/%s' % self.titles[named[0]]
            renamed = self.renamed.get(('product', slug))
            if slug not in self.products and renamed and renamed['post_name'] in self.products:
                self.problems.append((where, url, 'an old address the current site sends to /product/%s/ (%s); check it fits'
                                      % (renamed['post_name'], html.unescape(renamed['post_title']))))
                return '/products/%s' % renamed['post_name']
            if slug not in self.products:
                self.problems.append((where, url, 'a product that is %s; the link is taken out and its text kept'
                                      % ('a draft' if slug in self.drafts else 'not in the shop')))
                return None
            return '/products/%s' % slug
        if first == 'product-category' and rest:
            if rest[-1] in CATEGORIES:
                return '/collections/%s' % rest[-1]
            self.problems.append((where, url, 'a product category with no collection'))
            return '/collections/all'
        if first == 'product-tag' and rest:
            rule = self.tags.get(rest[0])
            if not rule:
                self.problems.append((where, url, 'a tag that is not a surface'))
                return '/collections/all'
            outside, inside = rule
            if outside and inside and outside != inside:
                return '/collections/%s' % handle(group_of(outside))
            if outside or inside:
                return '/collections/%s' % handle(outside or inside)
            # "Patio" names no one surface: its group page
            return '/collections/%s' % handle('Patio & paving' if rest[0] == 'patio' else 'all')
        if first == 'blog':
            if not rest:
                return '/blogs/guides'
            renamed = self.renamed.get(('post', rest[0]))
            if rest[0] not in self.guides and renamed and renamed['post_name'] in self.guides:
                return '/blogs/guides/%s' % renamed['post_name']
            if rest[0] not in self.guides:
                self.problems.append((where, url, 'a blog post that does not move across'))
                return '/blogs/guides'
            return '/blogs/guides/%s' % rest[0]
        if first == 'how-to-guides':
            return '/blogs/guides'
        if first == 'help-and-advice':
            return '/pages/contact' if rest[:1] == ['contact-us'] else '/pages/help-advice'
        self.problems.append((where, url, 'a page with no new address yet'))
        return url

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
