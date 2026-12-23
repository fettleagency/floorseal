// Product page: the price above Add to basket is the total for the quantity chosen
// (sections/fs-product-buy.liquid, "Total"). Shopify prints the price of one; each amount carries
// that price in pence (data-unit-price) and the VAT sum to do on it (data-times, data-over).
// The sticky basket bar copies the amount (buy-bar.js), so it shows the total too.
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('.product-buy').forEach(function (section) {
            var price = section.querySelector('product-price');
            var input = section.querySelector('.quantity-selector input');

            if (!price || !input) {
                return;
            }

            function update() {
                var quantity = Math.max(1, Math.floor(Number(input.value)) || 1);

                price.querySelectorAll('[data-unit-price]').forEach(function (amount) {
                    var data = amount.dataset;
                    var pence = Math.round(data.unitPrice * quantity * data.times / data.over);
                    var text = new Intl.NumberFormat('en-GB', {
                        style: 'currency',
                        currency: data.currency
                    }).format(pence / 100);

                    // Only write when the text has changed, or the observer below would loop
                    if (amount.textContent !== text) {
                        amount.textContent = text;
                    }
                });
            }

            // Typing sends "input"; the minus and plus buttons send "change" (product.js)
            input.addEventListener('input', update);
            input.addEventListener('change', update);

            // Choosing a size swaps in that size's price for one: work the total out again
            new MutationObserver(update).observe(price, { subtree: true, childList: true });

            // The browser can bring back an earlier quantity when returning to the page
            window.addEventListener('pageshow', update);
            update();
        });
    });
}());
