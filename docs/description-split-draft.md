# Product descriptions: read-through split

> **Superseded in part, 10 December 2026.** Charlie ruled that description text shows only in the intro and the two detail blocks, never in How to use. Every "How to use, lead-in" below was moved: back into the detail block the rest of its paragraph sits in, or into the intro behind Read more. The current placing is in `docs/adapted/<handle>.json`.

Reviewed 10 December 2026 for Charlie. Nothing here is in the store and the importer does not use it yet.

Every one of the 65 descriptions was read and each sentence placed by hand in the part of the page it is about. Whole sentences and whole bullets move; no wording is changed, and inside a block the sentences keep their original order (one exception, noted on Wood Floor Cleaner Concentrate). Every sentence is placed exactly once.

- **Intro**: the first heading stays as the intro heading. The sentences that say what the product is are always visible.
- **What it does**, **Where to use it**: a block is only made when the description has about 40 words or more on that subject.
- **How to use, lead-in**: application and preparation text, to sit above the numbered steps.
- **Intro, behind Read more**: background, extra tips, other Floorseal products and repeats.
- **Closing lines**: sizes, samples, user guide, data sheet and contact lines, once, at the end of Read more.

Headings: a block reuses one of the description's own headings where one fits. Where none fits, the heading is words lifted from one of the product's own sentences (marked ✎ in the table, with the sentence shown under each product). These lifted headings need Floorseal's approval, like the quick facts. How to use lead-ins have a heading only when the old site had one for that text.

The same split is stored per product in `docs/adapted/<handle>.json` under `description_split`, as sentence numbers from `tools/description_units.py`.

## Lengths

Words in each part. ✎ = heading lifted from the text. – = no block.

| Product | Old site | Intro, visible | What it does | Where to use it | How to use lead-in | Read more |
|---|---|---|---|---|---|---|
| Basic 7 Pump-Up Sprayer | 198 | 40 | – | – | – | 158 |
| Black Limestone Restorer | 837 | 35 | 109 | 93 ✎ | 142 | 379 |
| Black Spot Remover Plus | 564 | 68 | 108 | 111 | 134 | 24 |
| Block Paving Eco Seal | 252 | 43 | 77 | – | 75 | – |
| Block Paving Intensive Cleaner | 513 | 28 | 75 | – | 118 | 229 |
| Block Paving Sealer & Enhancer | 392 | 48 | 109 | – | 122 | 50 |
| Breathable Brick Sealer & Waterproofer | 473 | 56 | 131 | 58 ✎ | 101 | 62 |
| Brick & Mortar Cleaner | 183 | 62 | – | – | 53 | – |
| Car Tyre Mark Remover | 175 | 66 | – | – | 35 | – |
| Caravan & Motorhome Cleaner | 286 | 29 | 56 ✎ | 56 ✎ | 92 | – |
| Cement & Grout Haze Remover | 423 | 58 | 72 ✎ | 73 | 119 | 38 |
| Cleaner Additive | 290 | 37 | 92 | 82 ✎ | 23 | – |
| Concrete Floor Sealer | 307 | 55 | 63 ✎ | 75 | 31 | – |
| Concrete Penetrating Sealer | 334 | 28 | 112 ✎ | 61 ✎ | 57 | – |
| Concrete Wash | 245 | 55 | 84 | – | 48 | – |
| Conservatory & UPVC Cleaner | 238 | 29 | 59 ✎ | – | 90 | – |
| Everyday Porcelain Tile Cleaner | 201 | 61 | 63 | – | 29 | – |
| Exterior Wood Sealer | 273 | 29 | 144 | – | 35 | – |
| Flagstone Sealer | 483 | 38 | 59 | 70 ✎ | 83 | 162 |
| Granite Paver Sealer | 440 | 49 | 148 ✎ | 77 | 93 | – |
| Green Remover Concentrate | 528 | 53 | 128 | 45 ✎ | 140 | 72 |
| Hand Held Sprayer | 89 | 29 | – | – | – | 39 |
| Hard Floor Cleaner & Degreaser | 243 | 50 | – | 57 ✎ | 62 | 24 |
| IK 3.2m Extendable Telescopic Sprayer Lance | 126 | 25 | – | – | – | 101 |
| IK Multi 9 Professional Pump-Up Sprayer | 179 | 30 | – | – | – | 149 |
| Indian Sandstone Sealer & Colour Intensifier | 844 | 51 | 133 | – | 95 | 470 |
| Industrial 7 Pump-Up Sprayer | 228 | 19 | – | – | – | 209 |
| Intensive Tile Cleaner | 301 | 40 | 60 | 90 ✎ | 60 | – |
| Interior Brick Sealer & Dustproofer | 741 | 25 | 143 | 129 ✎ | 97 | 259 |
| Interior Porcelain Tile Deep Cleaner | 204 | 64 | – | – | 83 | – |
| Microfibre Cloths | 96 | 31 | – | – | – | 65 |
| Microfibre Flat Mop Kit | 111 | 26 | – | – | – | 72 |
| Natural Stone Colour Enhancer | 570 | 35 | 79 | 86 ✎ | 111 | 164 |
| Natural Stone Sealer Breathe | 468 | 63 | 154 ✎ | 86 ✎ | 78 | – |
| Natural Stone Sealer Wet Look | 468 | 56 | 110 | 114 ✎ | 73 | 28 |
| Outdoor Porcelain Tile Cleaner | 324 | 46 | 82 | – | 83 | 49 |
| Patio Cleaner Plus | 385 | 47 | 120 | – | 87 | 48 |
| Ph Neutral Floor Cleaner | 380 | 62 | 113 ✎ | 101 | 46 | – |
| Porcelain Patio Spring Clean | 430 | 34 | 133 | – | 106 | 75 |
| Porcelain Tile Eco Seal | 411 | 41 | 130 ✎ | – | 158 | – |
| Porcelain Tile Sealer For Patios | 441 | 45 | 102 ✎ | 100 ✎ | 100 | 16 |
| Premium Impregnating Sealer | 535 | 29 | 144 ✎ | 131 | 79 | 77 |
| Premium Stone Enhancer | 639 | 48 | 124 | 48 ✎ | 113 | 244 |
| Premium Tile & Grout Sealer | 352 | 47 | 88 ✎ | – | 147 | – |
| Remover Plus | 278 | 36 | 88 ✎ | – | 68 | 41 |
| Render Cleaner Softwash Solution | 356 | 37 | 59 ✎ | 86 | 49 | 46 |
| Render & Masonry Sealer | 317 | 67 | 125 | – | 56 | – |
| Resin Driveway Cleaner | 182 | 48 | – | – | 47 | 23 |
| Roof Cleaner Pro Wash | 365 | 68 | 59 ✎ | 80 ✎ | 92 | – |
| Roof Cleaner Rapid | 193 | 43 | – | – | 66 | 49 |
| Roof Sealer | 320 | 64 | 105 | – | 75 | – |
| Rust Remover For Stone | 243 | 34 | – | 89 ✎ | 75 | – |
| Safety Floor Deep Cleaner | 260 | 60 | – | 58 ✎ | 89 | – |
| Sandstone Wet Look Sealer | 478 | 57 | 91 | 93 ✎ | 126 | 37 |
| Sealer Residue Remover | 226 | 29 | 56 ✎ | 45 | 45 | – |
| Slate Sealer | 423 | 43 | 111 | – | 130 | 50 |
| Solar Panel Cleaner | 216 | 75 | – | – | 86 | – |
| Stabilising Solution | 318 | 29 | 111 ✎ | – | 101 | – |
| Stone Floor Cleaner | 329 | 38 | 55 ✎ | 58 ✎ | 77 | 29 |
| Stone Pro | 276 | 39 | 59 ✎ | 89 ✎ | 37 | – |
| Stone & Tile Sealer Satin | 410 | 51 | 62 | – | 120 | 111 |
| Tarmac Restorer for Driveways | 318 | 82 | 173 | – | – | – |
| Terracotta & Quarry Tile Sealer | 442 | 51 | – | 53 | 131 | 130 |
| Vinyl Floor Cleaner Concentrate | 181 | 33 | 55 | – | 16 | – |
| Wood Floor Cleaner Concentrate | 278 | 36 | 39 | – | 117 | – |

## Basic 7 Pump-Up Sprayer

198 words on the old site. Accessory: short, spec-like text with no headings. First paragraph shows; the rest sits behind Read more. No details blocks.

**Intro** · 40 words always visible · no heading

> The Basic 7 is a practical manual 5 Litre pressure sprayer designed for occasional DIY cleaning, surface treatment and sealer application. A reliable and keenly priced compression sprayer manufactured by Matabi, offering a quality alternative to low-cost disposable garden sprayers.

**Intro, behind Read more** · 158 words

> The Basic 7 is suitable for applying all Floorseal cleaners and sealers.
>
> Its translucent tank has a total capacity of 7 litres and a usable working capacity of 5 litres. The remaining space within the tank provides the air chamber required to build spraying pressure. The sprayer also features an ergonomic pump handle, plastic lance, safety valve and a connection for compatible accessories.
>
> The adjustable nozzle allows the spray pattern to be altered to suit the application, from a finer spray to a more direct stream. The supplied lance provides additional reach and helps apply products accurately to patios, driveways, walls and other surfaces.
>
> The shoulder strap makes the sprayer easier to carry during application, particularly when working over larger areas.
>
> The Basic 7 is best suited to occasional domestic and light-duty use. Customers applying cleaning products regularly or carrying out larger professional projects may prefer the upgraded and heavier-duty Industrial 7 or IK Multi 9 pump-up sprayers.

## Black Limestone Restorer

837 words on the old site. The 459-word paragraph under the second heading is split: the claims go to What it does, which limestones to Where, and the background on why limestone fades plus the acid warnings stay behind Read more.

**Intro** · 35 words always visible · heading: "The ultimate black limestone restorer & black limestone sealer"

> Black Limestone Restorer seals & strongly enhances surface colours to all black & grey limestones. This limestone sealer & restorer will enrich the colour of your black limestone pavers, deepening colour, and restoring faded surfaces.

**What it does** · 109 words · heading: "Black Limestone Restorer sealer will revive limestone that has faded to a dull finish" (the description's own heading)

> Black Limestone Restorer resists water & oil-based staining and also colour enhances the stone. Black limestone pavers will seem ‘blacker’ after the application of this product. Floorseal Black Limestone Restorer does not contain a pigment, it is a clear liquid which penetrates the stone altering the colour making the surface darker. This limestone sealer will dry to a matt, natural but enhanced appearance. It is not a non breathable surface coating that periodically requires stripping and resealing. Black Limestone Restorer is a powerful sealer and colour restorer which only requires a single application.
>
> Floorseal Black Limestone Restorer helps to deepen colour, reversing the natural fading associated with this stone.

**Where to use it** · 93 words · heading: "all black & grey limestones" (lifted from the sentence "Black Limestone Restorer seals & strongly enhances surface colours to all black & grey limestones.")

> Black Limestone Restorer can be used to seal & colour enhance newly laid pavers & tiles. It will also seal and revive older fading or weather worn black limestones.
>
> All black or grey limestones benefit from sealing and the deepening of surface colour. As a rule the deeper the colour of the limestone the more attractive black limestone looks. It is worth noting that, at best, black limestone is really an anthracite colour. Sometimes it is clearly a mid-grey, so is never actually a true black and all lighten in colour quite quickly.

**How to use, lead-in** · 142 words · no heading

> Before sealing it is important that your pavers or tiles are clear of grout, brush in compounds or sand & cement mortars. Obvious dirt, dust and surface contaminants should be removed. For newly laid external limestone we recommend pre-cleaning with Floorseal Sealer Residue Remover, if you have used a brush in compound. The residue remover will break down the invisible resinous slick left either side of the joint. Sealer Residue Remover will also remove general grime, oils and dirt. It is important that the limestone is totally clean and porous before applying the sealer.
>
> Interior floors can be cleaned with Floorseal Stone Floor Cleaner. It is a non-acidic deep cleaning solution for the removal of dirt, grime, oils and waxes. Ensure the limestone is totally dry before any sealing work takes place. We recommend 24 - 48 hours drying time before sealing.

**Intro, behind Read more** · 379 words

> Black limestone naturally fades from darker to lighter shades, this fading can become obvious even during the course of the installation. It is due to a variety of factors some chemical, and some from wear and abrasion. Wear or abrasion makes the surface of a soft stone, like limestone, appear washed out and faded. Wear on darker limestones manifests itself as a lightening of colour, which can be corrected. As limestone is an acid sensitive stone, even rainwater causes the stone to lighten over a relatively short period of time. The limestone becomes slightly etched as rainwater dissolves the surface, this etching process is a roughening of the stone. You will notice this roughness as a lightening of colour, even if you cannot obviously see it.
>
> When pre-cleaning black limestone it is important not to use an acid wash to remove cement residues. If you have already accidentally acid damaged a black limestone we recommend you call us before attempting other sealing or colour restoration treatments. Black Limestone Restorer will restore light acid etching, it is always prudent to carry out a test on a single slab or tile first. This will give an indication of the depth of colour that can be achieved. When installing black limestone the level of care the installer takes is crucial. Joints must be pointed neatly (or grouted) as mistakes can be difficult to correct. Excess jointing compounds may weather off over time but it is better not to have an excess at all! Remember that this is a soft stone that cannot be cleaned with an acid to remove grout or cement staining. Never use an acid to clean black limestone as it will etch the stone!!
>
> Floorseal Black Limestone Restorer seals and improves colour. On exterior surfaces sealing will also inhibit the growth of moss, algae and lichens. The sealer acts as a barrier to prevent general water & oil-based staining on both interior and exterior surfaces. This product does not produce an unnatural shine or gloss finish. It is purely designed to enhance colour and retain the natural appearance of black or grey limestone. This black limestone sealer & colour restorer covers a HUGE 30m² (or more) per litre. This product only needs to be applied in one single application.

**Closing lines** (end of Read more) · 56 words: sizes, user guide, data sheet

## Black Spot Remover Plus

564 words on the old site.

**Intro** · 68 words always visible · heading: "Powerful, targeted black spot elimination formula for patios and paving"

> Black Spot Remover Plus for natural stone, block pavers & concrete patios. Anyone who has tried to remove black spot lichen from a patio or flagstones will know it can be very difficult to remove. Black Spot lichen does not respond to pressure washing alone as it will be deeply ingrained. Some people recommend using bleach to remove black spots on patio but unfortunately, this simply doesn't work.

**What it does** · 108 words · heading: "Trouble with black spots on Indian Sandstone?" (the description's own heading)

> General patio cleaners need not apply here! Most cheap patio cleaners are just simply too weak to remove black spot lichen. They may have some effect but usually do not remove lichens. By using our Floorseal Black Spot Remover Plus it is a case of doing the job correctly with a full-strength product! Furthermore, this product is also a patio algae remover, it will eliminate mould, algae and other similar organic deposits including bird droppings.
>
> We highly recommend our Black Spot Remover Plus as the best product for removing black spot lichens from your patio and paving slabs!
>
> Black Spot Remover Plus is a fantastic professional-strength cleaning product.

**Where to use it** · 111 words · heading: "Black spot removal solution works on all natural stone types" (the description's own heading)

> Black Spot Remover Plus is highly effective at cleaning all garden stonework including walls, coping stones and natural stone patios.
>
> This is an excellent black spot lichen remover for all natural stone and concrete patios. It provides fantastic results on all difficult to remove organic marks and green algae and also works as a general patio stain remover. It can be used on external tiles, concrete, block paving and brickwork. If your Indian sandstone patio is suffering from black spot contamination you may have tried to pressure wash with little or no effect. Our black spot remover will easily remove black spot from both Indian sandstone and also Yorkshire sandstone flags.

**How to use, lead-in** · 134 words · no heading

> Black Spot Remover Plus is applied undiluted using a low-pressure sprayer, watering can or straight from the container. Apply it directly to pavers, slabs, block paving and driveways for an amazing effect. Simply rinse the area after treatment and pressure wash the surface to finish for best results.
>
> Apply the product undiluted, then leave it to dwell and work its magic! The dwell time can be specifically determined by carrying out a test patch on your surface. Typically, this will be up to one hour, you can always extend dwell times or repeat for severe infestations. Black spot removal is always possible but you must follow the instructions! Carrying out a small test patch on the lichen on patio will provide a timing that can be repeated when treating the rest of the area.

**Intro, behind Read more** · 24 words

> Once you have removed black spot lichens it is possible to prevent their return with a periodic over spray of Floorseal Green Remover Concentrate.

**Closing lines** (end of Read more) · 92 words: sizes, user guide, data sheet, contact

## Block Paving Eco Seal

252 words on the old site.

**Intro** · 43 words always visible · heading: "Water-Based Block Paving Sealer"

> Floorseal Block Paving Eco Seal is an easy-to-use water-based sealer. This product can be applied to old or new cement or concrete-based block pavers. This sealer will seal the surface of the paver and solidify sanded joints, thus inhibiting organic growth and staining.

**What it does** · 77 words · heading: "Matt finish block paving sealer" (the description's own heading)

> This paving sealer protects block paving whilst retaining a natural matt finish. Much easier to apply and work with than solvent-based sealers. Block paving Eco Seal can be applied and is dry within a few hours - allow the product to fully cure over the next 24 hours in dry weather.
>
> This environmentally friendly paving sealer is low odour and rapid drying.
>
> The sealer leaves a matt finish, retaining a more natural appearance to your block pavers.

**How to use, lead-in** · 75 words · no heading

> Block Paving Eco Seal is designed to make sealing pavers simple. If the pavers have a sanded joint, you should liberally apply the sealer into the sand to solidify it. When applied to pavers jointed with brush-in compounds you will require less product as the joint does not need solidifying.
>
> The sealer is to be applied in two thin coats, which dry rapidly.
>
> Please allow any newly sanded joints to slump and compact before sealing.

**Closing lines** (end of Read more) · 48 words: sizes, data sheet, contact

## Block Paving Intensive Cleaner

513 words on the old site. The intro on the old site is mostly application. The core method goes to How to use; the ten sentences of tips (test patch, working in sections, weather) stay behind Read more to keep the lead-in short.

**Intro** · 28 words always visible · heading: "Bring your block paving back to life with our outdoor cleaner for block pavers"

> Block Paving Intensive Cleaner is for cleaning dirt, grime, algae and black spot lichens from all forms of block pavers. This includes both clay-based and concrete-based block pavers.

**What it does** · 75 words · heading: "Easily remove common dirt and grime and from your block paving" (the description's own heading)

> Black spot lichens are very difficult to remove, they cannot be removed by pressure washing alone. This intensive block paving cleaning solution will remove black spot lichen and other organic contaminations where jet washing has failed!
>
> Block pavers are easy to clean with this powerful & intensive cleaning solution, easily cutting through dirt, grime and removing black spot lichens.
>
> Please note Floorseal Block Paving Intensive Cleaner is not designed to remove severe white spot lichen.

**How to use, lead-in** · 118 words · no heading

> Apply Block Paving Intensive Cleaner diluted at a rate of 1:1 with clean water and allow the product to dwell on the surface for at least 1 hour. Extend the dwell time when removing heavy contaminations of lichen or other organic staining. Do not allow the product to dry out during the dwell time, the surface must always remain visibly wet with product. Agitate with a stiff brush to move the liquid around the surface and to prevent pooling in low areas.
>
> The key to using Floorseal Block Paving Intensive Cleaner is to pre-wet the surface and apply the product with a sufficient dwell time. Extend dwell times to remove heavy infestations of black spot lichens when required.

**Intro, behind Read more** · 229 words

> We find it is a little more difficult to remove black spot from concrete-based block pavers than it is from clay-based block pavers. We always recommend carrying out a small test patch. This is to familiarise yourself with the application process and timings required to remove the lichens from your pavers. We also recommend working in smaller manageable sections when cleaning large areas, this makes the overall process much easier. You can revisit the odd paver or two that still require more attention whilst the product is being left to dwell on a new section. Be aware jointing materials, like kiln dried sand, can absorb liquid so add more solution periodically. We strongly advise carrying out a small test patch to determine the specific dwell time required. Try not to guess! You may need to adapt the dwell time to suit local conditions. Cool damp days are certainly more suitable than hot bright sunny days.
>
> You may also be interested in; Floorseal Block Paving Eco Seal to seal the surface with a natural matt finish & solidify sanded joints. Or Floorseal Block Paving Sealer & Enhancer to seal & deepen the colour of faded block pavers & solidify sanded joints
>
> Floorseal Cement & Grout Haze Remover a traditional acid based cleaning solution to remove cement staining & residues from clay-based block pavers. Do not apply to concrete-based block pavers.

**Closing lines** (end of Read more) · 38 words: sizes, data sheet, contact

## Block Paving Sealer & Enhancer

392 words on the old site.

**Intro** · 48 words always visible · heading: "Effective Modern Solvent-Based Block Paving Sealer"

> Floorseal Block Paving Sealer & Enhancer is a rapid dry modern solvent-based block paving sealer. This product can be applied to old or new cement/concrete-based or clay based block pavers. The sealer will protect the surface of the paver and solidify sanded joints, inhibiting organic growth and staining.

**What it does** · 109 words · heading: "Rapid dry block paving sealer" (the description's own heading)

> Block Paving Sealer & Enhancer deepens surface colours, enhancing the appearance of your blocks. producing an attractive, durable enhanced finish.
>
> Block Paving Sealer & Enhancer has a modern xylene free solvent-based formula which is low odour, rapid dry & non-flammable. Strongly resists moisture clouding, degradation/discolouration by UV light, resists surface staining & inhibits organic growth.
>
> This sealer will easily penetrate block pavers via its solvent based formula, enhancing dark & earthy colours with a deeper wet look finish.
>
> This paving sealer will dry rapidly and fully cures over the next 24 hours.
>
> Perfect for sealing darker or earthy coloured block pavers, deepening colour with a durable silk/wet look finish.

**How to use, lead-in** · 122 words · no heading

> Easy to apply via roller and/or sprayer.
>
> Dries rapidly & fully cures over 24 hours - apply a minimum of x2 thin coats in dry weather.
>
> You should liberally apply the sealer into the sanded joints to fully solidify the material, thus inhibiting weed growth. Flood the joint and roller (lightly) over the surface to solidify the sand and seal the block.
>
> When applied to pavers jointed with brush-in compounds you will require less product to seal the face of the blocks (as the joint will not require solidifying).
>
> Please allow any newly sanded blocks adequate time for the sand to slump before sealing. This will ensure new sand has become compacted prior to the sealer being applied to bond the sand.

**Intro, behind Read more** · 50 words

> We recommend applying a weed killer to the base of the joint before re-sanding. If you are sealing without re-sanding the joint you should remove all organic growth from the joint. Apply a weed killer to kill any weeds & their roots which may remain deeply embedded into the sand.

**Closing lines** (end of Read more) · 52 words: sizes, data sheet, contact

## Breathable Brick Sealer & Waterproofer

473 words on the old site.

**Intro** · 56 words always visible · heading: "A breathable exterior brick sealer & waterproofer"

> Breathable Brick Sealer & Waterproofer is a water-based impregnating sealer suitable for sealing exterior brickwork. Breathable Brick Sealer & Waterproofer can be applied to any porous clay-based brick, cement-based brick, natural stone & general masonry. This penetrating sealer resists rainwater penetration, UV light, carbon deposits and organic growth. Rapid drying - free from solvents & VOCs.

**What it does** · 131 words · heading: "An impregnating sealer which resists water, UV light & carbon deposits" (the description's own heading)

> This highly effective brick wall sealer will last 10 years or more on exterior walls. Impregnating sealers have a greater resistance to UV light, rainwater penetration & carbon deposits than normal acrylic sealers. Impregnating sealers are superior to surface acrylic sealers which are film-forming, this film or 'skin' can lead to trapped moisture. Impregnating sealers cannot trap moisture and are 100% breathable.
>
> Breathable Brick Sealer & Waterproofer is non-film forming, it does not alter the appearance of the sealed surface. The sealing polymers are deposited within the pores of the brick, thus sealing from within.
>
> The sealer is non-film forming, so cannot trap moisture and will not require stripping in the future. This form of external brick sealer can simply be reapplied if the porosity of the brick increases over time.

**Where to use it** · 58 words · heading: "any porous clay-based brick, cement-based brick, natural stone & general masonry" (lifted from the sentence "Breathable Brick Sealer & Waterproofer can be applied to any porous clay-based brick, cement-based brick, natural stone & general masonry.")

> Breathable Brick Sealer & Waterproofer is suitable for sealing old rubble-filled walls so appropriate for use on listed or historic buildings. But can also be applied to newly built brick walls & other structures.
>
> This product can also be applied indoors, typically to surfaces in wet areas which cannot be sealed with our Interior Brick Sealer & Dustproofer.

**How to use, lead-in** · 101 words · no heading

> This product is easy to apply using a low-pressure sprayer in one generous application with a light top-up application approximately 40 minutes later. Once the sealer has been applied please redistribute any areas where the sealer may have collected or pooled within 20-30 minutes. This can be completed using a brush or roller, this ensures no sealer has been left on the surface. Very porous bricks may absorb all the sealer immediately.
>
> Do not allow any sealer to simply dry on the surface, it should all have been absorbed into the treated surface or be removed (where present) after 20-30 minutes.

**Intro, behind Read more** · 62 words

> Please adjust the amount of sealer being applied based on porosity. Old Victorian clay bricks will be more porous than a modern dense house brick. Sand-blasted brick and masonry will be very porous. Very dense surfaces may not require a 2nd application, please carry out a test before any application to check the level of porosity of the material to be sealed.

**Closing lines** (end of Read more) · 47 words: sizes, data sheet, contact

## Brick & Mortar Cleaner

183 words on the old site. One section and 115 words of real text: what it removes, then how to rinse and dilute. Not enough for a details block.

**Intro** · 62 words always visible · heading: "For the removal of mortar, cement & lime hazing from general brickwork"

> Brick & Mortar Cleaner is a powerful cleaning agent for the removal of lime based contaminations from general clay brickwork. The product removes hazing from modern cements, mortar & traditional lime pointing. This also includes fresh/light efflorescence powder/salting.
>
> Brick & Mortar Cleaner is typically applied to external surfaces but can also be applied to internal walls due to its low fume formula.

**How to use, lead-in** · 53 words · no heading

> Always rinse the surface after use as mortar/cement/lime residue will become suspended in the liquid during treatment. The rinsing process will ensure any residue/contaminants/materials are completely removed from the surface.
>
> For heavy contaminations, apply undiluted and/or repeat the process. For mild contaminations, you may be able to dilute the product (subject to testing).

**Closing lines** (end of Read more) · 56 words: sizes, user guide, data sheet, contact

## Car Tyre Mark Remover

175 words on the old site. Only 105 words of real text: three sentences on what it removes and where, two on applying it. The first three make the intro; there is not enough for a details block.

**Intro** · 66 words always visible · heading: "Car Tyre Mark Remover for the easy removal of rubber car tyre marks & scuffs"

> Car Tyre Mark Remover effortlessly removes rubber tyre marks & scuff marks from concrete, painted & other water resistant hard floors. Removes rubber marks, dirt, grime, grease, surface oils, fresh soot & general soiling from concrete, asphalt, screeds, epoxy painted floors, porcelain, ceramic tiles, natural stone & other hard floors. Suitable for Industrial units, loading bays, workshops garages, car show rooms, domestic garages & domestic driveways.

**How to use, lead-in** · 35 words · heading: "Easy to apply with a simple low-pressure pump up sprayer, with excellent cleaning results" (the description's own heading)

> Apply undiluted via a low pressure pump-up sprayer and allow to dwell on the surface, rinse off after use. This product can be used in conjunction with floor machines and extracted with a wet vacuum.

**Closing lines** (end of Read more) · 45 words: sizes, data sheet, contact

## Caravan & Motorhome Cleaner

286 words on the old site.

**Intro** · 29 words always visible · heading: "A safe & effective caravan cleaner for the removal of a multitude of stains"

> Caravan Cleaner is a powerful cleaner, suitable for deep cleaning caravans & motorhomes. This product removes of algae, oils, grease, black streaks, bird droppings, traffic film & general grime.

**What it does** · 56 words · heading: "cleans the treated surface without damage" (lifted from the sentence "Caravan Cleaner does not contain bleaching agents or abrasives so cleans the treated surface without damage.")

> Caravan Cleaner does not contain bleaching agents or abrasives so cleans the treated surface without damage. Caravan Cleaner improves appearance and inhibits organic growth. Great for deep cleaning in the colder wetter months of the year and general daily cleaning in the summer.
>
> Perfect for DIYers and professional cleaning contractors for deep cleaning & general maintenance.

**Where to use it** · 56 words · heading: "the variety of surfaces you will encounter when cleaning caravans & motorhomes" (lifted from the sentence "Safe to use on the variety of surfaces you will encounter when cleaning caravans & motorhomes.")

> Safe to use on the variety of surfaces you will encounter when cleaning caravans & motorhomes. This includes plastics, vinyl, rubber, acrylic windows, GRP, Aluminium, ABS, paintwork, wheels, tow hitch areas & decals.
>
> As this product cleans plastics etc it is safe to use on UPVC windows and doors and also the plastic/UPVC frames of conservatories.

**How to use, lead-in** · 92 words · no heading

> Caravan Cleaner can be used at various dilution rates. Typically 1:20 (200ml in 4 litres of warm, not hot, water) or for more severe grime 1:4 (1 litre in 4 litres of warm, not very hot, water).
>
> Simply apply via cloth, sponge or sprayer, agitate then rinse off with clean water. This effective caravan cleaning solution can also be applied through a pressure washer lance.
>
> The dilution rate can be altered to suit the condition of the surface to be cleaned - from as little as 1:100 up to being applied undiluted.

**Closing lines** (end of Read more) · 39 words: sizes, data sheet, contact

## Cement & Grout Haze Remover

423 words on the old site.

**Intro** · 58 words always visible · heading: "Highly effective cleaner for the removal of grout hazes and cement mess"

> Cement & Grout Haze Remover is suitable for removing general grout haze, mortar staining, cement staining, lime plaster haze & concrete staining from acid resistant natural stone, pavers & tiles. This includes sandstones, slate, porcelain, ceramic tiles and clay-based tiles. It can also be used as an efflorescence remover on brickwork, acid resistant natural stone and block pavers.

**What it does** · 72 words · heading: "removing general grout haze, mortar staining, cement staining, lime plaster haze & concrete staining" (lifted from the sentence "Cement & Grout Haze Remover is suitable for removing general grout haze, mortar staining, cement staining, lime plaster haze & concrete staining from acid resistant natural stone, pavers & tiles.")

> Cement & Grout Haze Remover will remove general grout hazes left after tiling internal floors or walls. Always rinse the treated surface with clean water after its use. Once the tiles are dry simply buff the surface with a soft cloth, thus removing any remaining contaminants.
>
> Cement residues left on darker stones, like slate, will be very obvious after installation, Cement & Grout Haze Remover will effectively and easily remove the staining.

**Where to use it** · 73 words · heading: "Suitable for remaining deposits from all non acid sensitive natural stone" (the description's own heading)

> This product is suitable for use on sandstone, slate, porcelain tiles, ceramic tiles, clay-based tiles and clay-based block pavers. Cement & Grout Haze Remover is not to be used on acid sensitive surfaces like marble, travertine, finely finished concrete, cement pavers, limestone and terrazzo.
>
> *Please note this product is not for the removal of resin based brush in compounds or resin-based grouts and should not be used on acid sensitive surfaces like limestone.

**How to use, lead-in** · 119 words · no heading

> Apply the solution to newly installed patios, driveways, pavers & interior tiles to remove cement residues left over from construction processes. After use, always heavily rinse the surface as the cement residues will be suspended in the liquid. The rinsing process will ensure any contaminants are removed from the surface. Follow the same process when removing efflorescence from clay-based block pavers, natural stone & tiles. For heavy contamination of cement or grout, you should use the product undiluted and/or repeat the process. The solution can be diluted for less severe staining.
>
> Cement & Grout Haze Remover is typically applied undiluted but can be diluted for less severe contaminations. Apply allow to react and rinse away within a few minutes.

**Intro, behind Read more** · 38 words

> Once the residue is removed we recommend sealing the surface to further protect the stone. Sealing the surface means it will resist liquid-based staining, ongoing maintenance becomes easier. Floorseal has various types of sealers to suit most situations.

**Closing lines** (end of Read more) · 40 words: sizes, data sheet, contact

## Cleaner Additive

290 words on the old site. Sentence 9 gives the dose as 50ml to 200ml per litre; How to use and the FAQs say per 5 litres. Floorseal to confirm.

**Intro** · 37 words always visible · heading: "Foaming & thickening agent to boost cleaning power"

> Add our Cleaner Additive to boost the cleaning power of our exterior cleaners. Cleaner Additive can be in conjunction with our Patio Cleaner Plus, Black Spot Remover Plus or Render Cleaner Softwash Solution to boost cleaning power.

**What it does** · 92 words · heading: "Helps our patio cleaning products cling to surfaces and prevent premature drying" (the description's own heading)

> Cleaner additive helps our products cling to vertical surfaces and reduces the likelihood of premature drying. Cleaner Additive also slightly foams to identify the areas already treated with one of our exterior cleaners.
>
> Extremely useful when removing black spot lichens and tackling really dirty patios. This product will foam up to identify areas which have been treated with cleaner after pre-wetting the surface with water.
>
> This products helps the cleaning agent to cling to the surface and slows the natural drying process down, thus boosting the performance of the primary cleaning agent.

**Where to use it** · 82 words · heading: "walls, lintels or roofs" (lifted from the sentence "This may be to help to prevent the products drying too quickly or help the cleaner cling to a vertical surface such as walls, lintels or roofs where it is difficult to apply a large volume of cleaning product.")

> This product can be added to Black Spot Remover Plus, Patio Cleaner Plus & Render Cleaner Softwash Solution to boost their performance. This may be to help to prevent the products drying too quickly or help the cleaner cling to a vertical surface such as walls, lintels or roofs where it is difficult to apply a large volume of cleaning product.
>
> Cleaner Additive is also suitable for use on roofs & walls where there is little opportunity to directly agitate the surface.

**How to use, lead-in** · 23 words · no heading

> Floorseal Cleaner Additive should be diluted into the main cleaning product in small amounts - 50ml to 200ml per litre of cleaning fluid.

**Closing lines** (end of Read more) · 36 words: sizes, data sheet, contact

## Concrete Floor Sealer

307 words on the old site.

**Intro** · 55 words always visible · heading: "Durable sealer for concrete floors"

> Floorseal Concrete Floor Sealer is a water-based & rapid-dry sealer. This concrete sealer will dry to a translucent, very low sheen satin (almost matt) finish. It is suitable for sealing and hardening concrete floors, walls, steps and worktops. Concrete Floor Sealer is a dust sealer for concrete floors which resists staining and prevents natural dusting.

**What it does** · 63 words · heading: "resists staining and prevents natural dusting" (lifted from the sentence "Concrete Floor Sealer is a dust sealer for concrete floors which resists staining and prevents natural dusting.")

> The product will dry rapidly and cure in approximately 24 hours. This concrete sealer is water based, low odour, easy to apply & dries rapidly. Suitable for use as a primer prior to painting with durable floor paints, including 2-part epoxy paints.
>
> Concrete Floor Sealer can be over painted with a quality paint; it can be used as primer prior to using micro-toppings.

**Where to use it** · 75 words · heading: "Dustproof the surface finish for both new and old concrete flooring" (the description's own heading)

> Concrete Floor Sealer provides an economical way of sealing and dust-proofing domestic surfaces, garage floors, walls, steps and industrial/commercial walls & floors. This product can be used on interior or exterior projects.
>
> This dustproofer & sealer can be used as a concrete sealant for existing concrete surfaces and newly laid concretes (allow 28 days drying after pouring).
>
> This sealer can be used to seal power floated concretes and anhydrite screeds, this includes other porous screeds.

**How to use, lead-in** · 31 words · no heading

> This product is easy to apply via a low-pressure pump up sprayer. It can also be applied with a textured masonry style roller. Apply 2 consecutive coats approximately 1 hour apart.

**Closing lines** (end of Read more) · 67 words: sizes, user guide, data sheet, contact

## Concrete Penetrating Sealer

334 words on the old site.

**Intro** · 28 words always visible · heading: "100% breathable penetrating sealer for interior or exterior concrete"

> Concrete Penetrating Sealer is a fully breathable matt finish impregnating sealer. This concrete sealer is suited to applications where, once sealed, the treated surface retains an unaltered appearance.

**What it does** · 112 words · heading: "resist the penetration of damp/water & salts" (lifted from the sentence "This effective sealer is perfect for any situation where the treated surface will need to resist the penetration of damp/water & salts.")

> Concrete Penetrating Sealer allows moisture vapour transmission, suitable for any surface where moisture transfer is required. This effective sealer is perfect for any situation where the treated surface will need to resist the penetration of damp/water & salts.
>
> Concrete Penetrating Sealer does not alter the surface it is applied to, the sealing polymers are locked into the pores of the concrete. Therefore Concrete Penetrating Sealer will not reduce the slip resistance of the treated material. The polymers which seal the concrete penetrate the surface and become meshed into the pores, they do not create a surface sheen or shine. It is for this reason we describe the sealer as 'matt natural finish'

**Where to use it** · 61 words · heading: "internal or external concrete floors, walls or roofs" (lifted from the sentence "Suitable for sealing internal or external concrete floors, walls or roofs.")

> Suitable for sealing internal or external concrete floors, walls or roofs. This includes dense, polished or finely ground concrete.
>
> Food safe, so suitable for worktops, can also be applied in domestic bathrooms & wet rooms. This product can be applied to commercial floors, cladding & roofs.
>
> Perfect for general concrete/screeds - interior or exterior - Resists salt/water damage in marine environments.

**How to use, lead-in** · 57 words · no heading

> Concrete Penetrating Sealer should be applied to a totally dry surface and allowed to penetrate into the pores. You should wipe any excess from the surface before it dries (if an excess is noted). This product can be sprayed on, applied with a roller, brush or paint pad.
>
> *For freshly laid concrete wait 28 days before sealing.

**Closing lines** (end of Read more) · 67 words: sizes, user guide, data sheet, contact

## Concrete Wash

245 words on the old site. The only method text is three sentences about rinsing afterwards. It would sit better as the closing note of How to use than as the lead-in.

**Intro** · 55 words always visible · heading: "Concrete Wash is a low fume effective concrete etching solution"

> Concrete Wash is a powerful concrete cleaning solution which cleans & etches concrete prior to further treatments. The application of this solution removes laitance, generally cleans & etches concrete floors prior to further treatments, like painting.
>
> This effective cleaning agent can be applied to exterior concrete & internal surfaces due to its low fuming properties.

**What it does** · 84 words · heading: "Prepares concrete prior to painting, removing laitance & salt contaminations" (the description's own heading)

> Suitable for etching general rough concretes prior to painting. And also lightly etching power floated concrete prior to primers and paints being applied. This product will remove 'the fat' or laitance from newly laid concretes or any concrete which has not been previously treated.
>
> Please Note: Do NOT apply to finely finished/decorative concretes (or other finely finished acid sensitive surface) unless preparing them for further treatments i.e. over painting. This product is designed to etch/roughen the surface so primers/paints can key/adhere to the surface.

**How to use, lead-in** · 48 words · no heading

> After use, always rinse the surface as concrete residue will be suspended in the cleaning product. The rinsing process will ensure any contaminants/material are removed from the surface. The rinsing process should always be followed particularly when removing laitance, generally etching the surface and removing light efflorescence salting.

**Closing lines** (end of Read more) · 38 words: sizes, data sheet, contact

## Conservatory & UPVC Cleaner

238 words on the old site.

**Intro** · 29 words always visible · heading: "The best conservatory & UPVC cleaner for dirt, grime, oils & organic contaminations"

> Conservatory & UPVC Cleaner is suitable for cleaning UPVC window frames & conservatories. Perfect for the removal of dirt, grime, green algae, black streaking, bird droppings and greasy residues.

**What it does** · 59 words · heading: "cleans the treated surface without damage" (lifted from the sentence "Conservatory & UPVC Cleaner does not contain bleaching agents or abrasives so cleans the treated surface without damage.")

> A concentrated solution which can be diluted for deep & effective cleaning of window frames and conservatories. Safe for use on UPVC, plastics, powder coated metals, aluminium, glass & paintwork.
>
> Conservatory & UPVC Cleaner does not contain bleaching agents or abrasives so cleans the treated surface without damage. Greatly improves appearance, perfect for deep cleaning & general ongoing cleaning.

**How to use, lead-in** · 90 words · no heading

> Conservatory & UPVC Cleaner can be used at various dilution rates. Typically 1:20 (200ml in 4 litres of warm, not hot, water) or for more severe grime 1:4 (1 litre in 4 litres of warm 'not very hot' water). Can be applied 1:1 for severe marks.
>
> Simply apply via cloth, sponge or sprayer, agitate then rinse off with clean water. This effective conservatory cleaning solution can also be applied through a pressure washer lance.
>
> This product can also be applied through one of our hand sprayers to clean interior frames.

**Closing lines** (end of Read more) · 47 words: sizes, data sheet, contact

## Everyday Porcelain Tile Cleaner

201 words on the old site.

**Intro** · 61 words always visible · heading: "Specialist daily cleaning solution for interior porcelain tiled flooring"

> Everyday Porcelain Tile Cleaner is for daily cleaning of interior porcelain tiles. Suitable for all types of fully vitrified porcelains such as polished, glazed or matt finish porcelain tiles. Thoroughly cleans & leaves a streak-free finish to indoor porcelain & general ceramic tiling in kitchens, bathrooms and living areas.
>
> Perfect for all modern porcelain tiled floors found within homes and businesses.

**What it does** · 63 words · heading: "Powerful cleaning & degreasing power" (the description's own heading)

> Mop on & rinse away to safely remove general dirt, grime and greasy residues. Does not adversely affect other hard floors, metals, plastics, floor polishes or paints.
>
> Everyday Porcelain Tile Cleaner is perfect for cleaning & degreasing general interior porcelains & ceramic tiled floors. This product can be applied via normal mop & bucket systems to clean everyday dirt, grime & oily residues.

**How to use, lead-in** · 29 words · no heading

> This product can be used at various dilution rates to suit the level of soiling.
>
> Dilute at 1:20 (with warm water) for general cleaning or 1:4 for deeper cleaning.

**Closing lines** (end of Read more) · 34 words: sizes, data sheet, contact

## Exterior Wood Sealer

273 words on the old site. The three sentences on which woods and climates (34 words) are too few for their own Where to use it block, so they sit inside What it does.

**Intro** · 29 words always visible · heading: "Breathable exterior wood sealer for all external softwood and hardwood surfaces"

> Exterior Wood Sealer is a subsurface sealer & preserver for exterior wood. Suitable for use to seal sheds, fences, tables, chairs, workshops & decking with an invisible protective seal.

**What it does** · 144 words · heading: "Invisible Wood Sealer" (the description's own heading)

> This natural wood sealer creates a powerful water repellent surface, it is highly resistant to UV light & moisture penetration. The application of this product extends the lifespan of exterior wood by inhibiting the growth and staining of moulds & algae.
>
> Highly suited when sealing surfaces located in damp climates and shaded areas. Can be applied to softwood or hardwood to resist rotting and warping. Apply to Oak, Beech, Pine, Red Cedar, Douglas Fir & more. Up to 10 years protection from the elements.
>
> The sealer will penetrate the surface of the wood creating a water repelling barrier. This in turns inhibits the growth of organic contaminants such as green algae & also acts as a barrier against damp.
>
> This sealer is an invisible sealer which does not alter the appearance of the wood. Perfect for protecting exterior wood without altering its natural appearance.

**How to use, lead-in** · 35 words · no heading

> Apply via low pressure pump-up garden sprayer or brush, work the product into the surface with a brush (if required). After each application any run off can be worked back into the surface with brush.

**Closing lines** (end of Read more) · 51 words: sizes, data sheet, user guide

## Flagstone Sealer

483 words on the old site. The old "Pre-cleaning your Flagstones" section is a list of other Floorseal products. It keeps its heading and moves behind Read more; its closing note on drying times goes to How to use.

**Intro** · 38 words always visible · heading: "Rapid Dry Flagstone Sealer For Natural Stone & Faux Concrete Flagstones"

> This solvent-based sealer will invigorate the stone, leaving an enhanced silk finish. The product will blend with earthy colours to enrich the appearance of flagstones. Flagstone Sealer removes the dusty, washed out appearance that older flagstones suffer from.

**What it does** · 59 words · heading: "A modern solvent-based formula which invigorates flagstone floors" (the description's own heading)

> Flagstone Sealer will seal the surface against general liquid staining, bind dust & inhibit organic growth on exterior surfaces.
>
> Floorseal Flagstone Sealer is an easy to apply solvent-based floor finish, easy to work with and dries rapidly. The formula is Xylene and Polyurethane free and will not crack, peel or blister, penetrating into the stone to protect and enhance.

**Where to use it** · 70 words · heading: "most natural stone or concrete replica flagstones" (lifted from the sentence "Can be applied to most natural stone or concrete replica flagstones.")

> Can be applied to most natural stone or concrete replica flagstones. Flagstone Sealer is suitable for both newly laid and older flagstone floors. This rapid dry sealer can be applied to York Sandstone, Blue Lias, Indian Sandstone, Kandla Grey Sandstone, Cotswold Stone, Rough/honed limestone, Black Limestone, Basalt, Slate, Faux Concrete Flagstones & more.
>
> Perfect for old Flagstone floors or modern replica concrete slabs for sealing and enriching the surface colour.

**How to use, lead-in** · 83 words · no heading

> We recommend applying a minimum of 2 coats to protect the surface. You may apply more product (in thin coats) to create a more obvious sheen when sealing very porous interior floors. Apply using a masonry style roller, paint pad or microfibre flat mop, microfibre cloth or brush (for very porous floors).
>
> Please note: When deep cleaning (particularly) old flagstones you should neutralise any cleaning agent (by rinsing thoroughly) and wait 3-5 days before sealing. Ensure all slabs are totally dry before sealing.

**Intro, behind Read more** · 162 words

> **Pre-cleaning your Flagstones**
>
> For interior pre-cleaning & everyday cleaning you may be interested in:-
>
> Floorseal Stone Floor Cleaner - This product deep cleans porous surfaces, removing dirt, grime & grease. This product is highly recommended as a deep, pre-cleaning solution. Can be applied to natural flagstone floors - rinse thoroughly after use. Then allow the floor to dry over the next few days.
>
> Floorseal Cement & Grout Haze Remover - A cleaning solution for interior or exterior flagged floors, removes grout haze & cement staining from acid resistant surfaces - Do not use on Limestone, Concrete (faux/replica flagstones), Bath Stone, Cotswold Stone, Blue Lias. Only suitable for slates, sandstone & York Sandstone.
>
> Floorseal Ph Neutral Floor Cleaner - for day to day cleaning of interior floors once the surface is sealed. This product will not affect/disturb any of our sealers.
>
> For exterior surfaces, we recommend Black Spot Remover Plus or Patio Cleaner Plus for natural stone (or concrete) which requires deep cleaning.

**Closing lines** (end of Read more) · 52 words: sizes, data sheet, contact

## Granite Paver Sealer

440 words on the old site.

**Intro** · 49 words always visible · heading: "A fully breathable impregnating sealer for porous granite pavers & tiles."

> Granite Paver Sealer is a fully breathable invisible impregnating sealer suitable for natural honed granite pavers and tiles. This natural granite sealer does not alter the surface it is applied to. Your treated granite surfaces will resist liquid-based staining and inhibit organic growth such as algae, slime & lichens.

**What it does** · 148 words · heading: "totally invisible as it sinks into the pores of the granite" (lifted from the sentence "This sealer will not alter the appearance of the material it is applied to, it is totally invisible as it sinks into the pores of the granite.")

> Ongoing maintenance is much easier when the surface of the granite is sealed. This penetrating sealer soaks into the surface of the granite and becomes meshed into the pores of the stone. As this product is a breathable sealer it will still allow 100% moisture vapour transmission.
>
> This sealer will not alter the appearance of the material it is applied to, it is totally invisible as it sinks into the pores of the granite. The active components of the sealer penetrate the surface of the stone and become meshed into its pores. We describe this product as matt finish but in actual fact it has no visible finish due to it being a sub-surface penetrating sealer.
>
> Granite Paver Sealer cannot wear like a surface topical sealer as there is no coating to wear off.
>
> Granite Paver Sealer will leave the treated surface with a invisible breathable natural seal.

**Where to use it** · 77 words · heading: "Use Granite Paver Sealer to seal both the face of the stone & grout lines" (the description's own heading)

> Granite Paver Sealer Sealer allows vapour transmission so is suitable for sealing both newly laid paving which may still be releasing moisture.
>
> This granite paver sealer will seal both the face of the stone and the associated grout lines. This includes lime based joints, sand, Portland cement based pointing and any semi-porous resin based grout. Any porous granite can be sealed with this product.
>
> This sealer can be used on external or internal surfaces including wet rooms.

**How to use, lead-in** · 93 words · no heading

> Penetrating sealers should be applied to a totally dry stone and be allowed to soak into the pores of the tile. Make sure you wipe any excess from the surface before it dries. This product can be applied by roller, paint pad or brush in two consecutive applications. After allowing the product to soak in, remove any obvious excess within approximately 10 - 20 minutes. You should remove the excess with microfibre cloths, absorbing all obvious excess wet sealant. If the granite is particularly dense you may only require one application of product.

**Closing lines** (end of Read more) · 47 words: sizes, data sheet, contact

## Green Remover Concentrate

528 words on the old site. Sentences 17-18 give the yield and coverage (5 litres makes 30 litres and covers 120-150 m²). They sit behind Read more here; they are also the natural source for a coverage fact.

**Intro** · 53 words always visible · heading: "Powerful cleaning agent for eliminating organic green contaminations from roofs, tarmac, walls, patios & other hard outdoor surfaces"

> Green Remover Concentrate will effectively remove green organic contaminations from roofs, tarmac, resin bound driveways, concrete, natural stone, block pavers, patios, paths, wood & hard-surfaced driveways. This powerful cleaning fluid treats external vertical and horizontal surfaces, removing problematic organic growth. For the treatment of green growth, algae, moulds & lichens other organic contaminations.

**What it does** · 128 words · heading: "Spray on and leave the cleaner to eliminate green organic contaminations without agitation" (the description's own heading)

> Simply spray the product on and walk away, it could not be easier. This powerful cleaning agent has a non-acidic formula so it will not damage acid-sensitive surfaces like limestones or concrete. Green Remover Concentrate is highly effective at removing green contaminants and is suitable for use as a general one-step patio cleaner. This product removes the need to regularly pressure wash green organic contaminations, algae & mould from your patio or pavers.
>
> This cleaning fluid can be used as a general one-step, no-rinse patio cleaner. It can also be used as a quick periodic cleaning solution to treat surfaces which have been sealed with one of our sealers. It will also inhibit the reappearance of green growth, algae & lichens when applied once or twice per year.

**Where to use it** · 45 words · heading: "external vertical and horizontal surfaces" (lifted from the sentence "This powerful cleaning fluid treats external vertical and horizontal surfaces, removing problematic organic growth.")

> Green Remover Concentrate can be applied to any roof, driveway, patio, render, sheds, fences, resin drives & other external hard surfaces.
>
> Green Remover Concentrate is Ph neutral so does not adversely effect the treated surface or surrounding surfaces such as UPVC, metals, wood & composites.

**How to use, lead-in** · 140 words · no heading

> For the removal of heavier build-ups of green growth liberally spray over the area and allow the solution to soak in. This will start to break down any growth over the following days/weeks/months. For best effect always fully saturate the surface so the solution is fully absorbed into the contamination you wish to remove.
>
> Green Remover Concentrate is to be diluted 1:5 with clean water, you do not need to apply this product undiluted. (It can also be used at a dilution rate of 1:3 when treating heavily contaminated surfaces). Apply Green Remover Concentrate using a low-pressure sprayer, saturate the surface making sure not to exceed 5m² per litre of diluted cleaning fluid. Please allow the product to dry on/into the surface to remove green organic growths, algae & moulds. Do not rinse the product from the surface after application.

**Intro, behind Read more** · 72 words

> Follow the same procedure for the removal of green growth & other organic contaminants on tarmac or resin bound driveways.
>
> 5 litres of Green Remover Concentrate will produce 30 litres of cleaning fluid (when diluted at 1:5). This means you can cover a surface area of 120m² - 150m² with a single 5-litre container! Green Remover Concentrate is one of the most economical and effective green organic growth removers on the market.

**Closing lines** (end of Read more) · 59 words: sizes, data sheet, contact, user guide

## Hand Held Sprayer

89 words on the old site. Accessory: 68 words. No details blocks.

**Intro** · 29 words always visible · no heading

> Our Hand Held Spray Makers are an easy-to-use 750ml spray making head & containers suitable for spraying Floorseal cleaning solutions. Such as Stone Pro & other liquid cleaning agents.

**Intro, behind Read more** · 39 words

> This sprayer is resistant to some of our stronger cleaning agents, simply rinse out and use again!
>
> Can also be used for other purposes around your property. Please store in a cool dry place after rinsing out the container.

**Closing lines** (end of Read more) · 21 words: sizes, contact

## Hard Floor Cleaner & Degreaser

243 words on the old site. The six bullets repeat the key points shown beside the buy button. The two about surfaces are used in Where to use it; the other four stay behind Read more.

**Intro** · 50 words always visible · heading: "A safe & effective hard floor degreasing cleaner for most hard floors"

> Floorseal Hard Floor Cleaner & Degreaser is suitable for general cleaning & degreasing of hard floors & general work surfaces. Suitable for a multitude of hard floors and general work or kitchen surfaces.
>
> This product is a powerful cleaning solution to remove dirt, grime and degrease commercial & domestic flooring.

**Where to use it** · 57 words · heading: "a multitude of hard floors and general work or kitchen surfaces" (lifted from the sentence "Suitable for a multitude of hard floors and general work or kitchen surfaces.")

> - Can be applied to ceramics, porcelains, vinyl, natural stone, porcelains, concrete, terracotta, quarry tiles, bricks & more.
> - Can also be applied to metals, and plastics in kitchens.
>
> Can also be used as a surface cleaner to clean general metals & plastics. Can be used as an everyday cleaner for wooden flooring coated with varnishes or epoxy finishes.

**How to use, lead-in** · 62 words · no heading

> Adjust the dilution rate to suit the level of contamination found on site.
>
> Alter the dilution rate to suit to level of contamination found on site. Typically the dilution rate is 1:20 to 1:4 but can be used undiluted.
>
> Apply via mop & bucket, hand sprayers for metal kitchen units (see accessories), flat mops, rotary machines and scrubber driers. Rinse after use.

**Intro, behind Read more** · 24 words

> - Degreases & cleans most hard floors
> - Water-based & low odour
> - Economic dilution rates
> - Apply via machine, mop & bucket, sponge, hand sprayer or cloth.

**Closing lines** (end of Read more) · 38 words: sizes, data sheet, contact

## IK 3.2m Extendable Telescopic Sprayer Lance

126 words on the old site. Accessory: 126 words, mostly two bullet lists. No details blocks.

**Intro** · 25 words always visible · no heading

> The 3.2m Telescopic Sprayer Lance is designed to increase spraying reach when applying cleaning products and compatible water-based treatments to high or difficult-to-access exterior surfaces.

**Intro, behind Read more** · 101 words

> It is particularly useful for treating:
>
> - Roof tiles
> - Rendered buildings
> - High exterior walls
> - Gable ends
> - Conservatory roofs
> - Other difficult-to-reach surfaces
>
> The lance extends to approximately 3.2 metres, allowing the user to treat elevated areas while keeping the main sprayer at ground level.
>
> Its lightweight fibreglass construction helps provide greater control and precision during application. The lance folds down in sections, making it easier to carry, transport and store when it is not in use.
>
> The telescopic lance can be used with the following sprayers in the Floorseal range:
>
> - Basic 7 Pump-Up Sprayer
> - Industrial 7 Pump-Up Sprayer
> - IK Multi 9 Pump-Up Sprayer

## IK Multi 9 Professional Pump-Up Sprayer

179 words on the old site. Accessory: features and a bullet list. No details blocks.

**Intro** · 30 words always visible · no heading

> The IK Multi 9 is a robust, professional-quality pump-up sprayer designed for applying Floorseal cleaning products and compatible water-based sealers to patios, driveways, roofs, render, masonry and other exterior surfaces.

**Intro, behind Read more** · 149 words

> Its durable construction and chemical-resistant components make it particularly suitable for demanding exterior cleaning and maintenance work. It can be used with Ph neutral, acidic and alkali cleaning solutions.
>
> The sprayer has a 6-litre working capacity, allowing sufficient space within its 8-litre tank for pressurisation. It is supplied with an adjustable cone nozzle and a fan spray nozzle, making it suitable for both targeted treatment and more even coverage over larger surface areas.
>
> - Professional-quality pump-up pressure sprayer
> - Suitable for patios, driveways, roofs, render, brickwork and masonry
> - Suitable for Floorseal sealers & cleaning products
> - Adjustable cone nozzle for targeted application
> - 1.3-metre reinforced hose
> - 3-bar safety pressure-release valve
> - Shoulder strap for easier carrying
> - Fully reusable when cleaned and maintained correctly
>
> The IK Multi 9 is a professional, serviceable sprayer designed for long-term use. An extendable fibreglass lance is available separately for applying compatible products to roofs, render and other difficult-to-reach areas.

## Indian Sandstone Sealer & Colour Intensifier

844 words on the old site. 844 words on the old site. What it does takes the eight sentences about the finish. Behind Read more: the formula claims, 191 words on other products, and the last paragraph (44-50), which repeats 22-30 almost word for word and could be dropped.

**Intro** · 51 words always visible · heading: "One of the most popular Indian sandstone sealers in the UK"

> This subtle sandstone sealer has been specially formulated for sealing Indian sandstone patios and pavers. Indian Sandstone Sealer & Colour Intensifier is also suitable for other sandstones such as York sandstone, it can be used on internal floors. Exceptionally easy to apply and will create a subtle colour enriched matt finish.

**What it does** · 133 words · heading: "Enhances all common Indian sandstone paving with deeper colours and a matt protective finish" (the description's own heading)

> This Indian sandstone sealers primary purpose is to enhance the natural appearance of the sandstone. It is not designed to make sandstone seem shiny or unnatural. The best way to describe this sandstone sealer is that deepens colour but dries to a subtle natural matt finish. If you like the appearance of Indian sandstone when it is slightly damp, this sealer would be the correct sealant to choose. Indian Sandstone Sealer & Colour Intensifier will slightly increase the depth of colour, highlighting the warmer tones, veining and natural shading. Once sealed the attractive enhanced matt finish inhibits water and oil-based staining. It will also help to prevent efflorescence, moss, algae, and black spot on external surfaces. Indian Sandstone Sealer & Colour Intensifier creates a surface tension that reduces the need for regular maintenance.

**How to use, lead-in** · 95 words · no heading

> The sealer can be applied straight after new pavers are laid. Indian sandstone is very porous so readily accepts this form of impregnating sealer. The sealer has been developed to penetrate the surface quickly, easily and evenly. Apply the sealer and remove any excess product after approximately 20 - 30 minutes. After 40 minutes to an hour have elapsed since the first application you can now apply more product. You will not use as much product during this second application - remove any excess as before. A few microfibre cloths are useful for this purpose.

**Intro, behind Read more** · 470 words

> We highly recommend this product as an Indian stone sealer for external pavers and slabs. The sealer is water based, low odour and rapid drying. Indian sandstone often contains a large amount of colour which can be highlighted and subtly intensified. By using Floorseal Indian Sandstone Sealer & Colour Intensifier the natural colour contained within the stone will be enhanced. Indian Sandstone Sealer & Colour Intensifier seals the surface but is 100% breathable. The colour enhancing element of this sealer improves the appearance of the stone, whilst the impregnating element seals the surface. This natural stone sealer does not contain polyurethanes or surface forming lacquers which can blister, peel, crack, or flake over time. Does not contain any unpleasant solvents and is VOC free.
>
> As this sandstone sealer is 100% breathable you will not experience any issue with trapped moisture.
>
> It will never require stripping as it is not a surface coating which can become worn.
>
> This is our most popular sandstone sealer due to its natural appearance, low odour and ease of application.
>
> Here are a few other products that may be of interest - Please click the product title to see further information. If you have a Kandla grey or single coloured plain grey sandstone you may also be interested in Floorseal Natural Stone Sealer Breathe. This sealer is a non-colour colour enhancing sealer. It is more suited to sealing montone/plain coloured sandstones. Floorseal Black Spot Remover Pluswill remove organic growth, staining and grime from the surface of older external sandstones. In particular Patio Black Spot Remover Plus will remove any black spot lichen infestations. Once all the organic contaminants and grime have been removed the sealer will work to maximum effect. Floorseal Sealer Residue Remover is an eco friendly non-acidic cleaner which removes dirt, grime, waxes, oils and light grout/cement/grout haze contaminations. It will also remove the invisible resinous non-porous film left by brush in compounds. We recommend pre-cleaning slabs with this product if you have used brush in compounds. Floorseal Cement & Grout Haze Remover is a traditional acidic based cleaning solution for the removal of cement & grout hazes. It is suited to removing heavier contaminations of traditional cement pointing.
>
> Indian sandstone is very porous so readily accepts impregnating sealers. This sandstone sealing product has been developed to penetrate the surface quickly, easily and evenly. Repeat the process approximately 40 minutes after the first application. You will not use as much product on the 2nd application. Once sealed the attractive enhanced matt finish inhibits water and oil based staining. It will also help to prevent efflorescence, moss, algae, and black spot on external surfaces. Indian Sandstone Sealer & Colour Intensifier creates a surface tension that reduces the need for regular maintenance. This product is typically applied to external sandstone surfaces such as patios & paths.

**Closing lines** (end of Read more) · 70 words: sizes, user guide, data sheet, contact

## Industrial 7 Pump-Up Sprayer

228 words on the old site. Accessory: features and a bullet list. No details blocks.

**Intro** · 19 words always visible · no heading

> The Industrial 7 is a durable manual pressure sprayer designed for exterior cleaning, building maintenance and general spraying applications.

**Intro, behind Read more** · 209 words

> Manufactured in Spain by Goizper Group, the company behind the Matabi and IK professional sprayer brands, it offers a practical mid-range option for professional users and DIY customers who require a robust and reusable sprayer.
>
> The Industrial 7 is suitable for applying all Floorseal cleaning products, including acidic, Ph neutral, alkali cleaning solutions. It may also be used to apply water-based sealers & impregnators..
>
> The translucent polypropylene tank has a total capacity of 7 litres and a usable working capacity of 5 litres. The remaining space within the tank acts as an air chamber, allowing the sprayer to build sufficient pressure for a consistent spray.
>
> Viton seals provide enhanced chemical resistance, helping the sprayer withstand regular use with demanding cleaning solutions that can affect standard domestic sprayers.
>
> A calibrated 3-bar safety valve helps prevent over-pressurisation. The valve can also be used to release the pressure manually before opening, refilling or servicing the sprayer.
>
> The sprayer is supplied with:
>
> - An adjustable cone nozzle for varying the spray pattern from a fine spray to a more concentrated application
> - A fan spray nozzle for wider and more uniform coverage
> - A 40cm chemical-resistant lance
> - A 1.3-metre chemical-resistant hose
> - A strong adjustable shoulder strap
>
> The lance includes an adapter for attaching compatible spraying accessories.

## Intensive Tile Cleaner

301 words on the old site.

**Intro** · 40 words always visible · heading: "Highly effective intensive tile cleaner for grimy floor and wall tiles"

> Intensive Tile Cleaner is highly effective at cleaning really dirty heavily marked tiles & grout where other general household cleaning products have failed.
>
> This tile cleaner has a special blend of cleaning agents which dissolve ingrained grime, waxes and oils.

**What it does** · 60 words · heading: "A non-acidic cleaner that will not harm sensitive stone, porcelain tiles, old clay-based tiles & Victorian tiles." (the description's own heading)

> Intensive Tile Cleaner by Floorseal is a non acidic cleaning solution, so safe to use on acid sensitive materials like limestone or man-made/cement based tiles. It will effortlessly remove dirt, grime, oil and waxes from smooth or textured tiled surfaces. This intensive tile and grout cleaner is effective on very dirty grout lines and also the surface of the tile.

**Where to use it** · 90 words · heading: "ceramic tiles, porcelain tiles and clay based tiles" (lifted from the sentence "Floorseal Intensive Tile Cleaner is suitable for use on ceramic tiles, porcelain tiles and clay based tiles like terracotta, clay pamments and quarry tile.")

> Floorseal Intensive Tile Cleaner is suitable for use on ceramic tiles, porcelain tiles and clay based tiles like terracotta, clay pamments and quarry tile. It can also be used on any natural stone such as sandstones, slates, limestone and travertine.
>
> It is a highly effective deep cleaning solution for use on modern textured non-porous tiles which become ingrained with dirt. This includes anti-slip porcelain tiles and quarry tiles.
>
> If you have a pet which causes a rapid build up of grime on textured anti-slip tiles this product is the answer!

**How to use, lead-in** · 60 words · no heading

> Intensive Tile Cleaner can be applied with a mop, machine or brush. This deep cleaning product works at its optimum when left to dwell for around 10 - 15 minutes. For best results agitate the cleaning solution with a brush or mop after application. Remove the cleaning solution by rinsing with clean water and then allow the surface to dry.

**Closing lines** (end of Read more) · 23 words: sizes, user guide

## Interior Brick Sealer & Dustproofer

741 words on the old site. The 343-word paragraph under the second heading is split three ways. The 190 words on why non-breathable coatings fail and why old walls dust are background, so they stay behind Read more.

**Intro** · 25 words always visible · heading: "Specialist low odour sealer for internal exposed brick walls"

> Interior Brick Sealer & Dustproofer is low odour, easy to use and dries rapidly. Perfect for sealing old and new porous brickwork on internal walls.

**What it does** · 143 words · heading: "Sealing brick also builds a dustproofing barrier for low maintenance" (the description's own heading)

> Dustproofing will help reduce any material becoming detached from walls and becoming airborne dust. This prevents the dust contaminating computers and contributing to poor air quality for the occupants. Keeping dust to a minimum is very easy, simply apply Interior Brick Sealer & Dustproofer. It is cheap and easy to apply via low pressure sprayer brush or roller. Our internal brick wall sealer will help protect against dusting and water based staining. Interior Brick Sealer & Dustproofer can very delicately increase the natural earthy colours associated with old brick and stone. However, this product will not make your interior wall look shiny or unnatural; the sealer complements the surface it is applied to. Interior Brick Sealer & Dustproofer does not drastically change the appearance of old stone or brickwork. It will still retain its original character but will now resist staining and dusting.

**Where to use it** · 129 words · heading: "any exposed brick wall or natural stone wall" (lifted from the sentence "Seal any exposed brick wall or natural stone wall quickly and effectively with this product.")

> Interior Brick Sealer & Dustproofer will also seal other friable surfaces associated with dust problems. These might be old lime mortar joints or cement/concrete based materials. Interior Brick Sealer & Dustproofer is an excellent sealer and dustproofer for Yorkshire sandstone walls. Older sandstone walls will often be rubble filled and will require full moisture vapour transmission. They are often very dusty and will continue to shed dust once a building is occupied. This product is an easy and cost-effective way of sealing your internal structures. It is low odour, water based and a non-flammable product, therefore safe to use around fireplaces. Seal any exposed brick wall or natural stone wall quickly and effectively with this product. Interior Brick Sealer & Dustproofer is perfect for older buildings and newer structures.

**How to use, lead-in** · 97 words · no heading

> One coat is usually sufficient to dustproof but could be used in multiple coats. To apply this product, use a low pressure pump up sprayer, brush, microfibre cloth or a roller. Remove all obvious loose material and dust from your brick or masonry feature. Apply the sealer and allow the solution to soak in and bind the surface. It will dry in approximately 1 hour and cures in approximately 24 hours.
>
> Please note: It is possible to use Interior Brick Sealer & Dustproofer for sealing brick floors. In this situation we recommend applying at least 2-3 coats.

**Intro, behind Read more** · 259 words

> Historically, making internal brickwork and natural stone ‘dustproof’ meant using a non-breathable coating. This is not the correct way to seal old brickwork or natural stone. Our internal brick sealer will seal the brick and allow the surface to breathe. It is safe to apply to older rubble-filled walls and any surface which requires water vapour transmission. The older style non-breathable sealers meant that the surface could not transmit water vapour leading to various problems. A few of the issues associated with non-breathable coatings are -
>
> - Moisture becoming trapped between the surface of the stone/brickwork and the sealer. This can make the surface look opaque/white and grey. It could also lead to surface spalling and damp leaching into associated structures.
> - As a non-breathable coating starts to break down, efflorescence and spalling accelerates the delamination of the sealer & treated surface.
> - The surface becomes darker and unattractive. Over time excess trapped moisture darkens the surface.
>
> The bricks and stonework in older buildings are often soft and friable, leading to natural dusting. In addition to this, buildings have become warmer as they are now heated by more efficient heating systems. This can also accelerate the dusting from brickwork and stonework, and surfaces have slowly become drier and shed more material into the atmosphere of the room.
>
> Floorseal Cement & Grout Haze Remover is the perfect accompaniment to Floorseal Interior Brick Sealer & Dustproofer. It is a water based, low odour intensive cleaning solution. This brick & masonry cleaning product will remove dirt, grime, salts, lime paster residue & grout/cement haze residues.

**Closing lines** (end of Read more) · 69 words: sizes, user guide, data sheet, contact

## Interior Porcelain Tile Deep Cleaner

204 words on the old site. Everything under the second heading is application. That heading ("Perfect occasional use deep cleaning solution…") describes the product, not the method, and repeats the intro, so it is not used. No details block: there are only 66 words that are not application.

**Intro** · 64 words always visible · heading: "A powerful interior porcelain tile deep cleaner for modern porcelain floor tiles"

> Interior Porcelain Tile Deep Cleaner is an effective cleaning agent for the thorough cleaning of 'difficult to clean' modern porcelain interior tiled floors. Suitable for use on interior porcelains & general ceramic floor tiles, this includes textured or smooth tiles & grout lines.
>
> This porcelain tile cleaner effortlessly dissolves dirt, grease & oils. Perfect for busy family households with modern interior porcelain tiled flooring.

**How to use, lead-in** · 83 words · no heading

> Interior Porcelain Tile Deep Cleaner can be applied with a mop & bucket or machine. This type of cleaning product works at its optimum when left to dwell on the surface for around 10 to 15 minutes. Periodically agitate the cleaning solution with a brush or mop after application (do not allow the product to dry out), then liberally rinse the surface with clean water. You may wish to use a medium stiff brush to clean recessed grout lines which easily capture dirt.

**Heading not used:** "Perfect occasional use deep cleaning solution for hard to clean modern porcelain floor tiles"

**Closing lines** (end of Read more) · 31 words: sizes, user guide

## Microfibre Cloths

96 words on the old site. Accessory. "Dimensions:" and "Composition:" are specs and stay in the text as labels. No details blocks.

**Intro** · 31 words always visible · no heading

> Professional quality microfibre cloths are ideal for removing excess sealant and evenly applying our topical sealers. They can also be used for general cleaning purposes to remove dust, dirt and food.

**Intro, behind Read more** · 65 words

> Offering a high absorption capacity, these cloths can be used to remove sealer without streaking or smearing. Microfibre cloths provide an effortless cleaning solution, we recommend having plenty to hand when undertaking a sealing project.
>
> Our microfibre cloths can be used to apply our topical sealers reducing the likelihood of swoosh marks or application errors.
>
> **Dimensions:**
>
> 40x40cms.
>
> **Composition:**
>
> 80% Polyester - 20% Polyamide Ultrasoft Microfibre.

## Microfibre Flat Mop Kit

111 words on the old site. Accessory: 98 words. No details blocks.

**Intro** · 26 words always visible · no heading

> A collapsible microfibre flat mop kit from Floorseal - Perfect for applying sealers or use with some of our cleaners for general cleaning of tiled floors.

**Intro, behind Read more** · 72 words

> This kit consists of 1 microfibre pad, 1 pad holder and a handle (which arrives in 3 parts). This kit allows the user to apply sealers and use certain cleaners without bending over!
>
> The kit arrives with the handle in three parts which are easily screwed together before use - no tools are necessary!
>
> This system arrives with 1 pad, 1 frame & 1 handle (arrives in 3 parts to be assembled).

**Closing lines** (end of Read more) · 13 words: contact

## Natural Stone Colour Enhancer

570 words on the old site.

**Intro** · 35 words always visible · heading: "Natural looking matt effect sealer for natural stone slabs, pavers and tiles"

> Natural Stone Colour Enhancer seals & colour enhances natural stone & tiles leaving a natural matt finish. It can be applied to interior and exterior surfaces where a breathable, natural but enhanced appearance is desirable.

**What it does** · 79 words · heading: "Reduce maintenance by sealing out dirt, grime and organic deposits" (the description's own heading)

> This product is an impregnating solution which becomes meshed into the pores of the stone. Once dry, the surface becomes resistant to water and oil-based staining. The solution also contains a secondary element which deepens natural colour.
>
> When applied to external surfaces this natural stone sealer will inhibit organic growth like moss, algae & black spot lichens. Its application reduces the need for maintenance. You will still be able to jet wash the surface and apply periodic cleaning solutions.

**Where to use it** · 86 words · heading: "any porous surface which appears more attractive when surface colours are deepened" (lifted from the sentence "Natural Stone Colour Enhancer can be applied to any porous surface which appears more attractive when surface colours are deepened.")

> This natural stone sealer is suitable for sandstone, slate, limestones, block pavers and other porous surfaces. It is highly suited to sealing colourful stone like Indian sandstone and York sandstone slabs. Natural Stone Colour Enhancer will also seal & deepen the colour of slate, grey limestone and clay pavers. Natural Stone Colour Enhancer can be applied to any porous surface which appears more attractive when surface colours are deepened. A little like being very slightly damp but without a shine, thus preserving a more natural appearance.

**How to use, lead-in** · 111 words · no heading

> To apply this product we recommend using a pump up sprayer, masonry style textured roller or brushes in conjunction with microfibre cloths. Use microfibre cloths to remove any excess product. Natural Stone Colour Enhancer should be applied to saturation, we recommend working in manageable sections. Excess sealer (you may see some) should be removed within 20 - 30 minutes, possibly longer on cooler days. This product is an impregnator so will become meshed into the surface, it is not to be allowed to dry on the surface. The excess is usually located in the low areas of the stone and can easily be removed with a dry cloth or dry roller.

**Intro, behind Read more** · 164 words

> We also stock a range of cleaners for internal and external natural stone floors. These can be used to remove grout haze, dirt, grime, black spot lichens and moss. Floorseal Sealer Residue Remover is a water-based cleaning solution for the removal of dirt grime, oils & waxes. We recommend using this product as a pre-cleaner if you have used a brush in compound (for exterior surfaces). It removes the resinous slick either side of the joint which makes the surface non-porous. It is not for the removal of compounds where mistakes have been made i.e. obvious staining and heavy contaminations. Floorseal Black Spot Remover Plus is for removing black spot lichens from external surfaces. It will also remove all other organic contaminations. Floorseal Stone Floor Cleaner for deep cleaning internal surfaces prior to sealing. Floorseal Cement & Grout Haze Remover for the removal of cement based pointing and grouts for internal and external surfaces (not to be used on acid sensitive surfaces like limestone).

**Closing lines** (end of Read more) · 73 words: sizes, user guide, data sheet, contact

## Natural Stone Sealer Breathe

468 words on the old site. The old second heading ("Easy to apply stone sealer…") sat over a paragraph that is three sentences of application and eight of everything else. The heading now goes with the application sentences.

**Intro** · 63 words always visible · heading: "100% breathable stone floor sealer guarantees full water vapour transmission"

> Natural Stone Sealer Breathe is a water based impregnating & breathable stone floor sealer. It can be used on internal and external natural stone surfaces. This breathable stone sealer will dry to matt finish, so does not alter the appearance of natural stone. It can be used on Indian sandstone, Yorkshire sandstone flags, limestone, travertine, slate, porous granite, clay-based tiles & flints etc.

**What it does** · 154 words · heading: "protection against water/liquid staining" (lifted from the sentence "Natural Stone Sealer Breathe is a modern high performance impregnating sealer, providing protection against water/liquid staining.")

> Natural Stone Sealer Breathe is a modern high performance impregnating sealer, providing protection against water/liquid staining. The application of Floorseal Natural Stone Sealer Breathe will make general maintenance easier. This product inhibits efflorescence, moss, algae, black spot lichens and other organic growth on external surfaces. When applied to internal walls and floors it provides protection from water & oil-based staining. It will make general maintenance easier as the sealer turns back liquid staining.
>
> Natural Stone Sealer Breathe allows full water vapour transmission, therefore moisture clouding issues associated with topical non-breathable sealers do not occur. Unlike topical surface coatings this product will never require stripping due to wear, blistering or flaking. Natural Stone Sealer Breathe is meshed into the pores of the stone so cannot actually wear away from the surface. It is not designed to create a surface sheen or shine, its purpose is to leave the treated surface with a totally natural appearance.

**Where to use it** · 86 words · heading: "any porous natural stone or other porous surface like clay-based tiles or concrete" (lifted from the sentence "Natural Stone Sealer breathe can be used on any porous natural stone or other porous surface like clay-based tiles or concrete.")

> This breathable stone sealer is suitable for sealing patios, general masonry, old rubble filled walls & brickwork. It is safe to apply to external walls or within listed buildings as the sealer allows full moisture vapour transmission. This includes sealing gable end walls which have been lime pointed and are rubble filled.
>
> Natural Stone Sealer breathe can be used on any porous natural stone or other porous surface like clay-based tiles or concrete. This natural stone sealer is suitable for use on internal or external surfaces.

**How to use, lead-in** · 78 words · heading: "Easy to apply stone sealer, with a safe water-based formulation" (the description's own heading)

> Natural Stone Sealer Breathe is easy to apply with a low pressure sprayer, roller brush or paint pad. Simply build to saturation & remove the excess with microfibre cloths. Apply again approximately 40 minutes to an hour later for full protection. In the future the sealer can simply be applied again, this may be around 4 - 5 years after the initial application. This product can also be used as a pre-sealer when applied in a single coat.

**Closing lines** (end of Read more) · 67 words: sizes, user guide, data sheet, contact

## Natural Stone Sealer Wet Look

468 words on the old site.

**Intro** · 56 words always visible · heading: "Achieve a wet look finish with this natural stone sealer"

> Natural Stone Sealer Wet Look provides an attractive finish that enriches colour to naturally colourful stone & clay-tiles. This product intensifies natural colours and offers water and oil-based stain protection. The primary purpose of this product is to seal the surface leaving a subtle natural satin finish. It does not produce an unnatural high gloss finish.

**What it does** · 110 words · heading: "Deepen colours and hues of natural stone flooring" (the description's own heading)

> On colourful stones, like Indian sandstone, the product will slightly deepen the colour and highlight veining. It will also increase the variation in colour between individual slabs. Natural Stone Sealer Wet Look will slightly deepen colour as if the surface has been dampened with a little water. It will produce a satin finish, but nothing glossy, when applied correctly in 2 thin coats. You can apply more than x2 coats on interior surfaces (typically 3 or 4).
>
> The product is an opaque liquid that penetrates porous surfaces creating an attractive finish. It does not contain pigments or colours, the sealer will deepen colour in a subtle way creating a sheen.

**Where to use it** · 114 words · heading: "most porous natural stone patios, pavers or internal tiles" (lifted from the sentence "This wet look paver sealer can be used on most porous natural stone patios, pavers or internal tiles.")

> This wet look paver sealer can be used on most porous natural stone patios, pavers or internal tiles. It can also be used on clay-based tiles, bricks & terracotta to enhance their natural earthy colour. When applying a wet look sealer the finish is partially dictated by the individual level of porosity of the surface. A more natural low sheen satin finish is usually achieved on very porous surfaces like sandstone. A higher sheen can be seen on a slightly more dense surface, like blue/grey slate & Indian or Chinese slate.
>
> Not suitable for sealing faded black limestone or Kandala Grey Sandstone, to view our guide for sealing Kandala grey sandstone please click here

**How to use, lead-in** · 73 words · no heading

> Natural Stone Sealer Wet Look should be applied using a flat microfibre pad or cloth. It is possible to use a roller or sprayer with care. The key to applying this product is to apply in very thin coats in dry conditions. If the product is sprayed on we strongly recommend spreading the product out into thin coats using a flat microfibre mop, roller or cloth. Do not allow the product to puddle.

**Intro, behind Read more** · 28 words

> If you require a wet look stone sealer or wet look patio sealer we recommend this product. It is easy to apply, water-based, low odour and rapid drying.

**Closing lines** (end of Read more) · 69 words: sizes, user guide, data sheet, contact

## Outdoor Porcelain Tile Cleaner

324 words on the old site.

**Intro** · 46 words always visible · heading: "Outdoor Porcelain Tile Cleaner for cleaning all porcelain patio tiles & pavers"

> A specialist porcelain &ceramic tile cleaner for the removal of cements & general builders mess after your tiles have just been installed. Easy to use with a short dwell time, this porcelain cleaner effortlessly cuts through cement, mortar, efflorescence, leachate staining, concrete, slurry primers & more.

**What it does** · 82 words · heading: "A powerful porcelain patio cleaner for the removal of builders mess" (the description's own heading)

> When cleaning porcelain tile floors, you must consider that modern fully-vitrified and semi-vitrified porcelains are often matt finish and slightly textured leading to a build-up of dirt and grime. Outdoor Porcelain Tile Cleaner will remove cements & cement-based grouts with ease. This specialist porcelain paving cleaner will clean outdoor porcelain tiles to a spotless condition.
>
> This porcelain slab cleaner is safe to use on any type of external porcelain tile where thorough cleaning of cement-based staining is required on smooth/textured porcelain tiles.

**How to use, lead-in** · 83 words · no heading

> Typically applied undiluted but can be diluted with clean water (subject to testing) then agitate with a stiff brush. Do not allow the product to dry out during the dwell time - add more product to keep the surface wet. Rinse off (liberally) with clean water within a few minutes of application.
>
> For best results pressure wash the surface after use. The coverage rates will vary from 5m2 per litre and upwards, depending on the level of contamination and type/texture of the porcelain.

**Intro, behind Read more** · 49 words

> If you are cleaning general porcelain tiles which have been fitted for some time (or are contaminated with organic growth) you may be interested in our Floorseal Porcelain Patio Spring Clean. This product specifically targets organic contaminations - algae, slime, bird droppings, lichen, leaf staining, fungi & general grime.

**Closing lines** (end of Read more) · 41 words: sizes, data sheet, contact

## Patio Cleaner Plus

385 words on the old site. The old third section was labelled "Where to use it" but is the method, so it goes to How to use with its heading.

**Intro** · 47 words always visible · heading: "Best patio cleaner formula for outdoor patio and paving stone"

> Floorseal Patio Cleaner Plus will achieve fantastic results on surfaces like Indian sandstone, slate, outdoor porcelain tiles, limestone, granite, block paving, and paving slabs. Patio Cleaner Plus has a non-acidic formula so will not attack acid-sensitive surfaces like limestone and is perfect for cleaning all patio slabs.

**What it does** · 120 words · heading: "Looking for an effective algae remover?" (the description's own heading)

> This patio cleaning fluid will succeed where cheaper alternatives or even pressure washing has failed! It is a fantastic sandstone patio cleaner, suitable for all other external natural stones, block pavers and concrete. Patio Cleaner Plus works rapidly to remove organic contaminations, general dirt, black spot lichens and organic staining. Patio Cleaner Plus is suitable for use on outdoor porcelain tiles laid on patios. It will easily remove organic growth, dirt and ingrained grime. The surface of your patio can be difficult to clean, often contaminated with green algae, slime, black spot, and dirt. Patio Cleaner Plus is a highly effective paver cleaner, capable of tackling any organic contaminations and will be a useful addition to your garden cleaning process.

**How to use, lead-in** · 87 words · heading: "Our targeted patio cleaning solution is easy to apply" (the description's own heading)

> Patio Cleaner Plus is to be diluted 1:1 with clean water but can be used undiluted on problematic areas. Pre-wet the surface with water from a hose pipe or watering can, then apply the solution. This can be with a low-pressure pump-up garden sprayer or watering can. Agitate the solution and keep the surface wet during the dwell time (by adding more product). The dwell time could be as little as 15 minutes but can be extended to over one hour if required. Rinse off after use.

**Intro, behind Read more** · 48 words

> Patio Cleaner Plus is highly economical and suitable for cleaning all patio slabs and flagstones. If you have a very heavy infestation of black spot lichen we recommend using our super strong Floorseal Black Spot Remover Plus which has been specifically formulated to deal with this particular problem.

**Closing lines** (end of Read more) · 58 words: user guide, sizes, data sheet, contact

## Ph Neutral Floor Cleaner

380 words on the old site.

**Intro** · 62 words always visible · heading: "Neutral balance cleaner suitable for all sensitive stone surfaces"

> Floorseal Ph Neutral Floor Cleaner is particularly useful for cleaning sensitive surfaces or surfaces which have an existing coating. This could be anywhere which has had a surface polish or breathable impregnator applied. Ph Neutral Floor Cleaner will not have a negative effect on any surface due to its formula being Ph neutral, it is neither strongly alkaline or nor strongly acidic.

**What it does** · 113 words · heading: "cleaned without removing any pre-existing sealers or polishes" (lifted from the sentence "By using Ph Neutral Floor Cleaner the surface can be cleaned without removing any pre-existing sealers or polishes.")

> If you have a natural stone or tiled floor with an existing sealer, harsh cleaning products should not to be used. Strong cleaning agents are often highly alkaline and will strip or attack existing sealers. By using Ph Neutral Floor Cleaner the surface can be cleaned without removing any pre-existing sealers or polishes. Some natural stones are acid sensitive, notably marble, limestone and travertine. If these surfaces are cleaned with acidic based cleaners (typically limescale removers) you will etch the stone and dull the surface. This etching will become obvious on polished or semi-polished marbles, limestones and travertine. By cleaning with a ph neutral cleaner acid sensitive stone can be cleaned without damage.

**Where to use it** · 101 words · heading: "Ph Neutral Cleaner is also suitable for AMTICO and KARNDEAN flooring" (the description's own heading)

> A great product to use as a granite cleaner, marble cleaner, limestone floor cleaner, Amtico or Karndean floor cleaner.
>
> Expensive floors like Amtico and Karndean floors usually have a surface polish. It has been applied to protect and enhance their appearance. Strong alkaline cleaners will strip the polish from the surface. A Ph neutral floor cleaning solution will clean Amtico or Karndean flooring without attacking the polish. Our neutral floor cleaner is very versatile and can be used to clean any hard surface. Floorseal Ph Neutral Floor Cleaner is also safe to clean other natural materials like marmoleum and wooden flooring.

**How to use, lead-in** · 46 words · no heading

> This multi-surface cleaner is very economical, a little bit goes a very long way. Just a few capfuls of cleaner is to be diluted into 4 or 5 litres of clean water.
>
> It's highly economical due to its low dilution rate so great value for money.

**Closing lines** (end of Read more) · 38 words: sizes, data sheet, contact

## Porcelain Patio Spring Clean

430 words on the old site. The short "Removing leaf staining" section keeps its heading and sits behind Read more; it is one use case, not a section of its own.

**Intro** · 34 words always visible · heading: "Porcelain patio cleaner for external porcelain patios"

> This powerful porcelain patio cleaner will remove organic contaminations such as green algae, slime, fungi, lichens, leaf staining & bird droppings. Floorseal Porcelain Patio Spring Clean is specifically formulated for cleaning exterior porcelain patios.

**What it does** · 133 words · heading: "Looking for an effective porcelain patio cleaning solution for the spring?" (the description's own heading)

> Porcelain Patio Spring clean is perfectly suited to cleaning existing patios of build-ups of organic contaminants that appear during the winter months. But it can be applied at any time of year to deal with organic contaminations of algae, slime or bird droppings etc.
>
> Porcelain Patio Spring Clean works rapidly to remove organic contaminations, general dirt, lichens, algae, leaf staining and other organic staining. Porcelain Patio Spring Clean is specifically for use on external porcelain tiles laid on patios. It will easily remove organic growth, dirt and ingrained grime. During the spring and wetter months of the year the surface of your patio can become more difficult to clean, contaminated with algae, slime, black/grey lichen, leaf staining & dirt. Porcelain Patio Spring Clean is highly effective when tackling organic staining including leaf staining.

**How to use, lead-in** · 106 words · heading: "Our porcelain patio spring cleaning solution is easy to apply" (the description's own heading)

> Porcelain Patio Spring Clean is to be diluted 1:3 with clean water (but can be used undiluted on problematic areas). This product should be applied with a low-pressure pump-up garden sprayer or watering can. It is beneficial to agitate the solution with a stiff brush, you must keep the surface wet during the dwell time. The dwell time should be approximately 15 minutes but can be extended to many hours (if required for leaf staining). Rinse off after use with clean water. Porcelain Patio Spring Clean is highly economical - A 5 litre container diluted at 1:3 can clean up to 100m2+ of porcelain patio tiles.

**Intro, behind Read more** · 75 words

> This targeted porcelain cleaning agent is specifically for the removal of organic contaminations such as general dirt, dust, green algae, red algae, leaf staining, lichen, bird droppings, slime & fungi.
>
> **Removing leaf staining from porcelain patio tiles**
>
> This product is suitable for use when removing leaf staining from external porcelain patio tiles. The solution can be applied undiluted with a dwell time of 12 hours (or more) when required. Superficial leaf staining will disappear rapidly.

**Closing lines** (end of Read more) · 54 words: user guide, sizes, data sheet, contact

## Porcelain Tile Eco Seal

411 words on the old site. The How to use lead-in is long (156 words) because it covers two methods, pre-grout and existing floors, and they do not separate cleanly.

**Intro** · 41 words always visible · heading: "100% breathable matt finish porcelain sealer"

> Porcelain Tile Eco Seal is a matt finish water-based impregnating & breathable tile sealer. This porcelain sealer can be used on internal and external porcelain tiles. It leaves a natural matt finish, so does not alter the appearance of your tiles.

**What it does** · 130 words · heading: "protection from water-borne and oil-based staining" (lifted from the sentence "Porcelain Tile Eco Sealer is a high-performance impregnating sealer, providing protection from water-borne and oil-based staining.")

> Porcelain Tile Eco Sealer is a high-performance impregnating sealer, providing protection from water-borne and oil-based staining.
>
> The application of Floorseal Porcelain Tile Eco Seal will make general maintenance easier. This product inhibits staining, efflorescence, moss, algae, black spot lichens and other organic growth.
>
> Porcelain Tile Eco Seal can be applied prior to grouting as a pre-grout sealer. This reduces the likelihood of grout hazing associated with cement-based & resin-based grouting systems. It can also be applied to existing interior or exterior porcelain tiled floors & walls, sealing the tile & associated grout lines.
>
> This product can be applied every one-two years. As the sealer is not a surface coating it will not blister, peel or crack. The surface can be deep cleaned and new sealer applied as and when required.

**How to use, lead-in** · 158 words · heading: "Simple application with a huge coverage rate" (the description's own heading)

> Porcelain Tile Eco Seal is easy to apply with a microfibre mop or pad. Apply a thin coat over the whole of the tiled surface and allow to dry. This can be completed prior to grouting as a pre-grout sealer. Or apply to existing surfaces after installation - this can be to new or older tiled floors.
>
> When applied as a pre-grout sealer, apply to the tiles, allow the product to dry and grout as normal after at least one hour has elapsed. Do not walk on the tiles for one hour after the sealer has been applied. After the grout has been applied wait approximately 24 hours to allow the grout to dry & cure. Once any final clean-up has taken place apply again over the whole surface as before.
>
> To seal existing tiled floors, apply one thin coat over the tile and the grout lines. Allow to dry for one hour before walking on the floor.

**Closing lines** (end of Read more) · 69 words: sizes, user guide, data sheet, contact

## Porcelain Tile Sealer For Patios

441 words on the old site. The intro on the old site is one 214-word paragraph that mixes what it is, which tiles and the method. It is split across all four sections. Sentence 25 repeats 22.

**Intro** · 45 words always visible · heading: "The ideal sealer for quality outdoor porcelain tiles"

> This porcelain tile sealer is a very thin micro-coating which seals & can deepen surface colour. The sealer acts as a water repellent and creates an attractive finish. Your porcelain tiles & grout will be easier to maintain when sealed with this abrasion resistant micro-coating.

**What it does** · 102 words · heading: "slightly deepens surface colours, enriching the colour of the tiles" (lifted from the sentence "Floorseal Porcelain Tile Sealer slightly deepens surface colours, enriching the colour of the tiles.")

> Porcelain Tile Sealer For Patios creates a low sheen on the surface of the tile once it is dry. It should be applied carefully in just one thin coat. Floorseal Porcelain Tile Sealer slightly deepens surface colours, enriching the colour of the tiles. This is most obvious on darker colours such as charcoal/anthracite/black. The sealer will remove the dry pastel appearance darker matt finish tiles suffer from.
>
> 1 litre of product will cover 30m2+ of surface area on most porcelains. Porcelain Tile Sealer For Patios is water based & low odour - A small amount of product goes a very long way.

**Where to use it** · 100 words · heading: "both non-porous & semi-porous porcelain tiles" (lifted from the sentence "This porcelain tile sealer will seal both non-porous & semi-porous porcelain tiles.")

> Porcelain Tile Sealer For Patios is suitable for sealing fully vitrified non-porous tiles. It is also suitable for use on semi-vitrified micro porous porcelain tiles.
>
> This porcelain tile sealer will seal both non-porous & semi-porous porcelain tiles. If you are unsure what type of porcelain tile you have please contact us for advice. Please note the level of sheen on your tiles is not always an indication as to whether your porcelain tiles are micro-porous or not. If you require a matt (unaltered/invisible finish) porcelain tile sealer (for semi-vitrified semi-porous porcelain tiles only) please use Floorseal Porcelain Tile Eco Seal.

**How to use, lead-in** · 100 words · heading: "Easy to apply - a little goes a long way" (the description's own heading)

> We recommend using a microfibre flat mop or preferably a microfibre cloth soaked in the sealer. Apply the product in one thin even coat. Do not use a roller or brush! One thin even coat is more resilient than thick uneven coats. We recommend sealing small areas at a time, in one thin & even coat. Just the area you can reach into, seal the tile and grout line, then move back to complete a new section.
>
> Please pre-clean your porcelain tiles with Floorseal Sealer Residue Remover, if you have used a brush in compound - rinse heavily after use.

**Intro, behind Read more** · 16 words

> If you are unsure what sort of porcelain tile you have please contact us for advice.

**Closing lines** (end of Read more) · 60 words: user guide, sizes, data sheet, contact

## Premium Impregnating Sealer

535 words on the old site.

**Intro** · 29 words always visible · heading: "100% breathable sealer for quality internal and external natural stone"

> Premium Impregnating Sealer is a fully breathable powerful impregnating sealer. This impregnating breathable sealer is suited to any application where, once sealed, the surface retains an unaltered natural appearance.

**What it does** · 144 words · heading: "resist water and oil-based staining" (lifted from the sentence "This effective sealer is perfect for any situation where the treated surface needs to resist water and oil-based staining.")

> This effective sealer is perfect for any situation where the treated surface needs to resist water and oil-based staining. In addition to this Premium Impregnating Sealer does not alter the surface it is applied to. Sealing natural stone or tile helps the surface resist staining and inhibits organic growth like algae. The sealed surface makes ongoing maintenance much easier.
>
> The polymers which seal the tile penetrate the surface and become meshed into the pores, they do not create a surface sheen or shine. It is for this reason we describe the product as 'matt finish' - In actual fact, as with most impregnators, it has no visible finish due to it being a sub surface sealer. The sealer does not 'wear' like a surface sealer as there is no surface film to wear off. It will not effect the slip resistance to your tiles.

**Where to use it** · 131 words · heading: "Premium Impregnating Sealer for tiles & grout" (the description's own heading)

> This stone & tile sealer is suitable for sealing internal or external natural stone, man-made or clay-based tile. This includes surfaces which may be dense, polished or finely honed. Premium Impregnating Sealer allows full moisture vapour transmission so suitable for listed buildings. Suitable for Victorian geometric Minton tiles, including mosaics, quarry tile and Edwardian terrazzo floors. Suitable for use in kitchens, bathrooms, living areas, worktops and shower cubicles.
>
> This sealer can be used to seal both the face of the tile and associated grout lines. This includes lime based joints or modern sand and Portland cement based pointing. Any porous tile can be sealed with this product, it is particularly useful when you wish to retain an unaltered appearance. It can be used on external and internal surfaces including wet rooms.

**How to use, lead-in** · 79 words · no heading

> The product should be applied to a totally dry surface and allowed to penetrate into the pores of the tile. Make sure you wipe any excess from the surface before it dries. This product can be applied by roller, paint pad or brush in a single application or two consecutive applications (dependant on porosity). When sealing allow the product to soak in, then remove any obvious excess. Remove the excess with microfibre cloths, which should absorb all excess sealant.

**Intro, behind Read more** · 77 words

> This sealer penetrates the surface of the stone or tile and becomes meshed into the pores. It will still allow 100% moisture vapour transmission.
>
> It will allow moisture transmission from lime based screeds and mortar. Premium Impregnating Sealer can be applied to both interior and exterior surfaces for maximum protection against staining. It is a powerful and versatile floor tile sealer and wall tile sealer.
>
> This product will leave the treated surface with a breathable natural seal.

**Closing lines** (end of Read more) · 58 words: sizes, user guide, data sheet, contact

## Premium Stone Enhancer

639 words on the old site. 639 words on the old site. What it does keeps to the heading's subject, restoring colour to etched and faded stone. The general claims that repeat the intro (seals, inhibits growth, not a coating), the other products and the coverage figure (30 m² per litre, sentence 41) sit behind Read more.

**Intro** · 48 words always visible · heading: "Premium colour enhancement sealant for natural stone"

> Premium Stone Enhancer seals & enhances surface colour & veining. This powerful colour enhancer seals the surface but will still allow water vapour transmission. Premium Stone Enhancer is a breathable impregnator, which also deepens surface colour. This colour-enhancing sealer will dry to a matt natural & enhanced appearance.

**What it does** · 124 words · heading: "Powerful formula rebuilds colour appearance in etched stone surfaces" (the description's own heading)

> Some patchiness can disappear when the surface is sealed, this is due to the colour of the material/stone becoming deeper. This benefit is most obvious when sealing a darker stone like grey/black limestones. This colour enhancing sealer can correct mild acid etching to grey/black limestones. It can also improve the colour of faded clay based surfaces and limestones.
>
> Mild acid etching to dark limestones can be corrected by using this powerful colour enhancer. Testing one slab and allowing the product to cure will indicate the likelihood of success over the wider area. Acid etching rarely occurs evenly over an entire surface, one slab may be significantly worse than the others. Apply the product as a test, checking the depth of colour which is achieved.

**Where to use it** · 48 words · heading: "darker limestones, sandstone, terracotta, quarry tile and brick" (lifted from the sentence "Suitable for use on darker limestones, sandstone, terracotta, quarry tile and brick.")

> Suitable for use on darker limestones, sandstone, terracotta, quarry tile and brick.
>
> If the sealer is applied to an already shiny surface, such as polished granite, this surface will maintain its shine. If the surface is totally matt, like sandstone, it will retain this same appearance after sealing.

**How to use, lead-in** · 113 words · no heading

> Premium Stone Enhancer is to be applied in one single application, all excess product is to be fully removed. Before sealing it is important that your pavers or tiles are clear from residues of grout, brush in compounds and sand & cement mortars. All obvious surface contaminants should be removed. It is important that the surface is clean & porous before applying any form of sealer. After any cleaning work allow the surface to become 100% dry before applying the sealant. We do not recommend cleaning and sealing the surface on the same day. For external surfaces we also recommend waiting a suitable amount of time (24 hours+) after any rainfall has occurred.

**Intro, behind Read more** · 244 words

> For external surfaces we recommend pre cleaning with Floorseal Sealer Residue Remover, particularly if you have used a brush in compound. Floorseal Sealer Residue Remover will break down the invisible resinous slick left either side of the joint. Sealer Residue Remover will also remove general grime and dirt.
>
> Interior floors can be cleaned with Floorseal Stone Floor Cleaner. It is a non acidic deep cleaning solution for the removal of dirt, grime, oils and waxes.
>
> Many natural stones and clay based materials can fade from darker to lighter shades. Fading can occur even during the course of the installation. Using a colour enhancing impregnator to seal and also correct colour issues can remedy colour loss. This product also inhibits water and oil-based staining.
>
> Premium Stone Enhancer seals and improves colour. On exterior surfaces sealing will inhibit the growth of moss, algae and lichens. This powerful impregnating sealer will act as a barrier to prevent general water & oil-based staining on interior and exterior surfaces. This product is not designed to produce a satin or gloss finish. It is designed to enhance colour but retain a natural appearance.
>
> The sealer becomes meshed into the pores of the treated surface, it is not a surface coating. Premium Stone Enhancer is not a non breathable surface coating that eventually requires the laborious task of stripping. Premium Stone Enhancer will cover approximately 30m² per litre. This natural stone sealer only needs to be applied in one single application.

**Closing lines** (end of Read more) · 46 words: sizes, data sheet, contact

## Premium Tile & Grout Sealer

352 words on the old site.

**Intro** · 47 words always visible · heading: "100% Breathable Aerosol Sealer"

> Premium Tile & Grout Sealer is an invisible aerosol grout sealer spray. This effective penetrating sealer can be used on internal and external tiles and grout lines. The product leaves a natural invisible matt finish, so does not alter the appearance of your grout lines or tiles.

**What it does** · 88 words · heading: "protection from water-based staining, oils, grease and limescale" (lifted from the sentence "Premium Tile & Grout Sealer is a high-performance grout sealer, providing protection from water-based staining, oils, grease and limescale.")

> Premium Tile & Grout Sealer is a high-performance grout sealer, providing protection from water-based staining, oils, grease and limescale.
>
> The application of Premium Tile & Grout Sealer makes general maintenance easier. Inhibiting water and oil-based staining, this includes mould growth and limescales.
>
> This sealer is not a surface coating so it will not blister, peel, crack or trap moisture. The predicted lifespan of this grout sealer is 4 - 5 years. But the product can be reapplied after deep cleaning your grout and tiles as and when required.

**How to use, lead-in** · 147 words · heading: "Simple rapid application with great coverage" (the description's own heading)

> Premium Tile & Grout Sealer is very easy to apply, it is an aerosol spray available in a 500ml can suitable for DIY or professional use.
>
> Apply to the grout and allow the product to penetrate the grout, buff over the treated area with a microfibre or soft cloth if any residue is visible. The sealer usually dries within a few minutes and cures in around 5 hours. If the sealer has been applied in fully wet areas such as shower enclosures keep the surface dry for approximately 24 hours.
>
> To test for an effective seal sprinkle droplets of water onto the treated surface, if water beading is noted the surface is sealed. If water still penetrates add a 2nd or 3rd application.
>
> Covers 5m2 - 25m2 of total surface area up to 500 linear metres of grout line depending on width, porosity and number of treatments.

**Closing lines** (end of Read more) · 60 words: sizes, user guide, data sheet, contact

## Remover Plus

278 words on the old site. Sentences 16-18 repeat 2-3 and 12 word for word on the old site; they sit behind Read more and could be dropped. The heading is lifted from one of the bullets in the block.

**Intro** · 36 words always visible · heading: "Effective acrylic coating remover in a low odour water-based gel formula"

> Floorseal Remover Plus is for the removal of water-based acrylic coatings & certain resin-based brush in compound residues. Suitable for use, subject to testing, on natural stone, porcelain, concretes, and clay-based materials such as block pavers.

**What it does** · 88 words · heading: "Emulsifies most water-based acrylics" (lifted from the sentence "Emulsifies most water-based acrylics")

> - Gel formula
> - Water-based low odour
> - VOC & solvent free
> - Emulsifies most water-based acrylics
> - Use on Porcelain, Natural Stone, Bricks, Block Pavers, Yorkstone, Sandstone, Slate, Limestone & More
> - Removes oily 'rainbowing' slick left by single part brush in compounds
> - Also removes rubber deposits such as tyre marks
>
> With suitable dwell time the removal gel will break down residues/light coatings of water-based acrylics & certain single part brush in compounds.
>
> This product is NOT for the removal of solvent based acrylics, polyurethanes, 2-part brush in compounds, cements, or resin-based grouts.

**How to use, lead-in** · 68 words · no heading

> Always test for suitability before use. Apply undiluted, keep wet on the surface by adding more product (or a little water). Keep the surface wet for at least 30 mins, the longer the dwell time the more effective the product will be at emulsifying the sealer/contaminant. You may need to repeat this process depending on the type of surface and number of coats/thickness of sealer/contaminant the product encounters.

**Intro, behind Read more** · 41 words

> Remover Plus is for the removal of water-based acrylic coatings & certain resin-based brush in compound residues. Suitable for use (subject to testing) on natural stone, porcelain, concretes, and clay-based materials such as block paving.
>
> Always test for suitability before use.

**Closing lines** (end of Read more) · 34 words: sizes, data sheet, contact

## Render Cleaner Softwash Solution

356 words on the old site.

**Intro** · 37 words always visible · heading: "Fast acting, powerful render cleaner softwashing solution"

> Render Cleaner Softwash Solution is a fast-acting render and masonry cleaning solution which can also be used on roofs. This powerful render cleaning solution will remove green algae, red algae, black spot lichen and other organic contaminations.

**What it does** · 59 words · heading: "a perfect alternative to pressure washing" (lifted from the sentence "This render cleaning solution is a perfect alternative to pressure washing, but it can also be used in conjunction with pressure washing on really contaminated surfaces.")

> Floorseal render & softwash solution can be used when you want rapid results or when removing black spot lichens.
>
> This render cleaning solution is a perfect alternative to pressure washing, but it can also be used in conjunction with pressure washing on really contaminated surfaces. Pressure wash first then treat the remaining organic staining with Render Cleaner Softwash Solution.

**Where to use it** · 86 words · heading: "Render Cleaner Softwash Solution works on all renders, natural stone, clay tiles and concrete." (the description's own heading)

> This product is safe to use on acid-sensitive surfaces like cement-based renders or concretes. It is also safe to use on sandstone, slate, limestone, flint, granite and other natural stone.
>
> This powerful cleaning solution is safe to use on cement-based render, masonry, concrete or natural stone.
>
> This solution can be used on vertical surfaces or roof tiles, please add Floorseal Cleaner Additive to boost its cleaning power. Floorseal Cleaner Additive will help the solution cling to vertical surfaces and can also help to prevent premature drying.

**How to use, lead-in** · 49 words · no heading

> Unlike spray-and-leave products, this exterior cleaning solution is to be sprayed on and kept wet whilst it works its magic.
>
> Simply spray on keep the surface wet with the product and watch organic staining disappear.
>
> Once the cleaning process is complete rinse down the treated area with clean water.

**Intro, behind Read more** · 46 words

> After your primary treatment with Render Cleaner Softwash Solution, you can also spray the area with Floorseal Green Remover Concentrate. This product can be sprayed on and simply left to dry on the surface (without rinsing) protecting the treated surface from regrowth of algae's, and lichens.

**Closing lines** (end of Read more) · 58 words: sizes, user guide, data sheet, contact

## Render & Masonry Sealer

317 words on the old site.

**Intro** · 67 words always visible · heading: "Versatile external sealer for all porous render and masonry surfaces"

> Render & Masonry Sealer is a water based impregnating sealer suitable for sealing the exterior surfaces of a wide range of building materials. Render & Masonry Sealer can be used on porous render, concrete, natural stone, brick and general masonry. This render sealer is an impregnating sealer, so fully breathable. Render & Masonry Sealer is resistant to organic staining, rain water penetration, carbon contamination & UV light.

**What it does** · 125 words · heading: "Long life render sealer will resist the elements" (the description's own heading)

> This protective sealer will last 10 years or more. This is due to its resistance to UV light, water penetration, organic growth and carbon deposits from pollution. Floorseal Render & Masonry Sealer can be applied to any porous material including general render, concrete, natural stone and general brickwork. This water-based sealer fully penetrates the surface of the material being treated. Render & Masonry Sealer does not alter the appearance of the material being sealed and is 100% breathable. Render & Masonry Sealer is not a surface coating, it is a penetrating sealer which soaks into the pores of the surface, therefore seals from within.
>
> Please note: This product is not over paintable - If you require an over paintable sealer we recommend Floorseal Stabilising Solution.

**How to use, lead-in** · 56 words · no heading

> Easy to apply using a low-pressure sprayer, roller or brush in two consecutive applications. Apply once generously and then lightly reapply approximately 40 minutes to one hour later - less product will be required during the 2nd application. If any sealer runs or pools redistribute this with a brush/roller, so all the product soaks in evenly.

**Closing lines** (end of Read more) · 51 words: sizes, data sheet, contact

## Resin Driveway Cleaner

182 words on the old site. Only 105 words of real text. Three sentences describe it and three are the method. Not enough for a details block.

**Intro** · 48 words always visible · heading: "The best resin driveway cleaner for dirt, grime, oils & organic contaminations"

> Resin Driveway Cleaner is a non-acidic water-based deep cleaning agent for safe & effective cleaning of modern resin-based driveways, paths & car parking areas.
>
> This product will deep clean the surface without damaging the resin's binding agents or colour.
>
> Safely removes dirt, grime, oily residues & bird droppings.

**How to use, lead-in** · 47 words · heading: "Easy to apply, with excellent cleaning results" (the description's own heading)

> Dilute and apply the product via pump-up sprayer or watering can. Agitate with a stiff brush and rinse off with liberal amounts of clean water.
>
> For best results lightly pressure wash the surface before applying the product and lightly pressure wash to rinse off the cleaning solution.

**Intro, behind Read more** · 23 words

> Ongoing cleaning can be carried out with a quick (light) pressure wash & annual (or biannual) quick application of Floorseal Green Remover Concentrate.

**Closing lines** (end of Read more) · 45 words: sizes, data sheet, contact

## Roof Cleaner Pro Wash

365 words on the old site.

**Intro** · 68 words always visible · heading: "The best roof cleaning bio wash & fungicidal roof cleaner for all roof tiles"

> Roof Cleaner Pro Wash is for the treatment of organic contaminations on roofs & associated surfaces. It is a concentrated solution which is diluted from 1:5 (general/light contaminations) to 1:3 (more severe contaminations) with clean water. Spray on & simply leave this powerful cleaning agent to work over the following days, weeks & months. No rinsing is required after the application of this bio wash roof cleaning product.

**What it does** · 59 words · heading: "inhibits the return of organic contaminants & black spot lichens" (lifted from the sentence "This fungicidal roof wash also inhibits the return of organic contaminants & black spot lichens when applied once or twice per year.")

> This fungicidal roof wash also inhibits the return of organic contaminants & black spot lichens when applied once or twice per year.
>
> Please allow the product to dry on the surface to remove clumps of green organic growth, algae, lichens, slimes and fungi. Organic contaminations will disappear over the following days/weeks/months & stays active for up to one year.

**Where to use it** · 80 words · heading: "any roof tile where contaminations of algae, lichen, slimes etc occur" (lifted from the sentence "This product should be sprayed onto any roof tile where contaminations of algae, lichen, slimes etc occur.")

> This product should be sprayed onto any roof tile where contaminations of algae, lichen, slimes etc occur.
>
> Suitable for use on marley roof tiles, general concrete tiles, clay tiles, natural stone, general cement-based tiles, slate tiles, plastic tiles, composite tiles, & metal tiles. Does not have an adverse effect on UPVC windows, lead flashing or metal frames.
>
> Perfect for cleaning of roof tiles and/or a preventative treatment prior to sealing with Floorseal Roof Sealer (& to maintain the surface thereafter).

**How to use, lead-in** · 92 words · heading: "Roof Cleaner Pro Wash is a concentrated cleaning solution so produces huge coverage rates" (the description's own heading)

> Floorseal Roof Cleaner Pro Wash is to be diluted 1:5 with clean water. For heavy contaminations dilute the product at a slightly stronger concentration of 1:3. Once diluted, the solution should be applied at approximately 1 litre to 5m2 of surface area.
>
> 5 litres of Roof Cleaner Pro Wash concentrate will produce 30 litres of cleaning fluid (when diluted at 1:5). This will cover a surface area of 120m2 - 150m2. Apply this roof cleaner biocidal wash with a low-pressure sprayer, saturate the surface & leave to dry, no rinsing is required.

**Closing lines** (end of Read more) · 38 words: sizes, data sheet, contact

## Roof Cleaner Rapid

193 words on the old site. 193 words, mostly one bullet list. The method bullets go to How to use; the three other bullets (what it removes, what it is safe on, the follow-up product) stay as a list behind Read more, because the always-visible intro is one paragraph. No details block.

**Intro** · 43 words always visible · heading: "Powerful, targeted rapid power cleaning formula for roof tiles"

> Roof Cleaner Rapid is an intensive broad-spectrum cleaning solution for natural & man-made roof tiles.
>
> This product can be used on almost any roof tile such as natural stone, slate, sandstone, marley tiles, general clay tiles, granite, limestone, concrete & general manmade tiles.

**How to use, lead-in** · 66 words · no heading

> - Typically use this product at a dilution rate of 1:1 with water, with a minimum dwell time of approximately 15 minutes
> - Rinse off after use. Roof Cleaner Rapid produces a fast & clean finish
> - Can be applied on damp days or to damp roof tiles.
> - 5 litres covers up to a maximum area of 40m2 for one application - repeat as required
> - Rinse off after use

**Intro, behind Read more** · 49 words

> - Remove infestations of black spot, algae, green clumping organic contaminations, dirt & grime
> - Non-acidic formula so can also be used on concrete, limestone as well as general roof tiles
> - Follow up (or a really thorough & longer lasting clean) with a residual action biocidal clean (Roof Cleaner Pro Wash)

**Closing lines** (end of Read more) · 26 words: sizes, user guide

## Roof Sealer

320 words on the old site.

**Intro** · 64 words always visible · heading: "Breathable, natural finish roof tile sealer"

> Roof Sealer is a water-based breathable sealer which creates a water-repelling surface on porous roof tiles. It is suitable for sealing porous concrete tiles, slate tiles, clay-based tiles, sandstone, slate & other natural stone. This roof tile sealer is a low odour water-based impregnating sealer which allows 100% moisture vapour transmission. Roof Sealer resists organic staining, rainwater penetration, carbon deposits & inhibits organic growth.

**What it does** · 105 words · heading: "Sub-surface non-film-forming waterproofing agent" (the description's own heading)

> This protective roof tile sealer will last 10 years or more due to its powerful formulation. Sealing porous roof tiles prevents water penetration, organic staining and carbon deposits from airborne pollution.
>
> This water-based roof tile sealer will penetrate the surface of the tile. Roof Sealer does not alter the appearance of the material being sealed, as it is not a surface coating; it is a penetrating sealer which soaks into the pores of the surface, therefore seals from within.
>
> This product does not alter colour or create a visible sheen or shine.
>
> Please note: This product is not suitable for filling obvious holes or cracks.

**How to use, lead-in** · 75 words · no heading

> Apply once to porous roof tiles with a second lighter treatment applied within approximately 40 minutes of the first. Dense surfaces (like slate) may only require one application of product. Redistribute any excess product with a brush or roller to avoid pooling or puddling on low-angled roofs.
>
> It can be applied to older or new roof tiles. We recommend pre-cleaning older tiles with Floorseal Roof Cleaner Pro Wash to remove organic contaminations and inhibit regrowth.

**Closing lines** (end of Read more) · 66 words: sizes, user guide, data sheet, contact

## Rust Remover For Stone

243 words on the old site. The whole first paragraph is a list of surfaces, so it becomes Where to use it as it stands, and the intro is made from the two sentences that say what the product does.

**Intro** · 34 words always visible · heading: "The easy way to remove rust from stone floors, tiles & porcelain"

> Rust Remover For Stone is the perfect solution for removing rust without using traditional aggressive cleaning solutions . Rust Remover for Stone changes colour as it reacts with rust staining & other iron-rich stains.

**Where to use it** · 89 words · heading: "all natural stone such as sandstone pavers, granite, limestone and travertine" (lifted from the sentence "Rust Remover For Stone is powerful rust remover, suitable for use on all natural stone such as sandstone pavers, granite, limestone and travertine.")

> Rust Remover For Stone is powerful rust remover, suitable for use on all natural stone such as sandstone pavers, granite, limestone and travertine. This product is also suitable for use on clay-based materials such as quarry tile, bricks, terracotta, Victorian geometric & encaustic tiles & plain Victorian Quarry tiles. Floorseal Rust Remover for Stone is also suitable for use on interior or exterior porcelain tiles, ceramic tiles & concrete or screed floors. The product can also be used to remove iron sulphate lawn fertiliser staining on pavers and tiles.

**How to use, lead-in** · 75 words · heading: "Rapid acting rust removal formula" (the description's own heading)

> This product can be applied directly onto the affected surface and left to dwell (test before use, some surfaces will only require a few seconds/minutes of dwell time). The product must be kept wet with the solution during the dwell time. Agitate the solution with a medium stiff brush during the dwell time. Do not allow the product to dry on the surface, rinse away with clean water. For heavy staining please repeat the process.

**Closing lines** (end of Read more) · 28 words: data sheet, contact

## Safety Floor Deep Cleaner

260 words on the old site.

**Intro** · 60 words always visible · heading: "Powerful safety floor cleaner that eliminates grime and stubborn deposits"

> Safety Floor Deep Cleaner is a powerful cleaning solution suitable for deep cleaning, degreasing & general cleaning of vinyl safety flooring such as Altro safety flooring.
>
> Safety Floor Deep Cleaner can also be used to strip old emulsion floor polishes. Perfect for use in mop & buckets but also for use in conjunction with general scrubber driers or rotary machines.

**Where to use it** · 58 words · heading: "non-slip vinyl safety flooring in commercial & domestic situations" (lifted from the sentence "For use on non-slip vinyl safety flooring in commercial & domestic situations.")

> For use on non-slip vinyl safety flooring in commercial & domestic situations. Perfect for schools, offices, factories, warehouses, buses, the rail network & domestic flooring.
>
> Suitable for cleaning all types of safety flooring.
>
> Can be used on Altro safety flooring, LVT laminate & general vinyl floors. Use sparingly on laminate flooring in conjunction with a flat microfibre mop.

**How to use, lead-in** · 89 words · heading: "Simple to apply, excellent cleaning results" (the description's own heading)

> Safety Floor Deep Cleaner can be applied with a mop & bucket system or used in conjunction with rotary machine or scrubber drier. For best results agitate the cleaning solution whilst allowing it to dwell on the surface. This deep cleaning solution works best when left to dwell for approximately 10 -15 minutes. The dwell time can be extended but keep the surface wet during the dwell time (by adding more product). Remove the cleaning solution by rinsing away with clean water and allow the surface to fully dry.

**Closing lines** (end of Read more) · 37 words: sizes, data sheet, contact

## Sandstone Wet Look Sealer

478 words on the old site. The How to use lead-in is long (about 150 words): it carries the timing advice (4-8 weeks after laying, 3-5 days after cleaning), which belongs before the steps.

**Intro** · 57 words always visible · heading: "Achieve an enriched wet look finish with Floorseal Sandstone Wet Look Sealer"

> Sandstone Wet Look Sealer provides a perfect wet look silk finish which deepens the colour of natural stone. This natural sandstone paver sealer enriches natural colour and provides stain protection, inhibits organic growth and resisting dirt ingress. The sealer is easy to apply via roller, typically in x2 rapid dry thin coats, producing a wet look finish.

**What it does** · 91 words · heading: "Deepen colours, seals to resist organic growth & general staining" (the description's own heading)

> The sealer will slightly deepen earthy colours and highlight veining, it will also increase the variation in colour between individual slabs.
>
> The sealer will strongly resist moisture clouding and the effects of abrasion and UV light.
>
> Sandstone Wet Look Sealer is based on a low odour & non-flammable solvent-based formula. This modern solvent-based formula helps the sealer to penetrate the surface of the stone, which in turn deepens colour. Only x2 thin coats are required, its rapid dry formula is highly suited to the changeable weather conditions experienced in the UK.

**Where to use it** · 93 words · heading: "most porous natural sandstone pavers, patios, paths & interior slabs" (lifted from the sentence "Sandstone Wet Look Sealer can be used on most porous natural sandstone pavers, patios, paths & interior slabs.")

> Sandstone Wet Look Sealer can be used on most porous natural sandstone pavers, patios, paths & interior slabs. Suitable for use when sand & cement mortar, or resin-based brush in compounds have been applied.
>
> This product is suitable for Indian sandstone, general sandstone, sawn sandstone, York sandstone, Kandla grey sandstone & more.
>
> This product can be applied to paths, pavers, patios and interior floors to create a deeper colour to most sandstones.
>
> Sandstone Wet Look Sealer can also be applied to problematic monotone grey sandstones such as Kandla Grey & sawn grey sandstone.

**How to use, lead-in** · 126 words · no heading

> Sandstone Wet Look Sealer is easily applied (via roller) to interior floors in x2 thin coats. For exterior surfaces we recommend applying via a low-pressure pump-up sprayer in x2 thin coats.
>
> When sealing older (or very dense) surfaces, or surfaces which have sealed before, you may only require one application of Sandstone Wet Look Sealer.
>
> Apply this sealer approximately 4-8 weeks after the patio has been laid. This will allow for general settlement, the base to fully dry & any efflorescence/salting to escape. For any other general pre-existing/older surfaces application can be made to any dry unsealed stone providing they are clean and completely dry.
>
> When deep cleaning has taken place (of any old or new stone) we recommend waiting approximately 3-5 days prior to sealing.

**Intro, behind Read more** · 37 words

> Please test before use with one of our samples, these are available under the 'select size' option/drop down menu.
>
> We recommend testing the product for general suitability and the level of colour enhancement available within your sandstone.

**Closing lines** (end of Read more) · 52 words: sizes, data sheet, contact

## Sealer Residue Remover

226 words on the old site.

**Intro** · 29 words always visible · heading: "Powerful non-acidic residue stripping solution"

> Floorseal Sealer Residue Remover is a non-acidic powerful stone cleaner & pre-cleaning solution. This product breaks down the invisible film created by jointing compounds and generally clean the surface.

**What it does** · 56 words · heading: "removes dirt, grime, grease and rainbowing cause by resin-based compounds" (lifted from the sentence "Sealer Residue Remover removes dirt, grime, grease and rainbowing cause by resin-based compounds.")

> We recommend using Sealer Residue Remover before sealing your surface if you have used a single part brush in compound. Sealer Residue Remover removes dirt, grime, grease and rainbowing cause by resin-based compounds. This intensive cleaning solution will also remove the residue left behind by the over application of impregnating sealers (whilst it is still tacky).

**Where to use it** · 45 words · heading: "Suitable for cleaning acid sensitive stone surfaces" (the description's own heading)

> Suitable for cleaning and preparing natural stone and clay pavers prior to sealing.
>
> Floorseal Sealer Residue Remover has a non-acidic formula, safe to use on acid sensitive surfaces such as limestone. It can also be applied to sandstone, granite, porcelain, block pavers, concrete & slate.

**How to use, lead-in** · 45 words · no heading

> Apply Sealer Residue Remover with a pump up garden sprayer or watering can and allow to dwell. Floorseal Sealer Residue Remover works at its optimum when left to dwell for between 10 - 60 minutes. Please rinse heavily after using this product. Repeat as required.

**Closing lines** (end of Read more) · 39 words: sizes, data sheet, contact

## Slate Sealer

423 words on the old site.

**Intro** · 43 words always visible · heading: "Achieve a satin protective finish with this natural slate sealer"

> Slate Sealer creates a satin finish to exterior or interior tiles which also deepens colour. This water-based low odour sealer easily seals porous natural slate flooring, walls, tables and hearths.
>
> This sealer is a water-based sealer which dries rapidly and is low odour.

**What it does** · 111 words · heading: "Deepen the colour of slate of natural porous slate" (the description's own heading)

> Suitable for use to seal and deepen the colour of natural slate leaving an attractive enhanced satin finish. Slate is a porous but quite a dense natural stone which appears most attractive when sealed with a product which can enhance surface colours. The sealer will resist water & oil-based staining and inhibits organic stains and growth.
>
> Slate Sealer will slightly deepen surface colours similar to dampening with a small amount of water.
>
> This water-based sealer is an opaque liquid which penetrates the surface of the slate creating an attractive finish. The sealer does not contain a pigment or dyes, it seals in a subtle understated way creating a colour enhanced sheen.

**How to use, lead-in** · 130 words · no heading

> Slate sealer is easy to apply in two thin coats (or more on interior surfaces) with a microfibre cloth, roller, paint pad or flat mop.
>
> Apply to your slate in two consecutive thin coats to leaving an attractive enhanced finish.
>
> This slate sealer produces a satin finish when applied correctly in 2 thin coats on exterior surfaces. You may apply up to 4 coats on interior slate floors.
>
> The key to applying this product correctly is to apply in nice thin coats in dry conditions. If the sealer is applied with a sprayer we strongly recommend spreading the product out into thin coats using a flat microfibre mop or cloth. Do not allow the product to puddle, it must be evenly applied to the stone to produce the best finish.

**Intro, behind Read more** · 50 words

> We have various cleaning products to pre-clean or maintain the surface of your slate.
>
> Use Floorseal Stone Floor Cleaner to pre-clean interior floors, followed by Floorseal Ph Neutral Floor Cleaner to maintain the sealed surface.
>
> Floorseal Cement & Grout Haze Remover can be used to remove cement based grout hazes.

**Closing lines** (end of Read more) · 70 words: sizes, user guide, data sheet, contact

## Solar Panel Cleaner

216 words on the old site. 216 words: half describes the cleaner and half is the method. No details block.

**Intro** · 75 words always visible · heading: "Solar Panel Cleaner has a safe, effective, easy-to-use formula"

> Solar Panel Cleaner is an effective biodegradable cleaner, suitable for deep cleaning solar panels. This product removes algae, grease, black streaks, bird droppings, traffic film, algae & general organic contaminations.
>
> Solar Panel Cleaner does not contain acids, caustics, or abrasives, easily cleaning the panels without damage. Solar Panel Cleaner easily removes contaminants, which ensures optimal efficiency of solar panels.
>
> This product can be used by both DIYers and professionals for deep cleaning & general maintenance.

**How to use, lead-in** · 86 words · no heading

> Apply via water-fed pole systems, sprayers or by hand/sponge, then rinse off with clean water. This streak-free cleaning solution can also be applied through a pressure washer lance (with care).
>
> For general cleaning, dilute at 1:20 (50ml per 1 litre of warm or cold water). For more intensive cleaning, dilute at 1:10 (100ml per litre of warm or cold water).
>
> Ultimately, the dilution rate can be altered to suit the conditions found on site.
>
> Avoid applying to solar panels when very hot or in direct sunlight.

**Closing lines** (end of Read more) · 46 words: sizes, data sheet, contact

## Stabilising Solution

318 words on the old site. The nine bullets stay together in What it does, including the three about surfaces and the coverage figure (1 litre covers up to 8 m²): 27 words on surfaces is too few for a block of its own.

**Intro** · 29 words always visible · heading: "Concrete primer, concrete paint primer & render sealer - rapid dry"

> Stabilising Solution is a water-based, low-odour concrete primer and render primer used to prepare surfaces prior to painting. This product is very easy to apply and dries very quickly.

**What it does** · 111 words · heading: "improve the ability of paint to adhere to the surface" (lifted from the sentence "This product will improve the ability of paint to adhere to the surface.")

> The application of Floorseal Stabilising Solution will help surfaces, which have become soft and friable, accept masonry or concrete paints. This product will improve the ability of paint to adhere to the surface.
>
> - Low odour due to its water-based formula.
> - Stabilises soft, dusty & chalky surfaces.
> - A clear matt finish solution which primes the surface prior to painting.
> - Suitable for old & new concrete floors.
> - Suitable for general cementitious screeds & microcements.
> - Perfect for priming porous or semi-porous (old or new) renders prior to painting.
> - Generally improves paint adhesion.
> - Improves the adhesion of paints to less/semi-porous surfaces such as engineered brick, granite & certain renders.
> - 1 litre covers up to 8m².

**How to use, lead-in** · 101 words · heading: "Rapid dry, low odour and easy to apply to concrete floors or rendered walls." (the description's own heading)

> There is no need to dilute before use; simply apply via masonry roller or brush. When applying to very porous surfaces, it is possible to spray the primer with a low-pressure pump-up sprayer, fitted with a coarse nozzle.
>
> The surface you are priming should be laitance free (you may wish to etch & clean new concrete). Treat exterior surfaces such as render with Floorseal Green Remover Concentrate which is an easy to use fungicide.
>
> After application, brushes and rollers should be cleaned with warm soapy water before the primer dries on the tool. Sprayers should be rinsed out straight after use.

**Closing lines** (end of Read more) · 52 words: sizes, data sheet, contact

## Stone Floor Cleaner

329 words on the old site.

**Intro** · 38 words always visible · heading: "Powerful stone floor cleaner, easily eliminates grime & stubborn deposits"

> Floorseal Stone Floor Cleaner has a non-acidic formula which will not attack acid sensitive materials, such as honed marble, limestone, terrazzo, travertine or concrete. This product has a blend of ingredients to dissolve grime, waxes, oils & grease.

**What it does** · 55 words · heading: "remove dirt, grime, oils, waxes & light grout/cement hazes" (lifted from the sentence "It will easily remove dirt, grime, oils, waxes & light grout/cement hazes.")

> Stone Floor Cleaner is a non acidic cleaner so safe to deep clean honed limestone floors. It will easily remove dirt, grime, oils, waxes & light grout/cement hazes. Stone Floor Cleaner is a highly effective deep cleaning solution, suitable for thoroughly cleaning natural stone flags (or tiles) which have darkened over time from constant mopping.

**Where to use it** · 58 words · heading: "any natural stone flooring" (lifted from the sentence "Our natural stone floor cleaner can be used on any natural stone flooring & provides fantastic results.")

> Our natural stone floor cleaner can be used on any natural stone flooring & provides fantastic results. Floorseal Stone Floor Cleaner is the first port of call for intensively cleaning interior natural stone or tiled flooring. Effortlessly cleans Indian sandstone, Yorkshire sandstone flags, slate floors, travertine floors, quarry tiled floors, terracotta tiles, limestone floors, Victorian tiles & more.

**How to use, lead-in** · 77 words · heading: "Simple to apply, excellent cleaning results" (the description's own heading)

> Stone Floor Cleaner can be applied with a mop or brush. For best results agitate the cleaning solution whilst allowing it to dwell on the surface. This deep cleaning product works best when left to dwell for approximately 10 -15 minutes. The dwell time can be extended, but keep the surface wet during the dwell time by adding more product. Remove the cleaning solution by rinsing away with clean water and allow the surface to fully dry.

**Intro, behind Read more** · 29 words

> When cleaning stone it is always worth thinking about follow on procedures like sealing the surface against staining. Floorseal has a range of sealers to suit most stone floors.

**Closing lines** (end of Read more) · 56 words: sizes, user guide, data sheet, contact

## Stone Pro

276 words on the old site. No headings after the first on the old site. Both block headings are lifted from the text.

**Intro** · 39 words always visible · heading: "Rapid removal of lichens, mould & algae from headstones & mullions"

> Stone Pro is for the removal of organic contaminations from headstones, gravestones, ornaments & stone mullions. This product is an effective cleaning solution for the removal of organic marks and staining, such as lichen, mould, algae and bird droppings.

**What it does** · 59 words · heading: "the sort of organic growth which builds up in cold damp conditions" (lifted from the sentence "Stone Pro removes the sort of organic growth which builds up in cold damp conditions.")

> Stone Pro removes the sort of organic growth which builds up in cold damp conditions. Typically, this is green algae, moulds & lichens. Stone Pro will remove all of these contaminations including black/white lichens, bird droppings and leaf staining.
>
> This product will be successful on older stone which can be heavily contaminated with bright green algae and black lichen.

**Where to use it** · 89 words · heading: "headstones or other exterior stone" (lifted from the sentence "Stone Pro is perfect for removing organic growth from headstones or other exterior stone.")

> Stone Pro is perfect for removing organic growth from headstones or other exterior stone. This includes garden ornaments, monuments, statues & other surfaces. Suitable surfaces are sandstone, granite, basalt, slate, bathstone, blue lias, marble, limestone, bricks, terracotta, concrete & more.
>
> Do you have trouble with black mould on interior stone mullions?
>
> Apply Stone Pro to interior stone mullions which suffer from the build-up of black mould. This product will easily remove moulds from the surface of natural stone. But also associated surfaces such as brick, plaster, cement & lime.

**How to use, lead-in** · 37 words · no heading

> Stone Pro is a concentrated solution which is to be diluted 1:1 with water, use the hand sprayer provided to apply the product.
>
> Apply Stone Pro to matt-honed natural stone like sandstone to remove all organic contaminations.

**Closing lines** (end of Read more) · 41 words: sizes, data sheet, contact

## Stone & Tile Sealer Satin

410 words on the old site.

**Intro** · 51 words always visible · heading: "Satin finish sealer for all types of porous natural stone"

> Stone & Tile Sealer Satin can be applied to most natural stone or porous clay-based tiles. This sealer is suitable for both newly laid and older interior floors. Stone & Tile Sealer Satin is suitable for sealing sandstone, slate, quarry tile, terracotta, sandstone, Victorian geometric tiles, terrazzo and other porous surfaces.

**What it does** · 62 words · heading: "Safe, water-based sealing formula adds a satin sheen to stone" (the description's own heading)

> Floorseal Stone & Tile Sealer Satin will seal and protect the surface leaving an attractive subtle satin finish. When applied, this stone & tile sealer will enhance natural colour and create a low sheen finish.
>
> Floorseal Stone & Tile Sealer Satin is an easy to apply water based floor finish. It is low odour so easy to work with and dries rapidly.

**How to use, lead-in** · 120 words · no heading

> If you have deep cleaned your floor prior to sealing, we recommend at least 24 hours drying time (preferably more) before any sealing takes place. Please extend the drying time on new floors or very porous floors. Local conditions will dictate the drying time i.e. air temperature and time of year. It is imperative that the floor is dry before any sealing takes place.
>
> We recommend applying a minimum of 2 coats to protect the floor. You may apply more product, in thin coats, to create a more obvious sheen. This stone & tile sealing solution can be applied using a roller, paint pad or microfibre cloth. Applying the product with microfibre cloths ensures thin coats and a faultless finish.

**Intro, behind Read more** · 111 words

> For pre-cleaning & everyday cleaning you may be interested in:- Floorseal Stone Floor Cleaner- This product deep cleans porous surfaces removing dirt, grime & oils. This product is highly recommended as a deep, pre-cleaning solution. Floorseal Cement & Grout Haze Remover - A cleaning solution for removing grout haze and cement staining from acid resistant tiles (Do not use on limestone, travertine or other acid sensitive surfaces). Floorseal Ph Neutral Floor Cleaner - for day to day cleaning once the surface is sealed. This product will not effect any of our sealers. If you are finding it difficult to identify or remove an old existing sealer, please contact us for advice.

**Closing lines** (end of Read more) · 46 words: sizes, data sheet, contact

## Tarmac Restorer for Driveways

318 words on the old site. What it does is long (about 165 words) because it holds the nine-bullet list of benefits. There is almost no application text, so no How to use lead-in. Text error on the old site for Floorseal: a paragraph break falls in the middle of the sentence "It is suitable for recolouring faded / tarmacs providing a new lease of life."

**Intro** · 82 words always visible · heading: "Tarmac Colour Restoring Sealer"

> Floorseal Tarmac Restorer for Driveways is a professional sealer & colour restorer for black tarmacs. It is suitable for recolouring faded
>
> tarmacs providing a new lease of life. This high-quality tarmac sealer colours & seals, replacing lost resins & oils from tarmac. This colour restoring tarmac sealer provides long lasting protection from the elements & organic growth.
>
> Perfect for sealing and recolouring faded & oil-stained black tarmac. Also suitable for sealing and recolouring unsightly cement, dust & soil marks on new tarmac.

**What it does** · 173 words · heading: "Easy to apply, water-based tarmac colour repairing sealer" (the description's own heading)

> Tarmac Restorer for Driveways can be used to repair faded tarmacs due to weathering, general wear, & oil staining. This product is an impregnating sealer for tarmac which contains black pigments. These colour-restoring pigments penetrate the surface of the tarmac sealing & recolouring from within.
>
> Floorseal Tarmac Restorer for Driveways is a superior product to general bitumen paints. Due to the impregnating properties of this sealer, the colour-restoring pigments penetrate the tarmac recolouring from within.
>
> There are many benefits to sealing & recolouring tarmac -
>
> - Your tarmac will resist water-based & oil-based staining.
> - Effectively covers cement staining & dust.
> - Reduces stone chip loss from the surface.
> - Extends the lifespan of your tarmac.
> - Recolours & protects driveways, car parks & tennis courts.
> - A water-based sealer, a more environmentally friendly option than solvents and bitumen-based paints.
> - Reduces the need for full replacement of the tarmac.
> - Covers up to 60m2 (20-litre container).
> - Easy to apply with a roller & low odour.
>
> An easy to use and cost-effective option for sealing and recolouring faded and worn tarmacs.

**Closing lines** (end of Read more) · 51 words: sizes, data sheet, contact

## Terracotta & Quarry Tile Sealer

442 words on the old site. A thin block (54 words): the old second heading names the tiles it suits, so it heads Where to use it, with the three sentences that follow it. The pre-sealing tip (65 words) and the other products sit behind Read more.

**Intro** · 51 words always visible · heading: "Specialist tile sealer for terracotta, quarry tile and very porous types of tile"

> This terracotta & quarry tile sealing solution can be applied to any porous clay-based tiles, this could be either new tiles, or tiles which have been prepared for renovation. Terracotta & Quarry Tile Sealer will produce an enhanced satin finish, bringing out the earthy colours associated with terracotta & quarry tiles.

**Where to use it** · 53 words · heading: "Our rapid drying sealer is perfect for quarry, terracotta, clay pamments, or general clay-based Victorian tiles" (the description's own heading)

> Terracotta & Quarry Tile Sealer is a modern water-based floor finish which is low odour, easy to apply, and dries rapidly. We recommend a minimum of 2 coats to seal any surface - further coats can be applied if required. Terracotta is generally more porous than quarry tile so will accept more product.

**How to use, lead-in** · 131 words · no heading

> If you have deep cleaned your floor we recommend at least 24 hours drying time (preferably more) before any sealing takes place. Please extend the drying time on new floors as they can be very porous. Local conditions effecting the floor will dictate the drying time i.e. air temperature and time of year. It is imperative that the floor is totally dry before any sealing takes place.
>
> Terracotta & Quarry Tile Sealer can be applied using a roller, paint pad, microfibre cloth or brush. It is easy to work with and should be built up in a minimum of 2 thin coats. Using a paint pad or microfibre cloth are the easiest methods of application. It is imperative that this sealer is applied in thin coats to produce a favourable finish.

**Intro, behind Read more** · 130 words

> It is possible to pre-seal terracotta or quarry tile with Natural Stone Sealer Breathe to aid grout haze removal and prevent grout staining. Pre-sealing will also mean less Terracotta & Quarry Tile Sealer is required to finally seal the tiles. Do not pre-seal and apply Terracotta & Quarry Tile Sealer on the same day, the floor will be damp and the pre-sealer will not have had time to cure.
>
> For general pre-cleaning or everyday cleaning you may be interested in - Floorseal Cement & Grout Haze Remover, a cleaning solution for removing grout haze and cement staining from acid resistant tiles. Floorseal Intensive Tile Cleaner deep cleans porous surfaces of dirt, grime, oils & waxes. Floorseal Ph Neutral Floor Cleaner for day to day cleaning once the surface is sealed.

**Closing lines** (end of Read more) · 48 words: sizes, data sheet, contact

## Vinyl Floor Cleaner Concentrate

181 words on the old site.

**Intro** · 33 words always visible · heading: "Vinyl Floor Cleaner Concentrate for regular maintenance cleaning of all vinyl floors"

> Vinyl Floor Cleaner Concentrate is a gentle water-based cleaning solution for all types of vinyl flooring. This perfume free solution is suitable for general vinyl, Amtico, Karndean, Altro safety floors and LVT floors.

**What it does** · 55 words · heading: "Ph neutral, non aggressive formula for maintenance cleaning of all vinyl flooring" (the description's own heading)

> Vinyl Floor Cleaner Concentrate is suitable for general maintenance cleaning of all types of interior vinyl flooring. A non-aggressive solution which can be used regularly without adversely affecting any form of vinyl flooring. Perfect for daily/regular maintenance cleaning all vinyl flooring (including luxury brands & safety flooring) without affecting factory or retrospectively applied floor polish/finishes.

**How to use, lead-in** · 16 words · no heading

> Suitable for application via traditional mop & bucket systems, flat mops, spray mops or floor machines.

**Closing lines** (end of Read more) · 53 words: sizes, user guide, data sheet, contact

## Wood Floor Cleaner Concentrate

278 words on the old site. The one place where order inside a block changes: the dilution paragraph moves ahead of the mopping paragraphs so that it sits under its own heading, "Dilute into warm water…".

**Intro** · 36 words always visible · heading: "Wood Floor Cleaner Concentrate is a reliable & gentle cleaning solution."

> Floorseal Wood Floor Cleaner Concentrate is Ph neutral water-based cleaning solution, for cleaning general interior wood floor cleaning. This gentle cleaning solution can be used for regular cleaning of hard wood, soft wood & laminate flooring.

**What it does** · 39 words · heading: "Ph neutral formula to protect the finish to your hard & soft wood flooring." (the description's own heading)

> Wood Floor Cleaner Concentrate is a non-aggressive wood floor cleaner, suitable for cleaning without damaging the substrate. Consequently the gentle formula of this cleaning solution ensures it will not disturb floor finishes, such as lacquers, polishes, oils or varnishes.

**How to use, lead-in** · 117 words · heading: "Dilute into warm water for economical cleaning power." (the description's own heading)

> It is possible to adjust the concentration of the solution to cope with varying levels of dirt etc. Typically 25ml of product diluted into 5 litres of water is suitable for general mopping & 100ml diluted into 5 litres of water (for slightly deeper cleaning).
>
> Wood Floor Cleaner is applied via mop & bucket, flat mop or spray mop. Or even applied via a simple hand sprayer with the floor then mopped clean with a damp microfibre flat mop or traditional stringy mop.
>
> Lightly wet the floor with the solution following the grain of the wood. Never over wet or saturate wooden or laminate flooring. Lightly mopping your floor ensures rapid drying so over wetting cannot occur.

**Closing lines** (end of Read more) · 53 words: sizes, data sheet, contact

