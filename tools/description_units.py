"""Number the units of each product's long description from the old site.

A unit is a heading, one sentence of a paragraph, or one bullet, counted from 1
in reading order. The split of each description across the product page
(`description_split` in docs/adapted/<handle>.json) refers to these numbers, so
the numbering here must not change without redoing that split.

    python3 tools/description_units.py                 # list the handles
    python3 tools/description_units.py slate-sealer    # print one description
"""
import hashlib
import html
import re
import sys

from richtext import from_html
from wp_data import DEFAULT, load

# Closing lines that repeat on most products: sizes, user guide, data sheet, contact.
TAIL = [
    ('sizes', r'^(Available in|Select from)'),
    ('guide', r"(View|Read) our .{0,12}(user guide|User Guide)|Click Here to view|click here to view|^To view (all of )?our"),
    ('tds', r'Please read the full instructions'),
    ('contact', r'contact us at'),
]
SENTENCE_END = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9"\'‘(*])')


def text_of(node):
    out = []

    def walk(n):
        if 'value' in n:
            out.append(n['value'])
        for child in n.get('children', []):
            walk(child)

    walk(node)
    return re.sub(r'\s+', ' ', ''.join(out)).strip()


def _characters(children, link=None):
    """Each character of a block's inline content with its style: (character, bold, italic, link)."""
    for node in children:
        if node['type'] == 'link':
            yield from _characters(node['children'], {k: v for k, v in node.items() if k != 'children'})
        else:
            for character in node.get('value', ''):
                yield (character, bool(node.get('bold')), bool(node.get('italic')), link)


def _inline(characters):
    """Rich text inline nodes for a run of styled characters."""
    out = []
    for character, bold, italic, link in characters:
        target = out
        if link is not None:
            if not (out and out[-1]['type'] == 'link' and out[-1]['_link'] is link):
                out.append(dict(link, children=[], _link=link))
            target = out[-1]['children']
        last = target[-1] if target and target[-1]['type'] == 'text' else None
        if last and bool(last.get('bold')) == bold and bool(last.get('italic')) == italic:
            last['value'] += character
        else:
            node = {'type': 'text', 'value': character}
            if bold:
                node['bold'] = True
            if italic:
                node['italic'] = True
            target.append(node)
    for node in out:
        node.pop('_link', None)
    return out


def sentences(children):
    """A paragraph's inline content cut into sentences, each keeping its bold, italic and links.
    Runs of white space become one space, as they show on the page."""
    characters = []
    for item in _characters(children):
        if item[0].isspace():
            if characters and characters[-1][0] != ' ':
                characters.append((' ',) + item[1:])
        else:
            characters.append(item)
    while characters and characters[-1][0] == ' ':
        characters.pop()
    whole = ''.join(item[0] for item in characters)
    out = []
    start = 0
    for gap in list(SENTENCE_END.finditer(whole)) + [None]:
        end = gap.start() if gap else len(whole)
        if whole[start:end].strip():
            out.append(_inline(characters[start:end]))
        start = gap.end() if gap else end
    return out


def units_of(content):
    """A description as a list of units: kind (H heading, S sentence, L bullet), para (which
    original block it came from), text, inline (its rich text, with bold, italic and links),
    n, words, tail. A bullet also has ordered (a numbered list or not)."""
    out = []
    para = 0
    for block in from_html(content, line_breaks=True):
        para += 1
        if block['type'] == 'heading':
            out.append({'kind': 'H', 'para': para, 'inline': block['children']})
        elif block['type'] == 'list':
            for item in block['children']:
                out.append({'kind': 'L', 'para': para, 'inline': item['children'],
                            'ordered': block.get('listType') == 'ordered'})
        else:
            for inline in sentences(block['children']):
                out.append({'kind': 'S', 'para': para, 'inline': inline})
    for n, unit in enumerate(out, 1):
        unit['n'] = n
        unit['text'] = text_of({'children': unit['inline']})
        unit['words'] = len(unit['text'].split())
        unit['tail'] = [key for key, rx in TAIL if re.search(rx, unit['text'])] if unit['kind'] == 'S' else []
    return out


def units_for(post):
    return units_of(post['post_content'])


def checksum(units):
    """Changes when the description's text changes, so a split made for the old text is not
    applied to the new one."""
    return hashlib.sha1('\n'.join('%s %s' % (unit['kind'], unit['text']) for unit in units).encode('utf-8')).hexdigest()[:12]


def products():
    site = load(DEFAULT)
    return sorted((p for p in site.of_type('product') if p['post_status'] == 'publish'),
                  key=lambda p: p['post_name'])


if __name__ == '__main__':
    wanted = sys.argv[1:]
    for post in products():
        if not wanted:
            print(post['post_name'])
            continue
        if post['post_name'] not in wanted:
            continue
        units = units_for(post)
        print(f"\n### {post['post_name']}: {html.unescape(post['post_title'])} ({sum(u['words'] for u in units)} words)")
        last = None
        for unit in units:
            mark = '¶' if unit['para'] != last else ' '
            last = unit['para']
            print(f"{unit['n']:>2}{mark}{unit['kind']} {unit['text']}")
