#!/usr/bin/env python3
"""
Turns WordPress HTML into the JSON that Shopify rich text fields store.

    from richtext import from_html, heading, document

Shopify rich text holds a small set of blocks: paragraphs, headings and lists, with bold,
italic and links inside them. Anything else in the source (spans, divs, inline styles,
classes) is dropped and its text kept. WordPress stores paragraphs as blank lines rather than
<p> tags, so text separated by a blank line becomes separate paragraphs here too.

Lists inside lists are flattened into one list: Shopify rich text has no nesting.
"""

import json
import re
from html.parser import HTMLParser

HEADINGS = {'h1': 1, 'h2': 2, 'h3': 3, 'h4': 4, 'h5': 5, 'h6': 6}
BLOCK_BREAKS = {'p', 'div', 'section', 'blockquote', 'table', 'tr'}


def text(value, bold=False, italic=False):
    node = {'type': 'text', 'value': value}
    if bold:
        node['bold'] = True
    if italic:
        node['italic'] = True
    return node


def heading(value, level=3):
    return {'type': 'heading', 'level': level, 'children': [text(value)]}


def document(blocks):
    """The JSON string to store in a rich_text_field metafield."""
    return json.dumps({'type': 'root', 'children': blocks}, ensure_ascii=False)


class _Converter(HTMLParser):
    def __init__(self, heading_shift, min_level, line_breaks=False):
        super().__init__(convert_charrefs=True)
        self.line_breaks = line_breaks
        self.blocks = []
        self.inline = []          # the inline nodes of the block being built
        self.block = None         # None (a paragraph), ('heading', level) or 'list-item'
        self.lists = []           # open lists, innermost last
        self.bold = 0
        self.italic = 0
        self.link = None
        self.heading_shift = heading_shift
        self.min_level = min_level

    # ----- inline -----
    def target(self):
        return self.link['children'] if self.link is not None else self.inline

    def add_text(self, value):
        value = re.sub(r'[ \t\r\f\v ]+', ' ', value)
        if not value:
            return
        nodes = self.target()
        last = nodes[-1] if nodes else None
        same = (last and last['type'] == 'text'
                and bool(last.get('bold')) == bool(self.bold) and bool(last.get('italic')) == bool(self.italic))
        if same:
            last['value'] += value
        else:
            nodes.append(text(value, bool(self.bold), bool(self.italic)))

    # ----- blocks -----
    def flush(self):
        nodes = _trim(self.inline)
        self.inline = []
        kind, self.block = self.block, None
        if not nodes:
            return
        if kind == 'list-item' and self.lists:
            self.lists[-1]['children'].append({'type': 'list-item', 'children': nodes})
        elif isinstance(kind, tuple):
            self.blocks.append({'type': 'heading', 'level': kind[1], 'children': nodes})
        else:
            self.blocks.append({'type': 'paragraph', 'children': nodes})

    def handle_starttag(self, tag, attrs):
        if tag in HEADINGS:
            self.flush()
            level = max(self.min_level, min(6, HEADINGS[tag] + self.heading_shift))
            self.block = ('heading', level)
        elif tag in ('ul', 'ol'):
            self.flush()
            if not self.lists:
                self.lists.append({'type': 'list', 'listType': 'ordered' if tag == 'ol' else 'unordered', 'children': []})
            else:
                self.lists.append(self.lists[-1])   # nested: keep adding to the outer list
        elif tag == 'li':
            self.flush()
            self.block = 'list-item'
        elif tag in BLOCK_BREAKS:
            self.flush()
        elif tag == 'br':
            self.add_text('\n')
        elif tag in ('strong', 'b'):
            self.bold += 1
        elif tag in ('em', 'i'):
            self.italic += 1
        elif tag == 'a':
            href = dict(attrs).get('href')
            if href and self.link is None:
                self.link = {'type': 'link', 'url': href, 'children': []}

    def handle_endtag(self, tag):
        if tag in HEADINGS or tag == 'li' or tag in BLOCK_BREAKS:
            self.flush()
        elif tag in ('ul', 'ol'):
            self.flush()
            if self.lists:
                finished = self.lists.pop()
                if not self.lists and finished['children']:
                    self.blocks.append(finished)
        elif tag in ('strong', 'b'):
            self.bold = max(0, self.bold - 1)
        elif tag in ('em', 'i'):
            self.italic = max(0, self.italic - 1)
        elif tag == 'a' and self.link is not None:
            link, self.link = self.link, None
            link['children'] = _trim(link['children'], edges=False)
            if link['children']:
                self.inline.append(link)

    def handle_data(self, data):
        # A blank line is a paragraph break, unless we are inside a heading or list item
        # With line_breaks, a single line break starts a new paragraph too, as WordPress shows
        # it on a line of its own (outside a link, which can't be split)
        in_paragraph = self.block is None and not self.lists
        breaks = r'\n' if self.line_breaks and self.link is None else r'\n\s*\n'
        parts = re.split(breaks, data) if in_paragraph else [data]
        for index, part in enumerate(parts):
            if index:
                self.flush()
            self.add_text(part.replace('\n', ' '))


def _trim(nodes, edges=True):
    """Drops empty text nodes and, for a whole block, the spaces at its two ends."""
    nodes = [n for n in nodes if n['type'] != 'text' or n['value']]
    if edges and nodes:
        if nodes[0]['type'] == 'text':
            nodes[0]['value'] = nodes[0]['value'].lstrip()
        if nodes[-1]['type'] == 'text':
            nodes[-1]['value'] = nodes[-1]['value'].rstrip()
        nodes = [n for n in nodes if n['type'] != 'text' or n['value']]
    if all(n['type'] == 'text' and not n['value'].strip() for n in nodes):
        return []
    return nodes


def from_html(html, heading_shift=0, min_level=2, line_breaks=False):
    """A list of rich text blocks. heading_shift moves every heading down (+) or up (-) a level.
    line_breaks: a single line break also starts a paragraph (WordPress text with no <p> tags)."""
    converter = _Converter(heading_shift, min_level, line_breaks)
    converter.feed(html or '')
    converter.close()
    converter.flush()
    while converter.lists:
        finished = converter.lists.pop()
        if not converter.lists and finished['children']:
            converter.blocks.append(finished)
    return converter.blocks


def to_html(blocks):
    """Clean HTML for rich text blocks: paragraphs, headings and lists, with bold, italic and
    links. Used for the standard product description, which Shopify stores as HTML."""
    from html import escape

    def inline(nodes):
        out = []
        for node in nodes:
            if node['type'] == 'link':
                out.append('<a href="%s">%s</a>' % (escape(node['url']), inline(node['children'])))
                continue
            value = escape(node['value'], quote=False)
            if node.get('italic'):
                value = '<em>%s</em>' % value
            if node.get('bold'):
                value = '<strong>%s</strong>' % value
            out.append(value)
        return ''.join(out)

    out = []
    for block in blocks:
        if block['type'] == 'paragraph':
            out.append('<p>%s</p>' % inline(block['children']))
        elif block['type'] == 'heading':
            out.append('<h%d>%s</h%d>' % (block['level'], inline(block['children']), block['level']))
        elif block['type'] == 'list':
            tag = 'ol' if block.get('listType') == 'ordered' else 'ul'
            out.append('<%s>%s</%s>' % (tag, ''.join('<li>%s</li>' % inline(item['children'])
                                                    for item in block['children']), tag))
    return '\n'.join(out)


def plain(html):
    """The text of some HTML, with tags removed and spaces tidied."""
    from html import unescape
    return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', html or ''))).strip()


if __name__ == '__main__':
    sample = ('<h2>Heading</h2>Intro with <strong>bold</strong> and a <a href="/x">link</a>.\n\nSecond paragraph.'
              '<ul>\n <li>One</li>\n <li><strong>Two</strong> more</li>\n</ul>Tail &amp; done.')
    blocks = from_html(sample)
    kinds = [b['type'] for b in blocks]
    assert kinds == ['heading', 'paragraph', 'paragraph', 'list', 'paragraph'], kinds
    assert blocks[1]['children'][1] == {'type': 'text', 'value': 'bold', 'bold': True}
    assert blocks[1]['children'][3]['type'] == 'link' and blocks[1]['children'][3]['url'] == '/x'
    assert [len(i['children']) for i in blocks[3]['children']] == [1, 2]
    assert blocks[4]['children'][0]['value'] == 'Tail & done.'
    print('richtext: all checks passed')
