#!/usr/bin/env python3
"""
Adds the photos and the video the theme's sections use to the store, so the pages match the
design (the static build has grey placeholders in their place).

    python3 tools/setup_section_images.py --dry-run   say what would be done, change nothing
    python3 tools/setup_section_images.py             upload what is missing, set what differs
    python3 tools/setup_section_images.py --surfaces  the surface photos only, Files left alone
                                                      (with --dry-run too, to say only)

Two things:
- FILES go into Content > Files, so a template can name them in a setting
  ("shopify://shop_images/<file name>" for an image, "shopify://files/videos/<file name>" for a
  video). The templates are not touched here: each setting is written in the template JSON.
- SURFACES are set as the photo of a surface's collection (the home page's "Shop by surface"
  tiles, the Surfaces menu and the surface pages read the collection's photo).

Where they come from: Figma, page "Web designs v2" (the source images of the layers, not
re-saved) and page "Surface images" (each frame at its own size, saved as JPEG), kept in
data/section-images/ (git-ignored) under the names below; the hero video and its still are the
live site's, in source/assets/images/home/.

Safe to run again: a file whose name is already in Files is left alone, and a collection whose
photo is already the same picture is left alone. A collection's other photo is replaced: the
dry run names it.
"""

import os
import subprocess
import sys

from shopify_admin import ROOT, graphql

FOLDER = os.path.join(ROOT, 'data', 'section-images')

# file name, where it shows (template: section, setting), where it is in Figma
FILES = [
    ('home-selector-paving.jpg', 'Home: "Find the right product", the photo behind the box '
     '(index.json: selector, image)', 'section/product selector, 1393:178'),
    ('home-difference-before.jpg', 'Home: "See the difference", the before photo '
     '(index.json: why, before_image)', 'image/before, 1397:209'),
    ('home-difference-after.jpg', 'Home: "See the difference", the after photo '
     '(index.json: why, after_image)', 'image/after, 1397:207'),
    ('help-choosing-photo.png', 'Collection and surface pages: "Not sure which product you need?" '
     '(collection.json and collection.surface.json: help-choosing, image)', 'Frame 111, 640:352'),
    ('accessories-sprayer.png', 'Surface pages: the accessories band '
     '(collection.surface.json: promo, image)', 'section/accessories, 1272:12336'),
    ('problem-black-spot.jpg', 'Home: "Solve a problem", Black spot (index.json: problems, block image)',
     'section/solve a problem, 972:213'),
    ('problem-green-growth.png', 'Home: "Solve a problem", Green growth, moss & algae', '972:213'),
    ('problem-rust-marks.jpg', 'Home: "Solve a problem", Rust marks', '972:213'),
    ('problem-cement-haze.jpg', 'Home: "Solve a problem", Cement & grout haze', '972:213'),
    ('floorseal-banner-still-7s.jpg', 'Home: hero, the poster shown before the video plays '
     '(index.json: hero, image)', 'not in Figma: source/assets/images/home/'),
    ('floorseal-banner.mp4', 'Home: hero, the video (index.json: hero, video)',
     'not in Figma: source/assets/images/home/'),
]
HOME_FOLDER = os.path.join(ROOT, 'source', 'assets', 'images', 'home')

# collection handle, file: the photo of a surface's collection.
# Figma's "Surface images" page (1602:2): one 1000 x 1000 frame per surface, ordered by group,
# the first of each group being the group's own tile. A frame is named as the collection is,
# with "and" where the handle has nothing ("patio-and-paving" is /collections/patio-paving).
# Listed here in the page's order: all 37 surface collections, as they stood on 16 December
# 2026. The page's "Archive (not used)" section holds earlier photos and is not listed.
# A file is "surface-<frame name>.jpg". Shopify keeps a collection photo's file name when the
# photo is replaced, so the name does not say whether the store has the current picture: the
# two pictures are compared instead (same_picture).
# Some frames hold the same photo (Driveways and Block paving, the two limestones, the two
# renders, Concrete and Concrete floor, slate paving and slate tile, the porcelains); each
# still has its own file.
SURFACES = [
    # Patio & paving
    ('patio-paving', 'surface-patio-and-paving.jpg'),
    ('sandstone', 'surface-sandstone.jpg'),
    ('limestone-paving', 'surface-limestone-paving.jpg'),
    ('black-limestone', 'surface-black-limestone.jpg'),
    ('slate-paving', 'surface-slate-paving.jpg'),
    ('yorkstone-flagstone', 'surface-yorkstone-and-flagstone.jpg'),
    ('granite-paving', 'surface-granite-paving.jpg'),
    ('exterior-porcelain', 'surface-exterior-porcelain.jpg'),
    ('concrete-paving', 'surface-concrete-paving.jpg'),
    # Driveways
    ('driveways', 'surface-driveways.jpg'),
    ('block-paving', 'surface-block-paving.jpg'),
    ('tarmac', 'surface-tarmac.jpg'),
    ('resin-bound', 'surface-resin-bound.jpg'),
    ('concrete', 'surface-concrete.jpg'),
    # Interior floors & tiles
    ('interior-floors-tiles', 'surface-interior-floors-and-tiles.jpg'),
    ('natural-stone-floors', 'surface-natural-stone-floors.jpg'),
    ('travertine-tile', 'surface-travertine-tile.jpg'),
    ('limestone-tile', 'surface-limestone-tile.jpg'),
    ('slate-tile', 'surface-slate-tile.jpg'),
    ('victorian-tile', 'surface-victorian-tile.jpg'),
    ('quarry-tile', 'surface-quarry-tile.jpg'),
    ('terracotta', 'surface-terracotta.jpg'),
    ('marble', 'surface-marble.jpg'),
    ('terrazzo', 'surface-terrazzo.jpg'),
    ('vinyl', 'surface-vinyl.jpg'),
    ('porcelain-ceramic-tile', 'surface-porcelain-and-ceramic-tile.jpg'),
    ('concrete-floor', 'surface-concrete-floor.jpg'),
    ('granite', 'surface-granite.jpg'),
    # Brick, render & masonry
    ('brick-render-masonry', 'surface-brick-render-and-masonry.jpg'),
    ('exterior-brick', 'surface-exterior-brick.jpg'),
    ('interior-brick', 'surface-interior-brick.jpg'),
    ('render-masonry', 'surface-render-and-masonry.jpg'),
    # Roofs
    ('roofs', 'surface-roofs.jpg'),
    # Wood (Decking is not in the Surfaces menu)
    ('wood', 'surface-wood.jpg'),
    ('exterior-wood', 'surface-exterior-wood.jpg'),
    ('wood-floor', 'surface-wood-floor.jpg'),
    ('decking', 'surface-decking.jpg'),
]

FIND = '''query($q: String!) { files(first: 10, query: $q) { nodes { id fileStatus
  ... on MediaImage { image { url width height } } ... on Video { filename } } } }'''
COLLECTION = 'query($h: String!) { collectionByHandle(handle: $h) { id title image { url } } }'
SET_PHOTO = '''
mutation($input: CollectionInput!) {
  collectionUpdate(input: $input) { collection { image { url } } userErrors { field message } }
}'''
VIDEO_STATUS = 'query($id: ID!) { node(id: $id) { ... on Video { fileStatus fileErrors { message } } } }'


def in_files(name):
    """The file with exactly this name in Files, or None."""
    stem = os.path.splitext(name)[0]
    for node in graphql(FIND, {'q': 'filename:%s*' % stem})['files']['nodes']:
        url = (node.get('image') or {}).get('url') or ''
        if os.path.basename(url.split('?')[0]) == name or node.get('filename') == name:
            return node
    return None


def upload_video(path):
    """Adds a video to Files and waits until Shopify has processed it."""
    import time
    from shopify_files import CREATE, stage
    source = stage(path, 'VIDEO')
    result = graphql(CREATE, {'files': [{'originalSource': source, 'contentType': 'VIDEO',
                                         'filename': os.path.basename(path)}]})['fileCreate']
    if result['userErrors']:
        sys.exit('fileCreate failed: %s' % '; '.join(e['message'] for e in result['userErrors']))
    file_id = result['files'][0]['id']
    deadline = time.time() + 300
    while time.time() < deadline:
        node = graphql(VIDEO_STATUS, {'id': file_id})['node'] or {}
        if node.get('fileStatus') == 'READY':
            return file_id
        if node.get('fileStatus') == 'FAILED':
            sys.exit('Shopify could not process %s: %s'
                     % (path, '; '.join(e['message'] for e in node.get('fileErrors') or []) or 'no reason given'))
        time.sleep(3)
    sys.exit('Timed out waiting for Shopify to process %s' % path)


def file_of(url):
    return os.path.basename((url or '').split('?')[0])


def surface_photos(dry_run):
    print('\nSurface collection photos')
    for handle, name in SURFACES:
        path = os.path.join(FOLDER, name)
        found = graphql(COLLECTION, {'h': handle})['collectionByHandle']
        if not found:
            print('%s: no such collection' % handle)
            continue
        now = file_of((found['image'] or {}).get('url'))
        label = '%s (/collections/%s)' % (found['title'], handle)
        if not os.path.exists(path):
            print('%s\n  %s is not in data/section-images/: export it from Figma first' % (label, name))
            continue
        if now and same_picture(found['image']['url'], path):
            print('%s\n  already this picture (%s), left alone' % (label, now))
            continue
        what = 'replaces %s' % now if now else 'it has no photo now'
        if dry_run:
            print('%s\n  would set %s (%s); %s  [dry run]' % (label, name, size_of(path), what))
            continue
        from shopify_files import stage
        result = graphql(SET_PHOTO, {'input': {'id': found['id'], 'image': {'src': stage(path), 'altText': ''}}})
        errors = result['collectionUpdate']['userErrors']
        if errors:
            sys.exit('collectionUpdate failed for %s: %s' % (handle, '; '.join(e['message'] for e in errors)))
        print('%s\n  set %s; %s' % (label, name, what))


def tiny(path):
    """A picture as 16 x 16 pixels, as a list of (red, green, blue)."""
    import struct
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        out = os.path.join(folder, 'tiny.bmp')
        subprocess.run(['sips', '-z', '16', '16', '-s', 'format', 'bmp', path, '--out', out], capture_output=True)
        data = open(out, 'rb').read()
    start = struct.unpack('<I', data[10:14])[0]
    width, height = struct.unpack('<ii', data[18:26])
    step = struct.unpack('<H', data[28:30])[0] // 8
    row = (width * step + 3) // 4 * 4
    return [(data[i + 2], data[i + 1], data[i])
            for y in range(abs(height)) for x in range(width) for i in [start + y * row + x * step]]


def same_picture(url, path):
    """Whether the store's photo at this address is the picture in this file. Shopify saves a
    photo again in its own way, so the files never match byte for byte; shrunk to 16 x 16, the
    same picture differs by under 2 in 255 on average and another surface's by far more."""
    import tempfile
    import urllib.request
    with tempfile.NamedTemporaryFile(suffix='.jpg') as store:
        request = urllib.request.Request(url, headers={'User-Agent': 'curl/8'})
        store.write(urllib.request.urlopen(request).read())
        store.flush()
        a, b = tiny(store.name), tiny(path)
    return sum(abs(p - q) for one, two in zip(a, b) for p, q in zip(one, two)) / (len(a) * 3) < 4


def size_of(path):
    out = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', path], capture_output=True, text=True).stdout
    numbers = [line.split()[-1] for line in out.splitlines() if 'pixel' in line]
    return ' x '.join(numbers) if len(numbers) == 2 else 'size unknown'


def main():
    dry_run = '--dry-run' in sys.argv
    for name, where, figma in ([] if '--surfaces' in sys.argv else FILES):
        path = os.path.join(FOLDER, name)
        if not os.path.exists(path) and os.path.exists(os.path.join(HOME_FOLDER, name)):
            path = os.path.join(HOME_FOLDER, name)
        video = name.endswith('.mp4')
        print('%s\n  %s\n  Figma: %s' % (name, where, figma))
        found = in_files(name)
        if found:
            print('  in Files already, left alone')
            continue
        if not os.path.exists(path):
            print('  NOT in Files, and not on this machine either: export it from Figma first')
            continue
        detail = '%s%.1f MB' % ('' if video else size_of(path) + ', ', os.path.getsize(path) / 1e6)
        if dry_run:
            print('  would upload (%s)  [dry run]' % detail)
            continue
        if video:
            upload_video(path)
            print('  uploaded (%s)' % detail)
            continue
        from shopify_files import upload_local
        _, url = upload_local(path, alt='')
        print('  uploaded (%s): %s' % (detail, os.path.basename(url.split('?')[0])))
    surface_photos(dry_run)


if __name__ == '__main__':
    main()
