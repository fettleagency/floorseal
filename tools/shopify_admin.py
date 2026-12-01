#!/usr/bin/env python3
"""
Shopify Admin API helper for the Floorseal content scripts.

    python3 tools/shopify_admin.py        read-only connection test

Reads the store and credentials from .env in the repo root (git-ignored), never from the
command line, and never prints them. Either of these sets works:

    SHOPIFY_STORE=floorseal.myshopify.com
    SHOPIFY_CLIENT_ID=...            a Dev Dashboard app: exchanged for a short-lived token
    SHOPIFY_CLIENT_SECRET=...

    SHOPIFY_STORE=floorseal.myshopify.com
    SHOPIFY_ADMIN_TOKEN=shpat_...    a legacy custom app's Admin API access token

Other scripts import `graphql` from here. Standard library only.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API_VERSION = '2026-07'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_config = None
_token = None


def config():
    """The values from .env (and the environment, which wins), loaded once."""
    global _config
    if _config is None:
        values = {}
        path = os.path.join(ROOT, '.env')
        if os.path.exists(path):
            with open(path, encoding='utf-8') as handle:
                for line in handle:
                    line = line.strip()
                    if not line or line.startswith('#') or '=' not in line:
                        continue
                    name, value = line.split('=', 1)
                    values[name.strip()] = value.strip().strip('"').strip("'")
        for name in ('SHOPIFY_STORE', 'SHOPIFY_ADMIN_TOKEN', 'SHOPIFY_CLIENT_ID', 'SHOPIFY_CLIENT_SECRET'):
            if os.environ.get(name):
                values[name] = os.environ[name]
        if not values.get('SHOPIFY_STORE'):
            sys.exit('SHOPIFY_STORE is not set. Add it to .env in the repo root (%s).' % path)
        values['SHOPIFY_STORE'] = values['SHOPIFY_STORE'].replace('https://', '').strip('/')
        _config = values
    return _config


def _request(url, data, headers):
    request = urllib.request.Request(url, data=data, headers=headers, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as error:
        # Shopify's error bodies describe the problem and do not echo credentials
        detail = error.read().decode('utf-8', 'replace')[:400]
        sys.exit('Shopify returned HTTP %s for %s\n%s' % (error.code, url.split('?')[0], detail))
    except urllib.error.URLError as error:
        sys.exit('Could not reach %s: %s' % (url.split('?')[0], error.reason))


def token():
    """An Admin API access token: the one in .env, or one exchanged for the client credentials."""
    global _token
    if _token is None:
        values = config()
        if values.get('SHOPIFY_ADMIN_TOKEN'):
            _token = values['SHOPIFY_ADMIN_TOKEN']
        elif values.get('SHOPIFY_CLIENT_ID') and values.get('SHOPIFY_CLIENT_SECRET'):
            body = urllib.parse.urlencode({
                'grant_type': 'client_credentials',
                'client_id': values['SHOPIFY_CLIENT_ID'],
                'client_secret': values['SHOPIFY_CLIENT_SECRET'],
            }).encode('utf-8')
            result = _request(
                'https://%s/admin/oauth/access_token' % values['SHOPIFY_STORE'],
                body,
                {'Content-Type': 'application/x-www-form-urlencoded', 'Accept': 'application/json'},
            )
            _token = result.get('access_token')
            if not _token:
                sys.exit('Shopify did not return an access token. Is the app installed on the store?')
        else:
            sys.exit('No credentials found. Add SHOPIFY_ADMIN_TOKEN, or SHOPIFY_CLIENT_ID and '
                     'SHOPIFY_CLIENT_SECRET, to .env in the repo root.')
    return _token


def graphql(query, variables=None):
    """Runs an Admin GraphQL query or mutation and returns its data. Stops on any error."""
    result = _request(
        'https://%s/admin/api/%s/graphql.json' % (config()['SHOPIFY_STORE'], API_VERSION),
        json.dumps({'query': query, 'variables': variables or {}}).encode('utf-8'),
        {'Content-Type': 'application/json', 'Accept': 'application/json', 'X-Shopify-Access-Token': token()},
    )
    if result.get('errors'):
        sys.exit('GraphQL error: ' + json.dumps(result['errors'], indent=2)[:1200])
    return result['data']


def main():
    data = graphql('''
        {
          shop { name myshopifyDomain plan { displayName } }
          currentAppInstallation { app { title } accessScopes { handle } }
          productsCount { count }
        }
    ''')
    installation = data['currentAppInstallation']
    print('Connected to: %s (%s), plan: %s' % (
        data['shop']['name'], data['shop']['myshopifyDomain'], data['shop']['plan']['displayName']))
    print('App: %s' % installation['app']['title'])
    print('Scopes granted: %s' % ', '.join(sorted(scope['handle'] for scope in installation['accessScopes'])))
    print('Products in the store: %s' % data['productsCount']['count'])
    print('Read-only test: nothing was created or changed.')


if __name__ == '__main__':
    main()
