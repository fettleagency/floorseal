// Floorseal cart glue.
// Horizon's product form adds to the cart without a page load and announces it with Shopify's
// standard "cart lines update" event. This listens for that event and keeps the Floorseal
// header's basket button in step: the number inside the bag and the button's label.
// (The header markup and the [data-basket-button] / [data-basket-badge] hooks are in
// sections/fs-header.liquid.)
import { StandardEvents } from '@shopify/events';

/** @param {number} quantity */
function setBadge(quantity) {
  const button = document.querySelector('[data-basket-button]');
  const badge = button?.querySelector('[data-basket-badge]');

  if (!button || !(badge instanceof HTMLElement)) return;

  // 99 at most, so the number fits inside the bag
  badge.textContent = String(Math.min(quantity, 99));
  badge.hidden = quantity === 0;
  button.setAttribute(
    'aria-label',
    quantity ? `Basket, ${quantity} ${quantity === 1 ? 'item' : 'items'}` : 'Basket'
  );
}

async function refresh() {
  try {
    const response = await fetch(`${Theme.routes.cart_url}.js`, { headers: { Accept: 'application/json' } });
    const cart = await response.json();

    setBadge(Number(cart.item_count) || 0);
  } catch (error) {
    // The count is a convenience: if the cart can't be read, leave what is showing
    console.warn('[fs-cart] Could not read the cart', error);
  }
}

document.addEventListener(StandardEvents.cartLinesUpdate, (event) => {
  // The event is sent when the request starts; its promise settles once the cart has changed
  const pending = /** @type {{ promise?: Promise<unknown> }} */ (event).promise;

  if (pending && typeof pending.then === 'function') {
    pending.then(refresh, refresh);
  } else {
    refresh();
  }
});

// A page restored from the back/forward cache can show an out-of-date count
window.addEventListener('pageshow', (event) => {
  if (event.persisted) refresh();
});
