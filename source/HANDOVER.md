# Floorseal front-end: handover notes

For Charlie, and for Claude working with him. Written 30 November 2026, at commit `0c2ec64` on `main`. Updated 7 December 2026: the home page and the contact page are built, and the smaller changes are listed under "Changes since 30 November".

The static front-end for the new Floorseal site is built and reviewed page by page against the Figma designs. The next job is to move it into the Shopify theme. These notes say what exists, how it is put together, what each part needs from Shopify, and what is still undecided.

## Start here

1. The static pages are in `source/assets/static/`. Run them with `npm start` in `source/` and open http://localhost:8081/. Setup is in the repo's `README.md`.
2. **Every section in every page has an HTML comment above it.** That comment is the spec for the section: what it is, how it behaves at each breakpoint, what it maps to in Shopify (objects, fields, form actions) and what was not designed. Read it before theming the section.
3. Every SCSS partial opens with a comment giving the measurements and the reasoning. Read that before changing a style.
4. `main` is connected to the store through Shopify's GitHub integration, so **a push to `main` updates the connected theme**. Shopify also commits theme-editor changes back to `main`. Pull first, and do the theming on a branch.

Nothing in `source/` reaches the store today. The theme folders (`sections/`, `snippets/`, `templates/` and so on) are still the untouched Horizon 4.4.0 export.

## What is built

Eighteen static pages. The header, menu and footer are the same markup in all of them (only the highlighted menu item changes). The icon sprite at the top of each page is the same core set, plus a few symbols on the pages that need them (product, basket, Help & advice, contact, home and technical data sheets), so a page-specific icon goes only on the page that uses it.

| Static page | What it is | Shopify template | Figma frame |
|---|---|---|---|
| `index.html` | Home page: video hero, Shop by surface, Shop the range, product selector, Solve a problem, guides, Why Floorseal, reviews | `index.json` | Home page |
| `collection.html` | Cleaners collection: hero, filters, product grid, help choosing, guides, reviews | `collection.json` | Collection page |
| `surface.html` | Parent surface (Patio & paving) | a collection template of its own | Surface page |
| `sub-surface.html` | Sub-surface (Indian sandstone) | the same template as the parent | Surface page – Indian sandstone 1440 (banner hero mock) |
| `product.html` | Product page, with the basket drawer | `product.json` | Product page |
| `guides.html` | How-to guides archive, with filters | `blog.json` | How-to guides page |
| `guide.html` | A how-to guide | `article.json` | How-to guide page |
| `help-advice.html` | Help & advice, with the product selector | a page template | Help & advice page |
| `basket.html` | Basket, filled and empty (`basket.html?empty`) | `cart.json` | Basket page |
| `request-sds.html` | Request a safety data sheet (contact form) | a page template | Request SDS |
| `contact.html` | Contact us: image hero, contact form, email and address cards | a page template | Contact page (desktop only) |
| `page.html` | Default text page (delivery, legal) | `page.json` | none (built from the hero) |
| `404.html` | Not found | `404.json` | none (built from a mock-up) |
| `search.html` | Search results: products and guides in one grid | `search.json` | Search page (draft page, desktop only) |
| `search-no-results.html` | Search with no results | the same template | Search page – no results (reference) |
| `faqs.html` | Frequently asked questions, as an accordion | a page template | FAQs page (draft page, desktop only) |
| `technical-data-sheets.html` | Every product's data sheet, A to Z, with a filter | a page template | Technical data sheets page (draft page, desktop only) |
| `all-surfaces.html` | Every surface under its group | `list-collections.json` | All surfaces page (draft page, desktop only) |

The designs are in the Figma file `OVMSEtYao6571J057kmJ00`, page "Web designs v2" (the last five pages in the table are on "Web designs – draft (internal review)", reviewed by Matt but not yet seen by the client). Each frame has a desktop (1440) and usually a mobile (390) version.

**Not built yet:** search results, account and login pages, trade sign-in and the trade account page, the Technical Datasheets page, the "Upload a photo" destination and the list-collections page.

## How the front-end is put together

- **Bootstrap 5.3.9, compiled from SCSS**, with gulp 5. No jQuery. `lib.js` is Bootstrap's bundle plus Splide 4.1.4 and its auto-scroll extension. Custom scripts in `assets/js/custom/` are concatenated in alphabetical order into `script.js`.
- **Output** goes to `source/dist/` (not committed): `styles/main.css`, `scripts/lib.js`, `scripts/script.js`, plus images and fonts.
- **Font:** Rubik 400, 400 italic, 500 and 600, self-hosted from `@fontsource/rubik`.
- **Node 26** (`source/.nvmrc`). Sass is pinned at 1.77.5 on purpose.

### Rules the build follows

Keep to these when theming. Matt set each of them.

- **Breakpoints are Bootstrap's defaults, unchanged:** sm 576, md 768, lg 992, xl 1200, xxl 1400. No overrides and no one-off pixel media queries.
- **Every section is `.container-fluid > .row > .col-*`.** Columns come from the grid classes in the markup, not from custom CSS grid. The container stops at 1568px (1440 plus two 64px margins) and is centred above that. Backgrounds run to the window edges; content does not.
- **Spacing** comes from the scale in `_layout/_main.scss` (`--xxxxs-space` to `--xxxl-space`), which resizes itself per breakpoint. Each edge of a section takes its own step.
- **Type** follows the scale in `_layout/_typography.scss`, not the one-off sizes drawn in individual frames.
- **Sizes sit on an 8px grid.** "Square" corners are a 4px radius.
- **Buttons** are 56px tall. Hover rules are on the button variants in `_layout/_buttons.scss`: yellow goes navy, navy goes yellow with navy text, and a yellow button on a dark band goes white. Every hover takes 0.2s. `.btn-outline-white` (the home hero's second button) is the newest variant.
- **Rich text is styled by tag** inside `.rte` (`_layout/_rte.scss`), because the Shopify editor outputs no classes. `.rte` is also the class Horizon puts on rich text.
- **Markup follows Horizon where Shopify drives it:** form actions, field names and class names such as `.product-grid`, `.product-card` and `.product-card__link`, so the markup should carry into Liquid without restructuring.
- **Shared widgets stay identical everywhere.** The guides slider, product card, problem tile, section header and help-choosing block are each one widget reused across pages. Change the widget, not a copy of it. The home page is built almost entirely this way: the surface ticker, the selector form, the problem tiles, the guides band and the text and before-and-after block are the other pages' widgets, with a modifier class at most (see the table below).
- **No phone support.** Floorseal do not take calls. No phone number, phone or headset icon, or "call us" wording anywhere. Contact is by email. (The contact form does ask for the customer's own number.)
- **No breadcrumb below md.** Desktop trails include Home. The surface pages have no breadcrumb for now. The how-to guide has a "Back to how-to guides" link at every size, as drawn; whether it stays on mobile is not settled.

### Where things live

| Widget | SCSS partial (`assets/scss/_layout/`) | Script (`assets/js/custom/`) |
|---|---|---|
| Header, utility bar, basket button | `_header.scss` | `basket.js` (count badge) |
| Menu and sub-menu panels | `_mobile-menu.scss` | `mobile-menu.js` |
| Site search | `_site-search.scss` | |
| Footer | `_footer.scss` | |
| Buttons, breadcrumb, form fields | `_buttons.scss`, `_breadcrumb.scss`, `_forms.scss` | |
| Page forms (Request SDS, contact) and the contact cards | `_forms.scss` (`.page-form`, `.contact-card`) | |
| Collection hero (also on contact, yellow on the guides archive with `.collection-hero--yellow`, and in the surface's colour on the surface pages with `.collection-hero--surface`), listing, product grid and card | `_collection.scss` | |
| Filters (dropdowns and slide-in panel) | `_filters.scss` | `collection-filters.js` |
| Section header (heading plus "see all" link) | `_section-header.scss` | |
| Guides slider and guide card | `_guides.scss` | `sliders.js`, `guide-cards.js` |
| Help choosing | `_help-choosing.scss` | |
| Reviews heading row | `_reviews.scss` | |
| Product page (gallery, buy box, quantity) | `_product.scss` | `product.js` |
| Surface ticker: "Suitable for" on the product page, "Shop by surface" on the home page (`.suitable-for--shop`) | `_product.scss` | `sliders.js` |
| Product details, how to use, aftercare | `_product-details.scss` | `product.js` |
| Why Floorseal on the home page: the product details block on a grey band (`.product-details--band`) | `_product-details.scss` | `product.js` |
| Accessories block on the surface pages: the aftercare block without a product image (`.aftercare--plain`) | `_product-details.scss` | |
| FAQs | `_faqs.scss` | |
| Guide article | `_guide-article.scss`, `_rte.scss` | |
| Page hero, problem tiles, product selector, help cards | `_help-advice.scss` | `product-selector.js` |
| `data-sheets.js` | Yes. It filters the Technical data sheets list as you type: a row stays when every word typed starts a word of its product name. Nothing is sent to the server. |
| Search page form (`.search-form`) and the data sheets filter field (`.filter-field`) | `_forms.scss` | `data-sheets.js` for the filter |
| Stacked guide card with its summary, in the search results (`.guide-card--summary`) | `_guides.scss` | |
| FAQs: the product page accordion, and the same list on the FAQs page (`.faqs--page`) | `_faqs.scss` | Bootstrap's collapse plugin |
| Technical data sheets list (`.data-sheets`): the FAQ row with a download link | `_faqs.scss` | `data-sheets.js` |
| All surfaces (`.all-surfaces`): section headers over the surface card grid | `_surface.scss` | |
| Home page selector panel (`.product-selector--panel`) and problems section (`.problems--spaced`) | `_help-advice.scss` | `product-selector.js` (keyboard focus only) |
| Home hero with its video, and Shop the range (tabs and product slider) | `_home.scss` | `hero-video.js`, `sliders.js`, Bootstrap's tab plugin |
| Surface cards, step sections, "More about" (and the old two-column surface hero, kept only until the theme section changes over) | `_surface.scss` | |
| Basket page, order summary, basket drawer | `_basket.scss` | `basket.js` |

Variables (colours, breakpoints for the type scale, hover duration, overlay colour) are in `assets/scss/_configs/_variables.scss`.

### Scripts: which stay and which are stand-ins

Some scripts only exist so the static pages can be tried. They stand in for Shopify and should be replaced by the theme's own behaviour.

| Script | Keep in the theme? |
|---|---|
| `sliders.js`, `guide-cards.js`, `mobile-menu.js` | Yes. Pure front-end behaviour. `sliders.js` runs three sliders: guides, the surface ticker and the Shop the range products. |
| `hero-video.js` | Yes. It starts the home hero's video (marked `data-autoplay`, with no `autoplay` attribute), leaves it on its poster when reduced motion is on, and pauses it while it is scrolled out of view. |
| `product.js` | Yes for the gallery, the quantity buttons and the before-and-after slider. The size choice (which updates the amount shown) needs joining to Shopify's variant logic. |
| `collection-filters.js` | Yes, except the last block, marked "Static pages only". It ticks the boxes and draws the applied-filter chips from the URL, which Shopify renders itself. |
| `product-selector.js` | The show-in-place and URL behaviour stays. The results are one fixed example and need loading for real. The home page's selector has no `data-product-selector`: it is a plain GET form that opens the Help & advice page with `?job=&surface=#product-selector`, and that page's script fills in the answers and shows the results. |
| `basket.js` | No. It fakes line totals, the item count, removing lines, the empty state and opening the drawer. The theme's cart script does all of this. |

The hooks these scripts use are `data-` attributes (`data-basket`, `data-basket-item`, `data-collection-filters`, `data-product-selector` and so on), not classes, so they can be found and removed cleanly.

Two behaviours are set in the markup rather than the script. The surface ticker pauses on hover only where the slider has `data-pause-on-hover` (the home page, where the tiles are links; never on touch screens). The Shop the range tabs are Bootstrap's tab plugin (`data-bs-toggle="tab"`), and each tab's slider is measured again when its tab opens.

## Moving it into the theme

`gulpfile.js` is already set up for this. The comment at the top of it gives the three changes:

1. Set `bases.dist` to `'../assets/'`.
2. Set every entry in `out` to `''`. Shopify's assets folder is flat, with no subfolders.
3. Set `maps` to `false` so `.map` files do not end up in the theme.

The font path (`$font-path` in `_configs/_fonts.scss`, currently `../fonts/`) and the `/dist/...` paths in the HTML will need changing at the same time, the latter to `asset_url`.

**One decision to make first (Charlie):** how the Bootstrap build sits alongside Horizon. Horizon ships its own stylesheet, its own JavaScript components and its own sections. The static build assumes its own reset, sets a navy `body` background (so every section sets its own background) and uses Bootstrap's JavaScript for the menu, dropdowns, collapses and offcanvas panels. Loading both sets of CSS and JS on the same page will clash unless one of them is scoped or dropped. This has not been tested.

## What each part needs from Shopify

The section comments in the static pages go into more detail. This is the summary, grouped by where the data comes from.

### Standard Shopify, no decisions needed

- **Collection:** `collection.title`, `collection.description`, `collection.image`, `collection.products_count`, paginated `collection.products`. "Show more" is a plain link to `paginate.next.url`.
- **Search form:** `routes.search_url`, `name="q"` and a hidden `options[prefix]=last`, as in Horizon. The `.site-search` wrapper is layout only, so it can become Horizon's `<predictive-search-component>`.
- **Product form:** posts to `/cart/add` with the variant id and quantity. Sizes are radio buttons in a fieldset, as in Horizon's variant picker.
- **Basket:** one form posting to `/cart`, quantities as `updates[]`, the checkout button with `name="checkout"`, "Remove" as the line's change URL with quantity 0. The header badge is `cart.item_count`, hidden at 0.
- **Blog and article:** `blog.articles`, `article.title`, `article.image`, `article.excerpt`, `article.content`, `article.published_at`.
- **Request SDS:** `{% form 'contact' %}`, posting to `/contact#contact_form`. `contact[name]`, `contact[email]` and `contact[body]` are standard. `contact[Product]` and `contact[Order number]` are extra fields that Shopify adds to the email.
- **Contact page:** the same form. `contact[name]`, `contact[email]`, `contact[phone]` (as in Horizon's contact form, not required) and `contact[body]`, plus `contact[Product]` as an optional extra field.
- **Footer sign-up:** `{% form 'customer' %}` with `contact[email]`, as in Horizon's email-signup block.
- **Menus:** footer columns and shop links are linklists. Social links are theme settings.

### Needs metafields, metaobjects or section settings

| Where | What | Notes |
|---|---|---|
| Product card | Strapline ("Removes black spot lichen") | Not a standard field. Hidden on mobile. |
| Product card | Rating | `product.metafields.reviews.rating` from reviews.io |
| Product page | Summary and bullet points, quick facts (three), intro heading | Product metafields |
| Product page | Technical and safety data sheet documents | Product metafields. Linked in two places. |
| Product page | Coverage per size | Variant metafield |
| Product page | Gallery image captions | The design overlays text on gallery images; built as an image plus heading, so the text stays editable |
| Product page | Video | A YouTube URL. The section only shows when there is one. |
| Product page | "Suitable for" surfaces | A list of surfaces, each a photo and a name (metaobject references). Not links. |
| Home page | Hero | Section settings: the video (a file in Shopify Files) and its poster image, title, text and two buttons |
| Home page | "Shop by surface" tiles | The six parent surfaces, each a photo, a name and a URL. The same widget as "Suitable for", with links. |
| Home page | "Shop the range" tabs | One block per tab: a label and its products |
| Home page | Selector photo; "Why Floorseal" copy, points, link and photo pair | Section settings |
| Contact page | Email address and postal address cards | Section settings, or the shop's own details |
| Product page | Product detail blocks, how-to-use steps, aftercare, FAQs | Repeatable blocks, or metaobject lists on the product |
| Product page | Related guides, "The complete job" products | Lists chosen on the product. Complementary products from Search & Discovery would also work for the second. |
| Surface pages | Hero colour | One colour per surface, set on the section as `--surface-colour`. The tint is no longer used. |
| Surface pages | Hero photo | A wide lifestyle photo, desktop only, output at 2880 × 784. Not `collection.image`, which is the square surface photo used on the tiles, so it needs a field of its own. |
| Surface pages | Three hero points | Desktop only. Drawn for Indian sandstone; placeholder copy on Patio & paving. |
| Surface pages | Step heading, text and link; the two "More about" columns | Section settings or collection metafields |
| Surface pages | Accessories block: photo, overline, heading, text and button | Section settings. The same on the parent and sub-surface pages. |
| Guide | Category tag, products used, related guides | An article tag and two metafield lists |
| Guide | Reading time | Worked out from the word count of `article.content` |
| Guides archive | Intro text and hero image | A blog has no description or image field |

### Open questions for Charlie

These are data and platform questions that the front-end could not settle.

1. **Surface taxonomy.** The Surface filter is drawn as two levels (Patio & paving > Indian sandstone), which standard Shopify filters do not do. The static markup assumes a product metafield (`filter.p.m.custom.surface` is a placeholder name) with the grouping added by the theme. The parent checkboxes have no name; they tick their sub-surfaces. The same surface values are needed by the surface pages, the product selector and the guides filter, so they want one source.
2. **Surface pages as collections.** `surface.html` lists its child surfaces with a product count each (`collection.all_products_count`). How a parent collection knows its children (a menu, a collection list setting, a metafield) is open.
3. **Products on the surface pages.** Each step shows the cleaners (or sealers) for that surface. That is the cleaners collection filtered by the surface, or a hand-picked list. "View all patio cleaners" should land on the same filtered collection URL.
4. **"From" prices must leave out the sample size.** A card's price starts at the smallest full-size container. `product.price_min` will include the 100ml sample, so the card needs to skip that variant (by option name, a variant metafield, or by making samples a separate product).
5. **Filtering the guides blog.** Blogs have no storefront filters. Articles can only be filtered by tag at `/blogs/guides/tagged/tag-one+tag-two`, which returns articles with **all** of the tags. As drawn, ticking two surfaces should show guides for either. There are also no per-tag counts, so the numbers beside each option and the live "Show 85 guides" count need working out in Liquid or dropping.
6. **Product selector results.** Two answers (cleaning or sealing, and a surface) return the first three products of that collection filtered by the surface, a link to the full filtered collection, and one guide tagged with the surface. It needs to load without a page reload and work from a URL (`?job=&surface=`).
7. **Basket drawer.** It is only on the product page in the static build. In Shopify it belongs in the layout so it is on every page.
8. **reviews.io.** The app's widgets go in four places: the rating badge in the breadcrumb row, the rating line in the buy box, the product reviews block and the site-wide "What customers say" block. The badge and the two blocks are empty temporary spaces in the static pages (marked with a comment); the buy box rating is static text. "Read all reviews" has no destination yet.
9. **Request SDS product list.** The select lists products by name. It should be the shop's products, and the form may need to say which SDS was asked for more reliably than a free-text name. The contact page has the same select, so the answer covers both.
10. **Home surface tiles.** Where the six parent surfaces come from (photo, name, URL). This is the same question as number 2: one list of parent surfaces should feed both.
11. **Shop the range tabs.** What feeds each tab: a collection sorted by sales, or a hand-picked list. Popular cleaners was picked from 12 months of revenue to 3 December 2026.
12. **Home selector.** It needs the same job and surface values as the Help & advice selector, from one source (see numbers 1 and 6). The two forms use the same field names and options on purpose.
13. **Hero video.** The mp4 and its still are in `source/assets/images/home/` so the static page can play them. In the theme the video should be a Shopify-hosted file chosen in a section setting. If it is output with `video_tag`, leave the `autoplay` attribute off so `hero-video.js` can respect reduced motion.

## Placeholders and gaps

- **Images.** Every photo and packshot is a `placehold.co` placeholder, and the label on it is **the size to output in that slot**, not the size of the master file. A product card reads 800 × 800 and the gallery 1500 × 1500, though both come from the same product image, so use `image_url` with that width. Packshots fill their box with no CSS padding: the white space is part of the image file. Icons and logos are real SVG. The home hero's video and poster are the real files from the live site.
- **Links.** Most links are `href="#"`. A few go between static pages so the flow can be tried (the Indian sandstone tile, the product selector buttons, the basket, the home selector, "All problems" and every "Contact" link).
- **Shop the range products.** Only the Popular cleaners tab is designed. Popular sealers is the four best sellers known from the sales data plus four stand-ins, and two of its prices (Concrete Floor Sealer, Interior Brick Sealer & Dustproofer) are invented. Accessories is the three sprayers from the product page.
- **Placeholder copy:** ten of the twelve answers on the FAQs page (the questions are real; the answers need the current page's text), the intro, card text and product names on the Technical data sheets page, the product counts on All surfaces, the three hero points on the Patio & paving page, FAQ answers, some guide summaries, the 404 wording, the Request SDS and contact "sent" messages, and the rest of the product description under "Read more". The "More about" text on the sub-surface page is the parent's patio text, as drawn. On the home page, the "Why Floorseal" overline, text and points are not signed off (the heading is), and its photo pair is a stand-in.
- **Counts** in the filters are placeholders, apart from Patio & paving and Location.
- **Not designed:** mobile and tablet versions of the search, FAQs, Technical data sheets and All surfaces pages (each follows the widgets it reuses), the line shown when the data sheets filter matches nothing, the search page with more than one page of results (it should take the collection page's "Show more"), hover states for cards and tiles (the build has simple ones), sold-out sizes, form error and success messages, the product selector results on mobile, an empty basket drawer, and mobile versions of the sub-surface and Request SDS pages (both follow the nearest designed page). Added on 7 December: how the hero video plays (the build's behaviour is a suggestion, and there is no pause button), switching the Shop the range tabs, the hover state of the home surface tiles (the name underlines), the contact page below desktop (it follows Request SDS, with the cards under the form) and the accessories block on mobile and on the sub-surface page.

## Where the build differs from Figma

The build is the source of truth where the two disagree. These were agreed with Matt after the frames were drawn, and the frames have not been updated.

- Section headings and hero titles use the type scale, so some are larger than the frame draws them.
- Product page body text, bullets and how-to-use text are one size up on desktop, at the client's request.
- The footer logo is the header logo in white, without the tagline. The old file (`floorseal-logo-tagline-white.svg`) is kept, and `_footer.scss` records how to restore it.
- Menu and drawer overlays are navy at 60%, not black.
- The Help & advice menu has no Product guides or Surface guides links, and "Technical information" is now "Technical Datasheets" everywhere.
- Columns that were drawn off-grid are aligned to the grid.
- The surface ticker's tiles are sized by grid columns, not the 279px drawn, and its desktop tile was not redrawn for the home page.

Built on 7 December and **not yet confirmed by Matt**, so treat these as open rather than agreed:

- Home page section headings are all the H2 step (40px on desktop), because the widgets are shared with Help & advice. The frame draws 40px for "Shop by surface" and "Shop the range" and 32px for the others, including "Find the right product".
- The home page guides band has two category buttons (Cleaning and Sealing), as on Help & advice. The frame draws four.
- The home hero title is 28px on mobile, 40px from md and 48px from xl. The frame draws 28 and 48, which are not one row of the type scale.
- The home hero text ends "walls and roofs". The mobile frame says "brick and roofs".
- "Get in touch" on the contact page is the H3 step, and its intro runs the width of the form column.

## Changes since 30 November

On 7 December 2026, from the design notes of that date:

- **Home page** (`index.html`): built. See the comment above each section.
- **Contact page** (`contact.html`): new. The menu, footer and Help & advice links to it are in on every page.
- **Surface ticker:** now one widget on two pages. The mobile tiles sit on the two-up product card columns (`col-6` in place of `col-5`). On the home page the tiles are links and the strip pauses on hover.
- **Surface pages:** the accessories block, between "More about" and help choosing, on both the parent and the sub-surface page.
- **Help & advice:** all four help card icons are in (the contact one is an envelope). The selector's link now reads "Not sure what your surface is? Upload a photo", shortened to "Upload a photo" below md. The problems section has `id="solve-a-problem"` for the home page's link.
- **Product page:** the "Suitable for" label is navy at every size.

On 16 December 2026:

- **Surface pages, desktop hero:** both pages now use the collection hero in the surface's own colour (`.collection-hero--surface`), in place of the two-column hero. Title, three points one under the other, and a lifestyle photo fading in from the colour; no breadcrumb and no description. It is 392px tall at 1440, against 653px in the old frame. Mobile has not been redesigned: the static page still shows the title and description there. **Still to do in the theme:** `sections/fs-surface-hero.liquid` has the old markup. The old `.surface-hero` styles stay in `_surface.scss` until it changes over, then they can be deleted.

On 18 December 2026, from the four draft designs of that date:

- **Search** (`search.html`, `search-no-results.html`): the page hero with the count line and a search form, then products and guides in the collection grid. The markup is the same as `sections/fs-search.liquid`, which Charlie built from the same draft. One change to the shared styles: the title is the page hero's H1 again (64/72 on desktop), not the one-off 48/56 the theme build gave it, because the Help & advice and Request SDS frames draw 48/56 too and are built on the type scale. The theme picks that up at its next stylesheet build.
- **FAQs** (`faqs.html`): the product page accordion on white (`.faqs--page`) in the standard page column. Not in the theme yet: the store's page is still headings and paragraphs. **Update, later on 18 December:** in the theme now: `templates/page.faqs.json` and `sections/fs-page-faqs.liquid`. The questions and answers are 12 FAQ entries listed on the page (page field `custom.faq_entries`), the same kind of entry a product's FAQs use; the words are the store page's own.
- **Technical data sheets** (`technical-data-sheets.html`): one A to Z list with a filter field, each row the FAQ row with "Download PDF". **The theme differs:** `sections/fs-data-sheets.liquid` was built before the design, with the rows grouped under Cleaners and Sealers, no filter, and the product's name as a link. `.data-sheets` now carries the designed row (it moved from `_help-advice.scss` to `_faqs.scss`); the group heading styles are kept for the theme until its section changes over. To match: one list sorted by title, the hero's filter form (`data-sheet-filter`, `data-sheet-list`, `data-sheet-name`, `data-sheet-empty` are the script's hooks) and the new card wording. **Update, later on 18 December:** the theme section now matches: one A to Z list, the filter field (a setting of the page hero) and the "no matches" line. The name is plain text. The theme keeps its own intro and card wording, because the static page's are placeholders, and the group heading styles are gone from `_faqs.scss`.
- **All surfaces** (`all-surfaces.html`): the navy collection hero, then every surface under its group. **The theme differs:** `templates/list-collections.json` has the white page hero and breadcrumb row above the list and the help choosing panel after it; the design has the collection hero and nothing after the list. `.all-surfaces` now has LG above it for the collection hero. Tile order is A to Z within each group in the design; the theme follows the menu's order. **Update, later on 18 December:** the theme now matches: `sections/fs-collection-hero.liquid` takes a title for this page, the help choosing panel is off the template and Roofs has no link. The tiles still follow the Surfaces menu's order, which is A to Z within each group today.
- **Links:** the "All surfaces", "Technical Datasheets" and "FAQs" links in the header, footer and Help & advice now open the new static pages. The label "Technical Datasheets" is unchanged in the menus and footer; the page itself is titled "Technical data sheets" (Matt). Whether the links are renamed is Matt's call.
- **Open, for Matt:** Shopify's search page cannot return collections, so surfaces do not appear in the results, although the theme's header field says "Search products, surfaces & guides" (the static header still says "Search products & guides").

## For Claude

If you are an AI agent picking this up:

- Read this file, the root `README.md`, then the comment above the section you are working on and the opening comment of its SCSS partial. Those four things carry the decisions; do not re-derive them from the Figma frames alone.
- Before theming anything Shopify drives (search, product form, variant picker, basket, filters, pagination), read how Horizon builds it in `sections/`, `snippets/`, `blocks/` and `assets/`, and keep its form actions and field names.
- Keep the rules under "Rules the build follows". In particular, do not change the breakpoints, do not build one-off variants of a shared widget, and measure values from Figma rather than estimating them from a screenshot.
- Work on a branch. A push to `main` deploys to the connected theme.
- The open questions above are Charlie's to answer. Do not settle them by assumption; build what does not depend on them and flag the rest.
- Front-end design decisions (spacing, type, hover states, anything "not designed") are Matt's.
