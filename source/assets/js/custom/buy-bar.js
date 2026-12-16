// Product page: the sticky basket bar on mobile (sections/fs-product-buy.liquid, "Sticky basket bar").
// It shows once the main Add to basket button has scrolled up out of view, and hides again
// when that button is back on screen or the page is wide enough (lg) not to need it.
// It has no form of its own: it copies the price, the chosen size and the button's text and
// state from the purchase panel whenever Horizon swaps them for a new size, and its button
// presses the main one. Its size dropdown (a product with more than one size) picks the same
// size in the panel, so the price, photo, stock and button follow as if it was chosen there.
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('[data-buy-bar]').forEach(function (bar) {
            var section = bar.closest('.product-buy');
            var amount = bar.querySelector('[data-buy-bar-amount]');
            var size = bar.querySelector('[data-buy-bar-size]');
            var add = bar.querySelector('[data-buy-bar-add]');
            var select = bar.querySelector('[data-buy-bar-select]');

            if (!section || !add) {
                return;
            }

            function mainButton() {
                return section.querySelector('.product-form__add');
            }

            // 1. Copy what the panel shows. Horizon replaces the price and the button when a
            //    size is chosen, so read them fresh each time.
            function sync() {
                var price = section.querySelector('.product-form__amount');
                var checked = section.querySelector('.size-option__input:checked');
                var button = mainButton();

                if (price && amount) {
                    setText(amount, price.textContent.trim());
                }

                if (checked && size) {
                    setText(size, checked.value);
                }

                if (checked && select && select.value !== checked.value) {
                    select.value = checked.value;
                }

                if (button) {
                    setText(add, button.textContent.trim());
                    add.disabled = button.disabled;
                }
            }

            // Only write when the text has changed
            function setText(element, text) {
                if (element.textContent !== text) {
                    element.textContent = text;
                }
            }

            new MutationObserver(sync).observe(section.querySelector('.product-info') || section, {
                subtree: true,
                childList: true,
                characterData: true,
                attributes: true,
                attributeFilter: ['disabled', 'checked']
            });
            section.addEventListener('change', sync);

            // 2. Press the main button, which adds the chosen size and quantity to the basket.
            add.addEventListener('click', function () {
                var button = mainButton();

                if (button && !button.disabled) {
                    button.click();
                }
            });

            // 3. A size chosen in the bar: click the same size in the panel. A click on a radio
            //    sends the change event Horizon's <variant-picker> listens for.
            if (select) {
                select.addEventListener('change', function () {
                    var options = section.querySelectorAll('.size-option__input');
                    var wanted = Array.prototype.filter.call(options, function (option) {
                        return option.value === select.value;
                    })[0];

                    if (wanted && !wanted.checked) {
                        wanted.click();
                    } else {
                        sync();
                    }
                });
            }

            // 4. Show the bar only while the main button is above the top of the window.
            var watched = null;
            var observer = new IntersectionObserver(function (entries) {
                entries.forEach(function (entry) {
                    bar.hidden = entry.isIntersecting || entry.boundingClientRect.top > 0;
                    document.body.classList.toggle('has-buy-bar', !bar.hidden);
                });
            });

            function watch() {
                var button = mainButton();

                if (button && button !== watched) {
                    if (watched) {
                        observer.unobserve(watched);
                    }
                    observer.observe(button);
                    watched = button;
                }
            }

            watch();
            new MutationObserver(watch).observe(section, { subtree: true, childList: true });
            sync();
        });
    });
})();
