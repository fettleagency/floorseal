/*
 * App form (sections/fs-app-form.liquid, the Upload a photo page): styles the Shopify Forms
 * block like the contact form (sections/fs-contact-form.liquid, _forms.scss).
 *
 * The app draws its form inside its own shadow DOM, which the theme's CSS can't reach, so this
 * adds one stylesheet to that shadow root once the app has made it. The fields are picked by
 * element and by the start of the app's class names (the part after the last _ changes when the
 * app is updated), never by the full class.
 *
 * What changes, to match the contact form:
 * - labels above their field, 8px apart, in Text/Muted capitals (Medium 12/16), in place of
 *   the app's labels inside the field;
 * - fields, the select and the textarea 56px tall (the textarea 120px), white with a 1px
 *   Neutral/Line border, 4px corners, 16px side padding, Body (16/24); navy border on focus;
 * - first and last name side by side from md, everything else full width, 24px apart;
 * - the button as .btn-yellow: navy capitals (Medium 14/20), 56px tall, navy with white text on
 *   hover; full width on mobile, as wide as its text from md;
 * - the form fills its column (the app caps it at 450px).
 * - the company address (the trade form only; Floorseal, 23 Dec 2026): the app gives no way to
 *   change the names of its lines or leave one out, so here "Address" reads "Address line 1",
 *   "Apartment, suite, etc" "Address line 2" and "City" "Town / City", and its phone number is
 *   hidden, as the form already asks for one. The app does not require that number;
 * - a line under the file field, when the section has one (data-upload-note);
 * - the trade form's document: only pictures and PDFs can be added (Floorseal, 23 Dec 2026: no
 *   zip, exe and so on). Shopify's own setting, on the company field "Business document", has
 *   only "Any file type" or "Media files only", which would refuse PDFs. This is a check in the
 *   browser, before the app sees the file; it does not replace the app's own checks.
 * The fields themselves (which, their names, the success message) are set in the Shopify Forms
 * app.
 */
(function () {
  'use strict';

  var NAVY = '#002856';
  var YELLOW = '#F3C300';
  var LINE = '#D9DBE0';
  var MUTED = '#6B7380';
  var DARK = '#373737';

  var css = [
    ':host {',
    '  --inline-container-max-width: 100%;',
    '  --container-max-w: 100%;',
    '  --app-embed-padding-x: 0;',
    '  --app-embed-padding-y: 0;',
    '  --forms-body-font: normal 400 16px Rubik, sans-serif;',
    '  --form-field-border: none;',
    '  --form-field-border-focused: none;',
    '  --form-field-border-radius: 4px;',
    '  --button-border-radius: 4px;',
    '}',

    // The app's wrappers shrink to their content on narrow screens: make them fill the column
    // (the outer one is a grid that centres a column only as wide as its content)
    '[class*="_container_"] { grid-template-columns: minmax(0, 1fr) !important; justify-content: stretch !important; }',
    '[class*="_container_"] > div, [class*="_inline_"], [class*="_formContainer_"] { box-sizing: border-box; width: 100% !important; }',

    // Layout: one column, first and last name side by side from md, 24px apart
    'form[data-testid="form"] { display: grid !important; grid-template-columns: minmax(0, 1fr); gap: 24px; }',
    'form[data-testid="form"] > * { grid-column: 1 / -1; margin: 0 !important; }',
    'form[data-testid="form"] > div:empty, form[data-testid="form"] > div:has(> shop-lead-capture:empty) { display: none; }',
    '@media (min-width: 768px) {',
    '  form[data-testid="form"] { grid-template-columns: repeat(2, minmax(0, 1fr)); }',
    '  form[data-testid="form"] > [class*="_formFieldContainer_"]:has(#first_name),',
    '  form[data-testid="form"] > [class*="_formFieldContainer_"]:has(#last_name) { grid-column: auto; }',
    '}',

    // A label above its field, 8px apart (the label comes after the field in the app's markup)
    '[class*="_formFieldContainer_"] { display: flex !important; flex-direction: column-reverse; gap: 8px; margin: 0 !important; }',
    '[class*="_selectContainer_"], [class*="_formFileInput_"]:not([class*="_formFileInputField_"]) { display: flex; flex-direction: column; gap: 8px; }',
    '[class*="_formInputFieldLabel_"], [class*="_selectContainer_"] > p, [class*="_formFileInput_"] > p {',
    '  position: static !important; inset: auto !important; top: auto !important; transform: none !important;',
    '  margin: 0 !important; padding: 0 !important; background: none !important; pointer-events: auto;',
    '  color: ' + MUTED + ' !important; font: 500 12px/16px Rubik, sans-serif !important; text-transform: uppercase; letter-spacing: normal;',
    '}',

    // The control box
    'input[class*="_formInputField_"], textarea, button[class*="_selectToggle_"] {',
    '  box-sizing: border-box; width: 100%; height: 56px !important; min-height: 56px; margin: 0 !important; padding: 0 16px !important;',
    '  border: 1px solid ' + LINE + ' !important; border-radius: 4px !important; box-shadow: none !important; outline: 0;',
    '  background-color: #FFF !important; color: ' + MUTED + ' !important; font: 400 16px/24px Rubik, sans-serif !important; text-align: left;',
    '}',
    'input[class*="_formInputField_"]:focus, textarea:focus, button[class*="_selectToggle_"]:focus, button[class*="_selectToggle_"][aria-expanded="true"] {',
    '  border-color: ' + NAVY + ' !important; outline: 0; box-shadow: none !important;',
    '}',
    'input[aria-invalid="true"], textarea[aria-invalid="true"] { border-color: var(--form-error-color) !important; }',
    'textarea { height: 120px !important; padding: 16px !important; resize: vertical; }',
    'button[class*="_selectToggle_"] { display: flex; align-items: center; justify-content: space-between; }',
    '[class*="_arrowDownIcon_"] { color: ' + NAVY + '; }',

    // The photo field: the same border and corners
    '[class*="_formFileInputField_"] { box-sizing: border-box; width: 100%; border-color: ' + LINE + ' !important; border-radius: 4px !important; }',
    '[class*="_formFileInputButton_"] { font: 500 14px/20px Rubik, sans-serif; text-transform: uppercase; color: ' + NAVY + '; }',

    // The company address's own phone number: hidden, the form has one already
    '[class*="_formPhoneInputContainer_"]:has([name="billing_address_phone"]), div:has(> div > [class*="_formPhoneInputContainer_"] [name="billing_address_phone"]) { display: none !important; }',

    // The consent checkbox and the privacy line: Body S
    '[class*="_checkboxField_"] [class*="_textBody_"] { color: ' + DARK + '; font: 400 14px/20px Rubik, sans-serif; }',
    'form[data-testid="form"] ~ p, form[data-testid="form"] p:not([class]) { color: ' + MUTED + ' !important; font: 400 14px/20px Rubik, sans-serif !important; }',

    // The button, as .btn-yellow
    'button[type="submit"] {',
    '  box-sizing: border-box; justify-self: stretch; width: 100%; height: 56px !important; min-height: 0; padding: 14px 24px !important;',
    '  display: inline-flex !important; align-items: center; justify-content: center;',
    '  border: 1px solid ' + YELLOW + ' !important; border-radius: 4px !important; box-shadow: none !important;',
    '  background-color: ' + YELLOW + ' !important; color: ' + NAVY + ' !important; filter: none !important;',
    '  font: 500 14px/20px Rubik, sans-serif !important; letter-spacing: normal; text-transform: uppercase;',
    '  transition: background-color .15s ease-in-out, border-color .15s ease-in-out, color .15s ease-in-out;',
    '}',
    'button[type="submit"]:hover, button[type="submit"]:focus-visible, button[type="submit"]:active {',
    '  border-color: ' + NAVY + ' !important; background-color: ' + NAVY + ' !important; color: #FFF !important;',
    '}',
    '@media (min-width: 768px) { button[type="submit"] { justify-self: start; width: auto; } }'
  ].join('\n');

  // The app's names for the address lines, and ours
  var ADDRESS_LABELS = {
    'Address': 'Address line 1',
    'Apartment, suite, etc': 'Address line 2',
    'City': 'Town / City'
  };

  function renameAddress(root) {
    root.querySelectorAll('label[for^="billing_address_"]').forEach(function (label) {
      var name = ADDRESS_LABELS[label.textContent.trim()];
      var text = label.firstChild;
      // Change the text the app made, not the element, so the app can still update it
      if (name && text && text.nodeType === Node.TEXT_NODE) text.data = name;
    });
  }

  // The line under the file field, from the section's setting
  function uploadNoteCss(host) {
    var section = host.closest('[data-upload-note]');
    if (!section) return '';
    return '\n[class*="_formFileInput_"]:not([class*="_formFileInputField_"])::after {' +
      ' content: ' + JSON.stringify(section.dataset.uploadNote) + ';' +
      ' color: ' + MUTED + '; font: 400 14px/20px Rubik, sans-serif; }' +
      '\n:host([data-file-refused]) [class*="_formFileInput_"]:not([class*="_formFileInputField_"])::after {' +
      ' content: ' + JSON.stringify(DOCUMENT_ERROR) + '; color: var(--form-error-color, #E02229); }';
  }

  // The trade form's document: pictures and PDFs only, whether picked or dropped
  var DOCUMENT_NAME = /\.(jpe?g|png|gif|webp|heic|heif|pdf)$/i;
  var DOCUMENT_ACCEPT = 'image/jpeg,image/png,image/gif,image/webp,image/heic,image/heif,application/pdf,.pdf';
  var DOCUMENT_ERROR = 'That file type isn’t accepted. Please upload a jpeg or pdf.';

  function limitDocument(host, root) {
    var section = host.closest('.page-form--trade');
    if (!section) return;

    var message = document.createElement('p');
    message.className = 'visually-hidden';
    message.setAttribute('role', 'alert');
    section.appendChild(message);

    function check(event) {
      var input = event.type === 'change' ? event.target : null;
      if (input && input.type !== 'file') return;
      var files = input ? input.files : event.dataTransfer && event.dataTransfer.files;
      if (!files || !files.length) return;
      var refused = Array.prototype.some.call(files, function (file) { return !DOCUMENT_NAME.test(file.name); });

      host.toggleAttribute('data-file-refused', refused);
      message.textContent = refused ? DOCUMENT_ERROR : '';
      if (refused) {
        // Caught on the way down, so the app never gets the file
        event.preventDefault();
        event.stopImmediatePropagation();
        if (input) input.value = '';
      }
    }

    root.addEventListener('change', check, true);
    root.addEventListener('drop', check, true);
  }

  function setAccept(host, root) {
    var input = host.closest('.page-form--trade') && root.querySelector('input[type="file"]');
    if (input && input.accept !== DOCUMENT_ACCEPT) input.accept = DOCUMENT_ACCEPT;
  }

  function style(host) {
    var root = host.shadowRoot;
    if (!root || root.__fsStyled) return !!(root && root.__fsStyled);
    root.__fsStyled = true;
    // The app draws the fields later, and again when the country changes
    renameAddress(root);
    setAccept(host, root);
    limitDocument(host, root);
    new MutationObserver(function () { renameAddress(root); setAccept(host, root); })
      .observe(root, { subtree: true, childList: true, characterData: true });
    var sheetCss = css + uploadNoteCss(host);
    try {
      var sheet = new CSSStyleSheet();
      sheet.replaceSync(sheetCss);
      root.adoptedStyleSheets = root.adoptedStyleSheets.concat(sheet);
    } catch (error) {
      var tag = document.createElement('style');
      tag.textContent = sheetCss;
      root.appendChild(tag);
    }
    return true;
  }

  function init() {
    var hosts = document.querySelectorAll('.page-form--app shopify-forms-embed');
    var pending = Array.prototype.filter.call(hosts, function (host) { return !style(host); });
    if (!document.querySelector('.page-form--app')) return;
    // The app adds its element and shadow root after the page loads: look again as it does
    if (pending.length || !hosts.length) {
      var tries = 0;
      var timer = setInterval(function () {
        tries += 1;
        var left = Array.prototype.filter.call(
          document.querySelectorAll('.page-form--app shopify-forms-embed'),
          function (host) { return !style(host); }
        );
        if ((!left.length && document.querySelector('.page-form--app shopify-forms-embed')) || tries > 100) {
          clearInterval(timer);
        }
      }, 100);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
