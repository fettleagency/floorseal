#!/usr/bin/env python3
"""
Creates the guides blog and a handful of placeholder guides, so the guides page and the
guide cards elsewhere can be checked against the static build
(source/assets/static/guides.html).

    python3 tools/create_test_guides.py --dry-run   show what would be made, change nothing
    python3 tools/create_test_guides.py             make them (skips anything that exists)
    python3 tools/create_test_guides.py --delete    remove the placeholder guides again

- The blog: "How-to guides", at /blogs/guides. Kept by --delete.
- The guides: titles, summaries and types from the static page, with made-up tags so the
  filters have something to work on, a placeholder photo and one line of body text.
  Every one is also tagged "test-content", which is how --delete finds them.
- One full guide: "How to remove black spot from sandstone patios and pavers" is given the
  body of the static guide page (source/assets/static/guide.html) and up to three of the
  store's test products as its "Products used in this guide", so the guide page can be
  checked. This is written each time the script runs.
"""

import json
import os
import re
import sys

from shopify_admin import ROOT, graphql

BLOG_TITLE = 'How-to guides'
BLOG_HANDLE = 'guides'
MARKER = 'test-content'
IMAGE = 'https://placehold.co/1400x1000/D9DBE0/6B7380.png'

# title, summary, type, tags
GUIDES = [
    ('How to clean your patio: the complete guide',
     'Concrete, porcelain, block paving, natural stone and limestone.',
     'Surface guide', ['Patio & paving', 'Cleaning']),
    ('How to remove black spot from sandstone patios and pavers',
     'What black spot is, why it returns and the full process.',
     'Cleaning guide', ['Indian sandstone', 'Yorkstone & flagstone', 'Cleaning']),
    ('How to use Black Spot Remover Plus',
     'Step-by-step application, dwell time and test patch advice.',
     'Product guide', ['Indian sandstone', 'Limestone paving', 'Cleaning']),
    ('How to clean travertine tiles',
     'Everyday and deep cleaning for interior travertine floors.',
     'Surface guide', ['Travertine tiles', 'Cleaning']),
    ('Which cleaner do I need?',
     'Match the surface and the problem to the right product.',
     'Cleaning guide', ['Cleaning']),
    ('How to clean slate tiles',
     'Cleaning and sealing an interior slate floor.',
     'Surface guide', ['Slate tiles', 'Cleaning', 'Sealing']),
    ('How to seal Indian sandstone',
     'When to seal, which sealer to choose and how to apply it.',
     'Surface guide', ['Indian sandstone', 'Sealing']),
    ('How to seal block paving',
     'Preparing, sanding and sealing a block paved driveway.',
     'Surface guide', ['Block paving', 'Sealing']),
    ('How to clean a roof',
     'Removing moss, algae and lichen from roof tiles safely.',
     'Surface guide', ['Roofs', 'Cleaning']),
]

FULL_GUIDE = 'How to remove black spot from sandstone patios and pavers'
STATIC_GUIDE = os.path.join(ROOT, 'source', 'assets', 'static', 'guide.html')

FIND_BLOG = '{ blogs(first: 50) { nodes { id handle } } }'
CREATE_BLOG = '''
mutation($blog: BlogCreateInput!) {
  blogCreate(blog: $blog) { blog { id handle } userErrors { field message } }
}'''
FIND_ARTICLES = '''
query($query: String!) {
  articles(first: 100, query: $query) { nodes { id title tags blog { handle } } }
}'''
CREATE_ARTICLE = '''
mutation($article: ArticleCreateInput!) {
  articleCreate(article: $article) { article { id handle } userErrors { field message } }
}'''
UPDATE_ARTICLE = '''
mutation($id: ID!, $article: ArticleUpdateInput!) {
  articleUpdate(id: $id, article: $article) { article { id } userErrors { field message } }
}'''
TEST_PRODUCTS = '{ products(first: 3, query: "title:TEST*") { nodes { id title } } }'
DELETE_ARTICLE = '''
mutation($id: ID!) { articleDelete(id: $id) { deletedArticleId userErrors { field message } } }'''


def test_articles():
    nodes = graphql(FIND_ARTICLES, {'query': 'tag:%s' % MARKER})['articles']['nodes']
    return [node for node in nodes if MARKER in node['tags']]


def static_body():
    """The guide body from the static page: what is inside its .guide-article__body."""
    with open(STATIC_GUIDE, encoding='utf-8') as handle:
        html = handle.read()
    start = html.index('>', html.index('guide-article__body')) + 1
    end = html.index('</article>', start)
    body = html[start:html.rindex('</div>', start, html.rindex('</div>', start, html.rindex('</div>', start, html.rindex('</div>', start, end))))]
    return re.sub(r'\n\s+', '\n', body).strip()


def fill_full_guide(dry_run):
    article = next((a for a in test_articles() if a['title'] == FULL_GUIDE), None)
    if not article:
        return
    products = graphql(TEST_PRODUCTS)['products']['nodes']
    if dry_run:
        print('  would fill "%s" with the static body and %d products' % (FULL_GUIDE, len(products)))
        return
    values = {'body': static_body()}
    if products:
        values['metafields'] = [{'namespace': 'custom', 'key': 'products', 'type': 'list.product_reference',
                                 'value': json.dumps([p['id'] for p in products])}]
    errors = graphql(UPDATE_ARTICLE, {'id': article['id'], 'article': values})['articleUpdate']['userErrors']
    print('  %-8s %s (body and %d products)' % ('FAILED' if errors else 'filled', FULL_GUIDE, len(products)))
    for error in errors:
        print('           ' + error['message'])


def main():
    dry_run = '--dry-run' in sys.argv

    if '--delete' in sys.argv:
        for article in test_articles():
            if dry_run:
                print('  would delete %s' % article['title'])
                continue
            errors = graphql(DELETE_ARTICLE, {'id': article['id']})['articleDelete']['userErrors']
            print('  %-8s %s' % ('FAILED' if errors else 'deleted', article['title']))
        return

    blog = next((b for b in graphql(FIND_BLOG)['blogs']['nodes'] if b['handle'] == BLOG_HANDLE), None)
    if blog:
        print('  exists   blog /blogs/%s' % BLOG_HANDLE)
    elif dry_run:
        print('  would add blog "%s" at /blogs/%s' % (BLOG_TITLE, BLOG_HANDLE))
    else:
        result = graphql(CREATE_BLOG, {'blog': {'title': BLOG_TITLE, 'handle': BLOG_HANDLE}})['blogCreate']
        if result['userErrors']:
            sys.exit('Could not make the blog: ' + '; '.join(e['message'] for e in result['userErrors']))
        blog = result['blog']
        print('  added    blog /blogs/%s' % blog['handle'])

    have = {article['title'] for article in test_articles()}
    # Oldest first, so the newest (the first in the list) comes first on the page
    for title, summary, kind, tags in reversed(GUIDES):
        if title in have:
            print('  exists   %s' % title)
            continue
        if dry_run:
            print('  would add %-58s %s' % (title, ', '.join(tags)))
            continue
        result = graphql(CREATE_ARTICLE, {'article': {
            'blogId': blog['id'],
            'title': title,
            'author': {'name': 'Floorseal'},
            'summary': '<p>%s</p>' % summary,
            'body': '<p>Placeholder guide. %s</p>' % summary,
            'tags': tags + [MARKER],
            'isPublished': True,
            'image': {'url': IMAGE, 'altText': ''},
            'metafields': [{'namespace': 'custom', 'key': 'category', 'type': 'single_line_text_field', 'value': kind}],
        }})['articleCreate']
        if result['userErrors']:
            print('  FAILED   %s: %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
        else:
            print('  added    %s' % title)

    fill_full_guide(dry_run)


if __name__ == '__main__':
    main()
