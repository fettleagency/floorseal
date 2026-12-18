#!/usr/bin/env python3
"""
The Floorseal surface list: the one place it is written down.

Six groups; five have sub-surfaces, and Roofs is a surface in its own right. The list was
changed on 15 December 2026 to Floorseal's (tools/restructure_surfaces.py did it in the store:
renames, Ceramic merged into Porcelain & ceramic tile, Wood made a group, six surfaces added).
Everything else is built from this:
  - the choices on the product "Surfaces" field (setup_fields.py)
  - the surface collections, one per group and one per sub-surface (setup_collections.py)
  - the Surfaces menu, which the theme reads for the mega menu and to group the Surface
    filter (setup_menus.py)
"""

import re

GROUPS = [
    ('Patio & paving', [
        'Sandstone', 'Limestone paving', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone',
        'Granite paving', 'Exterior porcelain', 'Concrete paving',
    ]),
    ('Driveways', ['Block paving', 'Tarmac', 'Resin bound', 'Concrete']),
    ('Interior floors & tiles', [
        'Natural stone floors', 'Travertine tile', 'Limestone tile', 'Slate tile', 'Victorian tile',
        'Quarry tile', 'Terracotta', 'Marble', 'Terrazzo', 'Vinyl', 'Porcelain & ceramic tile',
        'Concrete floor', 'Granite',
    ]),
    ('Brick, render & masonry', ['Exterior brick', 'Interior brick', 'Render & masonry']),
    ('Roofs', []),
    ('Wood', ['Exterior wood', 'Wood floor', 'Decking']),
]


def handle(name):
    """The collection handle for a surface, matching Liquid's handleize filter."""
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def values(group, children):
    """The values of the product Surfaces field that put a product in this group."""
    return children or [group]


# Every value a product can be tagged with: the sub-surfaces, plus the two childless groups
SURFACES = [value for group, children in GROUPS for value in values(group, children)]

# What a name from before 15 December 2026 is called now. The mapping rules
# (docs/surface-mapping-rules.csv) and the WordPress export still use the old names, so anything
# that reads them goes through current(). Ceramic was merged into Porcelain & ceramic tile, and
# Wood & decking became the group Wood.
RENAMED = {
    'Indian sandstone': 'Sandstone',
    'Interior exposed brick': 'Interior brick',
    'Outdoor porcelain': 'Exterior porcelain',
    'Granite pavers': 'Granite paving',
    'Travertine tiles': 'Travertine tile',
    'Limestone tiles': 'Limestone tile',
    'Slate tiles': 'Slate tile',
    'Victorian tiles': 'Victorian tile',
    'Quarry tiles': 'Quarry tile',
    'Indoor porcelain': 'Porcelain & ceramic tile',
    'Ceramic': 'Porcelain & ceramic tile',
    'Wood & decking': 'Wood',
}


def current(name):
    """Today's name for a surface, whichever name it is given by."""
    return RENAMED.get(name, name)

if __name__ == '__main__':
    assert len(SURFACES) == 32 and len(set(handle(s) for s in SURFACES)) == 32
    assert len(set([handle(g) for g, _ in GROUPS] + [handle(s) for s in SURFACES])) == 37
    names = set(SURFACES) | {g for g, _ in GROUPS}
    assert all(new in names and old not in names for old, new in RENAMED.items())
    print('%d surfaces in %d groups; %d collections' % (len(SURFACES), len(GROUPS), 37))
