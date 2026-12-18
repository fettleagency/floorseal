#!/usr/bin/env python3
"""
Replaces one image on a product with a newer file of the same name, in place.

    python3 tools/replace_product_image.py HANDLE FILE [--apply]

Without --apply it reads the store and lists what it would do. FILE is the new export, named
after its Figma frame on the "Product images" page (e.g. stone-pro-spor-5-with-sprayer.png).
The product's image with that name is given the new picture: it keeps its place in the gallery,
its alt text and any size it is set on. No image is added or removed. The old picture is not
kept by Shopify, so keep a copy of it before applying.

Stops if the product has no image of that name, or more than one.

For a whole folder of re-exported images across every product, use tools/replace_product_images.py.
This one is for a single image on a single product, and refuses to guess.
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_product_images import stem  # noqa: E402
from shopify_admin import graphql  # noqa: E402
from shopify_files import stage  # noqa: E402

PRODUCT = '''query($handle: String!) { productByHandle(handle: $handle) { id title
  media(first: 60) { nodes { id alt ... on MediaImage { image { url width height } } } } } }'''
REPLACE = '''mutation($files: [FileUpdateInput!]!) { fileUpdate(files: $files) {
  files { id fileStatus } userErrors { field message } } }'''
STATUS = '''query($id: ID!) { node(id: $id) { ... on MediaImage {
  fileStatus image { url width height } fileErrors { message } } } }'''


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = {a for a in sys.argv[1:] if a.startswith('--')}
    if len(args) != 2 or flags - {'--apply'}:
        sys.exit(__doc__)
    handle, path = args
    apply = '--apply' in flags
    if not os.path.isfile(path):
        sys.exit('Stopped: %s is not a file' % path)
    print('Applying.\n' if apply else 'Dry run: nothing will be changed.\n')

    product = graphql(PRODUCT, {'handle': handle})['productByHandle']
    if not product:
        sys.exit('Stopped: no product with the handle %s' % handle)
    images = [node for node in product['media']['nodes'] if node.get('image')]
    wanted = stem(os.path.basename(path))
    matches = [(position, node) for position, node in enumerate(images, 1) if stem(node['image']['url']) == wanted]
    if len(matches) != 1:
        sys.exit('Stopped: %s has %d images named %s' % (product['title'], len(matches), wanted))
    position, node = matches[0]
    image = node['image']
    print('%s: image %d of %d is %s (%d x %d, alt text "%s")'
          % (product['title'], position, len(images), wanted, image['width'], image['height'], node.get('alt') or ''))
    if not apply:
        print('  would replace its picture with %s (%d bytes)' % (path, os.path.getsize(path)))
        return

    result = graphql(REPLACE, {'files': [{'id': node['id'], 'originalSource': stage(path)}]})['fileUpdate']
    if result['userErrors']:
        sys.exit('Replacing the picture failed: %s' % '; '.join(e['message'] for e in result['userErrors']))
    deadline = time.time() + 120
    while time.time() < deadline:
        now = graphql(STATUS, {'id': node['id']})['node'] or {}
        new_url = (now.get('image') or {}).get('url')
        if now.get('fileStatus') == 'READY' and new_url and new_url != image['url']:
            print('  replaced: %s (%d x %d)' % (now['image']['url'], now['image']['width'], now['image']['height']))
            return
        if now.get('fileStatus') == 'FAILED':
            sys.exit('Shopify could not process the new picture: %s'
                     % ('; '.join(e['message'] for e in now.get('fileErrors') or []) or 'no reason given'))
        time.sleep(2)
    sys.exit('Timed out waiting for Shopify to process the new picture')


if __name__ == '__main__':
    main()
