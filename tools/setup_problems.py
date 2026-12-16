#!/usr/bin/env python3
"""
Creates the Problem entries in the store: the eight problems the site showed as tiles.

    python3 tools/setup_problems.py            dry run: list what would be done, change nothing
    python3 tools/setup_problems.py --apply    do it

A Problem is one tile (Content, Metaobjects, Problem; the type is made by
tools/setup_fields.py): a name, a line of description, a photo, and a guide or a product to
link to. Three places show them, each choosing its own entries:
  - the home page and Help & advice ("Solve a problem" section, setting "Problems"),
  - a surface page ("Surface: common problems" on the surface, else its group, else the
    standard problems chosen in the section).

ENTRIES below is the eight tiles of Help & advice as they stood on 16 December 2026, word for
word, with the same photo and link. The home page's four were the same as its first four.
Until then each place held its own copy of the words in its template; the surface pages'
copy differed for three problems, and Charlie chose the home page wording (16 December 2026).

Two steps:
1. Reword. The first four entries were created that morning with the surface wording. Each
   is changed to the wording in ENTRIES only if it still says exactly what it was created
   with (OLD_WORDING); one that has been edited in the store since is left alone.
2. Create only (the store is the source of truth): an entry whose handle already exists is
   left exactly as it is, whatever it now says.
Nothing else is written: no page and no surface is given a list here. Safe to run again.
"""

import re
import sys

from shopify_admin import graphql

# handle, name, description, photo in Files (or None), link
ENTRIES = [
    ('black-spot', 'Black spot',
     'Stubborn black lichen on patios that pressure washing won’t shift.',
     'problem-black-spot.jpg', '/blogs/guides/how-to-remove-black-spot-from-sandstone-patios-and-pavers'),
    ('green-growth-moss-algae', 'Green growth, moss & algae',
     'Slippery green film on shaded or damp paving, roofs and drives.',
     'problem-green-growth.png', '/blogs/guides/how-to-remove-moss-from-roofs-driveways-tarmac-patios'),
    ('rust-marks', 'Rust marks',
     'Orange stains from furniture, fertiliser or iron in the stone.',
     'problem-rust-marks.jpg', '/blogs/guides/how-to-remove-rust-marks-from-your-patio'),
    ('cement-grout-haze', 'Cement & grout haze',
     'Cloudy residue left on new tiles and paving.',
     'problem-cement-haze.jpg', '/blogs/guides/how-to-remove-cement-staining-and-grout-hazes'),
    ('efflorescence', 'Efflorescence',
     'White salt deposits rising through new paving.',
     None, '/blogs/guides/how-to-remove-efflorescence-from-floors-walls-patios'),
    ('tyre-marks-oil', 'Tyre marks & oil',
     'Rubber and oil marks on driveways and garage floors.',
     None, '/products/car-tyre-mark-remover'),
    ('faded-colour', 'Faded colour',
     'Stone that has lost its colour and looks dry.',
     None, '/blogs/guides/how-to-seal-a-sandstone-patio'),
    ('dusty-concrete-floors', 'Dusty concrete floors',
     'Concrete that sheds dust and marks easily.',
     None, '/blogs/guides/how-to-seal-and-dustproof-a-concrete-floor'),
]

# The entry as it was created on the morning of 16 December 2026 -> its handle in ENTRIES
OLD_WORDING = [
    ('black-spot', 'Black spot',
     'Stubborn black lichen that pressure washing will not shift.', 'black-spot'),
    ('green-growth-moss-algae', 'Green growth, moss & algae',
     'Slippery film on shaded or damp paving.', 'green-growth-moss-algae'),
    ('cement-grout-hazing', 'Cement & grout hazing',
     'Remove unsightly builders mess and cement joint hazing.', 'cement-grout-haze'),
]

FIND = '''
query($handle: MetaobjectHandleInput!) {
  metaobjectByHandle(handle: $handle) {
    id
    handle
    name: field(key: "name") { value }
    text: field(key: "text") { value }
  }
}'''

CREATE = '''
mutation($metaobject: MetaobjectCreateInput!) {
  metaobjectCreate(metaobject: $metaobject) {
    metaobject { id handle }
    userErrors { field message code }
  }
}'''

UPDATE = '''
mutation($id: ID!, $metaobject: MetaobjectUpdateInput!) {
  metaobjectUpdate(id: $id, metaobject: $metaobject) {
    metaobject { id handle }
    userErrors { field message code }
  }
}'''


def find(handle):
    return graphql(FIND, {'handle': {'type': 'problem', 'handle': handle}})['metaobjectByHandle']


def value(entry, key):
    return (entry.get(key) or {}).get('value') or ''


def photo_id(filename):
    """problem-black-spot.jpg -> the id of that image in Files."""
    stem = filename.rsplit('.', 1)[0]
    data = graphql('''
        query($query: String!) {
          files(first: 10, query: $query) { nodes { ... on MediaImage { id image { url } } } }
        }''', {'query': 'filename:%s' % stem})
    for node in data['files']['nodes']:
        url = (node.get('image') or {}).get('url', '')
        if url.split('?')[0].rsplit('/', 1)[-1] == filename:
            return node['id']
    return None


def link_field(link):
    """/blogs/guides/<handle> -> ('guide', id); /products/<handle> -> ('product', id)."""
    match = re.match(r'^/blogs/([^/]+)/([^/?#]+)', link)
    if match:
        data = graphql('''
            query($query: String!) {
              articles(first: 5, query: $query) { nodes { id handle blog { handle } } }
            }''', {'query': 'handle:%s' % match.group(2)})
        for node in data['articles']['nodes']:
            if node['handle'] == match.group(2) and node['blog']['handle'] == match.group(1):
                return 'guide', node['id']
        return 'guide', None
    match = re.match(r'^/products/([^/?#]+)', link)
    if match:
        product = graphql('query($handle: String!) { productByHandle(handle: $handle) { id } }',
                          {'handle': match.group(1)})['productByHandle']
        return 'product', (product or {}).get('id')
    return 'link', None


def reword(apply):
    """Step 1. Returns the handles that are, or in a dry run would be, in the store after it."""
    print('1. Wording of the entries created with the surface wording')
    wanted = {entry[0]: entry for entry in ENTRIES}
    renamed = set()
    for old_handle, old_name, old_text, new_handle in OLD_WORDING:
        _, new_name, new_text, _, _ = wanted[new_handle]
        entry = find(old_handle)
        if not entry:
            print('  not there  %-26s (nothing to reword)' % old_handle)
            continue
        name, text = value(entry, 'name'), value(entry, 'text')
        if (name, text) == (new_name, new_text) and old_handle == new_handle:
            print('  already    %-26s "%s"' % (old_handle, text))
            continue
        if (name, text) != (old_name, old_text):
            print('  LEFT       %-26s edited in the store since it was created: "%s" / "%s"' % (
                old_handle, name, text))
            continue

        changes = []
        if new_name != name:
            changes.append('name "%s" -> "%s"' % (name, new_name))
        if new_text != text:
            changes.append('text "%s" -> "%s"' % (text, new_text))
        if new_handle != old_handle:
            changes.append('handle %s -> %s' % (old_handle, new_handle))
            renamed.add(new_handle)
        if not apply:
            print('  would change %-24s %s' % (old_handle, '; '.join(changes)))
            continue

        result = graphql(UPDATE, {'id': entry['id'], 'metaobject': {
            'handle': new_handle,
            'fields': [{'key': 'name', 'value': new_name}, {'key': 'text', 'value': new_text}],
        }})['metaobjectUpdate']
        if result['userErrors']:
            print('  FAILED     %-26s %s' % (old_handle, '; '.join(e['message'] for e in result['userErrors'])))
            renamed.discard(new_handle)
        else:
            print('  changed    %-26s %s' % (old_handle, '; '.join(changes)))
    return renamed


def create(apply, renamed):
    print('\n2. Entries that are missing')
    for handle, name, text, photo, link in ENTRIES:
        label = '%-26s "%s"' % (handle, name)
        if find(handle) or (not apply and handle in renamed):
            print('  exists     ' + label)
            continue

        fields = [{'key': 'name', 'value': name}, {'key': 'text', 'value': text}]
        missing = []
        if photo:
            image = photo_id(photo)
            fields.append({'key': 'photo', 'value': image})
            if not image:
                missing.append('photo ' + photo)
        key, target = link_field(link)
        fields.append({'key': key, 'value': target})
        if not target:
            missing.append(link)
        if missing:
            print('  SKIPPED    %s  (not found in the store: %s)' % (label, ', '.join(missing)))
            continue

        if not apply:
            print('  would add  %s  text "%s"  photo %s  %s %s' % (
                label, text, photo or 'none', key, link.rsplit('/', 1)[-1]))
            continue

        result = graphql(CREATE, {'metaobject': {
            'type': 'problem', 'handle': handle, 'fields': fields,
        }})['metaobjectCreate']
        if result['userErrors']:
            print('  FAILED     %s  %s' % (label, '; '.join(e['message'] for e in result['userErrors'])))
        else:
            print('  added      ' + label)


def main():
    apply = '--apply' in sys.argv
    print('Applying.\n' if apply else 'Dry run: nothing will be changed.\n')

    if not graphql('{ metaobjectDefinitionByType(type: "problem") { id } }')['metaobjectDefinitionByType']:
        print('The Problem content type is not in the store yet. Run tools/setup_fields.py first.')
        sys.exit(1)

    create(apply, reword(apply))


if __name__ == '__main__':
    main()
