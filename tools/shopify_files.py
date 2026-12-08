#!/usr/bin/env python3
"""
Adds files to the Shopify store, from a public URL or from this machine, and waits until ready.

    from shopify_files import upload_from_url, stage, upload_local
    file_id = upload_from_url('https://example.com/data-sheet.pdf')
    source = stage('photo.jpg')             # for productCreate media (originalSource)
    file_id, url = upload_local('photo.jpg') # into Files; url is its CDN address

upload_from_url: Shopify fetches the URL itself; nothing is downloaded to this machine.
stage: sends a local file to Shopify's upload storage (a staged upload) and returns the address
to give as originalSource. The returned id is what a file_reference metafield stores.
"""

import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from shopify_admin import graphql

CREATE = '''
mutation($files: [FileCreateInput!]!) {
  fileCreate(files: $files) {
    files { id fileStatus }
    userErrors { field message }
  }
}'''

STAGE = '''
mutation($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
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


def stage(path, resource='IMAGE'):
    """Uploads a local file to Shopify's staged storage. Returns the resourceUrl to pass as
    originalSource (productCreate media, fileCreate). resource: IMAGE or FILE."""
    filename = os.path.basename(path)
    mime = mimetypes.guess_type(filename)[0] or 'application/octet-stream'
    with open(path, 'rb') as handle:
        body = handle.read()
    result = graphql(STAGE, {'input': [{
        'filename': filename, 'mimeType': mime, 'resource': resource,
        'httpMethod': 'POST', 'fileSize': str(len(body)),
    }]})['stagedUploadsCreate']
    if result['userErrors']:
        sys.exit('stagedUploadsCreate failed for %s: %s' % (filename, '; '.join(e['message'] for e in result['userErrors'])))
    target = result['stagedTargets'][0]

    # multipart/form-data: the target's parameters first, then the file
    boundary = uuid.uuid4().hex
    parts = []
    for parameter in target['parameters']:
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (boundary, parameter['name'], parameter['value'])).encode('utf-8'))
    parts.append(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                  % (boundary, filename, mime)).encode('utf-8'))
    parts.append(body)
    parts.append(('\r\n--%s--\r\n' % boundary).encode('utf-8'))
    request = urllib.request.Request(target['url'], data=b''.join(parts), method='POST',
                                     headers={'Content-Type': 'multipart/form-data; boundary=%s' % boundary})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            response.read()
    except urllib.error.HTTPError as error:
        sys.exit('Upload of %s failed: HTTP %s %s' % (filename, error.code, error.read()[:300].decode('utf-8', 'replace')))
    return target['resourceUrl']


def upload_local(path, content_type='IMAGE', alt=None, timeout=120):
    """Adds a local file to Files. Returns (file id, CDN url)."""
    source = stage(path, 'IMAGE' if content_type == 'IMAGE' else 'FILE')
    return _create_and_wait(source, content_type, alt, os.path.basename(path), timeout, label=path)


def upload_from_url(url, content_type='FILE', alt=None, filename=None, timeout=90):
    """content_type is FILE (PDFs and other documents) or IMAGE. Returns the file's id."""
    filename = filename or os.path.basename(urllib.parse.urlparse(url).path)
    return _create_and_wait(url, content_type, alt, filename, timeout, label=url)[0]


def _create_and_wait(source, content_type, alt, filename, timeout, label):
    file_input = {'originalSource': source, 'contentType': content_type, 'filename': filename}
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
            return file_id, node.get('url') or (node.get('image') or {}).get('url')
        if status == 'FAILED':
            errors = '; '.join(e['message'] for e in node.get('fileErrors') or [])
            sys.exit('Shopify could not process %s: %s' % (label, errors or 'no reason given'))
        time.sleep(2)
    sys.exit('Timed out waiting for Shopify to process %s' % label)
