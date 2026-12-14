#!/usr/bin/env python3
"""
Maps the blog posts in the sanitised WordPress export onto the How-to guides blog in Shopify, and
writes them there. Without --apply or --import it only reads the export and never contacts the
store.

    python3 tools/import_guides.py                           every guide: summary on screen
    python3 tools/import_guides.py --only "<title or slug>"  one guide in full
    python3 tools/import_guides.py --export path/to.sql      a different sanitised export

    ... --apply  --only "<guide>"     write a TEST copy (TEST in the title, handle test-<slug>)
    ... --import --only "<guide>"     write the real guide, if it is not in the store yet
    ... --import --all                write every guide that is not in the store yet
    ... --delete --only "<guide>"     delete the guide's TEST copy
    ... --dry-run                     with any of those: read the store, say what would change,
                                      write nothing
    ... --images path/to/folder       use the delivered guide images (docs/image-delivery.md)

A real guide that is already in the store is never updated: the export of 8 December 2026 was
the last, and from 14 December 2026 the store holds the correct content, edited in the Shopify
admin (Charlie's decision, as for products in tools/import_products.py). It is reported as kept,
and --dry-run lists where it differs from the export, for information only. A TEST copy
(--apply) is still updated. To take a guide off surfaces its product no longer has, use
tools/remove_guide_surfaces.py.

Each summary run also writes data/guides-report.csv (data/ is git-ignored).

Run it after the product import: "Products used in this guide" can only point at products that
are in the store, and a product guide sets its product's user guide button.

The mapping (from "Guides" in the structure document)
  published posts                -> articles in the blog "How-to guides" (/blogs/guides), all but
                                    the 5 in "Customer Reviews", which are left behind
  title, slug, date              -> title, handle (the same slug, so /blog/<slug>/ can redirect),
                                    published date
  excerpt                        -> summary (the guide cards)
  Yoast meta description         -> search description
  featured image                 -> the guide's image (copied into Shopify)
  Elementor text blocks          -> body, cleaned to the plain HTML the theme styles by tag
                                    (classes, styles, spacers and pasted Word markup taken out,
                                    headings from Heading 2, links rewritten by tools/links.py,
                                    images copied into Shopify Files)
  Elementor video                -> a YouTube embed in the body, where it was on the page
  Elementor product grid         -> custom.products ("Products used in this guide"); draft
                                    products are left out and reported
  Cleaning / Sealing category    -> tags "Cleaning" / "Sealing" (the guides filter)
  material tags                  -> surface tags, by docs/surface-mapping-rules.csv. A tag that
                                    splits by location uses the guide's location, read from its
                                    title (patio, driveway... is outside; floor, tiles, interior...
                                    is inside; neither or both is both). "Patio" adds the group
                                    tag "Patio & paving" when no patio surface was found.
  product guides                 -> a post with no category whose title names a live product
                                    ("How to use Floorseal Stone Floor Cleaner"). It takes its
                                    product's surfaces and Cleaning or Sealing from its type, and
                                    is set as that product's user guide.
  type label (custom.category)   -> TYPE_LABELS below
  related guides                 -> left empty: the theme shows guides that share a tag
"""

import csv
import html
import html.parser
import json
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from links import REVIEWS, Links, tag_rules  # noqa: E402
from surfaces import GROUPS, SURFACES  # noqa: E402
from wp_data import DEFAULT, ROOT, load  # noqa: E402

BLOG_HANDLE = 'guides'
REPORT = os.path.join(ROOT, 'data', 'guides-report.csv')
SURFACE_CSV = os.path.join(ROOT, 'docs', 'surface-mapping.csv')
MARKER = 'test-content'
TEST_TITLE = 'TEST – %s'
TEST_HANDLE = 'test-%s'
AUTHOR = 'Floorseal'

# Said for a real guide that is already in the store, which the import no longer updates
KEPT = ('In the store, so left as it is: from 14 December 2026 the store holds the correct content '
        'and the import only creates guides.')

# The label on the guide's photo, from what the guide covers
TYPE_LABELS = {
    'product': 'Product guide',
    ('Cleaning',): 'Cleaning guide',
    ('Sealing',): 'Sealing guide',
    ('Cleaning', 'Sealing'): 'Cleaning & sealing guide',
    (): 'Guide',
}
PRODUCT_TYPE_TAGS = {'Cleaners': 'Cleaning', 'Sealers': 'Sealing'}

# A guide's location, from its title
SAYS_OUTSIDE = r'\b(exterior|external|outdoor|outside)\b'
SAYS_INSIDE = r'\b(interior|internal|indoor|inside)\b'
OUTSIDE_WORDS = r'\b(patios?|paving|pavers|paved|driveways?|roofs?|render|flags|mullions|headstones|monuments|tarmac)\b'
INSIDE_WORDS = r'\b(floors?|tiles?|tiled|shower)\b'

YOUTUBE = ('<p><iframe src="https://www.youtube-nocookie.com/embed/%s?rel=0" title="%s" width="1088" height="612" '
           'loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; '
           'picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></p>')


# ----- body HTML -----
class Cleaner(html.parser.HTMLParser):
    """Rebuilds HTML with only the tags and attributes the theme's rich text styles."""
    KEEP = {'p', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'strong', 'em', 'a', 'img', 'br', 'sup', 'sub', 'hr',
            'blockquote', 'table', 'thead', 'tbody', 'tr', 'td', 'th', 'iframe'}
    RENAME = {'b': 'strong', 'i': 'em', 'h1': 'h2', 'h5': 'h4', 'h6': 'h4'}
    ATTRIBUTES = {'a': ('href',), 'img': ('src', 'alt', 'width', 'height'), 'td': ('colspan', 'rowspan'),
                  'th': ('colspan', 'rowspan'),
                  'iframe': ('src', 'title', 'width', 'height', 'loading', 'allow', 'referrerpolicy', 'allowfullscreen')}
    VOID = {'img', 'br', 'hr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.stack = []      # (tag, kept) for each open element

    def handle_starttag(self, tag, attrs):
        tag = self.RENAME.get(tag, tag)
        values = dict(attrs)
        if tag not in self.VOID:
            self.stack.append((tag, tag in self.KEEP))
        if tag not in self.KEEP:
            return
        kept = []
        for name in self.ATTRIBUTES.get(tag, ()):
            if name in values:
                kept.append(name if values[name] is None else '%s="%s"' % (name, html.escape(values[name], quote=True)))
        self.out.append('<%s%s>' % (tag, ''.join(' ' + item for item in kept)))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        tag = self.RENAME.get(tag, tag)
        if tag not in self.VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = self.RENAME.get(tag, tag)
        if tag in self.VOID:
            return
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                for open_tag, kept in reversed(self.stack[index:]):
                    if kept:
                        self.out.append('</%s>' % open_tag)
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))

    def result(self):
        for open_tag, kept in reversed(self.stack):
            if kept:
                self.out.append('</%s>' % open_tag)
        return ''.join(self.out)


def clean(text):
    # Empty spacer blocks (<div class="fs-space-3" aria-hidden="true"></div>, or holding a space)
    text = re.sub(r'<div\b[^>]*aria-hidden="true"[^>]*>(?:\s|&nbsp;|\xa0)*</div>', '', text or '')
    # A heading typed as large text inside a spacer block: shown as a heading on the current site
    text = re.sub(r'<div\b[^>]*>\s*<span style="[^"]*font-size: ?(?:1\.[5-9]|[2-9])\d*rem[^"]*">(.*?)</span>\s*</div>',
                  r'<h2>\1</h2>', text, flags=re.S)
    cleaner = Cleaner()
    cleaner.feed(text)
    cleaner.close()
    body = cleaner.result().replace('\xa0', ' ')
    body = re.sub(r'<(strong|em|sup|sub)>(\s*)</\1>', r'\2', body)
    body = re.sub(r'</(strong|em)>(\s*)<\1>', r'\2', body)
    for level in ('h2', 'h3', 'h4'):  # headings are already bold
        body = re.sub(r'<%s>(.*?)</%s>' % (level, level),
                      lambda m, level=level: '<%s>%s</%s>' % (level, re.sub(r'</?strong>', '', m.group(1)), level), body, flags=re.S)
    # An image typed inside a heading on the current site (51 in 28 guides): a paragraph, so it
    # isn't styled or announced as a heading
    body = re.sub(r'<(h[2-4])>(\s*(?:<a [^>]*>)?\s*<img [^>]*>\s*(?:</a>)?\s*)</\1>', r'<p>\2</p>', body)
    for _ in range(2):
        body = re.sub(r'<(p|h2|h3|h4|li)>(\s|<br>)*</\1>', '', body)
    body = re.sub(r'(<br>\s*)+</(p|li|h2|h3|h4)>', r'</\2>', body)
    body = re.sub(r'<(p|li|h2|h3|h4)>(\s|<br>)+', r'<\1>', body)
    body = re.sub(r'\s+</(p|li|h2|h3|h4)>', r'</\1>', body)
    body = re.sub(r'[ \t]+', ' ', body)
    body = re.sub(r'\s*(</?(?:p|h2|h3|h4|ul|ol|li|table|thead|tbody|tr|hr|blockquote)\b[^>]*>)\s*', r'\1', body)
    body = re.sub(r'(</(?:p|h2|h3|h4|ul|ol|table|blockquote)>|<hr>)', r'\1\n', body)
    # Any text left between blocks goes in a paragraph
    body = re.sub(r'(^|\n)((?!<(?:p|h2|h3|h4|ul|ol|table|blockquote|hr)\b)[^\n]+?)(?=\n|$)', r'\1<p>\2</p>', body.strip())
    return body.strip()


def widgets(site, post):
    """The page's Elementor widgets in page order."""
    found = []

    def walk(nodes):
        for node in nodes:
            if node.get('elType') == 'widget':
                found.append(node)
            walk(node.get('elements') or [])
    try:
        walk(json.loads(site.meta[post['ID']].get('_elementor_data') or '[]'))
    except ValueError:
        pass
    return found


def youtube_id(url):
    found = re.search(r'(?:youtu\.be/|v=|embed/|shorts/)([\w-]{6,})', url or '')
    return found.group(1) if found else None


def attachment(site, attachment_id):
    row = site.posts.get(str(attachment_id or '').strip())
    if not row or row['post_type'] != 'attachment':
        return None
    return {'url': row['guid'], 'alt': html.unescape(site.meta[row['ID']].get('_wp_attachment_image_alt') or '')}


# ----- surfaces -----
def location(title):
    """'outside', 'inside' or 'both', from the words in a guide's title."""
    title = title.lower()
    outside, inside = re.search(SAYS_OUTSIDE, title), re.search(SAYS_INSIDE, title)
    if bool(outside) != bool(inside):
        return 'outside' if outside else 'inside'
    if outside and inside:
        return 'both'
    outside, inside = re.search(OUTSIDE_WORDS, title), re.search(INSIDE_WORDS, title)
    if bool(outside) != bool(inside):
        return 'outside' if outside else 'inside'
    return 'both'


def interior_only():
    """Surfaces the rules sheet marks as inside surfaces (flagged on an outside product)."""
    with open(os.path.join(ROOT, 'docs', 'surface-mapping-rules.csv'), encoding='utf-8-sig') as handle:
        return {row['If the product is interior'] for row in csv.DictReader(handle) if row['Note'].startswith('Interior surface')}


def surfaces_from_tags(tags, where, rules, inside_only, notes):
    chosen = []
    for tag in tags:
        if tag == 'How-to Guides':
            continue
        if tag not in rules:
            notes.append('tag "%s" is not a material in the rules, so left out' % tag)
            continue
        outside, inside = rules[tag]
        picks = ([outside] if where in ('outside', 'both') else []) + ([inside] if where in ('inside', 'both') else [])
        for name in picks:
            if not name or name in chosen:
                continue
            if where == 'outside' and name in inside_only:
                notes.append('tag "%s" is an inside surface (%s) on an outside guide, so left out' % (tag, name))
                continue
            chosen.append(name)
    patio = dict(GROUPS)['Patio & paving']
    if 'Patio' in tags and where != 'inside' and not any(name in patio for name in chosen):
        chosen.append('Patio & paving')
    return chosen


def ordered(names):
    """Surface names in the Surfaces menu's order, groups before their surfaces."""
    order = []
    for group, children in GROUPS:
        order += [group] + children
    return sorted(set(names), key=lambda name: order.index(name) if name in order else len(order))


# ----- product guides -----
def products_by_title(site):
    return {html.unescape(p['post_title']).lower(): p for p in site.of_type('product') if p['post_status'] == 'publish'}


def product_for(site, post, live=None):
    """The live product a product guide is about, or None for an advice guide. A product guide
    has no category of its own and names the product in its title."""
    if site.term_names(post['ID'], 'category') not in ([], ['Uncategorized']):
        return None
    live = live or products_by_title(site)
    title = html.unescape(post['post_title']).lower()
    named = sorted((name for name in live if name in title), key=len, reverse=True)
    return live[named[0]] if named else None


def product_guides(site):
    """{product slug: guide slug} for every product guide, for the product importer."""
    live = products_by_title(site)
    found = {}
    for post in guide_posts(site):
        product = product_for(site, post, live)
        if product:
            found[product['post_name']] = post['post_name']
    return found


def guide_posts(site):
    posts = [post for post in site.of_type('post') if post['post_status'] == 'publish'
             and REVIEWS not in site.term_names(post['ID'], 'category')]
    return sorted(posts, key=lambda post: post['post_date'])


def surface_rows():
    with open(SURFACE_CSV, encoding='utf-8-sig') as handle:
        return {row['Product']: row for row in csv.DictReader(handle)}


# ----- the mapping -----
class Context:
    def __init__(self, site):
        self.site = site
        self.links = Links(site)
        self.rules = tag_rules()
        self.inside_only = interior_only()
        self.live = products_by_title(site)
        self.surface_rows = surface_rows()


def map_guide(context, post):
    site = context.site
    meta = site.meta[post['ID']]
    title = html.unescape(post['post_title']).strip()
    notes = []

    # Body: the text blocks and videos in page order; the product grid gives the products
    parts, grid, videos = [], [], 0
    for widget in widgets(site, post):
        settings = widget.get('settings') or {}
        kind = widget.get('widgetType')
        if kind == 'text-editor':
            parts.append(settings.get('editor') or '')
        elif kind == 'video':
            video = youtube_id(settings.get('youtube_url'))
            if video:
                parts.append(YOUTUBE % (video, html.escape('%s video' % title, quote=True)))
                videos += 1
            else:
                notes.append('a video that is not on YouTube, left out')
        elif kind == 'loop-grid':
            grid += [str(i) for i in settings.get('product_query_posts_ids') or []]
        elif kind == 'image':
            notes.append('an image block outside the text, left out')
    raw = '\n'.join(parts) or post['post_content']
    before = len(context.links.problems)
    body = clean(context.links.rewrite(raw, where=post['post_name']))
    for _, old, why in context.links.problems[before:]:
        notes.append('link to %s: %s' % (old, why))
    inline = [{'url': html.unescape(src), 'alt': html.unescape(alt)}
              for src, alt in re.findall(r'<img src="([^"]*)"(?: alt="([^"]*)")?', body)]

    products, left_out = [], []
    for product_id in grid:
        row = site.posts.get(product_id)
        if row and row['post_type'] == 'product' and row['post_status'] == 'publish':
            if row['post_name'] not in products:
                products.append(row['post_name'])
        else:
            left_out.append('%s (%s)' % (html.unescape(row['post_title']), row['post_status']) if row else product_id)
    if left_out:
        notes.append('products left out of "Products used in this guide": %s' % ', '.join(left_out))
    if len(products) > 4:
        notes.append('%d products in the grid; the page shows the first four' % len(products))

    # Surfaces, Cleaning / Sealing and the type
    categories = site.term_names(post['ID'], 'category')
    tags = site.term_names(post['ID'], 'post_tag')
    product = product_for(site, post, context.live)
    if product:
        row = context.surface_rows.get(html.unescape(product['post_title']))
        where = 'product'
        surfaces = [name for name in (row['Proposed surfaces'].split('; ') if row else []) if name in SURFACES]
        if not row:
            notes.append('the product %s has no row in docs/surface-mapping.csv' % product['post_title'])
        jobs = [PRODUCT_TYPE_TAGS[row['Type']]] if row and row['Type'] in PRODUCT_TYPE_TAGS else []
        label = TYPE_LABELS['product']
        if product['post_name'] not in products:
            products.insert(0, product['post_name'])
    else:
        where = location(title)
        surfaces = surfaces_from_tags(tags, where, context.rules, context.inside_only, notes)
        jobs = [name for name in ('Cleaning', 'Sealing') if name in categories]
        if not jobs:
            # No Cleaning or Sealing category: read it from the title ("How to seal a ...")
            jobs = [name for name, word in (('Cleaning', r'\bclean'), ('Sealing', r'\bseal')) if re.search(word, title.lower())]
            notes.append('no Cleaning or Sealing category; %s' % ('taken from the title: %s' % ', '.join(jobs) if jobs
                                                                 else 'so not in either guides filter'))
        label = TYPE_LABELS[tuple(jobs)]
    if not surfaces:
        notes.append('no surfaces, so it is not found by surface')

    image = attachment(site, meta.get('_thumbnail_id'))
    if not image:
        notes.append('no featured image')
    excerpt = html.unescape((post['post_excerpt'] or '').strip())
    if not excerpt:
        notes.append('no excerpt for the guide card')

    return {
        'title': title,
        'handle': post['post_name'],
        'published': post['post_date_gmt'].replace(' ', 'T') + 'Z',
        'kind': 'product' if product else 'advice',
        'product': product['post_name'] if product else None,
        'label': label,
        'location': where,
        'tags': ordered(surfaces) + jobs,
        'products': products,
        'summary': excerpt,
        'seo_description': html.unescape(meta.get('_yoast_wpseo_metadesc') or '').strip(),
        'image': image,
        'body': body,
        'inline': inline,
        'videos': videos,
        'notes': notes,
    }


def show(item):
    print('%s  (/blogs/guides/%s, %s)' % (item['title'], item['handle'], item['published'][:10]))
    print('  type:      %s%s' % (item['label'], ' for %s' % item['product'] if item['product'] else ''))
    print('  location:  %s' % item['location'])
    print('  tags:      %s' % (', '.join(item['tags']) or '(none)'))
    print('  products:  %s' % (', '.join(item['products']) or '(none)'))
    print('  summary:   %s' % item['summary'])
    print('  search:    %s' % item['seo_description'])
    print('  image:     %s' % ((item['image'] or {}).get('url') or '(none)'))
    print('  in text:   %d image%s, %d video%s, %d words' % (
        len(item['inline']), '' if len(item['inline']) == 1 else 's', item['videos'], '' if item['videos'] == 1 else 's',
        len(re.sub(r'<[^>]+>', ' ', item['body']).split())))
    for note in item['notes']:
        print('  note:      %s' % note)
    print('\n--- body ---\n%s' % item['body'])


def write_report(items):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['Guide', 'Handle', 'Published', 'Type', 'Location', 'Tags', 'Products', 'Images in text',
                         'Videos', 'Notes'])
        for item in items:
            writer.writerow([item['title'], item['handle'], item['published'][:10], item['label'], item['location'],
                             '; '.join(item['tags']), '; '.join(item['products']), len(item['inline']), item['videos'],
                             ' | '.join(item['notes'])])


def summary(items):
    kinds = {kind: [i for i in items if i['kind'] == kind] for kind in ('advice', 'product')}
    print('%d guides: %d advice guides, %d product guides' % (len(items), len(kinds['advice']), len(kinds['product'])))
    labels = {}
    for item in items:
        labels[item['label']] = labels.get(item['label'], 0) + 1
    print('Types: %s' % ', '.join('%s %d' % pair for pair in sorted(labels.items())))
    print('Images in the text: %d; videos: %d' % (sum(len(i['inline']) for i in items), sum(i['videos'] for i in items)))
    print('\nGuide, location and tags')
    for item in items:
        print('  %-72s %-7s %s' % (item['title'][:72], item['location'], ', '.join(item['tags']) or '(none)'))
    noted = [item for item in items if item['notes']]
    print('\nNotes (%d guides)' % len(noted))
    for item in noted:
        print('  %s' % item['title'])
        for note in item['notes']:
            print('    - %s' % note)
    print('\nFull list: %s' % os.path.relpath(REPORT, ROOT))


# ----- writing to the store -----
BLOG = '{ blogs(first: 50) { nodes { id handle } } }'
STORE_ARTICLE = '''
query($q: String!) {
  articles(first: 10, query: $q) {
    nodes {
      id handle title body summary tags isPublished publishedAt
      blog { handle }
      image { url altText }
      metafields(first: 20) { nodes { namespace key value } }
    }
  }
}'''
CREATE = '''
mutation($article: ArticleCreateInput!) {
  articleCreate(article: $article) { article { id handle } userErrors { field message } }
}'''
UPDATE = '''
mutation($id: ID!, $article: ArticleUpdateInput!) {
  articleUpdate(id: $id, article: $article) { article { id handle } userErrors { field message } }
}'''
DELETE = 'mutation($id: ID!) { articleDelete(id: $id) { deletedArticleId userErrors { field message } } }'
PRODUCTS = 'query($q: String!) { products(first: 50, query: $q) { nodes { id handle metafield(namespace: "custom", key: "user_guide") { value } } } }'
SET_USER_GUIDE = '''
mutation($product: ProductUpdateInput!) {
  productUpdate(product: $product) { product { id } userErrors { field message } }
}'''
FIND_IMAGE = 'query($q: String!) { files(first: 20, query: $q) { nodes { id ... on MediaImage { image { url } } } } }'


def check(result, what):
    if result['userErrors']:
        sys.exit('%s failed: %s' % (what, json.dumps(result['userErrors'], indent=2)))
    return result


def file_name(url):
    """The file name in a URL, without the _<uuid> Shopify adds when a name is already taken."""
    name = os.path.basename(urllib.parse.urlparse(url or '').path)
    return re.sub(r'_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?=\.[^.]+$)', '', name)


def blog_id():
    from shopify_admin import graphql
    blog = next((b for b in graphql(BLOG)['blogs']['nodes'] if b['handle'] == BLOG_HANDLE), None)
    if not blog:
        sys.exit('No blog with the handle "%s" in the store. Make it with tools/create_test_guides.py.' % BLOG_HANDLE)
    return blog['id']


def in_store(handle):
    from shopify_admin import graphql
    nodes = graphql(STORE_ARTICLE, {'q': 'handle:%s' % handle})['articles']['nodes']
    return next((n for n in nodes if n['handle'] == handle and n['blog']['handle'] == BLOG_HANDLE), None)


def store_products(handles):
    """{handle: (id, user guide value)} for those of these products that are in the store."""
    from shopify_admin import graphql
    if not handles:
        return {}
    query = ' OR '.join('handle:%s' % handle for handle in handles)
    nodes = graphql(PRODUCTS, {'q': query})['products']['nodes']
    return {n['handle']: (n['id'], (n['metafield'] or {}).get('value')) for n in nodes if n['handle'] in handles}


def image_url(source, alt, dry_run, local=False):
    """The Files CDN address for an image: one already in Files with the same file name, else a
    new upload (from the current site, or from this machine when local). A dry run uploads
    nothing and returns None for an image that would be new."""
    from shopify_admin import graphql
    name = file_name(source) if not local else os.path.basename(source)
    nodes = graphql(FIND_IMAGE, {'q': 'filename:%s*' % os.path.splitext(name)[0]})['files']['nodes']
    found = next(((n.get('image') or {}).get('url') for n in nodes
                  if (n.get('image') or {}).get('url') and file_name(n['image']['url']) == name), None)
    if found or dry_run:
        return found
    import shopify_files
    if local:
        return shopify_files.upload_local(source, alt=alt or None)[1]
    return shopify_files._create_and_wait(source, 'IMAGE', alt or None, name, 120, label=source)[1]


def image_plan(item, folder):
    """The guide's images: (main image, [inline images]), each {'url' or 'path', 'alt'}. A
    delivered image replaces the current one in the same place; extra ones go at the end."""
    main, inline = item['image'], [dict(image) for image in item['inline']]
    if not folder:
        return with_alt(main, item['title']), inline, []
    from images import Delivery
    delivery = Delivery(folder)
    delivered = delivery.guides.get(item['handle'], {})

    def alt_for(path, fallback):
        caption, alt = delivery.caption(path)
        return alt or caption or fallback

    if 'main' in delivered:
        main = {'path': delivered['main'], 'alt': alt_for(delivered['main'], (main or {}).get('alt') or '')}
    extra = []
    for number in sorted(key for key in delivered if key != 'main'):
        path = delivered[number]
        if number <= len(inline):
            inline[number - 1] = {'path': path, 'alt': alt_for(path, inline[number - 1]['alt'])}
        else:
            extra.append({'path': path, 'alt': alt_for(path, '')})
    return with_alt(main, item['title']), inline, extra


def with_alt(image, title):
    """The main image, with the guide's title as its alt text when it has none (most current
    guides have none)."""
    if image and not (image.get('alt') or '').strip():
        return dict(image, alt=title)
    return image


def test_copy(item):
    return in_store(TEST_HANDLE % item['handle'])


def write_guide(item, folder=None, test=False, dry_run=False):
    """Creates the guide. A TEST copy already in the blog is updated; a real guide already there
    is kept as it is (see KEPT) and only compared with the export on a dry run. Nothing is
    deleted; the product's user guide is set when a product guide is created (not for a TEST
    copy)."""
    from shopify_admin import graphql
    title = TEST_TITLE % item['title'] if test else item['title']
    handle = TEST_HANDLE % item['handle'] if test else item['handle']
    store = in_store(handle)
    if store and not test and MARKER in store['tags']:
        print('SKIP   %s  (/blogs/guides/%s)\n  a placeholder guide (tagged %s) has this handle: remove the placeholders '
              'with tools/create_test_guides.py --delete first' % (title, handle, MARKER))
        return
    kept = bool(store) and not test
    print('%s %s  (/blogs/guides/%s)' % ('KEPT' if kept else 'UPDATE' if store else 'CREATE', title, handle))
    if kept:
        print('  %s' % KEPT)
        if not dry_run:
            return
        print('  Where the store differs from the export, for information:')

    # Images: copied into Files once (found again by file name on later runs)
    main, inline, extra = image_plan(item, folder)
    body = item['body']
    new_images = 0
    sources = re.findall(r'<img src="([^"]*)"', body)
    for index, image in enumerate(inline):
        local = 'path' in image
        url = image_url(image.get('path') or image['url'], image['alt'], dry_run, local=local)
        if not url:
            new_images += 1
            continue
        old = sources[index]
        tag = re.search(r'<img src="%s"[^>]*>' % re.escape(old), body).group(0)
        new = '<img src="%s" alt="%s"%s>' % (html.escape(url, quote=True), html.escape(image['alt'], quote=True),
                                             '' if local else ''.join(re.findall(r' (?:width|height)="\d+"', tag)))
        body = body.replace(tag, new, 1)
    for image in extra:
        url = image_url(image['path'], image['alt'], dry_run, local=True)
        if url:
            body += '\n<p><img src="%s" alt="%s"></p>' % (html.escape(url, quote=True), html.escape(image['alt'], quote=True))
        else:
            new_images += 1

    # Products used in this guide, and the product of a product guide
    found = store_products(item['products'] + ([item['product']] if item['product'] else []))
    if test:
        # A TEST guide shows the TEST copy of a product where there is one (import_products.py --apply)
        copies = store_products(['test-full-%s' % h for h in item['products']])
        found.update({h: copies['test-full-%s' % h] for h in item['products'] if 'test-full-%s' % h in copies})
    product_ids = [found[h][0] for h in item['products'] if h in found][:4]
    missing = [h for h in item['products'] if h not in found]

    tags = item['tags'] + ([MARKER] if test else [])
    metafields = [{'namespace': 'custom', 'key': 'category', 'type': 'single_line_text_field', 'value': item['label']}]
    if product_ids:
        metafields.append({'namespace': 'custom', 'key': 'products', 'type': 'list.product_reference',
                           'value': json.dumps(product_ids)})
    if item['seo_description']:
        metafields.append({'namespace': 'global', 'key': 'description_tag', 'type': 'single_line_text_field',
                           'value': item['seo_description']})
    article = {'title': title, 'handle': handle, 'body': body, 'summary': '<p>%s</p>' % html.escape(item['summary'], quote=False),
               'tags': tags, 'isPublished': True, 'publishDate': item['published'], 'metafields': metafields}

    # The main image: only sent when it is new or a different file
    image_note = 'none'
    if main:
        current = file_name((store or {}).get('image') and store['image']['url'])
        wanted = os.path.basename(main['path']) if 'path' in main else file_name(main['url'])
        if current and os.path.splitext(current)[0].startswith(os.path.splitext(wanted)[0]):
            image_note = 'unchanged'
        else:
            image_note = 'to %s' % ('replace' if store else 'add')
            source = main.get('url')
            if 'path' in main:
                source = image_url(main['path'], main['alt'], dry_run, local=True)
            if source:
                article['image'] = {'url': source, 'altText': main['alt']}

    # What will happen
    if store:
        changed = []
        if store['title'] != title:
            changed.append('title')
        if re.sub(r'\s+', ' ', store['body'] or '') != re.sub(r'\s+', ' ', body):
            changed.append('body')
        if sorted(store['tags']) != sorted(tags):
            changed.append('tags')
        if html.unescape(re.sub(r'<[^>]+>', '', store['summary'] or '')).strip() != item['summary']:
            changed.append('summary')
        current = {(n['namespace'], n['key']): n['value'] for n in store['metafields']['nodes']}
        for field in metafields:
            if current.get((field['namespace'], field['key'])) != field['value']:
                changed.append(field['key'])
        print('  %s: %s' % ('differs in' if kept else 'changes', ', '.join(changed) or ('nothing' if kept else 'none')))
    print('  type %s; tags %s' % (item['label'], ', '.join(tags) or '(none)'))
    print('  products: %d of %d in the store%s' % (len(product_ids), len(item['products']),
                                                     '; not yet: %s' % ', '.join(missing) if missing else ''))
    print('  images: main %s%s; %d in the text%s%s' % ('differs' if kept and image_note == 'to replace' else image_note,
                                                    ' (from the folder)' if main and 'path' in main else '',
                                                    len(inline) + len(extra),
                                                  ', %d to copy into Files' % new_images if new_images else '',
                                                  ' (%d from the folder)' % sum('path' in i for i in inline + extra) if folder else ''))
    if item['videos']:
        print('  videos: %d embedded in the text' % item['videos'])
    for note in item['notes']:
        print('  note: %s' % note)

    product_store = found.get(item['product']) if item['product'] else None
    if dry_run:
        if item['product'] and not test and not kept:
            print('  user guide of %s: %s' % (item['product'], 'would be set' if product_store else 'product not in the store yet'))
        print('  (dry run: nothing written)')
        return

    if store:
        del article['handle']
        result = check(graphql(UPDATE, {'id': store['id'], 'article': article})['articleUpdate'], 'articleUpdate')
    else:
        article['blogId'] = blog_id()
        article['author'] = {'name': AUTHOR}
        result = check(graphql(CREATE, {'article': article})['articleCreate'], 'articleCreate')
    article_id = result['article']['id']
    print('  written: %s' % article_id)

    if item['product'] and not test and product_store and product_store[1] != article_id:
        check(graphql(SET_USER_GUIDE, {'product': {'id': product_store[0], 'metafields': [
            {'namespace': 'custom', 'key': 'user_guide', 'type': 'article_reference', 'value': article_id}]}})
            ['productUpdate'], 'productUpdate')
        print('  set as the user guide of %s' % item['product'])


# ----- command line -----
def argument(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv and sys.argv.index(flag) + 1 < len(sys.argv) else None


def find(posts, only):
    wanted = only.lower().strip().strip('/')
    found = [p for p in posts if p['post_name'] == wanted or html.unescape(p['post_title']).lower() == wanted]
    if not found:
        sys.exit('No guide with the title or slug "%s" in the export.' % only)
    return found


def main():
    site = load(argument('--export') or DEFAULT)
    context = Context(site)
    posts = guide_posts(site)

    writing = [flag for flag in ('--apply', '--import', '--delete') if flag in sys.argv]
    if len(writing) > 1:
        sys.exit('Use one of --apply, --import and --delete at a time.')
    if writing:
        flag = writing[0]
        if not (flag == '--import' and '--all' in sys.argv):
            if not argument('--only'):
                sys.exit('%s needs --only "<title or slug>"%s.' % (flag, ' or --all' if flag == '--import' else ''))
            posts = find(posts, argument('--only'))
        if flag == '--delete':
            from shopify_admin import graphql
            node = test_copy(map_guide(context, posts[0]))
            if not node or MARKER not in node['tags']:
                sys.exit('No TEST copy of that guide in the store.')
            if '--dry-run' in sys.argv:
                print('Would delete %s' % node['title'])
                return
            check(graphql(DELETE, {'id': node['id']})['articleDelete'], 'articleDelete')
            print('Deleted %s' % node['title'])
            return
        for number, post in enumerate(posts, 1):
            if len(posts) > 1:
                print('\n[%d/%d]' % (number, len(posts)), end=' ')
            write_guide(map_guide(context, post), argument('--images'), test=flag == '--apply',
                        dry_run='--dry-run' in sys.argv)
        return

    if argument('--only'):
        show(map_guide(context, find(posts, argument('--only'))[0]))
        return
    items = [map_guide(context, post) for post in posts]
    write_report(items)
    summary(items)


if __name__ == '__main__':
    main()
