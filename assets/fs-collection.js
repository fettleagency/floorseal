// Floorseal collection listing: the two things that need Shopify.
//
// Markup and hooks: sections/fs-collection-listing.liquid. The filter dropdowns, the slide-in
// panel, the group tick-boxes and the counts on the buttons are js/custom/collection-filters.js
// (part of the static build). This adds:
//
// 1. A live result count. Ticking a box updates "Show 27 products" before the form is sent,
//    by asking Shopify how many products the ticked filters would leave.
// 2. "Show more products" loads the next page into the grid instead of leaving the page.
//
// Both ask Shopify for the listing section again, rendered by Liquid, and take what they need
// from the reply. Without this script the form and the link still work as plain HTML.

const listing = /** @type {HTMLElement | null} */ (document.querySelector('[data-collection-listing]'));

/**
 * The listing section as Shopify would render it at a URL.
 * @param {string} url
 * @param {AbortSignal} [signal]
 */
async function fetchListing(url, signal) {
  const address = new URL(url, window.location.origin);

  address.searchParams.set('section_id', listing?.dataset.sectionId ?? '');

  const response = await fetch(address, { signal });

  if (!response.ok) throw new Error(`Listing request failed: ${response.status}`);

  return new DOMParser().parseFromString(await response.text(), 'text/html');
}

if (listing) {
  // ----- 1. Live result count -----
  const form = /** @type {HTMLFormElement | null} */ (listing.querySelector('form[data-collection-filters]'));
  /** @type {AbortController | undefined} */
  let pending;
  /** @type {number | undefined} */
  let timer;

  /** @param {number} count */
  const showCount = (count) => {
    const total = /** @type {HTMLElement | null} */ (listing.querySelector('[data-collection-count]'));
    const noun = count === 1 ? total?.dataset.nounOne : total?.dataset.nounMany;

    for (const element of listing.querySelectorAll('[data-filter-results]')) element.textContent = String(count);
    for (const element of listing.querySelectorAll('[data-filter-results-noun]')) element.textContent = noun ?? '';
  };

  const updateCount = async () => {
    if (!form) return;

    pending?.abort();
    pending = new AbortController();

    // The ticked boxes, as the address the form would go to
    const params = new URLSearchParams();

    for (const [name, value] of new FormData(form)) params.append(name, String(value));

    try {
      const page = await fetchListing(`${form.action}?${params}`, pending.signal);
      const total = /** @type {HTMLElement | null} */ (page.querySelector('[data-collection-count]'));

      if (total) showCount(Number(total.dataset.collectionCount) || 0);
    } catch (error) {
      if (/** @type {Error} */ (error).name !== 'AbortError') console.warn('[fs-collection] Count failed', error);
    }
  };

  const queueCount = () => {
    window.clearTimeout(timer);
    timer = window.setTimeout(updateCount, 250);
  };

  if (form) {
    form.addEventListener('change', queueCount);
    // "Clear" and "Clear all" untick boxes without a change event
    form.addEventListener('click', (event) => {
      if (event.target instanceof Element && event.target.closest('[data-filter-clear], [type="reset"]')) queueCount();
    });
  }

  // ----- 2. Show more, in place -----
  listing.addEventListener('click', async (event) => {
    const link = event.target instanceof Element ? event.target.closest('[data-show-more]') : null;

    if (!(link instanceof HTMLAnchorElement)) return;

    const grid = listing.querySelector('[data-product-grid]');
    const more = listing.querySelector('[data-collection-more]');

    if (!grid || !more) return;

    event.preventDefault();
    link.setAttribute('aria-disabled', 'true');

    try {
      const page = await fetchListing(link.href);
      const items = page.querySelectorAll('[data-product-grid] > li');
      const nextMore = page.querySelector('[data-collection-more]');
      const first = items[0];

      grid.append(...items);
      if (nextMore) more.replaceWith(nextMore);

      // Move keyboard focus to the first new product, so it carries on from where it was
      first?.querySelector('a')?.focus({ preventScroll: true });
    } catch (error) {
      // Fall back to the plain link
      console.warn('[fs-collection] Show more failed', error);
      window.location.href = link.href;
    }
  });
}
