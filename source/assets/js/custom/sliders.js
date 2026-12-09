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
                //
                // Only when the tiles are wider than the row. A product ticked for fewer
                // surfaces than fit across (four from md, three from sm, two on mobile) shows
                // them once, as a still row centred under the heading (_product.scss): looping would fill the row with
                // copies of the same tile. Checked again when the window is resized.
                selector: '.splide.surfaces-slider',
                extensions: true,
                still: function (el) {
                    var list = el.querySelector('.splide__list');
                    var slides = el.querySelectorAll('.splide__slide:not(.splide__slide--clone)');

                    if (!list || !slides.length) {
                        return true;
                    }

                    return slides.length * slides[0].getBoundingClientRect().width
                        <= list.getBoundingClientRect().width + 1;
                },
                stillOptions: {
                    type: 'slide',
                    drag: false,
                    autoWidth: true,
                    pagination: false,
                    arrows: false
                },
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
                var splide;
                var isStill;

                function mount() {
                    isStill = slider.still ? slider.still(el) : false;

                    var options = isStill
                        ? slider.stillOptions
                        : (typeof slider.options === 'function' ? slider.options(el) : slider.options);

                    splide = new Splide(el, options);

                    if (slider.extensions && !isStill) {
                        splide.mount(window.splide.Extensions);
                    } else {
                        splide.mount();
                    }

                    el.classList.toggle('is-still', isStill);
                }

                mount();

                if (slider.ready) {
                    slider.ready(el, splide);
                }

                // A slider that can be still is mounted again only when a resize changes whether
                // its tiles fit (the check leaves out Splide's copies of the slides)
                if (slider.still) {
                    var timer;

                    window.addEventListener('resize', function () {
                        clearTimeout(timer);
                        timer = setTimeout(function () {
                            if (slider.still(el) !== isStill) {
                                splide.destroy(true);
                                mount();
                            }
                        }, 200);
                    });
                }
            });
        });
    });
}());
