#!/usr/bin/env python3
"""
Puts the delivered gallery captions on the product images already in the store.

The captions come from the delivered list (product,image,caption,note,client source file; see
docs/image-delivery.md). Each row's "image" is the Figma frame name, which is the file name the
image was uploaded with (Shopify may add _<id> to it). The caption is copied as it is, and is
stored as the image's alt text, "Caption: <caption>": the product gallery shows that text over
the photo (sections/fs-product-buy.liquid). The same rule as tools/images.py, for images that
were uploaded before the list arrived.

    python3 tools/apply_captions.py path/to/captions.csv            what would change (reads only)
    python3 tools/apply_captions.py path/to/captions.csv --apply    write it to the store

Rows with no image name (client files that aren't in Figma) are left out. An image whose alt
already says the same is skipped. Notes in the list (possible typos) are printed for review;
the caption is still copied as it is.
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402

PRODUCTS = '''query($c: String) { products(first: 50, after: $c) {
  pageInfo { hasNextPage endCursor }
  nodes { handle status media(first: 50) { nodes { id alt ... on MediaImage { image { url } } } } } } }'''
UPDATE = '''mutation($files: [FileUpdateInput!]!) { fileUpdate(files: $files) {
  files { id } userErrors { field message } } }'''
UPLOAD_SUFFIX = re.compile(r'_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')


def stem(url):
    name = os.path.splitext(url.split('?')[0].rsplit('/', 1)[-1])[0]
    return UPLOAD_SUFFIX.sub('', name).lower()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    apply = '--apply' in sys.argv[1:]

    with open(args[0], encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    captions, notes = {}, []
    for row in rows:
        image = (row.get('image') or '').strip().lower()
        caption = (row.get('caption') or '').strip()
        if not image or not caption:
            continue
        captions[image] = caption
        if (row.get('note') or '').strip():
            notes.append((image, row['note'].strip()))

    media, cursor = {}, None
    while True:
        page = graphql(PRODUCTS, {'c': cursor})['products']
        for product in page['nodes']:
            if product['status'] != 'ACTIVE' or product['handle'].startswith('test-'):
                continue
            for item in product['media']['nodes']:
                if item.get('image'):
                    media.setdefault(stem(item['image']['url']), []).append(item)
        if not page['pageInfo']['hasNextPage']:
            break
        cursor = page['pageInfo']['endCursor']

    changes, same, missing = [], 0, []
    for image, caption in captions.items():
        found = media.get(image)
        if not found:
            missing.append(image)
            continue
        alt = 'Caption: ' + caption
        for item in found:
            if item['alt'] == alt:
                same += 1
            else:
                changes.append((image, item, alt))

    for image, item, alt in changes:
        print('%-50s %s' % (image, alt))
    print()
    print('Captions in the list: %d. To set: %d. Already set: %d. Not in the store: %d%s' % (
        len(captions), len(changes), same, len(missing), (' (' + ', '.join(missing) + ')') if missing else ''))
    if notes:
        print('\nNotes in the list (captions copied as they are):')
        for image, note in notes:
            print('  %s: %s' % (image, note))

    if not apply:
        print('\nRead only. Run again with --apply to write these captions.')
        return

    failed = 0
    for i in range(0, len(changes), 25):
        files = [{'id': item['id'], 'alt': alt} for _, item, alt in changes[i:i + 25]]
        errors = graphql(UPDATE, {'files': files})['fileUpdate']['userErrors']
        for error in errors:
            print('  FAILED %s: %s' % (error['field'], error['message']))
        failed += len(errors)
    print('\nWritten: %d captions%s.' % (len(changes), ', with %d errors' % failed if failed else ''))


if __name__ == '__main__':
    main()
