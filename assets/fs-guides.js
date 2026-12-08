// Floorseal guides page: filtering and "show more".
//
// Markup and hooks: sections/fs-blog-listing.liquid, whose comment explains the tags. The
// dropdowns, the slide-in panel, the group tick-boxes, the counts on the buttons, and the
// ticked boxes and chips read back from the address are js/custom/collection-filters.js
// (part of the static build). This adds what needs the guides themselves:
//
// 1. It fetches every guide once, as cards already rendered by Liquid
//    (sections/fs-blog-index.liquid).
// 2. The address says which boxes are ticked (?tag=Indian+sandstone&tag=Cleaning). The grid
//    then shows the guides that match, a page at a time, with the count and progress bar.
// 3. "Show more guides" adds the next page of them in place.
// 4. While boxes are being ticked, "Show 12 guides" says how many would match.
// 5. Each option shows how many guides have its tag.
//
// If the guides can't be fetched, the page stays as Liquid drew it: every guide, page by
// page, with "show more" as a plain link.

const listing = /** @type {HTMLElement | null} */ (document.querySelector('[data-guide-listing]'));

/**
 * @typedef {object} Guide
 * @property {HTMLElement} item - The card's list item.
 * @property {string[]} tags
 */

/**
 * The ticked boxes, one list per filter. A box matches a guide tagged with its value, or
 * with the name of the surface group it belongs to.
 * @param {HTMLElement} root
 * @param {(box: HTMLInputElement) => boolean} isTicked
 */
function selection(root, isTicked) {
  return [...root.querySelectorAll('[data-filter-group]')]
    .map((group) =>
      [.../** @type {NodeListOf<HTMLInputElement>} */ (group.querySelectorAll('input[name="tag"]'))]
        .filter(isTicked)
        .map((box) => [box.value, box.dataset.guideGroup].filter(Boolean))
    )
    .filter((group) => group.length > 0);
}

/**
 * Any ticked box within a filter, and every filter that has a ticked box.
 * @param {Guide} guide
 * @param {(string | undefined)[][][]} chosen
 */
function matches(guide, chosen) {
  return chosen.every((group) => group.some((tags) => tags.some((tag) => tag && guide.tags.includes(tag))));
}

async function start() {
  if (!listing) return;

  const grid = listing.querySelector('[data-guide-grid]');
  const perPage = Number(listing.dataset.perPage) || 6;
  // ?tag=A&tag=B, or ?tag=A,B (the old blog tag redirects: Shopify keeps one value per name
  // when it passes a redirect's query string on, and a tag can't contain a comma)
  const applied = new URLSearchParams(window.location.search)
    .getAll('tag')
    .flatMap((value) => value.split(','))
    .map((value) => value.trim())
    .filter(Boolean);

  // Write a comma-separated address out as ?tag=A&tag=B, so the ticked boxes and chips (drawn
  // from the address when the page has loaded, in fs-script.js) match. This runs first: both
  // scripts are deferred and that one waits for DOMContentLoaded.
  const params = new URLSearchParams(window.location.search);

  if (params.getAll('tag').some((value) => value.includes(','))) {
    params.delete('tag');
    for (const tag of applied) params.append('tag', tag);
    window.history.replaceState(window.history.state, '', `${window.location.pathname}?${params}${window.location.hash}`);
  }
  /** @type {Guide[]} */
  let guides = [];

  try {
    const response = await fetch(listing.dataset.indexUrl ?? '');

    if (!response.ok) throw new Error(`Guides request failed: ${response.status}`);

    const page = new DOMParser().parseFromString(await response.text(), 'text/html');

    guides = [.../** @type {NodeListOf<HTMLElement>} */ (page.querySelectorAll('[data-guide-index] > li'))].map(
      (item) => ({ item, tags: JSON.parse(item.dataset.guideTags ?? '[]') })
    );
  } catch (error) {
    console.warn('[fs-guides] Could not load the guides', error);
    listing.removeAttribute('data-guide-pending');
    return;
  }

  /** @param {number} count */
  const noun = (count) => (count === 1 ? listing.dataset.nounOne : listing.dataset.nounMany) ?? '';

  // 5. How many guides have each option's tag
  for (const element of listing.querySelectorAll('[data-guide-tag-count]')) {
    const box = /** @type {HTMLInputElement | null} */ (element.closest('.filter-option')?.querySelector('input[name="tag"]'));

    if (box) {
      element.textContent = String(
        guides.filter((guide) => matches(guide, [[[box.value, box.dataset.guideGroup].filter(Boolean)]])).length
      );
    }
  }

  // 4. The count on the "Show" buttons, for the boxes as they are ticked now
  const showWouldMatch = () => {
    const count = guides.filter((guide) => matches(guide, selection(listing, (box) => box.checked))).length;

    for (const element of listing.querySelectorAll('[data-filter-results]')) element.textContent = String(count);
    for (const element of listing.querySelectorAll('[data-filter-results-noun]')) element.textContent = noun(count);
  };

  listing.addEventListener('change', showWouldMatch);
  // "Clear" and "Clear all" untick boxes without a change event
  listing.addEventListener('click', (event) => {
    if (event.target instanceof Element && event.target.closest('[data-filter-clear], [type="reset"]')) {
      window.setTimeout(showWouldMatch, 0);
    }
  });

  // 2. The guides the address asks for. With no filter the grid is already right, so it is
  // left alone until "show more" is pressed.
  const found = guides.filter((guide) => matches(guide, selection(listing, (box) => applied.includes(box.value))));
  let shown = applied.length ? 0 : grid?.children.length ?? 0;

  const draw = () => {
    const total = found.length;
    const more = listing.querySelector('[data-guide-more]');
    const bar = more?.querySelector('[role="progressbar"]');
    const fill = /** @type {HTMLElement | null} */ (bar?.querySelector('.progress-bar'));
    const button = more?.querySelector('[data-guide-show-more]');
    const count = listing.querySelector('[data-guide-count]');
    const showing = listing.querySelector('[data-guide-showing]');
    const empty = /** @type {HTMLElement | null} */ (listing.querySelector('[data-guide-empty]'));

    if (count) count.textContent = `${total} ${noun(total)}`;
    if (showing) showing.textContent = `Showing ${shown} of ${total} ${noun(total)}`;
    if (bar) {
      bar.setAttribute('aria-valuenow', String(shown));
      bar.setAttribute('aria-valuemax', String(total));
    }
    if (fill) fill.style.width = `${total ? Math.round((shown / total) * 10000) / 100 : 100}%`;
    if (button instanceof HTMLElement) button.hidden = shown >= total;
    if (more instanceof HTMLElement) more.hidden = total === 0;
    if (empty) empty.hidden = total > 0;
  };

  /** Adds the next page of matching guides to the grid. */
  const addPage = () => {
    const next = found.slice(shown, shown + perPage).map((guide) => guide.item);

    grid?.append(...next);
    shown += next.length;
    draw();

    return next[0];
  };

  if (applied.length) {
    grid?.replaceChildren();
    addPage();
    showWouldMatch();
  }

  listing.removeAttribute('data-guide-pending');

  // 3. Show more, in place
  listing.addEventListener('click', (event) => {
    const link = event.target instanceof Element ? event.target.closest('[data-guide-show-more]') : null;

    if (!link) return;

    event.preventDefault();

    // Move keyboard focus to the first new guide, so it carries on from where it was
    addPage()?.querySelector('a')?.focus({ preventScroll: true });
  });
}

start();
