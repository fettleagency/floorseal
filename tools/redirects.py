#!/usr/bin/env python3
"""
Makes a Shopify URL redirect for every address on the current site, so search rankings,
bookmarks and links from other websites keep working after the move. The new address for each
one comes from tools/links.py, the same rules that rewrite links in the imported text.

    python3 tools/redirects.py                 list every redirect (reads the export only)
    python3 tools/redirects.py --dry-run       check them against the store, write nothing
    python3 tools/redirects.py --apply         write them to the store
    python3 tools/redirects.py --export path/to.sql   a different sanitised export

Each run also writes data/redirects.csv (data/ is git-ignored).

The old addresses, from the export:
  every live product (/product/<slug>/) and every old slug WordPress still redirects
  the product categories (/product-category/...) and product tags (/product-tag/<tag>/)
  every published blog post (/blog/<slug>/), its categories (/blog/category/...) and tags
    (/blog/tag/<tag>/)
  every published page (by its full path, /help-and-advice/contact-us/)

Shopify ignores the trailing slash and the letter case of an old address, and keeps a visitor's
query string (?utm_source=...), so one redirect per address covers them all (tested on the
store). A redirect only acts when nothing on the new site has that address.

Writing:
  - A redirect whose new address isn't in the store yet (a product, page or guide not imported)
    is held back and listed, so the run can be repeated after each import and only adds what is
    new. --apply never deletes a redirect, and one already pointing elsewhere is updated.
  - Draft products, empty tags and pages that need nothing (404) get no redirect.
"""

import csv
import html
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from links import NO_REDIRECT, Links  # noqa: E402
from wp_data import DEFAULT, ROOT, load  # noqa: E402

REPORT = os.path.join(ROOT, 'data', 'redirects.csv')


def argument(flag):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv and sys.argv.index(flag) + 1 < len(sys.argv) else None


def page_path(site, page):
    parts, row = [page['post_name']], page
    while row['post_parent'] not in (None, '', '0') and row['post_parent'] in site.posts:
        row = site.posts[row['post_parent']]
        parts.insert(0, row['post_name'])
    return '/'.join(parts)


def term_paths(site, taxonomy):
    """[(path below the base, name, count)] for a taxonomy, parents in the path."""
    out = []
    rows = {row['term_id']: row for row in site.taxonomy.values() if row['taxonomy'] == taxonomy}
    for row in rows.values():
        parts, current = [], row
        while current:
            parts.insert(0, site.terms[current['term_id']]['slug'])
            current = rows.get(current['parent']) if current['parent'] not in (None, '', '0') else None
        out.append(('/'.join(parts), html.unescape(site.terms[row['term_id']]['name']), int(row['count'] or 0)))
    return sorted(out)


def old_addresses(site):
    """[(old path, kind, note)] for every address on the current site worth redirecting."""
    found = []
    products = sorted(site.of_type('product'), key=lambda p: p['post_name'])
    for post in products:
        if post['post_status'] == 'publish':
            found.append(('/product/%s/' % post['post_name'], 'product', ''))
    for old, post_id in sorted(site.old_slugs.items()):
        post = site.posts.get(post_id)
        if not post or post['post_name'] == old or post['post_status'] != 'publish':
            continue
        if post['post_type'] == 'product':
            found.append(('/product/%s/' % old, 'old product slug',
                          'WordPress sends this to /product/%s/ (%s)' % (post['post_name'], html.unescape(post['post_title']))))
        elif post['post_type'] == 'post':
            found.append(('/blog/%s/' % old, 'old guide slug', 'WordPress sends this to /blog/%s/' % post['post_name']))
    for path, name, count in term_paths(site, 'product_cat'):
        if count or path != 'uncategorized':
            found.append(('/product-category/%s/' % path, 'product category', name))
    for path, name, count in term_paths(site, 'product_tag'):
        if count:
            found.append(('/product-tag/%s/' % path, 'product tag', name))
    for post in sorted(site.of_type('post'), key=lambda p: p['post_name']):
        if post['post_status'] == 'publish':
            found.append(('/blog/%s/' % post['post_name'], 'guide', ''))
    found.append(('/blog/', 'blog', ''))
    for path, name, count in term_paths(site, 'category'):
        if count:
            found.append(('/blog/category/%s/' % path, 'blog category', name))
    for path, name, count in term_paths(site, 'post_tag'):
        if count:
            found.append(('/blog/tag/%s/' % path, 'blog tag', name))
    for page in sorted(site.of_type('page'), key=lambda p: page_path(site, p)):
        path = page_path(site, page)
        if page['post_status'] == 'publish' and path not in NO_REDIRECT:
            found.append(('/%s/' % path, 'page', html.unescape(page['post_title'])))
    return found


def plan(site):
    """[{'path', 'target', 'kind', 'note'}] with the new address for each old one."""
    links = Links(site)
    rows, seen = [], set()
    for path, kind, note in old_addresses(site):
        key = path.rstrip('/').lower()
        if key in seen:
            continue
        seen.add(key)
        before = len(links.problems)
        target = links.address(path, where=path)
        problems = [why for _, _, why in links.problems[before:]]
        if kind.startswith('old'):
            problems = []  # the note already says where WordPress sends it
            wordpress = note.split(' sends this to ')[-1].split(' ')[0].rstrip('/').split('/')[-1]
            if target and not target.rstrip('/').endswith('/' + wordpress):
                note += '; sent to %s instead, the live one with the same name (links.OLD_SLUG_FIXES)' % target
        rows.append({'path': path.rstrip('/') or '/', 'target': target, 'kind': kind,
                     'note': '; '.join([note] + problems if note else problems)})
    return rows


def write_report(rows):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, 'w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['Old address', 'New address', 'Kind', 'Store', 'Note'])
        for row in rows:
            writer.writerow([row['path'] + '/', row['target'] or '(none)', row['kind'], row.get('store', ''), row['note']])


# ----- the store -----
EXISTING = '''
query($after: String) {
  urlRedirects(first: 250, after: $after) { nodes { id path target } pageInfo { hasNextPage endCursor } }
}'''
CREATE = '''
mutation($r: UrlRedirectInput!) {
  urlRedirectCreate(urlRedirect: $r) { urlRedirect { id } userErrors { field message } }
}'''
UPDATE = '''
mutation($id: ID!, $r: UrlRedirectInput!) {
  urlRedirectUpdate(id: $id, urlRedirect: $r) { urlRedirect { id } userErrors { field message } }
}'''
HANDLES = {
    'products': 'query($q: String!) { products(first: 250, query: $q) { nodes { handle } } }',
    'collections': 'query($q: String!) { collections(first: 250, query: $q) { nodes { handle } } }',
    'pages': 'query($q: String!) { pages(first: 250, query: $q) { nodes { handle } } }',
}
ARTICLES = '''
query($after: String) {
  articles(first: 250, after: $after) { nodes { handle blog { handle } } pageInfo { hasNextPage endCursor } }
}'''
ALWAYS_THERE = ('/', '/cart', '/account', '/collections', '/collections/all', '/blogs/guides', '/search')


def existing_redirects():
    from shopify_admin import graphql
    found, after = {}, None
    while True:
        data = graphql(EXISTING, {'after': after})['urlRedirects']
        for node in data['nodes']:
            found[node['path'].rstrip('/').lower()] = node
        if not data['pageInfo']['hasNextPage']:
            return found
        after = data['pageInfo']['endCursor']


def store_handles(rows):
    """{kind: set of handles} in the store, for the targets these redirects point at."""
    from shopify_admin import graphql
    wanted = {'products': set(), 'collections': set(), 'pages': set()}
    for row in rows:
        parts = urllib.parse.urlparse(row['target'] or '').path.strip('/').split('/')
        if len(parts) == 2 and parts[0] in wanted:
            wanted[parts[0]].add(parts[1])
    have = {}
    for kind, handles in wanted.items():
        have[kind] = set()
        handles = sorted(handles)
        for start in range(0, len(handles), 40):
            query = ' OR '.join('handle:%s' % h for h in handles[start:start + 40])
            have[kind] |= {n['handle'] for n in graphql(HANDLES[kind], {'q': query})[kind]['nodes']}
    have['guides'], after = set(), None
    while True:
        data = graphql(ARTICLES, {'after': after})['articles']
        have['guides'] |= {n['handle'] for n in data['nodes'] if n['blog']['handle'] == 'guides'}
        if not data['pageInfo']['hasNextPage']:
            break
        after = data['pageInfo']['endCursor']
    return have


def target_ready(target, have):
    path = urllib.parse.urlparse(target).path.rstrip('/') or '/'
    if path in ALWAYS_THERE or path.startswith('/policies/'):
        return True
    parts = path.strip('/').split('/')
    if len(parts) == 2 and parts[0] in ('products', 'collections', 'pages'):
        return parts[1] in have[parts[0]]
    if len(parts) == 3 and parts[:2] == ['blogs', 'guides']:
        return parts[2] in have['guides']
    return False


def sync(rows, dry_run):
    from shopify_admin import graphql
    current = existing_redirects()
    have = store_handles(rows)
    counts = {'add': 0, 'update': 0, 'same': 0, 'waiting': 0, 'none': 0}
    waiting = {}
    for row in rows:
        if not row['target']:
            row['store'] = 'no redirect'
            counts['none'] += 1
            continue
        there = current.get(row['path'].lower())
        # Shopify keeps some characters unencoded (a comma, not %2C), so compare them decoded
        if there and urllib.parse.unquote(there['target']) == urllib.parse.unquote(row['target']):
            row['store'] = 'in place'
            counts['same'] += 1
            continue
        if not target_ready(row['target'], have):
            row['store'] = 'waiting for %s' % row['target']
            counts['waiting'] += 1
            kind = urllib.parse.urlparse(row['target']).path.strip('/').split('/')[0] or 'home'
            waiting.setdefault(kind, []).append(row['target'])
            continue
        action = 'update' if there else 'add'
        row['store'] = 'would %s' % action if dry_run else {'add': 'added', 'update': 'updated'}[action]
        if action == 'update':
            row['store'] = row['store'] + ' (was %s)' % there['target']
        counts[action] += 1
        if dry_run:
            continue
        if there:
            result = graphql(UPDATE, {'id': there['id'], 'r': {'target': row['target']}})['urlRedirectUpdate']
        else:
            result = graphql(CREATE, {'r': {'path': row['path'], 'target': row['target']}})['urlRedirectCreate']
        if result['userErrors']:
            row['store'] = 'FAILED: %s' % '; '.join(e['message'] for e in result['userErrors'])
            print('  FAILED %s -> %s: %s' % (row['path'], row['target'], row['store']))

    verb = 'would be' if dry_run else 'were'
    print('\nIn the store: %d already in place; %d %s added, %d %s updated.'
          % (counts['same'], counts['add'], verb, counts['update'], verb))
    if counts['waiting']:
        print('Held back until their new address exists (%d):' % counts['waiting'])
        for kind, targets in sorted(waiting.items()):
            unique = sorted(set(targets))
            sample = ', '.join(unique[:6]) + (' …' if len(unique) > 6 else '')
            print('  %-12s %3d redirects to %d %s: %s' % (kind, len(targets), len(unique),
                                                          'address' if len(unique) == 1 else 'addresses', sample))
    if dry_run:
        print('(dry run: nothing written)')


def main():
    site = load(argument('--export') or DEFAULT)
    rows = plan(site)

    kinds = {}
    for row in rows:
        kinds[row['kind']] = kinds.get(row['kind'], 0) + 1
    print('%d old addresses: %s' % (len(rows), ', '.join('%d %s' % (n, k) for k, n in kinds.items())))
    noted = [row for row in rows if row['note'] and row['kind'] not in ('product category', 'product tag',
                                                                         'blog category', 'blog tag', 'page')]
    if '--apply' in sys.argv or '--dry-run' in sys.argv:
        sync(rows, dry_run='--apply' not in sys.argv)
    else:
        print()
        for row in rows:
            print('  %-60s -> %s' % (row['path'] + '/', row['target'] or '(none)'))
    if noted:
        print('\nTo check (%d):' % len(noted))
        for row in noted:
            print('  %s/ -> %s: %s' % (row['path'], row['target'] or '(none)', row['note']))
    write_report(rows)
    print('\nFull list: %s' % os.path.relpath(REPORT, ROOT))


if __name__ == '__main__':
    main()
