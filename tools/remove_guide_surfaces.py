#!/usr/bin/env python3
"""
Takes one guide off surfaces it should no longer show under.

For when Floorseal removes surfaces from a product in the Shopify admin and the product's guide
still carries them. The guide was given its surface tags by tools/import_guides.py, and
tools/link_surface_guides.py then listed it on those surfaces' pages; nothing clears either.

    python3 tools/remove_guide_surfaces.py GUIDE-HANDLE "Surface; Surface"            reads only
    python3 tools/remove_guide_surfaces.py GUIDE-HANDLE "Surface; Surface" --apply    write it

Surface names are those of tools/surfaces.py ("Travertine tiles"). What it does:
- removes those surface tags from the guide (its other tags stay);
- removes the guide from the Guides list (collection metafield custom.guides) of each of those
  surfaces' pages;
- removes it from the Guides list of a surface group's page (Interior floors & tiles...) when
  the guide is left with no tag for that group or any of its surfaces.

Nothing else on the guide, the product or the pages changes, and no other guide is touched. The
rest of each list keeps its order. Safe to run again: a tag or a listing that is already gone
is reported and left.

    python3 tools/remove_guide_surfaces.py how-to-use-black-spot-remover-plus \\
        "Travertine tiles; Quarry tiles; Terracotta; Marble"
(Floorseal took these four off Black Spot Remover Plus on 11 December 2026.)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402
from surfaces import GROUPS, SURFACES, handle  # noqa: E402

BLOG_HANDLE = 'guides'

ARTICLE = '''query($q: String!) { articles(first: 10, query: $q) {
  nodes { id handle title tags blog { handle } } } }'''
COLLECTION = '''query($h: String!) { collectionByHandle(handle: $h) { id title
  guides: metafield(namespace: "custom", key: "guides") { value } } }'''
SET_TAGS = '''mutation($id: ID!, $article: ArticleUpdateInput!) {
  articleUpdate(id: $id, article: $article) { article { id tags } userErrors { field message } } }'''
SET = '''mutation($fields: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $fields) {
  metafields { id } userErrors { field message } } }'''
CLEAR = '''mutation($fields: [MetafieldIdentifierInput!]!) { metafieldsDelete(metafields: $fields) {
  deletedMetafields { key } userErrors { field message } } }'''


def check(result, what):
    if result['userErrors']:
        sys.exit('%s failed: %s' % (what, json.dumps(result['userErrors'], indent=2)))
    return result


def main():
    arguments = [a for a in sys.argv[1:] if not a.startswith('--')]
    apply = '--apply' in sys.argv[1:]
    if len(arguments) != 2:
        sys.exit(__doc__)
    guide_handle = arguments[0]
    remove = [name.strip() for name in arguments[1].split(';') if name.strip()]
    unknown = [name for name in remove if name not in SURFACES]
    if unknown:
        sys.exit('Not a surface in tools/surfaces.py: %s' % ', '.join(unknown))

    nodes = graphql(ARTICLE, {'q': 'handle:%s' % guide_handle})['articles']['nodes']
    guide = next((n for n in nodes if n['handle'] == guide_handle and n['blog']['handle'] == BLOG_HANDLE), None)
    if not guide:
        sys.exit('No guide with the handle "%s" in the %s blog.' % (guide_handle, BLOG_HANDLE))
    print('%s  (/blogs/%s/%s)%s' % (guide['title'], BLOG_HANDLE, guide_handle, '' if apply else '  [read only]'))

    # Tags
    gone = [name for name in remove if name in guide['tags']]
    tags = [tag for tag in guide['tags'] if tag not in remove]
    print('  tags to remove: %s' % (', '.join(gone) or 'none (already gone)'))
    print('  tags kept:      %s' % ', '.join(tags))

    # Pages to take it off: each surface named, then a group left with none of its surfaces
    pages = list(remove)
    for group, children in GROUPS:
        if set(children) & set(remove) and not ({group} | set(children)) & set(tags):
            pages.append(group)
    changes = []
    for name in pages:
        collection = graphql(COLLECTION, {'h': handle(name)})['collectionByHandle']
        if not collection:
            print('  %s: no such page in the store' % name)
            continue
        listed = json.loads((collection['guides'] or {}).get('value') or '[]')
        if guide['id'] not in listed:
            print('  %s: not in its Guides list' % collection['title'])
            continue
        after = [guide_id for guide_id in listed if guide_id != guide['id']]
        print('  %s: take it out of the Guides list, at place %d of %d (leaves %d)' % (
            collection['title'], listed.index(guide['id']) + 1, len(listed), len(after)))
        changes.append((collection, after))

    if not apply:
        print('Read only. Run again with --apply to write this.')
        return
    if gone:
        check(graphql(SET_TAGS, {'id': guide['id'], 'article': {'tags': tags}})['articleUpdate'], 'Removing the tags')
    filled = [{'ownerId': collection['id'], 'namespace': 'custom', 'key': 'guides',
               'type': 'list.article_reference', 'value': json.dumps(after)}
              for collection, after in changes if after]
    emptied = [{'ownerId': collection['id'], 'namespace': 'custom', 'key': 'guides'}
               for collection, after in changes if not after]
    if filled:
        check(graphql(SET, {'fields': filled})['metafieldsSet'], 'Setting the Guides lists')
    if emptied:
        # A list left empty is cleared, so the page shows its group's guides (sections/fs-guides.liquid)
        check(graphql(CLEAR, {'fields': emptied})['metafieldsDelete'], 'Clearing the empty Guides lists')
    print('Written: %d tag%s removed, %d list%s changed.' % (
        len(gone), '' if len(gone) == 1 else 's', len(changes), '' if len(changes) == 1 else 's'))


if __name__ == '__main__':
    main()
