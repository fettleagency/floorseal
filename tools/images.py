#!/usr/bin/env python3
"""
Reads a delivered image folder (laid out as in docs/image-delivery.md) and matches each file to
a product size, a product gallery, a guide or a surface. Read-only: it changes nothing.

    python3 tools/images.py path/to/floorseal-images     report what matches and what doesn't

The folder:
    products/   <product>-<sku>.png packshots, <product>-gallery-<n>.jpg gallery photos
    guides/     <guide>-main.jpg, <guide>-<n>.jpg (images in the guide's text, in order); the
                Figma frame names <guide>-hero and <guide>-image-<n> work too
    surfaces/   <surface>.jpg (one texture photo per surface)
    captions.csv   file,caption,alt (file without its extension). "image" works in place of
                   "file", a "note" column is shown in the report, and other columns are ignored.

Packshots are matched on the SKU at the end of the name, so the product part of the name only
has to be close. Anything that matches nothing is reported, never guessed.

The product importer uses this with --images (tools/import_products.py).
"""

import collections
import csv
import os
import re
import sys

EXTENSIONS = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}
GALLERY = re.compile(r'^(.+)-gallery-(\d+)$')
# <guide>-main / <guide>-<n>, or the Figma "Guide images" frame names <guide>-hero / <guide>-image-<n>
GUIDE = re.compile(r'^(.+?)-(main|hero|(?:image-)?\d+)$')


def slug(text):
    """A name as the folder spells it: lower case, "and" for "&", hyphens between words."""
    return re.sub(r'[^a-z0-9]+', '-', (text or '').lower().replace('&', ' and ')).strip('-')


def mime_type(path):
    return EXTENSIONS[os.path.splitext(path)[1].lower()]


class Delivery:
    def __init__(self, root):
        if not os.path.isdir(root):
            sys.exit('No folder at %s' % root)
        self.root = root
        self.problems = []
        self.packshots = {}                          # file name (no extension) -> path
        self.gallery = collections.defaultdict(dict)  # product slug -> {n: path}
        self.guides = collections.defaultdict(dict)   # guide slug -> {'main' or n: path}
        self.surfaces = {}                           # surface slug -> path
        self.captions = {}                           # file name -> (caption, alt)
        self.caption_notes = []                      # (file name, note) from a "note" column
        self.caption_rows_without_file = 0
        self.captions_waiting = []                   # captions for images not in the folder (yet)

        for stem, path in self._files('products'):
            match = GALLERY.match(stem)
            if match:
                self.gallery[match.group(1)][int(match.group(2))] = path
            else:
                self.packshots[stem] = path
        for stem, path in self._files('guides'):
            match = GUIDE.match(stem)
            if not match:
                self.problems.append('guides/%s: the name should end in -main (or -hero) or -<number> (or -image-<number>)' % os.path.basename(path))
                continue
            key = match.group(2)
            self.guides[match.group(1)]['main' if key in ('main', 'hero') else int(key.rsplit('-', 1)[-1])] = path
        for stem, path in self._files('surfaces'):
            self.surfaces[stem] = path
        for product, numbered in self.gallery.items():
            self._check_numbers('products/%s-gallery-' % product, numbered)
        for guide, images in self.guides.items():
            self._check_numbers('guides/%s-' % guide, {k: v for k, v in images.items() if k != 'main'})
        self._read_captions()

    def _files(self, folder):
        """(name without extension, path) for each image in a subfolder, in name order."""
        directory = os.path.join(self.root, folder)
        if not os.path.isdir(directory):
            return []
        seen, files = {}, []
        for name in sorted(os.listdir(directory)):
            path = os.path.join(directory, name)
            stem, extension = os.path.splitext(name)
            if name.startswith('.') or os.path.isdir(path):
                continue
            if extension.lower() not in EXTENSIONS:
                self.problems.append('%s/%s: not a PNG, JPG or WebP, so left out' % (folder, name))
                continue
            if stem != stem.lower() or ' ' in stem:
                self.problems.append('%s/%s: names are lower case with hyphens; read as %s' % (folder, name, slug(stem)))
                stem = slug(stem)
            if stem in seen:
                self.problems.append('%s/%s: the same name as %s, so left out' % (folder, name, os.path.basename(seen[stem])))
                continue
            seen[stem] = path
            files.append((stem, path))
        return files

    def _check_numbers(self, prefix, numbered):
        if numbered and sorted(numbered) != list(range(1, len(numbered) + 1)):
            self.problems.append('%s…: numbered %s, not 1 to %d with no gaps (the order still follows the numbers)'
                                 % (prefix, ', '.join(map(str, sorted(numbered))), len(numbered)))

    def _read_captions(self):
        path = os.path.join(self.root, 'captions.csv')
        if not os.path.exists(path):
            return
        with open(path, encoding='utf-8-sig', newline='') as handle:
            sample = handle.read(2048)
            handle.seek(0)
            dialect = csv.Sniffer().sniff(sample, delimiters=',;\t') if sample.strip() else csv.excel
            rows = list(csv.reader(handle, dialect))
        if not rows:
            return
        header = [cell.strip().lower() for cell in rows[0]]
        if 'file' not in header and 'image' in header:
            header[header.index('image')] = 'file'
        if 'file' not in header:
            self.problems.append('captions.csv: the first row should be the headings file,caption,alt')
            return
        column = {name: header.index(name) for name in ('file', 'caption', 'alt', 'note') if name in header}

        def cell(row, name):
            index = column.get(name)
            return row[index].strip() if index is not None and index < len(row) else ''

        known = self.all_names()
        for number, row in enumerate(rows[1:], 2):
            name = os.path.splitext(cell(row, 'file'))[0]
            if not name:
                if any(cell.strip() for cell in row):
                    self.caption_rows_without_file += 1
                continue
            if cell(row, 'note'):
                self.caption_notes.append((name, cell(row, 'note')))
            if name in self.captions:
                self.problems.append('captions.csv row %d: %s is listed twice; the first row is used' % (number, name))
                continue
            if name not in known:
                self.captions_waiting.append(name)
            self.captions[name] = (cell(row, 'caption'), cell(row, 'alt'))

    def all_names(self):
        names = set(self.packshots) | set(self.surfaces)
        names |= {'%s-gallery-%d' % (product, n) for product, numbered in self.gallery.items() for n in numbered}
        names |= {'%s-%s' % (guide, key) for guide, images in self.guides.items() for key in images}
        return names

    def caption(self, path):
        """(caption, alt) for an image, from captions.csv. Both empty when it has no row."""
        return self.captions.get(os.path.splitext(os.path.basename(path))[0], ('', ''))

    # ----- matching -----
    def packshot(self, sku):
        """The packshot for a SKU: the one file whose name ends in -<sku>, or None."""
        if not sku:
            return None
        ending = '-' + sku.lower()
        found = [path for stem, path in self.packshots.items() if stem.endswith(ending)]
        return found[0] if len(found) == 1 else None

    def gallery_for(self, title):
        numbered = self.gallery.get(slug(title), {})
        return [numbered[n] for n in sorted(numbered)]

    def for_product(self, title, sizes):
        """What the folder has for one product. sizes: dicts with name and sku, in shop order.
        Returns packshots (sku -> path), gallery (paths in order), and the sizes with no packshot."""
        packshots, missing = {}, []
        for size in sizes:
            path = self.packshot(size['sku'])
            if path:
                packshots[size['sku']] = path
            else:
                missing.append(size['name'] or 'the one size')
        return {'packshots': packshots, 'gallery': self.gallery_for(title), 'missing': missing}


def media_for(delivery, title, sizes, is_sample):
    """The product's images in page order, each (path, alt, sku or None).
    The first full size's packshot leads (it is the card image and the first slide), then the
    other packshots in size order, then the gallery. Alt text: a caption from captions.csv as
    "Caption: …" (the theme shows it over the photo), else the alt column, else the product name
    (and the size, for a packshot)."""
    found = delivery.for_product(title, sizes)
    order = sorted(sizes, key=lambda size: is_sample(size['name']))  # full sizes first, order kept
    items = []
    for size in order:
        path = found['packshots'].get(size['sku'])
        if path:
            items.append((path, alt_text(delivery, path, ('%s %s' % (title, size['name'])).strip()), size['sku']))
    for path in found['gallery']:
        items.append((path, alt_text(delivery, path, title), None))
    return items


def alt_text(delivery, path, fallback):
    caption, alt = delivery.caption(path)
    if caption:
        return 'Caption: ' + caption
    return alt or fallback


# ----- report -----
def report(delivery, site):
    from import_products import is_sample, sizes as size_rows
    from surfaces import SURFACES

    live = sorted((p for p in site.of_type('product') if p['post_status'] == 'publish'),
                  key=lambda p: p['post_title'].lower())
    used = set()
    complete, partial, empty = [], [], []
    for post in live:
        title = post['post_title']
        rows = size_rows(site, post, site.meta[post['ID']])
        found = delivery.for_product(title, rows)
        used |= set(found['packshots'].values()) | set(found['gallery'])
        line = '%s: %d of %d packshots, %d gallery' % (title, len(found['packshots']), len(rows), len(found['gallery']))
        if found['missing'] and found['packshots']:
            line += '; no packshot for %s' % ', '.join(found['missing'])
        if not found['packshots'] and not found['gallery']:
            empty.append(title)
        elif found['missing'] or not found['gallery']:
            partial.append(line)
        else:
            complete.append(line)

    guides = {p['post_name']: p for p in site.of_type('post') if p['post_status'] == 'publish'}
    guide_lines, unknown_guides = [], []
    for name, images in sorted(delivery.guides.items()):
        if name not in guides:
            unknown_guides.append(name)
            continue
        inline = sorted(k for k in images if k != 'main')
        current = len(re.findall(r'<img\b', guides[name]['post_content'] or ''))
        note = ''
        if inline and inline[-1] > current:
            note = ' (the guide has %d image%s now, so %d %s added at the end)' % (
                current, '' if current == 1 else 's', inline[-1] - current, 'is' if inline[-1] - current == 1 else 'are')
        guide_lines.append('%s: %s%d in the text%s' % (name, 'main image, ' if 'main' in images else 'no main image, ',
                                                     len(inline), note))

    surface_names = {slug(name): name for name in SURFACES}
    unknown_surfaces = sorted(set(delivery.surfaces) - set(surface_names))
    missing_surfaces = sorted(name for key, name in surface_names.items() if key not in delivery.surfaces)

    unused = sorted(os.path.basename(path) for path in set(delivery.packshots.values()) - used)
    unused += sorted('%s-gallery-*' % product for product in delivery.gallery
                     if not any(slug(p['post_title']) == product for p in live))

    def section(title, lines):
        print('\n%s (%d)\n%s' % (title, len(lines), '-' * (len(title) + 5)))
        for line in lines:
            print('  ' + line)

    print('Image folder: %s' % delivery.root)
    print('Files: %d packshots, %d gallery, %d guide, %d surface; %d captions'
          % (len(delivery.packshots), sum(map(len, delivery.gallery.values())),
             sum(map(len, delivery.guides.values())), len(delivery.surfaces), len(delivery.captions)))
    section('Products with every packshot and a gallery', complete)
    section('Products with some images', partial)
    section('Products with no images yet', empty)
    section('Product files that match no live product or size', unused)
    section('Guides', guide_lines)
    section('Guide files that match no live guide', unknown_guides)
    section('Surfaces with no photo yet', missing_surfaces)
    section('Surface files that match no surface', unknown_surfaces)
    section('Problems with names or captions', delivery.problems)
    if delivery.caption_rows_without_file:
        print('\ncaptions.csv: %d row%s with no file name, left out (a record of images not in the delivery)'
              % (delivery.caption_rows_without_file, '' if delivery.caption_rows_without_file == 1 else 's'))
    if delivery.captions_waiting:
        print('\ncaptions.csv: %d caption%s for images not in this folder (yet), kept for when they arrive'
              % (len(delivery.captions_waiting), '' if len(delivery.captions_waiting) == 1 else 's'))
    section('Caption notes to check', ['%s: %s' % pair for pair in delivery.caption_notes])


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from wp_data import DEFAULT, load
    report(Delivery(sys.argv[1]), load(DEFAULT))


if __name__ == '__main__':
    main()
