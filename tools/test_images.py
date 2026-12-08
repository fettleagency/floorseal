#!/usr/bin/env python3
"""
Checks tools/images.py against a small made-up image folder (empty files: only names matter).

    python3 tools/test_images.py
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from images import Delivery, media_for, slug  # noqa: E402

FILES = [
    'products/black-spot-remover-plus-pbsrp-5.png',
    'products/black-spot-remover-plus-pbsrp-10.png',
    'products/black-spot-remover-plus-pbsrp-15.png',      # a size the shop doesn't sell
    'products/black-spot-remover-plus-pbsrp-20.png',
    'products/black-spot-remover-plus-gallery-2.jpg',
    'products/black-spot-remover-plus-gallery-1.jpg',
    'products/black-spot-remover-plus-gallery-10.jpg',    # gap: 1, 2, 10
    'products/Indian Sandstone Sealer and Colour Intensifier-ISSCI-5.png',  # wrong case and spaces
    'products/notes.txt',                                 # not an image
    'guides/how-to-use-black-spot-remover-plus-main.jpg',
    'guides/how-to-use-black-spot-remover-plus-1.jpg',
    'guides/how-to-use-black-spot-remover-plus-cover.jpg',  # neither -main nor a number
    'surfaces/yorkstone-and-flagstone.jpg',
]
CAPTIONS = ('﻿file,caption,alt\n'
            'black-spot-remover-plus-gallery-1,Removes black spot staining & algae quickly,\n'
            'black-spot-remover-plus-gallery-2,,A clean patio\n'
            'black-spot-remover-plus-gallery-9,Nothing,\n')

SIZES = [{'name': '100ml Sample', 'sku': 'PBSRP-100'}, {'name': '5 Litre', 'sku': 'PBSRP-5'},
         {'name': '10 Litre', 'sku': 'PBSRP-10'}, {'name': '20 Litre', 'sku': 'PBSRP-20'}]


def check(condition, message):
    if not condition:
        sys.exit('FAILED: ' + message)


def main():
    with tempfile.TemporaryDirectory() as root:
        for name in FILES:
            path = os.path.join(root, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w').close()
        with open(os.path.join(root, 'captions.csv'), 'w', encoding='utf-8') as handle:
            handle.write(CAPTIONS)

        delivery = Delivery(root)
        problems = '\n'.join(delivery.problems)

        check(slug('Indian Sandstone Sealer & Colour Intensifier') == 'indian-sandstone-sealer-and-colour-intensifier', 'slug')
        check(delivery.packshot('PBSRP-5').endswith('pbsrp-5.png'), 'packshot by SKU, case ignored')
        check(delivery.packshot('PBSRP-1') is None, 'PBSRP-1 must not match pbsrp-10 or pbsrp-15')
        check(delivery.packshot('ISSCI-5') is not None, 'a badly named file is still read')
        check('lower case with hyphens' in problems, 'bad name reported')
        check('notes.txt' in problems, 'non-image reported')
        check('-cover.jpg' in problems, 'guide name without -main or a number reported')
        check('numbered 1, 2, 10' in problems, 'gap in gallery numbers reported')
        check(delivery.captions_waiting == ['black-spot-remover-plus-gallery-9'], 'caption for an image not delivered yet')
        check(delivery.guides['how-to-use-black-spot-remover-plus'].keys() == {'main', 1}, 'guide images')
        check('yorkstone-and-flagstone' in delivery.surfaces, 'surface')

        found = delivery.for_product('Black Spot Remover Plus', SIZES)
        check(found['missing'] == ['100ml Sample'], 'only the sample has no packshot: %s' % found['missing'])
        check([os.path.basename(p) for p in found['gallery']] ==
              ['black-spot-remover-plus-gallery-1.jpg', 'black-spot-remover-plus-gallery-2.jpg',
               'black-spot-remover-plus-gallery-10.jpg'], 'gallery in number order, not name order')

        plan = media_for(delivery, 'Black Spot Remover Plus', SIZES, lambda name: 'sample' in name.lower())
        names = [(os.path.basename(path), alt, sku) for path, alt, sku in plan]
        check(names[0] == ('black-spot-remover-plus-pbsrp-5.png', 'Black Spot Remover Plus 5 Litre', 'PBSRP-5'),
              'the first full size leads: %s' % (names[0],))
        check([sku for _, _, sku in names[:3]] == ['PBSRP-5', 'PBSRP-10', 'PBSRP-20'], 'packshots in size order')
        check(names[3][1] == 'Caption: Removes black spot staining & algae quickly', 'caption as alt')
        check(names[4][1] == 'A clean patio', 'alt column when there is no caption')
        check(names[5][1] == 'Black Spot Remover Plus', 'product name when there is no row')
        check(len(plan) == 6, 'the 15 litre packshot is not used')

        # The layout the caption list arrived in: "image" for "file", a note, extra columns, and
        # rows for images that aren't in the delivery
        with open(os.path.join(root, 'captions.csv'), 'w', encoding='utf-8') as handle:
            handle.write('product,image,caption,note,client source file\n'
                         'black-spot-remover-plus,black-spot-remover-plus-gallery-2,Removes black spot,Check: wording,a.psd\n'
                         'black-spot-remover-plus,,Not in Figma,Not in Figma: duplicate,b.psd\n')
        other = Delivery(root)
        check(other.caption(os.path.join(root, 'products', 'black-spot-remover-plus-gallery-2.jpg'))[0] == 'Removes black spot',
              '"image" column read as the file')
        check(other.caption_notes == [('black-spot-remover-plus-gallery-2', 'Check: wording')], 'note kept')
        check(other.caption_rows_without_file == 1, 'row with no image counted, not an error')
        check(not any('captions.csv' in problem for problem in other.problems), 'no caption problems: %s' % other.problems)
    print('All checks passed.')


if __name__ == '__main__':
    main()
