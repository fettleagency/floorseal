# Floorseal images: how to deliver them

8 December 2026. For whoever exports the images (Matt and the design side), and for Charlie.

The images go into Shopify by script, matched by file name, so nobody has to place them by hand. If every file follows the names below, everything lands in the right place. Anything that doesn't match is listed in a report rather than guessed.

To check a delivery before anything is uploaded, run `python3 tools/images.py path/to/floorseal-images`. It lists, for each product, guide and surface, what the folder has and what is missing, and any file or caption that matches nothing.

## What to send

One folder, laid out like this:

```
floorseal-images/
  products/
    black-spot-remover-plus-pbsrp-5.png        packshot, one per size
    black-spot-remover-plus-gallery-1.jpg      gallery photo, in page order
  guides/
    how-to-use-black-spot-remover-plus-main.jpg    the guide's main image
    how-to-use-black-spot-remover-plus-1.jpg       images in the guide's text, in order
  surfaces/
    indian-sandstone.jpg                        one texture photo per surface
  captions.csv
```

It can arrive in parts (products first, guides later). Send each part with the same layout, and the script only adds what is new.

## File names

The names are the Figma frame names, so **don't rename frames in Figma**. Figma's export uses the frame name as the file name.

| Kind | Name | Example |
|---|---|---|
| Packshot | `<product>-<sku>` | `black-spot-remover-plus-pbsrp-5` |
| Gallery photo | `<product>-gallery-<n>` | `black-spot-remover-plus-gallery-1` |
| Guide main image | `<guide>-main` (or `<guide>-hero`) | `how-to-use-black-spot-remover-plus-hero` |
| Image in a guide's text | `<guide>-<n>` (or `<guide>-image-<n>`) | `how-to-use-black-spot-remover-plus-image-2` |
| Surface photo | `<surface>` | `yorkstone-and-flagstone` |

- **`<product>`** is the product name in lower case, with hyphens for spaces and "and" for "&", as the Figma page already does.
- **`<sku>`** is the size's SKU exactly as it is in the shop (case doesn't matter). The script matches packshots on the SKU, so this is the part that has to be right.
- **`<guide>`** is the end of the guide's current web address, the part after `floorseal.co.uk/blog/`.
- **`<n>`** counts from 1, in the order the images appear on the page.

## Product images

**Packshots:** one per size.
- Each one is set as that size's image in Shopify. The gallery doesn't yet move to it when a customer picks a size (see 5 under "Still to settle").
- The smallest full size's packshot is also the product card image in collections and search, and the first gallery slide.
- Export the 1000 × 1000 frames at 2x, so 2000 × 2000, as PNG with the background as it is in Figma. The white space around the bottle is part of the image.

**Gallery photos:**
- Square, 2000 × 2000 (the page shows them up to 1500 × 1500).
- JPG is fine for these.
- No text in the image: captions go in `captions.csv`.
- They follow the packshot in number order. Matt already has six per product, give or take.

## Captions and alt text: `captions.csv`

One row per image that needs words. Images with no row get plain alt text written by the script (the product name, and the size for packshots).

```
file,caption,alt
black-spot-remover-plus-gallery-1,Removes black spot staining & algae quickly,
black-spot-remover-plus-gallery-6,,Clean sandstone patio after treatment
how-to-use-black-spot-remover-plus-2,,Black spot lichen on a sandstone slab
```

- **`file`** is the file name without its extension.
- **`caption`** is the text shown over a gallery photo. Leave it empty for no caption.
- **`alt`** is for screen readers. It's only needed when there is no caption, because a caption already describes the photo.

A spreadsheet saved as CSV is fine. The caption list from 8 December (`product,image,caption,note,client source file`) also works as it is: `image` is read as `file`, notes show in the report, and rows with no image name are skipped. In Shopify the caption is kept in the image's alt text, starting with "Caption:", which is what the theme reads. The script does that, so nobody types "Caption:" by hand.

## Guide images

The Figma page "Guide images" (8 December 2026) has a frame for every image of all 72 guides, named `<guide>-hero` and `<guide>-image-<n>`. Both those names and the ones above work.

- **Main image (`-main`):**
  - It is shown 2176 × 1200 at the top of the guide.
  - The guide cards crop it to 1400 × 1000.
  - Send at least 2400 pixels wide at about 1.8 : 1, with the subject near the middle so both crops work.
- **Images in the text (`-1`, `-2` …):**
  - Shown up to 1728 pixels wide. Send at least 1800 wide.
  - The design uses 2 : 1 and 3 : 2. Any landscape shape works.
  - Each one replaces the current image in the same position. Every current guide has two to four, 216 across the 77 guides. A guide with fewer new images keeps its remaining current ones.

## Surface photos

- One texture photo for each of the 28 surfaces, shown as a 4 : 5 tile (672 × 840) in "Suitable for" and on the surface pages.
- Send at least 900 × 1125.
- Name each one after the surface: `indian-sandstone`, `limestone-paving`, `black-limestone`, `slate-paving`, `yorkstone-and-flagstone`, `granite-pavers`, `outdoor-porcelain`, `block-paving`, `tarmac`, `resin-bound`, `concrete`, `natural-stone-floors`, `travertine-tiles`, `limestone-tiles`, `slate-tiles`, `victorian-tiles`, `quarry-tiles`, `terracotta`, `ceramic`, `marble`, `terrazzo`, `vinyl`, `indoor-porcelain`, `exterior-brick`, `interior-exposed-brick`, `render-and-masonry`, `roofs`, `wood-and-decking`.

## For every file

- JPG for photos (quality around 80–85) and PNG for packshots and cut-outs, in sRGB.
- At most 4000 pixels on the longest side and 20 MB each (Shopify's upload limits).
- Don't convert to WebP or shrink them first. Shopify keeps the file as the master and serves each visitor a resized AVIF or WebP copy for the slot it fills. Tested on a packshot: a 347 KB PNG reached the browser as a 45 KB AVIF. Converting first only adds a second round of compression.
- No text baked into an image unless it's part of the product itself, like the label on a bottle.

## Still to settle

1. **Sizes in Figma that the shop doesn't sell (14 frames).**
   - 15 litre of Black Spot Remover Plus, Block Paving Intensive Cleaner, Exterior Wood Sealer, Interior Brick Sealer and Patio Cleaner Plus.
   - 5 and 10 litre of Everyday Porcelain Tile Cleaner (the shop has a 5 litre, but with no SKU).
   - 10 litre of Interior Porcelain Tile Deep Cleaner.
   - 3 and 4 litre of Porcelain Tile Sealer For Patios.
   - 2, 3 and 4 litre of Rust Remover For Stone.
   - Stone Pro 5 litre with sprayer.

   New sizes coming, or frames to leave out? (Charlie, with Floorseal.)
2. **100ml samples.** 26 products have a sample size and none has a packshot. Do they get their own, or reuse the smallest size's? (Matt.)
3. **Accessories.** The seven accessories have no packshots or gallery photos yet.
4. **Gallery photos still missing** for Cleaner Additive, Hard Floor Cleaner & Degreaser, Natural Stone Colour Enhancer, Premium Stone Enhancer, Remover Plus, Sealer Residue Remover and Stone & Tile Sealer Satin.
5. **Which packshots the gallery shows, and what happens when a size is picked.** Every size's packshot one after another (as now), or only the chosen size's? Either way, should the gallery move to the chosen size's packshot? It doesn't yet. (Matt.)
6. **Aftercare images.** The block uses a background photo (2880 × 1440) and a cut-out of products (560 × 496, PNG with a transparent background). They wait on what aftercare shows for each product.
