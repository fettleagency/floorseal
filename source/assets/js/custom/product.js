// Product page: gallery, size choice and quantity.
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        // 1. Gallery: a Splide slider of the images, fading from one to the next. On mobile it
        //    is swiped and has dots; from md the thumbnails pick the image and show which one is
        //    on, and arrows over the image step through them, going round at each end. The arrows
        //    are in the markup (only when there is more than one image) and shown from md.
        document.querySelectorAll('.product-gallery').forEach(function (gallery) {
            var thumbs = gallery.querySelectorAll('.product-gallery__thumb');
            var slider = new Splide(gallery.querySelector('.splide'), {
                type: 'fade',
                speed: 200, // the fade takes 0.2s
                rewind: true,
                arrows: !!gallery.querySelector('.splide__arrows'),
                pagination: true,
                i18n: {
                    prev: 'Previous image',
                    next: 'Next image',
                    first: 'Go to the first image',
                    last: 'Go to the last image'
                }
            });

            slider.on('mounted move', function () {
                thumbs.forEach(function (thumb, index) {
                    var active = index === slider.index;

                    thumb.classList.toggle('is-active', active);
                    thumb.setAttribute('aria-current', active ? 'true' : 'false');
                });
            });

            thumbs.forEach(function (thumb, index) {
                thumb.addEventListener('click', function () {
                    slider.go(index);
                });
            });

            slider.mount();

            // The gallery follows the chosen size (Shopify theme only). Its first place holds
            // one size image: the chosen size's own, or the product's first image when that
            // size has none. The other sizes' images are not in the gallery; each waits in a
            // <template> (image and thumbnail, by media id). The size picker keeps the chosen
            // variant as JSON in a <script> and redraws itself when a size is picked; when the
            // variant changes, the first slide and thumbnail are swapped and shown.
            var section = gallery.closest('.product-buy') || document;
            var picker = section.querySelector('variant-picker');
            var lead = gallery.querySelector('[data-gallery-lead]');
            var leadThumb = gallery.querySelector('[data-gallery-lead-thumb]');

            if (!picker || !lead) {
                return;
            }

            var readVariant = function () {
                var data = picker.querySelector('script[type="application/json"]');
                var text = data ? data.textContent.trim() : '';

                // Only a whole JSON object is read (nothing, while the picker is being redrawn)
                return /^\{[\s\S]*\}$/.test(text) ? JSON.parse(text) : null;
            };
            var showVariantImage = function (variant) {
                var media = variant.featured_media || variant.featured_image;
                var id = String(media ? media.id : gallery.dataset.fallbackMediaId);
                var image = gallery.querySelector('template[data-gallery-image="' + id + '"]');
                var thumb = gallery.querySelector('template[data-gallery-thumb="' + id + '"]');

                if (image && lead.dataset.mediaId !== id) {
                    lead.replaceChildren(image.content.cloneNode(true));
                    lead.dataset.mediaId = id;

                    if (leadThumb && thumb) {
                        leadThumb.replaceChildren(thumb.content.cloneNode(true));
                    }
                }

                slider.go(0);
            };
            var current = readVariant();
            var currentId = current ? current.id : null;

            new MutationObserver(function () {
                var variant = readVariant();

                if (variant && variant.id !== currentId) {
                    currentId = variant.id;
                    showVariantImage(variant);
                }
            }).observe(picker, { subtree: true, childList: true, characterData: true });
        });

        // 2. Quantity: the minus and plus buttons step the number, never below its minimum.
        //    Handled from the document, so it also works for quantity boxes added to the page
        //    later (the basket drawer's rows are redrawn each time the basket changes).
        document.addEventListener('click', function (event) {
            var button = event.target.closest('.quantity-selector button');

            if (!button) {
                return;
            }

            var input = button.closest('.quantity-selector').querySelector('input');
            var min = Number(input.min) || 1;
            var value = (Number(input.value) || min) + (button.name === 'plus' ? 1 : -1);

            input.value = Math.max(min, value);
            input.dispatchEvent(new Event('change', { bubbles: true }));
        });

        // 3. Size: the price under the options follows the chosen size.
        //    (In Shopify the theme does this from the variant data.)
        document.querySelectorAll('.product-form').forEach(function (form) {
            var amount = form.querySelector('.product-form__amount');

            form.querySelectorAll('.size-option__input').forEach(function (input) {
                input.addEventListener('change', function () {
                    // Static pages only: in the theme the sizes carry no data-price and
                    // Shopify's variant script updates the amount.
                    if (input.dataset.price) {
                        amount.textContent = input.dataset.price;
                    }
                });
            });
        });

        // 4. Before and after slider: the range input laid over the photos moves the divider.
        document.querySelectorAll('[data-compare]').forEach(function (compare) {
            var range = compare.querySelector('.compare__range');
            var update = function () {
                compare.style.setProperty('--compare-position', range.value + '%');
            };

            range.addEventListener('input', update);
            update();
        });
    });
}());
