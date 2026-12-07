// Sliders (Splide). Each slider's slides are sized by Bootstrap grid classes in the markup,
// so Splide runs with autoWidth and only handles the movement.
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        var canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

        var sliders = [
            {
                // Guides: dragged by hand. (The cards' navy panels are kept the same height
                // by guide-cards.js.)
                selector: '.splide.guides-slider',
                options: {
                    autoWidth: true,
                    pagination: false,
                    arrows: false
                }
            },
            {
                // Products ("Shop the range" on the home page): product cards, dragged by hand
                // like the guides. Each tab has its own slider. A slider in a tab that is not
                // showing can't measure itself, so it is measured again when its tab opens.
                selector: '.splide.products-slider',
                options: {
                    autoWidth: true,
                    pagination: false,
                    arrows: false
                },
                ready: function (el, splide) {
                    var pane = el.closest('.tab-pane');

                    if (!pane) {
                        return;
                    }

                    document.addEventListener('shown.bs.tab', function (event) {
                        if (event.target.getAttribute('data-bs-target') === '#' + pane.id) {
                            splide.refresh();
                        }
                    });
                }
            },
            {
                // Surfaces ("Suitable for" on the product page, "Shop by surface" on the home
                // page): a ticker tape. The strip loops and scrolls slowly to the left on its own
                // (Splide's AutoScroll extension). It can be dragged and carries on when let go.
                // With reduced motion switched on it stays still until dragged.
                //
                // It does not pause on hover unless the slider has data-pause-on-hover, which
                // the home page sets because its tiles are links. Even then it only pauses for
                // a pointer that can really hover (a mouse): on a touch screen a tap counts as
                // hovering and nothing ends it, which left the strip stopped.
                //
                // Keyboard: Splide takes the links in slides that are off screen out of the tab
                // order, and that includes the copies of the slides it makes to loop. So the
                // tiles that can be tabbed to are the ones on screen, in the order they appear,
                // and the strip stops while one has focus (pauseOnFocus).
                selector: '.splide.surfaces-slider',
                extensions: true,
                options: function (el) {
                    return {
                        type: 'loop',
                        drag: 'free',
                        autoWidth: true,
                        pagination: false,
                        arrows: false,
                        autoScroll: {
                            speed: 0.5, // pixels per frame, about 30px a second
                            autoStart: !reducedMotion,
                            pauseOnHover: el.hasAttribute('data-pause-on-hover') && canHover,
                            pauseOnFocus: true
                        }
                    };
                }
            }
        ];

        sliders.forEach(function (slider) {
            document.querySelectorAll(slider.selector).forEach(function (el) {
                var options = typeof slider.options === 'function' ? slider.options(el) : slider.options;
                var splide = new Splide(el, options);

                if (slider.extensions) {
                    splide.mount(window.splide.Extensions);
                } else {
                    splide.mount();
                }

                if (slider.ready) {
                    slider.ready(el, splide);
                }
            });
        });
    });
}());
