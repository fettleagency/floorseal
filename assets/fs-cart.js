// Floorseal basket: the count in the header and the basket drawer.
//
// Markup and hooks: sections/fs-header.liquid ([data-basket-button], [data-basket-badge]) and
// sections/fs-basket-drawer.liquid ([data-basket-drawer] and the hooks listed in its comment).
//
// Horizon's product form adds to the cart without a page load and announces it with Shopify's
// standard "cart lines update" event. This listens for that, redraws the drawer and opens it.
// Changes made inside the drawer (quantity, remove, add a suggested product) go to Shopify's
// cart endpoints from here. Every request asks Shopify to send the drawer's section back
// already rendered, so the drawer is always drawn by Liquid, never by this script.
//
// Horizon's own cart drawer and cart items components are not used: they are built around
// Horizon's dialog and row markup.
import { StandardEvents } from '@shopify/events';

const drawer = /** @type {HTMLElement | null} */ (document.querySelector('[data-basket-drawer]'));
const sectionId = drawer?.dataset.sectionId ?? '';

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
 * Swaps the drawer's contents for the section HTML Shopify sent back, and updates the count.
 * @param {string | undefined} html - The rendered section (the whole section wrapper).
 */
function draw(html) {
  if (!drawer || !html) return;

  const fresh = new DOMParser().parseFromString(html, 'text/html').querySelector('[data-basket-drawer-content]');
  const current = drawer.querySelector('[data-basket-drawer-content]');

  if (!(fresh instanceof HTMLElement) || !current) return;

  current.replaceWith(fresh);
  setBadge(Number(fresh.dataset.itemCount) || 0);
}

/** Asks Shopify for the drawer as it is now. Used after something else changed the cart. */
async function refresh() {
  try {
    if (!sectionId) {
      const cart = await (await fetch(`${Theme.routes.cart_url}.js`)).json();

      setBadge(Number(cart.item_count) || 0);
      return;
    }

    const response = await fetch(`${window.location.pathname}?sections=${encodeURIComponent(sectionId)}`);
    const sections = await response.json();

    draw(sections[sectionId]);
  } catch (error) {
    // The drawer is a convenience: if it can't be redrawn, the basket page still works
    console.warn('[fs-cart] Could not refresh the basket', error);
  }
}

/** @param {string} message */
function showError(message) {
  const element = drawer?.querySelector('[data-basket-error]');

  if (!(element instanceof HTMLElement)) return;

  element.textContent = message;
  element.hidden = !message;
}

/**
 * Sends a change to one of Shopify's cart endpoints and redraws the drawer from the reply.
 * @param {string} url
 * @param {Record<string, unknown>} body
 */
async function send(url, body) {
  drawer?.setAttribute('aria-busy', 'true');

  try {
    const response = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ ...body, sections: sectionId, sections_url: window.location.pathname }),
    });
    const result = await response.json();

    if (!response.ok) {
      // Shopify explains why (for example, not enough stock). Show the drawer as the cart
      // really is, then the reason.
      await refresh();
      showError(result.description || result.message || 'Sorry, that could not be updated.');
      return;
    }

    if (result.sections?.[sectionId]) {
      draw(result.sections[sectionId]);
    } else {
      await refresh();
    }
  } catch (error) {
    console.warn('[fs-cart] Basket request failed', error);
    await refresh();
  } finally {
    drawer?.removeAttribute('aria-busy');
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

if (drawer) {
  // A quantity was changed (typed, or stepped by the minus and plus buttons, which
  // js/custom/product.js handles and reports as a change)
  drawer.addEventListener('change', (event) => {
    const input = event.target;

    if (!(input instanceof HTMLInputElement) || input.name !== 'updates[]') return;

    const line = /** @type {HTMLElement | null} */ (input.closest('[data-basket-key]'));

    if (!line) return;

    const quantity = Math.max(1, Math.floor(Number(input.value)) || 1);

    send(`${Theme.routes.cart_change_url}.js`, { id: line.dataset.basketKey, quantity });
  });

  drawer.addEventListener('click', (event) => {
    if (!(event.target instanceof Element)) return;

    // "Remove": the link works on its own (it is the line's remove URL); here it is done
    // without leaving the page
    const remove = event.target.closest('[data-basket-remove]');

    if (remove) {
      const line = /** @type {HTMLElement | null} */ (remove.closest('[data-basket-key]'));

      if (!line) return;

      event.preventDefault();
      send(`${Theme.routes.cart_change_url}.js`, { id: line.dataset.basketKey, quantity: 0 });
      return;
    }

    // The plus button on a suggested product adds one of it
    const add = /** @type {HTMLElement | null} */ (event.target.closest('[data-basket-add]'));

    if (add) {
      send(Theme.routes.cart_add_url, { items: [{ id: Number(add.dataset.basketAdd), quantity: 1 }] });
    }
  });
}

// A page restored from the back/forward cache can show an out-of-date basket
window.addEventListener('pageshow', (event) => {
  if (event.persisted) refresh();
});
