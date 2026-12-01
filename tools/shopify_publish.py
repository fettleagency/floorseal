#!/usr/bin/env python3
"""
Publishes products and collections to the Online Store sales channel.

    from shopify_publish import publish
    publish([product_or_collection_id, ...])

    python3 tools/shopify_publish.py collections   publish every collection not yet published
    python3 tools/shopify_publish.py products      publish every product not yet published

Things created through the API are not on the storefront until they are published.
"""

import sys

from shopify_admin import graphql

_publication = None


def online_store():
    """The id of the Online Store publication."""
    global _publication
    if _publication is None:
        nodes = graphql('{ publications(first: 20) { nodes { id name } } }')['publications']['nodes']
        match = [n for n in nodes if n['name'] == 'Online Store']
        if not match:
            sys.exit('No "Online Store" sales channel found. Channels: %s' % ', '.join(n['name'] for n in nodes))
        _publication = match[0]['id']
    return _publication


def publish(ids):
    """Publishes each id to the Online Store. Returns how many were published."""
    done = 0
    for resource_id in ids:
        result = graphql('''
            mutation($id: ID!, $input: [PublicationInput!]!) {
              publishablePublish(id: $id, input: $input) { userErrors { field message } }
            }''', {'id': resource_id, 'input': [{'publicationId': online_store()}]})['publishablePublish']
        if result['userErrors']:
            print('  could not publish %s: %s' % (resource_id, '; '.join(e['message'] for e in result['userErrors'])))
        else:
            done += 1
    return done


def unpublished(kind):
    """(id, title) of every collection or product that is not on the Online Store."""
    found, cursor = [], None
    while True:
        data = graphql('''
            query($cursor: String, $publication: ID!) {
              %s(first: 100, after: $cursor) {
                nodes { id title publishedOnPublication(publicationId: $publication) }
                pageInfo { hasNextPage endCursor }
              }
            }''' % kind, {'cursor': cursor, 'publication': online_store()})[kind]
        found += [(n['id'], n['title']) for n in data['nodes'] if not n['publishedOnPublication']]
        if not data['pageInfo']['hasNextPage']:
            return found
        cursor = data['pageInfo']['endCursor']


if __name__ == '__main__':
    kind = sys.argv[1] if len(sys.argv) > 1 else ''
    if kind not in ('collections', 'products'):
        sys.exit('Say what to publish: collections or products')
    todo = unpublished(kind)
    print('%d %s not yet on the Online Store' % (len(todo), kind))
    print('published %d' % publish([resource_id for resource_id, _ in todo]))
