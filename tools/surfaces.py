#!/usr/bin/env python3
"""
The Floorseal surface list: the one place it is written down.

Six groups; four have sub-surfaces, two (Roofs, Wood & decking) are surfaces in their own
right. Everything else is built from this:
  - the choices on the product "Surfaces" field (setup_fields.py)
  - the surface collections, one per group and one per sub-surface (setup_collections.py)
  - the Surfaces menu, which the theme reads for the mega menu and to group the Surface
    filter (setup_menus.py)
"""

import re

GROUPS = [
    ('Patio & paving', [
        'Indian sandstone', 'Limestone paving', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone',
        'Granite pavers', 'Outdoor porcelain',
    ]),
    ('Driveways', ['Block paving', 'Tarmac', 'Resin bound', 'Concrete']),
    ('Interior floors & tiles', [
        'Natural stone floors', 'Travertine tiles', 'Limestone tiles', 'Slate tiles', 'Victorian tiles',
        'Quarry tiles', 'Terracotta', 'Ceramic', 'Marble', 'Terrazzo', 'Vinyl', 'Indoor porcelain',
    ]),
    ('Brick, render & masonry', ['Exterior brick', 'Interior exposed brick', 'Render & masonry']),
    ('Roofs', []),
    ('Wood & decking', []),
]


def handle(name):
    """The collection handle for a surface, matching Liquid's handleize filter."""
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def values(group, children):
    """The values of the product Surfaces field that put a product in this group."""
    return children or [group]


# Every value a product can be tagged with: the sub-surfaces, plus the two childless groups
SURFACES = [value for group, children in GROUPS for value in values(group, children)]

if __name__ == '__main__':
    assert len(SURFACES) == 28 and len(set(handle(s) for s in SURFACES)) == 28
    assert len(set([handle(g) for g, _ in GROUPS] + [handle(s) for s in SURFACES])) == 32
    print('%d surfaces in %d groups; %d collections' % (len(SURFACES), len(GROUPS), 32))
