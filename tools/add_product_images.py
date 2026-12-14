#!/usr/bin/env python3
"""
Adds two images that the product import does not place, because their names end in no size's SKU.

    python3 tools/add_product_images.py FOLDER --stone-pro [--apply]
    python3 tools/add_product_images.py FOLDER --samples [--apply]

Without --apply it reads the store and lists what it would do. FOLDER holds the two exports,
named after their Figma frames on the "Product images" page:

    stone-pro-spor-5-with-sprayer.png   added to Stone Pro as its second image, after the bottle
    sample-pot.png                      uploaded once, added to every product with a size named
                                        "... Sample" as its last image, and set as that size's image

The sample pot goes last so it is never a product's card image. The product page opens on the
first full size, not the sample (sections/fs-product-buy.liquid), so the pot only shows once the
sample is chosen. Put that theme change live before running --samples.

Safe to run again: an image a product already has is not added twice. Nothing is removed.
TEST products (handle starting "test-") are left alone.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402
from shopify_files import upload_local  # noqa: E402

STONE_PRO = ('stone-pro', 'stone-pro-spor-5-with-sprayer.png', 'Stone Pro with hand sprayer')
SAMPLE = ('sample-pot.png', '100ml sample')

PRODUCTS = '''query($c: String) { products(first: 50, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { id handle title
    media(first: 60) { nodes { id ... on MediaImage { image { url } } } }
    variants(first: 30) { nodes { id title sku media(first: 2) { nodes { id } } } } } } }'''
FILES = '''query($q: String!) { files(first: 10, query: $q) { nodes {
  ... on MediaImage { id image { url } } } } }'''
ATTACH = '''mutation($files: [FileUpdateInput!]!) { fileUpdate(files: $files) {
  files { id } userErrors { field message } } }'''
REORDER = '''mutation($id: ID!, $moves: [MoveInput!]!) { productReorderMedia(id: $id, moves: $moves) {
  job { id } userErrors: mediaUserErrors { field message } } }'''
SET_IMAGE = '''mutation($id: ID!, $media: [ProductVariantAppendMediaInput!]!) {
  productVariantAppendMedia(productId: $id, variantMedia: $media) { userErrors { field message } } }'''
UPLOAD_SUFFIX = re.compile(r'_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')


def stem(name):
    base = os.path.splitext(name.split('?')[0].rsplit('/', 1)[-1])[0]
    return UPLOAD_SUFFIX.sub('', base).lower()


def products():
    found, cursor = [], None
    while True:
        page = graphql(PRODUCTS, {'c': cursor})['products']
        found += [node for node in page['nodes'] if not node['handle'].startswith('test-')]
        if not page['pageInfo']['hasNextPage']:
            return found
        cursor = page['pageInfo']['endCursor']


def image_names(product):
    return [stem((node.get('image') or {}).get('url') or '') for node in product['media']['nodes']]


def check(result, doing):
    if result['userErrors']:
        sys.exit('%s failed: %s' % (doing, '; '.join(e['message'] for e in result['userErrors'])))


def in_files(filename):
    """The id of an image already in Files under this name, so a second run does not upload again."""
    wanted = stem(filename)
    for node in graphql(FILES, {'q': 'filename:%s' % wanted})['files']['nodes']:
        if node and stem((node.get('image') or {}).get('url') or '') == wanted:
            return node['id']
    return None


def file_id(path, alt, apply):
    name = os.path.basename(path)
    found = in_files(name)
    if found:
        print('  in Files already: %s' % name)
        return found
    if not apply:
        print('  would upload to Files: %s (alt text "%s")' % (name, alt))
        return None
    uploaded = upload_local(path, 'IMAGE', alt)[0]
    print('  uploaded to Files: %s' % name)
    return uploaded


def stone_pro(folder, everything, apply):
    handle, filename, alt = STONE_PRO
    product = next(p for p in everything if p['handle'] == handle)
    names = image_names(product)
    print('%s: %d images now, first is %s' % (product['title'], len(names), names[0] if names else 'none'))
    if stem(filename) in names:
        print('  already has %s; nothing to do' % filename)
        return
    media = file_id(os.path.join(folder, filename), alt, apply)
    if not apply:
        print('  would add it to %s as image 2 of %d, after %s' % (product['title'], len(names) + 1, names[0]))
        return
    check(graphql(ATTACH, {'files': [{'id': media, 'referencesToAdd': [product['id']]}]})['fileUpdate'], 'Adding the image')
    check(graphql(REORDER, {'id': product['id'], 'moves': [{'id': media, 'newPosition': '1'}]})['productReorderMedia'],
          'Moving it to second place')
    print('  added to %s as image 2' % product['title'])


def samples(folder, everything, apply):
    filename, alt = SAMPLE
    rows = []
    for product in everything:
        for size in product['variants']['nodes']:
            if 'sample' in size['title'].lower() and len(product['variants']['nodes']) > 1:
                rows.append((product, size))
    print('%d sample sizes on %d products' % (len(rows), len({p['id'] for p, _ in rows})))
    media = file_id(os.path.join(folder, filename), alt, apply)
    to_add = [p for p, _ in rows if stem(filename) not in image_names(p)]
    to_set = [(p, s) for p, s in rows if not s['media']['nodes']]
    has_other = [(p, s) for p, s in rows if s['media']['nodes'] and s['media']['nodes'][0]['id'] != media]
    for product, size in has_other:
        print('  left alone, the size has another image: %s, %s' % (product['title'], size['title']))
    for product, size in rows:
        doing = []
        if product in to_add:
            doing.append('add as image %d of %d' % (len(image_names(product)) + 1, len(image_names(product)) + 1))
        if (product, size) in to_set:
            doing.append('set on "%s" (%s)' % (size['title'], size['sku']))
        print('  %-46s %s' % (product['title'][:46], '; '.join(doing) or 'nothing to do'))
    if not apply:
        print('Would add the image to %d products and set it on %d sizes.' % (len(to_add), len(to_set)))
        return
    if to_add:
        check(graphql(ATTACH, {'files': [{'id': media, 'referencesToAdd': [p['id'] for p in to_add]}]})['fileUpdate'],
              'Adding the image to the products')
    for product, size in to_set:
        check(graphql(SET_IMAGE, {'id': product['id'], 'media': [{'variantId': size['id'], 'mediaIds': [media]}]})
              ['productVariantAppendMedia'], 'Setting the image on %s' % product['title'])
    print('Added the image to %d products and set it on %d sizes.' % (len(to_add), len(to_set)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = {a for a in sys.argv[1:] if a.startswith('--')}
    if len(args) != 1 or not flags & {'--stone-pro', '--samples'} or flags - {'--stone-pro', '--samples', '--apply'}:
        sys.exit(__doc__)
    folder, apply = args[0], '--apply' in flags
    for name in ([STONE_PRO[1]] if '--stone-pro' in flags else []) + ([SAMPLE[0]] if '--samples' in flags else []):
        if not os.path.isfile(os.path.join(folder, name)):
            sys.exit('Stopped: %s is not in %s' % (name, folder))
    print('Applying.\n' if apply else 'Dry run: nothing will be changed.\n')
    everything = products()
    if '--stone-pro' in flags:
        stone_pro(folder, everything, apply)
    if '--samples' in flags:
        samples(folder, everything, apply)


if __name__ == '__main__':
    main()
