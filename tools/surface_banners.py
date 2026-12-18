#!/usr/bin/env python3
"""
The banner photo and colour of each surface page (Figma "Lifestyle images" and "Hero mock-ups
(lifestyle images)", page "Surface images", 18 December 2026).

    python3 tools/surface_banners.py crop              crop the photos on this machine; no store access
    python3 tools/surface_banners.py photos --dry-run  list what would be uploaded and set; change nothing
    python3 tools/surface_banners.py photos            upload the photos and set them on the surfaces
    python3 tools/surface_banners.py colours --dry-run list the colours that would be set; change nothing
    python3 tools/surface_banners.py colours           set the colours

crop reads data/surface-banners/original/<figma name>.jpg (the photos as uploaded to Figma,
3061 x 1312) and writes data/surface-banners/cropped/<handle>-banner.jpg. The banner is far
wider than the photo, and each mock-up shows a different band of its photo (62% of its height).
The crop keeps as much of the photo as fits evenly above and below the middle of that band, so
the page, which centres the photo, shows the designer's band at 1440 and stays centred on it at
every other width. Saved 2880 wide, the widest the page asks for.

photos adds each cropped photo to Files and puts it in the surface's "Surface: banner photo"
field (custom.banner_image). colours fills "Surface: hero colour" (custom.surface_colour).
The five group pages have no mock-up of their own: each takes the photo and colour of the
surface whose label carries the group's name in Figma (GROUPS below).

Both only fill a field that is empty, read just before writing: a photo or colour already on a
surface is left as it is and reported, so a change made in the admin is never overwritten.
Nothing else on a collection is touched. Safe to run again.
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGINAL = os.path.join(ROOT, 'data', 'surface-banners', 'original')
CROPPED = os.path.join(ROOT, 'data', 'surface-banners', 'cropped')

SOURCE_WIDTH, SOURCE_HEIGHT = 3061, 1312
BAND = 0.6222          # the share of the photo's height a mock-up shows
OUTPUT_WIDTH = 2880

# Figma frame name (hero/<name>, <name>-lifestyle), the collection's handle, the colour in the
# mock-up's label, and where the band the mock-up shows starts, as a share of the photo's height
SURFACES = [
    ('sandstone', 'sandstone', '#756C61', 0.1258),
    ('limestone-paving', 'limestone-paving', '#74706A', 0.1587),
    ('black-limestone', 'black-limestone', '#3F4247', 0.1134),
    ('slate-paving', 'slate-paving', '#4F5963', 0.0378),
    ('yorkstone-and-flagstone', 'yorkstone-flagstone', '#4E463D', 0.1134),
    ('granite-paving', 'granite-paving', '#63676D', 0.0756),
    ('exterior-porcelain', 'exterior-porcelain', '#736F6B', 0.1889),
    ('concrete-paving', 'concrete-paving', '#6E685D', 0.0189),
    ('block-paving', 'block-paving', '#7A6A5C', 0.1322),
    ('tarmac', 'tarmac', '#35363A', 0.0945),
    ('resin-bound', 'resin-bound', '#84643F', 0.1134),
    ('concrete', 'concrete', '#666B6E', 0.1322),
    ('natural-stone-floors', 'natural-stone-floors', '#786A53', 0.0756),
    ('travertine-tile', 'travertine-tile', '#826950', 0.0756),
    ('limestone-tile', 'limestone-tile', '#776B5E', 0.0567),
    ('slate-tile', 'slate-tile', '#434B57', 0.0378),
    ('victorian-tile', 'victorian-tile', '#7A5A4B', 0.1322),
    ('quarry-tile', 'quarry-tile', '#874C40', 0.0756),
    ('terracotta', 'terracotta', '#9C5C3E', 0.0756),
    ('marble', 'marble', '#696D73', 0.2267),
    ('terrazzo', 'terrazzo', '#7E684E', 0.17),
    ('vinyl', 'vinyl', '#716A66', 0.0756),
    ('porcelain-and-ceramic-tile', 'porcelain-ceramic-tile', '#6D6A66', 0.1322),
    ('concrete-floor', 'concrete-floor', '#5F6467', 0.272),
    ('granite', 'granite', '#5C5F63', 0.1322),
    ('exterior-brick', 'exterior-brick', '#864A3C', 0.1889),
    ('interior-brick', 'interior-brick', '#8F563E', 0.1889),
    ('render-and-masonry', 'render-masonry', '#786D60', 0.1889),
    ('roofs', 'roofs', '#535D69', 0.1889),
    ('exterior-wood', 'exterior-wood', '#8C602E', 0.1889),
    ('wood-floor', 'wood-floor', '#875830', 0.0378),
    ('decking', 'decking', '#85602F', 0.0),
]

# A group's handle and the surface it takes its photo and colour from
GROUPS = [
    ('patio-paving', 'sandstone'),
    ('driveways', 'block-paving'),
    ('interior-floors-tiles', 'natural-stone-floors'),
    ('brick-render-masonry', 'exterior-brick'),
    ('wood', 'exterior-wood'),
]

COLOUR = {handle: colour for _, handle, colour, _ in SURFACES}


def pages():
    """Every surface page as (handle, the surface whose photo and colour it has)."""
    return [(handle, handle) for _, handle, _, _ in SURFACES] + GROUPS


def cropped_path(handle):
    return os.path.join(CROPPED, '%s-banner.jpg' % handle)


def band(start):
    """Top and height, in pixels, of the part of the photo to keep."""
    middle = (start + BAND / 2) * SOURCE_HEIGHT
    half = min(middle, SOURCE_HEIGHT - middle)
    top = max(0, int(round(middle - half)))
    height = min(SOURCE_HEIGHT - top, int(round(half * 2)))
    return top, height


def size(path):
    out = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', path],
                         capture_output=True, text=True, check=True).stdout
    values = {line.split(':')[0].strip(): int(line.split(':')[1]) for line in out.splitlines() if 'pixel' in line}
    return values['pixelWidth'], values['pixelHeight']


def crop():
    os.makedirs(CROPPED, exist_ok=True)
    for name, handle, _, start in SURFACES:
        source = os.path.join(ORIGINAL, '%s.jpg' % name)
        if not os.path.exists(source):
            sys.exit('Stopped: no photo %s' % source)
        if size(source) != (SOURCE_WIDTH, SOURCE_HEIGHT):
            sys.exit('Stopped: %s is %dx%d, not %dx%d' % ((source,) + size(source) + (SOURCE_WIDTH, SOURCE_HEIGHT)))
        top, height = band(start)
        target = cropped_path(handle)
        # ImageMagick, not sips: sips crops from the middle when the offset is 0, 0
        subprocess.run(['magick', source, '-crop', '%dx%d+0+%d' % (SOURCE_WIDTH, height, top), '+repage',
                        '-resize', '%dx' % OUTPUT_WIDTH, '+profile', '!icc,*', '-quality', '85', target],
                       capture_output=True, check=True)
        width, out_height = size(target)
        print('%-26s rows %4d to %4d of %d  ->  %d x %d, %d KB' % (
            handle, top, top + height, SOURCE_HEIGHT, width, out_height, os.path.getsize(target) // 1024))


READ = '''query($handle: String!) { collectionByHandle(handle: $handle) { id title templateSuffix
  photo: metafield(namespace: "custom", key: "banner_image") { value }
  colour: metafield(namespace: "custom", key: "surface_colour") { value } } }'''
SET = '''mutation($metafields: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $metafields) {
  metafields { key value } userErrors { field message } } }'''
DEFINITION = '''{ metafieldDefinitions(first: 5, ownerType: COLLECTION, namespace: "custom", key: "banner_image") {
  nodes { key name type { name } } } }'''


def read(handle):
    from shopify_admin import graphql
    data = graphql(READ, {'handle': handle})
    collection = data.get('data', data)['collectionByHandle']
    if not collection:
        sys.exit('Stopped: no collection %s' % handle)
    if collection['templateSuffix'] != 'surface':
        sys.exit('Stopped: %s is not a surface page' % handle)
    return collection


def write(collection, key, kind, value):
    from shopify_admin import graphql
    data = graphql(SET, {'metafields': [{'ownerId': collection['id'], 'namespace': 'custom',
                                         'key': key, 'type': kind, 'value': value}]})
    result = data.get('data', data)['metafieldsSet']
    if result['userErrors']:
        sys.exit('Stopped at %s: %s' % (collection['title'], '; '.join(e['message'] for e in result['userErrors'])))


def photos(dry_run):
    from shopify_admin import graphql
    data = graphql(DEFINITION)
    have_field = bool(data.get('data', data)['metafieldDefinitions']['nodes'])
    if not have_field:
        print('The field "Surface: banner photo" does not exist yet (tools/setup_fields.py adds it).')
        if not dry_run:
            sys.exit('Stopped: add the field first.')
    for _, handle, _, _ in SURFACES:
        if not os.path.exists(cropped_path(handle)):
            sys.exit('Stopped: no cropped photo for %s. Run "crop" first.' % handle)

    uploaded = {}   # surface handle -> file id, so a group shares its surface's file
    done = left = 0
    for handle, source in pages():
        collection = read(handle)
        name = os.path.basename(cropped_path(source))
        if collection['photo'] and collection['photo']['value']:
            print('  has one, left   %-26s %s' % (collection['title'], collection['photo']['value']))
            left += 1
            continue
        if dry_run:
            how = 'the same file as above' if source in uploaded else 'upload'
            uploaded.setdefault(source, True)
            print('  would set       %-26s %s  (%s)' % (collection['title'], name, how))
            done += 1
            continue
        if source not in uploaded:
            from shopify_files import upload_local
            uploaded[source] = upload_local(cropped_path(source), content_type='IMAGE')[0]
        # Read again: the upload takes a few seconds
        if (read(handle)['photo'] or {}).get('value'):
            print('  set meanwhile, left %s' % collection['title'])
            left += 1
            continue
        write(collection, 'banner_image', 'file_reference', uploaded[source])
        print('  set             %-26s %s' % (collection['title'], name))
        done += 1
    print('\n%s %d. Left as they are: %d. Files %s: %d.' % (
        'Would set' if dry_run else 'Set', done, left, 'to upload' if dry_run else 'uploaded', len(uploaded)))


def colours(dry_run):
    done = same = left = 0
    for handle, source in pages():
        collection = read(handle)
        wanted = COLOUR[source]
        now = (collection['colour'] or {}).get('value')
        if now and now.upper() == wanted:
            print('  already         %-26s %s' % (collection['title'], now))
            same += 1
        elif now:
            print('  DIFFERENT, left %-26s has %s, the mock-up has %s' % (collection['title'], now, wanted))
            left += 1
        elif dry_run:
            print('  would set       %-26s %s' % (collection['title'], wanted))
            done += 1
        else:
            write(collection, 'surface_colour', 'color', wanted)
            print('  set             %-26s %s' % (collection['title'], wanted))
            done += 1
    print('\n%s %d. Already right: %d. Different and left: %d.' % ('Would set' if dry_run else 'Set', done, same, left))


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else ''
    dry_run = '--dry-run' in sys.argv
    if command == 'crop':
        crop()
    elif command in ('photos', 'colours'):
        print('Dry run: nothing will be changed.\n' if dry_run else '')
        (photos if command == 'photos' else colours)(dry_run)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
