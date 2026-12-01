#!/usr/bin/env python3
"""
Adds a file to the Shopify store's Files from a public URL, and waits until it is ready.

    from shopify_files import upload_from_url
    file_id = upload_from_url('https://example.com/data-sheet.pdf')

Shopify fetches the URL itself; nothing is downloaded to this machine. The returned id is what
a file_reference metafield stores (e.g. custom.technical_data_sheet).
"""

import os
import sys
import time
import urllib.parse

from shopify_admin import graphql

CREATE = '''
mutation($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files { id fileStatus }
    userErrors { field message }
  }
}'''

STATUS = '''
query($id: ID!) {
  node(id: $id) {
    ... on GenericFile { fileStatus url fileErrors { message } }
    ... on MediaImage { fileStatus image { url } fileErrors { message } }
  }
}'''


def upload_from_url(url, content_type='FILE', alt=None, filename=None, timeout=90):
    """content_type is FILE (PDFs and other documents) or IMAGE. Returns the file's id."""
    file_input = {
        'originalSource': url,
        'contentType': content_type,
        'filename': filename or os.path.basename(urllib.parse.urlparse(url).path),
    }
    if alt:
        file_input['alt'] = alt
    result = graphql(CREATE, {'files': [file_input]})['fileCreate']
    if result['userErrors']:
        sys.exit('fileCreate failed: %s' % '; '.join(e['message'] for e in result['userErrors']))
    file_id = result['files'][0]['id']

    deadline = time.time() + timeout
    while time.time() < deadline:
        node = graphql(STATUS, {'id': file_id})['node'] or {}
        status = node.get('fileStatus')
        if status == 'READY':
            return file_id
        if status == 'FAILED':
            errors = '; '.join(e['message'] for e in node.get('fileErrors') or [])
            sys.exit('Shopify could not fetch %s: %s' % (url, errors or 'no reason given'))
        time.sleep(2)
    sys.exit('Timed out waiting for Shopify to process %s' % url)
