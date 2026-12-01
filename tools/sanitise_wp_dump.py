#!/usr/bin/env python3
"""
Sanitise a WordPress / WooCommerce SQL dump so it holds catalogue content only.

    python3 tools/sanitise_wp_dump.py RAW.sql[.gz] CLEAN.sql[.gz]

It works as a keep-list: anything it does not recognise is left out.

  Kept as they are   terms, taxonomies, product lookup tables, attribute definitions,
                     redirect rules (Redirection plugin)
  Kept, filtered     posts     only the post types in --post-types (no orders, coupons,
                               revisions, form entries); post passwords are blanked
                     postmeta  only for the kept posts, minus keys that look personal or secret
                     options   only a short list of harmless settings (site URL, permalinks, units)
  Left out           everything else: users, customers, orders, comments and reviews, sessions,
                     logs, API keys, payment and email settings, and every other plugin table

Run it, read the report it prints, and add any missing post type with --add-post-types
(the report lists every post type found and whether it was kept).

Standard library only. Reads mysqldump, phpMyAdmin and Adminer style dumps, plain or .gz.
"""

import argparse
import gzip
import os
import re
import sys
from collections import Counter

DEFAULT_POST_TYPES = ['product', 'product_variation', 'post', 'page', 'attachment', 'nav_menu_item']
DROP_STATUSES = {'trash', 'auto-draft'}

# Table names without the prefix (wp_ or whatever the site uses)
VERBATIM_TABLES = {
    'terms', 'term_taxonomy', 'term_relationships', 'termmeta',
    'wc_product_meta_lookup', 'wc_product_attributes_lookup', 'woocommerce_attribute_taxonomies',
    'redirection_items', 'redirection_groups',
    'yoast_primary_term',  # each product's primary category (post id, term id, taxonomy)
}
FILTERED_TABLES = {'posts', 'postmeta', 'options'}

KEEP_OPTIONS = {
    'siteurl', 'home', 'blogname', 'blogdescription', 'permalink_structure', 'category_base', 'tag_base',
    'woocommerce_permalinks', 'woocommerce_currency', 'woocommerce_weight_unit', 'woocommerce_dimension_unit',
    'woocommerce_prices_include_tax', 'woocommerce_tax_display_shop', 'page_on_front', 'page_for_posts',
    'woocommerce_shop_page_id',
}

# postmeta keys that are dropped even on a kept post
DENY_META = re.compile(
    r'billing|shipping_(?:first|last|address|city|postcode|phone|company|country|state)|customer|e-?mail|phone'
    r'|passw|secret|token|api_?key|licen[sc]e|ip_address|user_agent|_edit_lock|_edit_last',
    re.I,
)

STMT = re.compile(
    r'^\s*(?:/\*!\d+\s+)?(INSERT(?:\s+IGNORE)?\s+INTO|CREATE\s+TABLE(?:\s+IF\s+NOT\s+EXISTS)?'
    r'|DROP\s+TABLE(?:\s+IF\s+EXISTS)?|ALTER\s+TABLE|LOCK\s+TABLES|TRUNCATE(?:\s+TABLE)?)\s+`([^`]+)`',
    re.I,
)
# Lines outside a table statement that are safe to copy. Comments are not copied (they can name
# the host and database), and neither is anything unrecognised.
SAFE_LINE = re.compile(
    r'^\s*(?:$|SET\s[^;]*;\s*$|/\*!\d+\s+SET\s[^;]*\*/;\s*$|UNLOCK\s+TABLES;\s*$|START\s+TRANSACTION;\s*$|COMMIT;\s*$)',
    re.I,
)
INSERT_HEAD = re.compile(r'^\s*INSERT(?:\s+IGNORE)?\s+INTO\s+`[^`]+`\s*(?:\(([^)]*)\))?\s*VALUES\s*', re.I)
COLUMN_LINE = re.compile(r'^\s*`([^`]+)`\s')

STRING = r"'[^'\\]*(?:(?:\\.|'')[^'\\]*)*'"
TOKEN = re.compile(STRING + r"|[(),;]|[^'(),;]+", re.S)
CHUNK = re.compile(STRING + r"|[^']+", re.S)
UNESCAPE = re.compile(r"\\(.)|''", re.S)
ESCAPES = {'n': '\n', 'r': '\r', 't': '\t', '0': '\0', 'Z': '\x1a', 'b': '\b'}
EMAIL = re.compile(r'[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})')


def open_text(path, mode):
    # latin-1 maps every byte to one character and back, so the content passes through untouched
    if path.endswith('.gz'):
        return gzip.open(path, mode + 't', encoding='latin-1', newline='')
    return open(path, mode, encoding='latin-1', newline='')


def is_complete(statement):
    """True when the text is a whole statement: every string is closed and it ends with ';'."""
    position = 0
    for match in CHUNK.finditer(statement):
        if match.start() != position:
            return False
        position = match.end()
    if position != len(statement):
        return False
    last = None
    for match in CHUNK.finditer(statement):
        last = match
    return last is not None and not last.group().startswith("'") and statement.rstrip().endswith(';')


def statements(handle):
    """Yields (kind, table, text). kind is 'insert', 'create', 'other' (a table statement) or 'line'."""
    for line in handle:
        match = STMT.match(line)
        if not match:
            yield 'line', None, line
            continue
        keyword = match.group(1).upper().split()[0]
        table = match.group(2)
        parts = [line]
        if keyword == 'INSERT':
            # A statement can run over several lines. A string may hold a line that ends in ';',
            # so the end is only trusted once every string in the statement is closed.
            while not (parts[-1].rstrip().endswith(';') and is_complete(''.join(parts))):
                following = next(handle, None)
                if following is None:
                    break
                parts.append(following)
            yield 'insert', table, ''.join(parts)
        else:
            while not parts[-1].rstrip().endswith(';'):
                following = next(handle, None)
                if following is None:
                    break
                parts.append(following)
            yield ('create' if keyword == 'CREATE' else 'other'), table, ''.join(parts)


def create_columns(text):
    return [m.group(1) for m in (COLUMN_LINE.match(line) for line in text.split('\n')[1:]) if m]


def insert_parts(text):
    """Returns (head, column names or None, list of rows); a row is a list of raw SQL values."""
    head = INSERT_HEAD.match(text)
    if not head:
        return None, None, []
    columns = [c.strip().strip('`') for c in head.group(1).split(',')] if head.group(1) else None
    rows, fields, current, depth = [], [], [], 0
    for match in TOKEN.finditer(text, head.end()):
        token = match.group()
        if depth == 0:
            if token == '(':
                depth, fields, current = 1, [], []
        elif token == ',':
            fields.append(''.join(current).strip())
            current = []
        elif token == ')':
            fields.append(''.join(current).strip())
            rows.append(fields)
            depth = 0
        else:
            current.append(token)
    return head.group(), columns, rows


def value(raw):
    """The plain value of a raw SQL token: None for NULL, the unescaped text of a string."""
    if raw.upper() == 'NULL':
        return None
    quote = raw.find("'")
    if quote == -1:
        return raw
    return UNESCAPE.sub(lambda m: ESCAPES.get(m.group(1), m.group(1)) if m.group(1) else "'", raw[quote + 1:-1])


def find_prefix(tables):
    for name in sorted(tables, key=len):
        if name.endswith('posts') and name[:-5] + 'postmeta' in tables:
            return name[:-5]
    return None


def main():
    parser = argparse.ArgumentParser(description='Sanitise a WordPress / WooCommerce SQL dump.')
    parser.add_argument('source', help='the raw dump (.sql or .sql.gz)')
    parser.add_argument('output', help='where to write the sanitised dump (.sql or .sql.gz)')
    parser.add_argument('--post-types', help='post types to keep, comma separated (replaces the default list)')
    parser.add_argument('--add-post-types', help='extra post types to keep, comma separated (e.g. a custom guides type)')
    parser.add_argument('--prefix', help='table prefix, if it cannot be detected (e.g. wp_)')
    parser.add_argument('--force', action='store_true', help='overwrite the output file if it exists')
    args = parser.parse_args()

    if os.path.abspath(args.source) == os.path.abspath(args.output):
        sys.exit('The output must be a different file from the source.')
    if os.path.exists(args.output) and not args.force:
        sys.exit('%s already exists. Use --force to overwrite it.' % args.output)

    keep_types = set((args.post_types.split(',') if args.post_types else DEFAULT_POST_TYPES))
    if args.add_post_types:
        keep_types |= set(args.add_post_types.split(','))
    keep_types = {t.strip() for t in keep_types if t.strip()}

    # ----- Pass 1: table columns, the prefix, and which posts are kept -----
    columns, post_inserts = {}, []
    with open_text(args.source, 'r') as handle:
        for kind, table, text in statements(handle):
            if kind == 'create':
                columns[table] = create_columns(text)
    prefix = args.prefix if args.prefix is not None else find_prefix(columns)
    if prefix is None:
        sys.exit('Could not find the posts and postmeta tables. Pass the table prefix with --prefix.')

    def short(table):
        return table[len(prefix):] if table.startswith(prefix) else None

    def index_of(table, insert_columns, name):
        names = insert_columns or columns.get(table)
        if not names or name not in names:
            sys.exit('Cannot find column %s in %s. The dump may be missing its CREATE TABLE.' % (name, table))
        return names.index(name)

    kept_posts, type_counts, type_kept = set(), Counter(), Counter()
    with open_text(args.source, 'r') as handle:
        for kind, table, text in statements(handle):
            if kind != 'insert' or short(table) != 'posts':
                continue
            _, cols, rows = insert_parts(text)
            if not rows:
                continue
            i_id, i_type, i_status = (index_of(table, cols, c) for c in ('ID', 'post_type', 'post_status'))
            for row in rows:
                post_type = value(row[i_type])
                type_counts[post_type] += 1
                if post_type in keep_types and value(row[i_status]) not in DROP_STATUSES:
                    kept_posts.add(value(row[i_id]))
                    type_kept[post_type] += 1

    # ----- Pass 2: write -----
    table_in, table_out, dropped_tables = Counter(), Counter(), Counter()
    dropped_meta, dropped_lines, emails_by_place, email_domains = Counter(), 0, Counter(), Counter()

    def note_emails(place, row_text):
        for match in EMAIL.finditer(row_text):
            emails_by_place[place] += 1
            email_domains[match.group(1).lower()] += 1

    with open_text(args.source, 'r') as handle, open_text(args.output, 'w') as out:
        out.write('-- Sanitised WordPress / WooCommerce dump: catalogue content only.\n')
        out.write('-- Made by tools/sanitise_wp_dump.py. Not a full backup.\n\n')
        for kind, table, text in statements(handle):
            if kind == 'line':
                if SAFE_LINE.match(text):
                    out.write(text)
                else:
                    dropped_lines += 1
                continue
            name = short(table)
            wanted = name in VERBATIM_TABLES or name in FILTERED_TABLES
            if kind != 'insert':
                if wanted:
                    out.write(text)
                continue
            head, cols, rows = insert_parts(text)
            if not wanted:
                dropped_tables[table] += len(rows)
                continue
            table_in[table] += len(rows)
            kept = []
            if name in VERBATIM_TABLES:
                kept = rows
            elif name == 'posts':
                i_id, i_password = index_of(table, cols, 'ID'), index_of(table, cols, 'post_password')
                for row in rows:
                    if value(row[i_id]) in kept_posts:
                        row[i_password] = "''"
                        kept.append(row)
            elif name == 'postmeta':
                i_post, i_key = index_of(table, cols, 'post_id'), index_of(table, cols, 'meta_key')
                for row in rows:
                    if value(row[i_post]) not in kept_posts:
                        continue
                    key = value(row[i_key]) or ''
                    if DENY_META.search(key):
                        dropped_meta[key] += 1
                        continue
                    kept.append(row)
                    note_emails('postmeta: ' + key, ','.join(row))
            elif name == 'options':
                i_name = index_of(table, cols, 'option_name')
                kept = [row for row in rows if value(row[i_name]) in KEEP_OPTIONS]
            if name != 'postmeta':
                for row in kept:
                    note_emails(name, ','.join(row))
            if kept:
                table_out[table] += len(kept)
                out.write(head.rstrip() + ' ' + ','.join('(' + ','.join(row) + ')' for row in kept) + ';\n')

    # ----- Report -----
    def section(title):
        print('\n' + title + '\n' + '-' * len(title))

    print('Sanitised dump written to %s (table prefix: %s)' % (args.output, prefix))
    section('Tables kept (rows in dump -> rows written)')
    for table in sorted(table_in):
        print('  %-45s %9d -> %d' % (table, table_in[table], table_out[table]))
    section('Post types (found -> kept)')
    for post_type, count in type_counts.most_common():
        flag = '' if post_type in keep_types else '   left out'
        print('  %-30s %9d -> %d%s' % (post_type, count, type_kept[post_type], flag))
    print('  Is a content type you need marked "left out"? Run again with --add-post-types name')
    section('Tables left out entirely (%d)' % len(dropped_tables))
    for table, count in sorted(dropped_tables.items()):
        print('  %-45s %9d rows' % (table, count))
    if dropped_meta:
        section('postmeta keys removed from kept posts')
        for key, count in dropped_meta.most_common(30):
            print('  %-45s %9d' % (key, count))
    if dropped_lines:
        print('\n%d other lines (comments, views, triggers, anything unrecognised) were left out.' % dropped_lines)
    section('Check before sharing: email addresses still in the output')
    if not email_domains:
        print('  None found.')
    else:
        print('  By domain (your own domain is expected; personal domains need a look):')
        for domain, count in email_domains.most_common(15):
            print('    %-40s %6d' % (domain, count))
        print('  Where they are:')
        for place, count in emails_by_place.most_common(15):
            print('    %-40s %6d' % (place, count))


if __name__ == '__main__':
    main()
