#!/usr/bin/env python3
"""
Maps the current site's text pages in the sanitised WordPress export onto Shopify pages, and
writes them there. Without --apply or --import it only reads the export and never contacts the
store.

    python3 tools/import_pages.py                           every page: summary on screen
    python3 tools/import_pages.py --only "<title, slug or handle>"  one page in full
    python3 tools/import_pages.py --export path/to.sql      a different sanitised export

    ... --apply  --only "<page>"     write a TEST copy (TEST in the title, handle test-<handle>)
    ... --import --only "<page>"     write the real page, if it is not in the store yet
    ... --import --all               write every page that is not in the store yet
    ... --delete --only "<page>"     delete the page's TEST copy
    ... --policies                   write the policies into Settings > Policies, where the store
                                     has none (every one in POLICIES below, or --only "<terms,
                                     refund or privacy>")
    ... --dry-run                    with any of those: read the store, say what would change,
                                     write nothing

A real page that is already in the store is never updated, and a policy that has text in the
store is never replaced: the export of 8 December 2026 was the last, and from 14 December 2026
the store holds the correct content, edited in the Shopify admin (Charlie's decision, as for
products in tools/import_products.py). Each is reported as kept, and --dry-run says where it
differs from the export, for information only. A TEST copy (--apply) is still updated.

Each summary run also writes data/pages-report.csv, and the policy text Shopify keeps in
Settings > Policies to data/policies/, cleaned the same way, to read before --policies writes it.
data/ is git-ignored. --policies needs the app to have the read_legal_policies and
write_legal_policies scopes.

The mapping
  the pages in PAGES below      -> Shopify pages on the default page template (title, then the
                                   content), at the handle tools/links.py sends the old address
                                   to, so the redirects and the store's menus agree
  title                         -> TITLES below: the old title in sentence case, like the other
                                   pages in the store
  Elementor text blocks         -> the content, cleaned as the guides are (tools/import_guides.py:
                                   only tags the theme styles, links rewritten by tools/links.py)
  a bold label on its own line  -> a heading ("<strong>Refunds</strong><br>Once we..." becomes a
                                   Heading 2 and a paragraph), as on the delivery page
  headings                      -> moved up so the first level is Heading 2
  Elementor FAQ accordion       -> each question as a Heading 2, its answer below
  Yoast meta description        -> search description
  the page heading, breadcrumb,
  logo, icon and reviews widget -> left out: the theme draws its own title, breadcrumb and reviews

Left behind, with why, in LEFT_BEHIND below.

The wording is Floorseal's, so it is copied as it is: anything that reads wrong is listed in
the notes, not changed.
"""

import csv
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from import_guides import clean, widgets  # noqa: E402
from links import PAGES as NEW_ADDRESSES, Links  # noqa: E402
from wp_data import DEFAULT, ROOT, load  # noqa: E402

REPORT = os.path.join(ROOT, 'data', 'pages-report.csv')
POLICY_FOLDER = os.path.join(ROOT, 'data', 'policies')
TEST_TITLE = 'TEST – %s'

# Said for a real page or a policy that is already in the store, which the import no longer updates
KEPT = ('In the store, so left as it is: from 14 December 2026 the store holds the correct content '
        'and the import only creates pages and policies.')
TEST_HANDLE = 'test-%s'

# The old page's path (without slashes) and its title on the new site
PAGES = [
    ('about-us', 'About us'),
    ('complaints-procedure', 'Complaints procedure'),
    ('late-missing-deliveries', 'Late and missing delivery'),
    ('help-and-advice/frequently-asked-questions', 'Frequently asked questions'),
    ('refund-policy', '30 day returns'),
]

# Shopify policies (Settings > Policies): the old page's path, the file its text is written to,
# and which of Shopify's policies it is
POLICIES = [
    ('terms-and-conditions', 'terms-of-service.html', 'TERMS_OF_SERVICE'),
    ('refund-policy', 'refund-policy.html', 'REFUND_POLICY'),
    ('privacy-policy', 'privacy-policy.html', 'PRIVACY_POLICY'),
]
POLICY_SCOPES = ('read_legal_policies', 'write_legal_policies')

# Old pages with text that this doesn't import, and why
LEFT_BEHIND = {
    'delivery-charges': 'already in the store as /pages/delivery (tools/setup_pages.py, from the static build)',
    'cookie-policy-uk': 'no text of its own: the cookie plugin (Complianz) filled it in. The old address goes to '
                        'the privacy policy, and so does the footer\'s "Cookie policy" link, until there is a cookie page',
    'terms-and-conditions': 'a Shopify policy, written to data/policies/ to paste in',
    'privacy-policy': 'a Shopify policy, written to data/policies/ to paste in',
    'help-and-advice': 'a theme page (Help & advice); its content is in the template',
    'help-and-advice/contact-us': 'a theme page (Contact)',
    'help-and-advice/upload-a-photo': 'a theme page (Upload a photo)',
    'sds-library': 'a theme page (Request a safety data sheet)',
}

# Widgets the theme replaces, so they are left out without a note
THEME_DRAWS = {'heading', 'breadcrumbs', 'icon', 'spacer', 'divider'}


def path_of(site, post):
    """The page's path without slashes, with its parent's slug in front ("help-and-advice/...")."""
    parts = [post['post_name']]
    parent = site.posts.get(str(post['post_parent']))
    while parent and parent['post_type'] == 'page':
        parts.insert(0, parent['post_name'])
        parent = site.posts.get(str(parent['post_parent']))
    return '/'.join(parts)


def published_pages(site):
    return {path_of(site, p): p for p in site.of_type('page') if p['post_status'] == 'publish'}


def labels_to_headings(text):
    """<p><strong>Refunds<br></strong>Once we...</p> (or <strong>Refunds</strong>:<br>) becomes
    <h2>Refunds</h2><p>Once we...</p>."""
    def heading(match):
        label = match.group(1).strip().rstrip(':').strip()
        return '<h2>%s</h2>\n<p>%s</p>' % (label, match.group(2).strip())
    text = re.sub(r'<p><strong>([^<]+?)\s*<br></strong>\s*:?\s*(?:<br>)?\s*(.+?)</p>', heading, text)
    return re.sub(r'<p><strong>([^<]+?)</strong>\s*:?\s*<br>\s*(.+?)</p>', heading, text)


def headings_from_h2(text):
    """Moves every heading up so the first level used is Heading 2."""
    levels = [int(level) for level in re.findall(r'<h([2-4])>', text)]
    shift = min(levels) - 2 if levels else 0
    if not shift:
        return text
    return re.sub(r'<(/?)h([2-4])>', lambda m: '<%sh%d>' % (m.group(1), int(m.group(2)) - shift), text)


def page_body(site, post, notes):
    """The page's content, from its Elementor widgets (or its plain content without them)."""
    parts = []
    found = widgets(site, post)
    for widget in found:
        kind, settings = widget.get('widgetType'), widget.get('settings') or {}
        if kind == 'text-editor':
            parts.append(clean(settings.get('editor')))
        elif kind == 'accordion':
            for tab in settings.get('tabs') or []:
                question = html.escape(html.unescape(tab.get('tab_title') or '').strip(), quote=False)
                parts.append('<h2>%s</h2>\n%s' % (question, clean(tab.get('tab_content'))))
        elif kind == 'image':
            image = settings.get('image') or {}
            if image.get('url'):
                notes.append('an image left out (%s)' % os.path.basename(image['url']))
        elif kind == 'html':
            if 'reviews.co.uk' in (settings.get('html') or '') or 'reviews.io' in (settings.get('html') or ''):
                continue  # the reviews carousel: the theme has its own
            notes.append('an HTML block left out')
        elif kind not in THEME_DRAWS:
            notes.append('a "%s" block left out' % kind)
    if not found:
        parts.append(clean(post['post_content']))
    body = '\n'.join(part for part in parts if part.strip())
    # A link that ran a script on the old site (the cookie settings): its text kept
    scripted = re.findall(r'<a href="javascript:[^"]*">(.*?)</a>', body, flags=re.S)
    if scripted:
        notes.append('a script link taken out, its text kept (%s)' % ', '.join('"%s"' % text for text in scripted))
        body = re.sub(r'<a href="javascript:[^"]*">(.*?)</a>', r'\1', body, flags=re.S)
    return headings_from_h2(labels_to_headings(body))


def wording_notes(body):
    """Things in the copy that read wrong: noted for Floorseal, never changed here."""
    text = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    notes = []
    for word in re.findall(r'\b(\w+) \1\b', text, flags=re.I):
        if word.lower() not in ('that', 'had'):
            notes.append('wording: "%s %s" (a repeated word)' % (word, word))
    for word in re.findall(r'\bS(Floorseal)\b', text):
        notes.append('wording: "S%s" (a stray letter)' % word)
    return notes


def map_page(site, links, path, title):
    post = published_pages(site)[path]
    notes = []
    body = page_body(site, post, notes)
    before = len(links.problems)
    body = links.rewrite(body, where=title)
    for _, url, why in links.problems[before:]:
        notes.append('link to %s: %s' % (url, why))
    notes.extend(wording_notes(body))
    description = html.unescape(site.meta[post['ID']].get('_yoast_wpseo_metadesc') or '').strip()
    target = NEW_ADDRESSES[path]
    return {
        'old': '/%s/' % path,
        'title': title,
        'handle': target.split('/pages/', 1)[1],
        'body': body,
        'description': description,
        'notes': notes,
    }


def policy_text(site, links, path):
    post = published_pages(site)[path]
    return links.rewrite(page_body(site, post, []), where=path)


# ----- output -----
def show(item):
    print('%s  ->  /pages/%s' % (item['old'], item['handle']))
    print('  title:       %s' % item['title'])
    print('  description: %s' % (item['description'] or '(none)'))
    for note in item['notes']:
        print('  note:        %s' % note)
    print()
    print(item['body'])


def write_report(items):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['Old address', 'New page', 'Title', 'Search description', 'Notes'])
        for item in items:
            writer.writerow([item['old'], '/pages/' + item['handle'], item['title'], item['description'],
                             '; '.join(item['notes'])])


def write_policies(site, links):
    os.makedirs(POLICY_FOLDER, exist_ok=True)
    written = []
    for path, name, _ in POLICIES:
        with open(os.path.join(POLICY_FOLDER, name), 'w', encoding='utf-8') as handle:
            handle.write(policy_text(site, links, path) + '\n')
        written.append(name)
    return written


def summary(items, policies):
    print('Pages: %d to import\n' % len(items))
    for item in items:
        print('  %-44s -> /pages/%-30s %s' % (item['old'], item['handle'], item['title']))
        for note in item['notes']:
            print('  %44s    %s' % ('', note))
    print('\nLeft behind:')
    for path, why in LEFT_BEHIND.items():
        print('  /%s/  %s' % (path, why))
    print('\nPolicy text written to data/policies/: %s' % ', '.join(policies))
    print('Report: data/pages-report.csv')


# ----- store -----
FIND = '''
query($q: String!) {
  pages(first: 10, query: $q) {
    nodes { id handle title body isPublished templateSuffix
            metafield(namespace: "global", key: "description_tag") { value } }
  }
}'''
CREATE = '''
mutation($page: PageCreateInput!) {
  pageCreate(page: $page) { page { id handle } userErrors { field message } }
}'''
UPDATE = '''
mutation($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) { page { id handle } userErrors { field message } }
}'''
DELETE = 'mutation($id: ID!) { pageDelete(id: $id) { deletedPageId userErrors { field message } } }'


def check(result, what):
    if result['userErrors']:
        sys.exit('%s failed: %s' % (what, json.dumps(result['userErrors'], indent=2)))
    return result


def in_store(handle):
    from shopify_admin import graphql
    nodes = graphql(FIND, {'q': 'handle:%s' % handle})['pages']['nodes']
    return next((node for node in nodes if node['handle'] == handle), None)


def same_html(a, b):
    squash = lambda text: re.sub(r'\s+', ' ', html.unescape(text or '')).replace('> <', '><').strip()  # noqa: E731
    return squash(a) == squash(b)


def write_page(item, test=False, dry_run=False):
    """Creates the page. A TEST copy already in the store is updated; a real page already there
    is kept as it is (see KEPT) and only compared with the export on a dry run. Nothing is
    deleted."""
    from shopify_admin import graphql
    title = TEST_TITLE % item['title'] if test else item['title']
    handle = TEST_HANDLE % item['handle'] if test else item['handle']
    store = in_store(handle)
    changes = {}
    if store:
        if store['title'] != title:
            changes['title'] = title
        if not same_html(store['body'], item['body']):
            changes['body'] = item['body']
        if not store['isPublished']:
            changes['isPublished'] = True
        if store['templateSuffix']:
            changes['templateSuffix'] = ''
        if item['description'] and (store['metafield'] or {}).get('value') != item['description']:
            changes['metafields'] = [{'namespace': 'global', 'key': 'description_tag',
                                      'type': 'single_line_text_field', 'value': item['description']}]
    kept = bool(store) and not test
    action = 'KEPT  ' if kept else ('UPDATE' if changes else 'SAME  ') if store else 'CREATE'
    print('%s %s  (/pages/%s)%s' % (action, title, handle, '  [dry run]' if dry_run else ''))
    if kept:
        print('  %s' % KEPT)
        if dry_run:
            differs = ['description' if key == 'metafields' else key for key in changes
                       if key in ('title', 'body', 'metafields')]
            print('  Where the store differs from the export, for information: %s' % (', '.join(differs) or 'nowhere'))
        return
    if store and changes:
        print('  changes: %s' % ', '.join('description' if key == 'metafields' else key for key in changes))
    for note in item['notes']:
        print('  note: %s' % note)
    if dry_run or (store and not changes):
        return

    if store:
        check(graphql(UPDATE, {'id': store['id'], 'page': changes})['pageUpdate'], 'pageUpdate')
    else:
        values = {'title': title, 'handle': handle, 'body': item['body'], 'isPublished': True}
        if item['description']:
            values['metafields'] = [{'namespace': 'global', 'key': 'description_tag',
                                     'type': 'single_line_text_field', 'value': item['description']}]
        made = check(graphql(CREATE, {'page': values})['pageCreate'], 'pageCreate')['page']
        if made['handle'] != handle:
            print('  WARNING: Shopify gave it the handle "%s"' % made['handle'])
    print('  done')


# ----- policies -----
STORE_POLICIES = '{ currentAppInstallation { accessScopes { handle } } }'
POLICY_BODIES = '{ shop { shopPolicies { type title url body } } }'
POLICY_UPDATE = '''
mutation($policy: ShopPolicyInput!) {
  shopPolicyUpdate(shopPolicy: $policy) { shopPolicy { type url } userErrors { field message } }
}'''


def words(text):
    return len(re.sub(r'<[^>]+>', ' ', html.unescape(text or '')).split())


def same_text(a, b):
    """The same words in the same tags; Shopify stores HTML with its own spacing."""
    even = lambda value: re.sub(r'>\s+<', '><', re.sub(r'\s+', ' ', html.unescape(value or ''))).strip()
    return even(a) == even(b)


def write_shop_policies(site, links, only, dry_run):
    """Puts the old site's policy text into Settings > Policies, for a policy the store has no
    text for. One that has text is kept as it is (see KEPT); the dry run says how the two compare."""
    from shopify_admin import graphql
    chosen = [policy for policy in POLICIES
              if not only or only.lower().strip('/') in (policy[0], policy[1], policy[1][:-5], policy[2].lower(),
                                                         policy[0].split('-')[0], policy[1].split('-')[0])]
    if not chosen:
        sys.exit('No policy called "%s". Policies: terms, refund, privacy.' % only)
    granted = {scope['handle'] for scope in graphql(STORE_POLICIES)['currentAppInstallation']['accessScopes']}
    missing = [scope for scope in POLICY_SCOPES if scope not in granted]
    if missing:
        sys.exit('The app can\'t reach the store\'s policies yet. It needs %s (Admin API access scopes).'
                 % ' and '.join(missing))
    in_store_now = {policy['type']: policy for policy in graphql(POLICY_BODIES)['shop']['shopPolicies']}
    for path, name, kind in chosen:
        body = policy_text(site, links, path)
        current = in_store_now.get(kind)
        old = (current or {}).get('body') or ''
        label = '%s  (/%s/ -> %s)' % (name[:-5], path, kind)
        if same_text(old, body):
            print('SAME    %s  %d words%s' % (label, words(body), '  [dry run]' if dry_run else ''))
            continue
        if old.strip():
            print('KEPT    %s%s\n  %s' % (label, '  [dry run]' if dry_run else '', KEPT))
            if dry_run:
                first = ' '.join(re.sub(r'<[^>]+>', ' ', html.unescape(old)).split()[:14])
                print('  For information. In the store now: %d words, starting "%s..."\n  On the old site: %d words'
                      % (words(old), first, words(body)))
            continue
        print('ADD     %s%s\n  nothing in the store now\n  from the old site: %d words'
              % (label, '  [dry run]' if dry_run else '', words(body)))
        if dry_run:
            continue
        result = graphql(POLICY_UPDATE, {'policy': {'type': kind, 'body': body}})['shopPolicyUpdate']
        check(result, 'shopPolicyUpdate')
        print('  done: %s' % result['shopPolicy']['url'])


# ----- command line -----
def argument(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv and sys.argv.index(flag) + 1 < len(sys.argv) else None


def find(items, only):
    wanted = only.lower().strip().strip('/')
    found = [item for item in items
             if wanted in (item['old'].strip('/'), item['old'].strip('/').split('/')[-1], item['handle'],
                           item['title'].lower())]
    if not found:
        sys.exit('No page with the title, old slug or handle "%s". Pages: %s'
                 % (only, ', '.join(item['handle'] for item in items)))
    return found


def main():
    site = load(argument('--export') or DEFAULT)
    links = Links(site)
    items = [map_page(site, links, path, title) for path, title in PAGES]
    for item in items:
        twins = [other['old'] for other in items if other is not item and item['description']
                 and other['description'] == item['description']]
        if twins:
            item['notes'].append('the search description is the same as %s\'s' % ', '.join(twins))

    writing = [flag for flag in ('--apply', '--import', '--delete', '--policies') if flag in sys.argv]
    if len(writing) > 1:
        sys.exit('Use one of --apply, --import, --delete and --policies at a time.')
    if writing == ['--policies']:
        write_shop_policies(site, links, argument('--only'), '--dry-run' in sys.argv)
        return
    if writing:
        flag = writing[0]
        if not (flag == '--import' and '--all' in sys.argv):
            if not argument('--only'):
                sys.exit('%s needs --only "<page>"%s.' % (flag, ' or --all' if flag == '--import' else ''))
            items = find(items, argument('--only'))
        if flag == '--delete':
            from shopify_admin import graphql
            handle = TEST_HANDLE % items[0]['handle']
            node = in_store(handle)
            if not node or not node['title'].startswith('TEST'):
                sys.exit('No TEST copy of that page in the store.')
            if '--dry-run' in sys.argv:
                print('Would delete %s (/pages/%s)' % (node['title'], handle))
                return
            check(graphql(DELETE, {'id': node['id']})['pageDelete'], 'pageDelete')
            print('Deleted %s (/pages/%s)' % (node['title'], handle))
            return
        for number, item in enumerate(items, 1):
            if len(items) > 1:
                print('\n[%d/%d]' % (number, len(items)), end=' ')
            write_page(item, test=flag == '--apply', dry_run='--dry-run' in sys.argv)
        return

    if argument('--only'):
        show(find(items, argument('--only'))[0])
        return
    write_report(items)
    summary(items, write_policies(site, links))


if __name__ == '__main__':
    main()
