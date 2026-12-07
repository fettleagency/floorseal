// Hero video (the home page). A video marked data-autoplay plays behind the hero's text:
// muted, looping and inline (those are attributes in the markup). It is started here rather
// than with the autoplay attribute so that it can be left on its poster image when the
// visitor has reduced motion switched on, and it stops while it is scrolled out of view.
// Without JavaScript the poster shows.
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

        document.querySelectorAll('video[data-autoplay]').forEach(function (video) {
            var inView = true;

            function update() {
                if (inView && !reducedMotion.matches) {
                    var playing = video.play();

                    // A browser that refuses to autoplay leaves the poster showing
                    if (playing && playing.catch) {
                        playing.catch(function () {});
                    }
                } else {
                    video.pause();
                }
            }

            video.muted = true;

            if ('IntersectionObserver' in window) {
                new IntersectionObserver(function (entries) {
                    inView = entries[entries.length - 1].isIntersecting;
                    update();
                }).observe(video);
            } else {
                update();
            }

            if (reducedMotion.addEventListener) {
                reducedMotion.addEventListener('change', update);
            }
        });
    });
}());
