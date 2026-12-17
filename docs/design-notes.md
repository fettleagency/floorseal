# Floorseal: notes for the designer

Charlie's own list, to pass on. Nothing here is being built until design has answered.
New design comments get added to the bottom section as they come in.

Last updated 15 December 2026 (nos. 21 to 26 added from Floorseal's emails about the surface, Cleaners and Sealers pages).

## 1. Needs a design decision

| # | Where | What | Question |
|---|---|---|---|
| 1 | Surface pages | Only Patio & paving has its own colours. The other 31 surface pages use the default navy. | A colour and a tint per surface, per group, or leave navy? (Tracker no. 11) |
| 2 | Product page, quick facts | The strip of up to three facts under the buy section. | Should the facts be centred? (Tracker no. 18) |
| 3 | Product page, quick facts | Floorseal want to choose each fact's icon from a set in the admin. Built on 16 December: each fact has an icon dropdown on the product. The set is only the three icons drawn so far: Coverage, Application and Clock. A fact with no icon is hidden, which today is 57 of the 186 facts, on 45 products; five products (three sprayers, the cloths, the mop kit) show none. The clock would suit 28 of the 57 (drying, recoat and cure times, foot traffic). The other 29 are: what it is used on or with (12: "Use on", "Works over", "Use for", "Good for", "Fits", "Use with"), a size or amount (7: "Capacity", "Size", "Length", "Contents"), "Removes" (2), "Nozzles" (2) and six one-offs ("Build", "Hose & lance", "Material", "Assembly", "Pad care", "Finish"). | Which icons make up the set, and who draws the extra ones? Claude's suggestion, not a decision: three more would cover everything, "use on", "size or amount" and a general one. (Tracker nos. 18 and 44) |
| 4 | Product page, How to use | The numbered-steps layout on the sprayer products. | How should the steps lay out on sprayers? (Tracker no. 18) |
| 5 | Product page, "Suitable for" | The gap under the row of surface tiles. | What should the gap be? (Tracker no. 18) |
| 6 | Product page, "Suitable for" | The heading is a small label on phones (14px). | Should phones get the full section heading too? |
| 7 | Product page, gallery | The arrows on the main photo show on hover. A tablet has no hover, so there they always show. | Is always-on fine on tablets, or hide them and rely on swipe? |
| 8 | Product page, related products | Floorseal want related sealers and cleaners to sit underneath the accessories. | One row with accessories first, or a second row with its own heading? (Tracker no. 46) |
| 9 | Product page, aftercare | The panel is designed and built but none is switched on. | Each panel needs a photo and a cut-out product image. Which ones? (Tracker no. 13) |
| 10 | Product page, reviews | reviews.io is not connected yet. The stars under the product name and the Reviews section will come from it. | Does the reviews.io display need styling to match the designs? (Tracker nos. 14 and 43) |
| 11 | FAQs page | It uses the plain text page layout. | Does it need a design of its own? (Tracker no. 31) |

## 2. Changed without a design: please check

These were changed at Floorseal's request or on Charlie's call. None of them is in Web designs v2.

| # | Where | What it is now | Live? |
|---|---|---|---|
| 12 | Product page, "Suitable for" heading | Was up to 64px on wide screens; Floorseal said it was too large. Now the same size as the other section headings: 32px on tablets, 40px on computers. | Live shows 24px. The new size goes live with the next update. |
| 13 | Product page, "Suitable for" tiles | Square. The home page's "Shop by surface" keeps its taller tile. | Live |
| 14 | Product page, "What it does" and "Where to use it" | The paragraph is no longer bold and is 16px, the same as the key points at the top. | Live |
| 15 | Product page, gallery thumbnails | Four across, two rows at most (8 in all). | Live |
| 16 | Product page, gallery arrows | Arrows left and right of the main photo on tablets and computers. They use the arrow from the guide cards, with no shadow, and show on hover. After the last photo they go back to the first. | Live shows them always on, with a shadow. Hover-only goes live with the next update. |
| 17 | Product page, guides heading | Reads "How-to guides" (was "Guides and advice for this product"). | Live |
| 18 | Surface pages, top of page | The description is no longer shown. The tick points run as a list, one under the other. On a phone only the title shows. | Live |

## 3. Figma

| # | What | Question |
|---|---|---|
| 19 | New frame `spray-bottle` (the bottle on its own) on the Product images page. | Is it meant for the Hand Held Sprayer product? That product still uses its old packshot. |
| 20 | Frame `stone-pro-spor-5-with-sprayer` was updated. | The new picture is on Stone Pro in the store. Nothing needed, for information. |

## 4. New comments

Add design comments here as they come in ("x is too big", and so on).

| # | Date | Where | Comment |
|---|---|---|---|
| 21 | 15 Dec 2026 | Surface pages, top banner | Floorseal: "too large, too deep", and want it about a third to a half of its current height. It is built as drawn: 653px tall at 1440 in Web designs v2. (Tracker no. 51) |
| 22 | 15 Dec 2026 | Surface pages, top banner | Floorseal want a lifestyle photo in the banner rather than the surface texture. A surface has one image today, and it is used in four places: this banner, the "Choose your surface" tile, the "Suitable for" tile on products and "Shop by surface" on the home page. A lifestyle photo in the banner means a second image per surface (a small build, not started). Is a lifestyle photo right for the banner, and what shape? (Tracker no. 51) |
| 23 | 15 Dec 2026 | Surface pages, "Choose your surface" tiles | Floorseal: the tiles are rectangular and too large; they want square, smaller tiles, five across on computers. Built as drawn: 304 by 360, four across. The product page's "Suitable for" tiles were already made square (no. 13 above). (Tracker no. 52) |
| 24 | 15 Dec 2026 | Cleaners and Sealers pages, top banner | Floorseal: the title ("Cleaners") is too large, and the banner could be shallower. Built as drawn: the title is 64px and the banner 402px tall in the design (416px as built, because the title's line height follows the type scale, 72px against 64px). (Tracker no. 57) |
| 25 | 15 Dec 2026 | Product cards, the line above the product name | Floorseal: too dark a grey and more prominent than on the visuals; they ask for a lighter grey or a smaller size. The build had it at 12px (the type scale's Overline); the design draws 10px. Set to 10px on 15 December, not live yet. The colour is as drawn, Text/Dark (#373737). Is 10px in that grey right, or should it go lighter (Text/Muted, #6B7380)? (Tracker no. 58) |
| 26 | 15 Dec 2026 | Product cards, product name | Found while checking no. 25, not raised by Floorseal: the name is 18px in the build (the type scale's H4) and 20px in the design. Left as built. Which is wanted? |
| 27 | 15 Dec 2026 | Product page, aftercare panel | Floorseal want the panel to link through to related cleaners and sealers, set product by product, and to work as "pre-care" on sealers. Two things were added that are not in the designs. (1) The label can be set per panel, e.g. "Before you seal" in place of "Aftercare"; same style, no design change. (2) A list of related products under the text, each a link to its product page. Built as underlined navy text links, one a line, in the text's size (14px on phones, 16px from tablet), kept to the text's 224px width so they clear the cut-out. The design names the products in the paragraph and has only the one button. With four links the card grows from 496px to about 600px tall at 1440. How should the links look, and is there a limit on how many? (Tracker no. 46) |
| 28 | 15 Dec 2026 | Header, Surfaces panel on computers | Floorseal's surface changes (tracker nos. 8 and 9) turn "Wood & decking", a plain link today, into a group "Wood" with three surfaces under it. The panel is drawn for four groups that fill its 12 columns (Patio & paving 3, Driveways 2, Interior floors & tiles 4, Brick, render & masonry 3). A fifth group needs 2 more, so Wood would wrap onto a second row. Interior floors & tiles also grows from 12 to 13 surfaces and Patio & paving from 7 to 8. Not changed yet; the surface changes have not been run. How should five groups be laid out? |
| 29 | 16 Dec 2026 | Product page, floating basket bar on phones and tablets | Floorseal: the bar has no size selector. The design shows the price over the size as plain text ("£29.95 / 5 litre • inc. VAT") beside a 56px button. Built on the preview, not in the designs (Charlie's direction, 16 Dec): the bar is two halves, edge to edge and the full height of the bar. The left half shows the chosen size (SemiBold 18/24, the design's price style) over the price and "inc. VAT" (12/16), with a 12px chevron on its right; tapping anywhere on it opens the phone's own list of sizes with prices. The right half is the yellow button with square corners. Kept from the design: the 81px height, 24px side padding, 16px gap, type sizes and the button label. A product with one size shows its price over "inc. VAT" and no chevron. Known and left as it is (Charlie, 16 Dec): the halves are equal unless a size name needs more room, and the button never goes under its label's width (174px), so at 375 wide "x3 500ml Cans" is cut to "x3 500ml Ca…" and at 360 wide "100ml Sample" is cut to "100ml Sam…"; the name cannot be made to fit at these sizes without smaller text or less padding. To decide: (a) is the price too small at 12px now that the size is the larger line? (b) on tablets each half is half the screen, so the button is very wide. Screenshots are in `docs/design-options/floating-bar/`: `built-1` to `built-4` are the build; 1 to 8 and the two `0-…side-by-side` sheets are the mock-ups it was chosen from (1 is the design, 2 the first build with underlined text, 8 the direction chosen). (Tracker no. 59) |
| 30 | 16 Dec 2026 | Surface photos, Yorkstone & flagstone | Found while checking the 16 December photos, not raised by Floorseal: the new photo in Figma's "Surface images" page (frame `yorkstone-and-flagstone`) is soft at full size, with blocky compression marks, as if enlarged from a small picture. The frame is 1000 by 1000 and the surface banner shows it up to 1040px wide, so the softness will show there; it is fine on the small tiles. It also reads as a rough rock face more than laid paving. Is there a sharper source? |
| 31 | 16 Dec 2026 | Surface photos, Brick, render & masonry and Render & masonry | Found while checking the 16 December photos, not raised by Floorseal: both frames now hold the same white render texture, which is close to plain white. On the home page's "Shop by surface" tile and the "Suitable for" tiles it will read as an almost empty white square, and the group no longer shows any brick. Is that intended? |
