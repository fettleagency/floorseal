#!/usr/bin/env python3
"""
Creates the store pages the theme needs, and points each at its template.

    python3 tools/setup_pages.py            create any that are missing
    python3 tools/setup_pages.py --dry-run  list what would be done, change nothing

- Help & advice (/pages/help-advice, template "help-advice"). Its sections and their content
  live in the theme template (templates/page.help-advice.json), so the page is just a title.
- Request a safety data sheet (/pages/request-sds, template "request-sds"). The page's
  content is the intro under the title.
- Delivery information (/pages/delivery, the default page template). Its content is the
  delivery page from the static build (source/assets/static/page.html), which is the current
  site's copy: a first real text page, and the one the default template was checked against.
- Technical Datasheets (/pages/technical-information, template "technical-information"). The
  footer and the Help & advice menu have linked to this address since the menus were set up.
  The list of data sheets comes from the products (sections/fs-data-sheets.liquid); the
  page's content is only the intro under the title, which starts as the line on the Help &
  advice card.

Safe to run again: a page that exists is left alone (its content is never overwritten),
apart from being switched to its template if it is on another one.
"""

import os
import re
import sys

from shopify_admin import ROOT, graphql

STATIC_PAGE = os.path.join(ROOT, 'source', 'assets', 'static', 'page.html')

SDS_INTRO = ('<p>Safety Data Sheets (SDS) are available to customers who have purchased the product. To request a '
             'copy, please provide the product name and your order number, and we’ll email the SDS to you as a '
             'PDF.</p>')

TDS_INTRO = '<p>Technical data sheets for every product. Safety data sheets on request.</p>'


def static_page_body():
    """The text of the static default page: what is inside its .rte."""
    with open(STATIC_PAGE, encoding='utf-8') as handle:
        html = handle.read()
    start = html.index('>', html.index('<div class="rte"')) + 1
    body = html[start:html.index('</section>', start)]
    body = body[:body.rindex('</div>', 0, body.rindex('</div>', 0, body.rindex('</div>', 0, body.rindex('</div>'))))]
    return re.sub(r'\n\s+', '\n', body).strip()


# title, handle, template (None is the default page template), content
PAGES = [
    ('Help & advice', 'help-advice', 'help-advice', ''),
    ('Request a safety data sheet', 'request-sds', 'request-sds', SDS_INTRO),
    ('Delivery information', 'delivery', None, static_page_body),
    ('Technical Datasheets', 'technical-information', 'technical-information', TDS_INTRO),
]

FIND = 'query($query: String!) { pages(first: 5, query: $query) { nodes { id handle templateSuffix } } }'
CREATE = '''
mutation($page: PageCreateInput!) {
  pageCreate(page: $page) { page { id handle } userErrors { field message } }
}'''
UPDATE = '''
mutation($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) { page { id } userErrors { field message } }
}'''


def main():
    dry_run = '--dry-run' in sys.argv

    for title, handle, template, body in PAGES:
        nodes = graphql(FIND, {'query': 'handle:%s' % handle})['pages']['nodes']
        page = next((node for node in nodes if node['handle'] == handle), None)

        if page and (page['templateSuffix'] or None) == template:
            print('  exists    %-28s /pages/%s' % (title, handle))
        elif page:
            if dry_run:
                print('  would set %-28s template "%s"' % (title, template))
                continue
            errors = graphql(UPDATE, {'id': page['id'], 'page': {'templateSuffix': template}})['pageUpdate']['userErrors']
            print('  %-9s %-28s template "%s"' % ('FAILED' if errors else 'set', title, template))
        elif dry_run:
            print('  would add %-28s /pages/%s (template "%s")' % (title, handle, template or 'default'))
        else:
            values = {'title': title, 'handle': handle, 'isPublished': True,
                      'body': body() if callable(body) else body}
            if template:
                values['templateSuffix'] = template
            result = graphql(CREATE, {'page': values})['pageCreate']
            if result['userErrors']:
                print('  FAILED    %-28s %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
            else:
                print('  added     %-28s /pages/%s' % (title, result['page']['handle']))


if __name__ == '__main__':
    main()
