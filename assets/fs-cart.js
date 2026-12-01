// Floorseal basket: the count in the header, the basket drawer and the basket page.
//
// Markup and hooks: sections/fs-header.liquid ([data-basket-button], [data-basket-badge]),
// sections/fs-basket-drawer.liquid ([data-basket-drawer]) and sections/fs-basket.liquid
// ([data-basket-page]); the hooks inside them are listed in each section's comment.
//
// Horizon's product form adds to the cart without a page load and announces it with Shopify's
// standard "cart lines update" event. This listens for that, redraws the drawer and opens it.
// Changes made inside the drawer or the basket page (quantity, remove, add a suggested
// product) go to Shopify's cart endpoints from here. Every request asks Shopify to send the
// sections back already rendered, so both are always drawn by Liquid, never by this script.
// On the basket page the drawer is there too, so a change in one redraws the other.
//
// Horizon's own cart drawer and cart items components are not used: they are built around
// Horizon's dialog and row markup.
import { StandardEvents } from '@shopify/events';

const drawer = /** @type {HTMLElement | null} */ (document.querySelector('[data-basket-drawer]'));
const page = /** @type {HTMLElement | null} */ (document.querySelector('[data-basket-page]'));

// Each part that is redrawn: its container, and the element inside it that is swapped
const parts = [
  { container: drawer, content: '[data-basket-drawer-content]' },
  { container: page, content: '[data-basket-page-content]' },
].filter((part) => part.container?.dataset.sectionId);
const sectionIds = parts.map((part) => part.container?.dataset.sectionId ?? '');

/** @param {number} quantity */
function setBadge(quantity) {
  const button = document.querySelector('[data-basket-button]');
  const badge = button?.querySelector('[data-basket-badge]');

  if (!button || !(badge instanceof HTMLElement)) return;

  // 99 at most, so the number fits inside the bag
  badge.textContent = String(Math.min(quantity, 99));
  badge.hidden = quantity === 0;
  button.setAttribute('aria-label', quantity ? `Basket, ${quantity} ${quantity === 1 ? 'item' : 'items'}` : 'Basket');
}

/**
 * Swaps each part's contents for the section HTML Shopify sent back, and updates the count.
 * @param {Record<string, string | undefined> | undefined} sections - Rendered sections by id.
 * @returns {boolean} Whether every part was redrawn.
 */
function draw(sections) {
  let complete = true;

  for (const { container, content } of parts) {
    const html = sections?.[container?.dataset.sectionId ?? ''];
    const fresh = html ? new DOMParser().parseFromString(html, 'text/html').querySelector(content) : null;
    const current = container?.querySelector(content);

    if (!(fresh instanceof HTMLElement) || !current) {
      complete = false;
      continue;
    }

    // Keep the keyboard where it was when the part it was in is replaced
    const active = document.activeElement;
    const key = active instanceof HTMLElement ? active.closest('[data-basket-key]')?.getAttribute('data-basket-key') : null;
    const name = active instanceof HTMLElement ? active.getAttribute('name') : null;
    const hadFocus = current.contains(active);

    current.replaceWith(fresh);
    setBadge(Number(fresh.dataset.itemCount) || 0);

    if (hadFocus && key && name) {
      for (const line of fresh.querySelectorAll('[data-basket-key]')) {
        if (line.getAttribute('data-basket-key') !== key) continue;

        const again = line.querySelector(`[name="${name}"]`);

        if (again instanceof HTMLElement) again.focus({ preventScroll: true });
      }
    }
  }

  return complete;
}

/** Asks Shopify for the basket as it is now. Used after something else changed the cart. */
async function refresh() {
  try {
    if (!sectionIds.length) {
      const cart = await (await fetch(`${Theme.routes.cart_url}.js`)).json();

      setBadge(Number(cart.item_count) || 0);
      return;
    }

    const response = await fetch(`${window.location.pathname}?sections=${encodeURIComponent(sectionIds.join(','))}`);

    draw(await response.json());
  } catch (error) {
    // Redrawing is a convenience: if it fails, the basket page still works as a form
    console.warn('[fs-cart] Could not refresh the basket', error);
  }
}

/**
 * @param {Element | null} container - The drawer or the page the change was made in.
 * @param {string} message
 */
function showError(container, message) {
  const element = container?.querySelector('[data-basket-error]');

  if (!(element instanceof HTMLElement)) return;

  element.textContent = message;
  element.hidden = !message;
}

/**
 * Sends a change to one of Shopify's cart endpoints and redraws from the reply.
 * @param {HTMLElement} container - The drawer or the page the change was made in.
 * @param {string} url
 * @param {Record<string, unknown>} body
 */
async function send(container, url, body) {
  container.setAttribute('aria-busy', 'true');

  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ ...body, sections: sectionIds.join(','), sections_url: window.location.pathname }),
    });
    const result = await response.json();

    if (!response.ok) {
      // Shopify explains why (for example, not enough stock). Show the basket as it really
      // is, then the reason.
      await refresh();
      showError(container, result.description || result.message || 'Sorry, that could not be updated.');
      return;
    }

    if (!draw(result.sections)) await refresh();
  } catch (error) {
    console.warn('[fs-cart] Basket request failed', error);
    await refresh();
  } finally {
    container.removeAttribute('aria-busy');
  }
}

function open() {
  // Bootstrap loads after this module (assets/fs-lib.js), so it is looked up when needed
  const { bootstrap } = /** @type {any} */ (window);

  if (drawer && bootstrap?.Offcanvas) bootstrap.Offcanvas.getOrCreateInstance(drawer).show();
}

// Something was added from a product form: redraw, then open
document.addEventListener(StandardEvents.cartLinesUpdate, (event) => {
  // The event is sent when the request starts; its promise settles once the cart has changed
  const pending = /** @type {{ promise?: Promise<unknown> }} */ (event).promise;
  const then = async () => {
    await refresh();
    open();
  };

  if (pending && typeof pending.then === 'function') {
    pending.then(then, refresh);
  } else {
    then();
  }
});

for (const { container } of parts) {
  if (!container) continue;

  // A quantity was changed (typed, or stepped by the minus and plus buttons, which
  // js/custom/product.js handles and reports as a change)
  container.addEventListener('change', (event) => {
    const input = event.target;

    if (!(input instanceof HTMLInputElement) || input.name !== 'updates[]') return;

    const line = /** @type {HTMLElement | null} */ (input.closest('[data-basket-key]'));

    if (!line) return;

    const quantity = Math.max(1, Math.floor(Number(input.value)) || 1);

    send(container, `${Theme.routes.cart_change_url}.js`, { id: line.dataset.basketKey, quantity });
  });

  container.addEventListener('click', (event) => {
    if (!(event.target instanceof Element)) return;

    // "Remove": the link works on its own (it is the line's remove URL); here it is done
    // without leaving the page
    const remove = event.target.closest('[data-basket-remove]');

    if (remove) {
      const line = /** @type {HTMLElement | null} */ (remove.closest('[data-basket-key]'));

      if (!line) return;

      event.preventDefault();
      send(container, `${Theme.routes.cart_change_url}.js`, { id: line.dataset.basketKey, quantity: 0 });
      return;
    }

    // The plus button on a suggested product adds one of it
    const add = /** @type {HTMLElement | null} */ (event.target.closest('[data-basket-add]'));

    if (add) {
      send(container, Theme.routes.cart_add_url, { items: [{ id: Number(add.dataset.basketAdd), quantity: 1 }] });
    }
  });
}

// A page restored from the back/forward cache can show an out-of-date basket
window.addEventListener('pageshow', (event) => {
  if (event.persisted) refresh();
});
