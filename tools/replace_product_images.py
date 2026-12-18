#!/usr/bin/env python3
"""
Replaces product images already in the store with new exports of the same name, in place.

For a re-export of images that are already on the products (for example the packshots of
8 December, which went out with a grey background by mistake). Each image is matched by its
file name (the Figma frame name; Shopify may add _<id> when it stores it), and its file is
swapped with fileUpdate: the image keeps its id, its place in the gallery, its alt text or
caption, and the size (variant) it is set on. Nothing is added or removed.

    python3 tools/replace_product_images.py NEW_FOLDER --was OLD_FOLDER           reads only
    python3 tools/replace_product_images.py NEW_FOLDER --was OLD_FOLDER --apply   replace them

--was: the folder the store's images were uploaded from. Only files that differ from their copy
there are replaced (unchanged ones are left alone). Without it, every file in NEW_FOLDER that
matches an image in the store is replaced.
TEST products (handle starting "test-") are left alone.

For one image on one product, use tools/replace_product_image.py: it names the product, and stops
when the product has no image of that name or more than one.
"""
import filecmp
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402
from shopify_files import stage  # noqa: E402

PRODUCTS = '''query($c: String) { products(first: 50, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { handle status media(first: 50) { nodes { id ... on MediaImage { image { url } } } } } } }'''
UPDATE = '''mutation($files: [FileUpdateInput!]!) { fileUpdate(files: $files) {
  files { id fileStatus } userErrors { field message } } }'''
STATUS = '''query($ids: [ID!]!) { nodes(ids: $ids) { ... on MediaImage { id fileStatus } } }'''
UPLOAD_SUFFIX = re.compile(r'_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')
IMAGE_TYPES = ('.png', '.jpg', '.jpeg', '.webp')


def stem(name):
    base = os.path.splitext(name.split('?')[0].rsplit('/', 1)[-1])[0]
    return UPLOAD_SUFFIX.sub('', base).lower()


def main():
    args = sys.argv[1:]
    folder = next((a for i, a in enumerate(args) if not a.startswith('--') and (i == 0 or args[i - 1] != '--was')), None)
    if not folder:
        sys.exit(__doc__)
    was = args[args.index('--was') + 1] if '--was' in args else None
    apply = '--apply' in args

    files, unchanged = {}, 0
    for name in sorted(os.listdir(folder)):
        if not name.lower().endswith(IMAGE_TYPES):
            continue
        path = os.path.join(folder, name)
        old = os.path.join(was, name) if was else None
        if old and os.path.exists(old) and filecmp.cmp(path, old, shallow=False):
            unchanged += 1
            continue
        files[stem(name)] = path

    media, cursor = {}, None
    while True:
        page = graphql(PRODUCTS, {'c': cursor})['products']
        for product in page['nodes']:
            if product['status'] == 'ARCHIVED' or product['handle'].startswith('test-'):
                continue
            for item in product['media']['nodes']:
                if item.get('image'):
                    media.setdefault(stem(item['image']['url']), []).append((product['handle'], item['id']))
        if not page['pageInfo']['hasNextPage']:
            break
        cursor = page['pageInfo']['endCursor']

    to_replace, not_in_store = [], []
    for key, path in files.items():
        if key not in media:
            not_in_store.append(os.path.basename(path))
        for handle, media_id in media.get(key, []):
            to_replace.append((handle, media_id, path))

    for handle, media_id, path in to_replace:
        print('%-45s %s' % (handle, os.path.basename(path)))
    print()
    print('Changed files: %d%s. Images to replace: %d. Not on any product: %d%s' % (
        len(files), (' (%d unchanged, left alone)' % unchanged) if was else '', len(to_replace),
        len(not_in_store), (' (' + ', '.join(not_in_store) + ')') if not_in_store else ''))

    if not apply:
        print('Read only. Run again with --apply to replace these images.')
        return

    failed, pending = 0, []
    for number, (handle, media_id, path) in enumerate(to_replace, 1):
        result = graphql(UPDATE, {'files': [{'id': media_id, 'originalSource': stage(path)}]})['fileUpdate']
        for error in result['userErrors']:
            print('  FAILED %s %s: %s' % (handle, os.path.basename(path), error['message']))
            failed += 1
        if not result['userErrors']:
            pending.append(media_id)
        if number % 20 == 0:
            print('  %d of %d sent' % (number, len(to_replace)))

    # Shopify processes the new files in the background: wait until each is ready
    deadline = time.time() + 600
    while pending and time.time() < deadline:
        time.sleep(5)
        still = []
        for i in range(0, len(pending), 100):
            for node in graphql(STATUS, {'ids': pending[i:i + 100]})['nodes']:
                if node and node['fileStatus'] == 'FAILED':
                    print('  FAILED processing %s' % node['id'])
                    failed += 1
                elif node and node['fileStatus'] != 'READY':
                    still.append(node['id'])
        pending = still
    print('\nReplaced: %d images%s%s.' % (
        len(to_replace) - failed - len(pending), ', %d failed' % failed if failed else '',
        ', %d still processing' % len(pending) if pending else ''))


if __name__ == '__main__':
    main()
