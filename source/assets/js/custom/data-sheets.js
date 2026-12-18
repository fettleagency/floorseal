// Technical data sheets: the field in the page hero filters the list of products as you type.
// A row stays when every word typed starts a word of its product name, in any order ("roof"
// finds Roof Sealer but not Waterproofer). With nothing left, the "no matches" line under
// the list is shown. Nothing is sent anywhere: the form
// has no action, and pressing Enter only applies the filter.
// Markup hooks: [data-sheet-filter] on the form, [data-sheet-list] on the list,
// [data-sheet-name] on each name and [data-sheet-empty] on the "no matches" line.
(function () {
    'use strict';

    document.addEventListener('DOMContentLoaded', function () {
        var form = document.querySelector('[data-sheet-filter]');
        var list = document.querySelector('[data-sheet-list]');

        if (!form || !list) {
            return;
        }

        var input = form.querySelector('input');
        var empty = document.querySelector('[data-sheet-empty]');
        // Lower-case words, with punctuation dropped ("Tile & Grout" is tile, grout)
        function split(text) {
            return text.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
        }

        var rows = Array.prototype.map.call(list.children, function (row) {
            var name = row.querySelector('[data-sheet-name]');

            return { row: row, words: split(name ? name.textContent : row.textContent) };
        });

        function filter() {
            var typed = split(input.value);
            var shown = 0;

            rows.forEach(function (item) {
                var match = typed.every(function (word) {
                    return item.words.some(function (nameWord) {
                        return nameWord.indexOf(word) === 0;
                    });
                });

                item.row.hidden = !match;
                shown += match ? 1 : 0;
            });

            if (empty) {
                empty.hidden = shown > 0;
            }
        }

        input.addEventListener('input', filter);
        form.addEventListener('submit', function (event) {
            event.preventDefault();
            filter();
        });

        // A browser can restore what was typed when the page is reloaded
        filter();
    });
})();
