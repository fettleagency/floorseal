#!/usr/bin/env python3
"""
Creates the store pages the theme has its own templates for, and points each at its template.

    python3 tools/setup_pages.py            create any that are missing
    python3 tools/setup_pages.py --dry-run  list what would be done, change nothing

So far: Help & advice (/pages/help-advice, template "help-advice"). The page's sections and
their content live in the theme template (templates/page.help-advice.json), so the page
itself is just a title.

Safe to run again: a page that exists is left alone, apart from being switched to its
template if it is on another one.
"""

import sys

from shopify_admin import graphql

# title, handle, template
PAGES = [
    ('Help & advice', 'help-advice', 'help-advice'),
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

    for title, handle, template in PAGES:
        nodes = graphql(FIND, {'query': 'handle:%s' % handle})['pages']['nodes']
        page = next((node for node in nodes if node['handle'] == handle), None)

        if page and page['templateSuffix'] == template:
            print('  exists    %-16s /pages/%s' % (title, handle))
        elif page:
            if dry_run:
                print('  would set %-16s template "%s"' % (title, template))
                continue
            errors = graphql(UPDATE, {'id': page['id'], 'page': {'templateSuffix': template}})['pageUpdate']['userErrors']
            print('  %-9s %-16s template "%s"' % ('FAILED' if errors else 'set', title, template))
        elif dry_run:
            print('  would add %-16s /pages/%s (template "%s")' % (title, handle, template))
        else:
            result = graphql(CREATE, {'page': {'title': title, 'handle': handle, 'templateSuffix': template,
                                                'isPublished': True}})['pageCreate']
            if result['userErrors']:
                print('  FAILED    %-16s %s' % (title, '; '.join(e['message'] for e in result['userErrors'])))
            else:
                print('  added     %-16s /pages/%s' % (title, result['page']['handle']))


if __name__ == '__main__':
    main()
