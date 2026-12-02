// Floorseal product selector: loads the results for the two answers.
//
// Markup and hooks: sections/fs-product-selector.liquid. Showing and hiding the results, the
// address (?job=Cleaning&surface=Indian+sandstone), the back button and the scroll are
// js/custom/product-selector.js (part of the static build), which treats the results as
// already there. This fills them in: it asks Shopify for the chosen surface's collection,
// drawn by the cleaners or sealers results section (snippets/fs-selector-results.liquid),
// and swaps that in.

const form = /** @type {HTMLFormElement | null} */ (document.querySelector('[data-product-selector]'));
const results = form?.closest('.product-selector')?.querySelector('[data-selector-results]');

/** @type {AbortController | undefined} */
let pending;
let loaded = '';

async function load() {
  if (!form || !results) return;

  const job = /** @type {HTMLSelectElement} */ (form.elements.namedItem('job'));
  const surface = /** @type {HTMLSelectElement} */ (form.elements.namedItem('surface'));
  const section = job.selectedOptions[0]?.dataset.resultsSection;
  const base = surface.selectedOptions[0]?.dataset.resultsUrl;

  if (!section || !base) return;

  const address = new URL(base, window.location.origin);

  address.searchParams.set('section_id', section);

  // Already showing these answers
  if (address.href === loaded) return;

  pending?.abort();
  pending = new AbortController();
  results.setAttribute('aria-busy', 'true');

  try {
    const response = await fetch(address, { signal: pending.signal });

    if (!response.ok) throw new Error(`Selector request failed: ${response.status}`);

    const fresh = new DOMParser().parseFromString(await response.text(), 'text/html').querySelector('[data-selector-content]');
    const current = results.querySelector('[data-selector-content]');

    if (fresh && current) {
      current.replaceWith(fresh);
      loaded = address.href;
    }
  } catch (error) {
    if (/** @type {Error} */ (error).name === 'AbortError') return;

    // Leave the heading the other script wrote; the link to the collection page still works
    console.warn('[fs-product-selector] Could not load the results', error);
  }

  results.removeAttribute('aria-busy');
}

if (form && results) {
  // The other script decides whether results show; this only needs both answers. It reads
  // the answers from the address on load and on back/forward, so wait for it to finish.
  const soon = () => window.setTimeout(load, 0);

  form.addEventListener('submit', soon);
  form.addEventListener('change', () => {
    if (!(/** @type {HTMLElement} */ (results).hidden)) soon();
  });
  window.addEventListener('popstate', soon);

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', soon);
  } else {
    soon();
  }
}
