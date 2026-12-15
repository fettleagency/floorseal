#!/usr/bin/env python3
"""
Changes the surface list in one pass: Floorseal's list of 15 December 2026 (tracker no. 9) and
the Sandstone rename (tracker no. 8).

    python3 tools/restructure_surfaces.py              list what it would do, change nothing
    python3 tools/restructure_surfaces.py --rehearse   the same, then walk through every step of
                                                       --apply, listing each write without sending it
    python3 tools/restructure_surfaces.py --apply      make the changes

--apply saves what the store holds first, in data/surfaces-before-<time>.json (or --keep FILE).

What changes is written out below, in PLAN. In short: 11 surfaces are renamed, Ceramic is
merged into Indoor porcelain as "Porcelain & ceramic tile", Wood & decking becomes the group
"Wood" with three surfaces under it, and three more surfaces are added.

The theme matches a surface by its name, so every one of these has to say the same thing, and
all of them are changed:

  - the choices of the product "Surfaces" field (custom.surface)
  - that field on every product that has a changed surface ticked
  - each surface's collection: its rule, its title and its address (the handle, which the
    "Suitable for" tile uses to find the photo); its short name only where PLAN gives one
  - the Surfaces menu, which names the mega menu links and groups both filters
  - the surface tags on guides
  - redirects that point at an address that changes

Left alone: descriptions, photos, tick points, guide lists (but for the merge, below), product
names, guide titles and all written text.

The merge. Indoor porcelain's collection is the one kept. The guides listed on Ceramic's are
added to its list, Ceramic's collection is deleted and its address forwarded. Everything
Ceramic's collection held is in the --keep file first.

Shopify will not change the choices of a field while any collection's rule uses it, and every
surface collection's rule does. So while this runs, every surface collection is given a
placeholder rule that matches no product, and is empty. Each gets a rule back at the end, also
if a step in between fails: its new rule when the products have moved, its old rule when
nothing has moved, and a rule naming both old and new names when it stopped half way.

People edit the store while this runs. Products, the menu and the guides' tags are read again
just before they are written, and a product whose ticks change in that moment is read again
and retried, never overwritten blind. Three products are also set to Floorseal's own list
(TICKS); one of them whose ticks are no longer what they were on 15 December is not set, only
renamed, because somebody has edited it since.

It can be run again after a stop: every step works from what the store holds at that moment.

It ran on 15 December 2026 at 19:11 and took 71 seconds; what the store held before is in
data/surfaces-before-20261215-191151.json. tools/surfaces.py now holds FINAL_GROUPS. Run again,
it finds nothing to do.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402
from surfaces import handle as handle_of  # noqa: E402

# ----- PLAN -----
# old name -> new name
RENAMES = {
    'Indian sandstone': 'Sandstone',
    'Interior exposed brick': 'Interior brick',
    'Outdoor porcelain': 'Exterior porcelain',
    'Granite pavers': 'Granite paving',
    'Travertine tiles': 'Travertine tile',
    'Limestone tiles': 'Limestone tile',
    'Slate tiles': 'Slate tile',
    'Victorian tiles': 'Victorian tile',
    'Quarry tiles': 'Quarry tile',
    'Indoor porcelain': 'Porcelain & ceramic tile',
    'Wood & decking': 'Wood',  # the collection and the menu item; it stops being a tick
}
# merged away -> the surface it joins (by that surface's new name)
MERGES = {'Ceramic': 'Porcelain & ceramic tile'}
# a tick that becomes other ticks
SPLITS = {'Wood & decking': ['Exterior wood', 'Decking']}
# new surfaces: group (new name) -> [(name, short name)], added after the group's others
NEW = {
    'Patio & paving': [('Concrete paving', 'concrete paving')],
    'Interior floors & tiles': [('Concrete floor', 'concrete floor'), ('Granite', 'granite')],
    'Wood': [('Exterior wood', 'exterior wood'), ('Wood floor', 'wood floor'), ('Decking', 'decking')],
}
# short names that change (new name -> short name); the others keep theirs
SHORT_NAMES = {'Sandstone': 'sandstone', 'Porcelain & ceramic tile': 'porcelain & ceramic tile'}

# The list as it will be. tools/surfaces.py takes this after the run.
FINAL_GROUPS = [
    ('Patio & paving', ['Sandstone', 'Limestone paving', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone',
                        'Granite paving', 'Exterior porcelain', 'Concrete paving']),
    ('Driveways', ['Block paving', 'Tarmac', 'Resin bound', 'Concrete']),
    ('Interior floors & tiles', ['Natural stone floors', 'Travertine tile', 'Limestone tile', 'Slate tile',
                                 'Victorian tile', 'Quarry tile', 'Terracotta', 'Marble', 'Terrazzo', 'Vinyl',
                                 'Porcelain & ceramic tile', 'Concrete floor', 'Granite']),
    ('Brick, render & masonry', ['Exterior brick', 'Interior brick', 'Render & masonry']),
    ('Roofs', []),
    ('Wood', ['Exterior wood', 'Wood floor', 'Decking']),
]
FINAL_CHOICES = [value for group, children in FINAL_GROUPS for value in (children or [group])]

# Floorseal's own lists for three products (tracker no. 9), in the new names. 'was' is what the
# product had ticked on 15 December 2026; if it has changed since, the product is only renamed.
TICKS = {
    'Green Remover Concentrate': {
        'was': ['Indian sandstone', 'Limestone paving', 'Slate paving', 'Yorkstone & flagstone', 'Granite pavers',
                'Block paving', 'Tarmac', 'Concrete', 'Travertine tiles', 'Quarry tiles', 'Terracotta', 'Marble',
                'Exterior brick', 'Render & masonry', 'Wood & decking'],
        'to': ['Sandstone', 'Limestone paving', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone',
               'Granite paving', 'Exterior porcelain', 'Block paving', 'Tarmac', 'Resin bound', 'Concrete',
               'Exterior brick', 'Render & masonry', 'Exterior wood', 'Decking'],
    },
    'Natural Stone Sealer Wet Look': {
        'was': ['Natural stone floors', 'Travertine tiles', 'Limestone tiles', 'Slate tiles'],
        'to': ['Sandstone', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone', 'Granite paving',
               'Natural stone floors', 'Travertine tile', 'Limestone tile', 'Slate tile'],
    },
    'Rust Remover For Stone': {
        'was': ['Indian sandstone', 'Limestone paving', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone',
                'Granite pavers', 'Outdoor porcelain', 'Block paving', 'Concrete', 'Travertine tiles',
                'Victorian tiles', 'Quarry tiles', 'Terracotta', 'Marble', 'Exterior brick'],
        'to': ['Sandstone', 'Limestone paving', 'Black limestone', 'Slate paving', 'Yorkstone & flagstone',
               'Granite paving', 'Exterior porcelain', 'Concrete', 'Exterior brick', 'Render & masonry'],
    },
}
# ----- end of PLAN -----

# What a product's tick becomes, and what a guide's tag becomes
TICK_MAP = {old: [new] for old, new in RENAMES.items()}
TICK_MAP.update({old: [new] for old, new in MERGES.items()})
TICK_MAP.update(SPLITS)
TAG_MAP = {old: [new] for old, new in RENAMES.items()}
TAG_MAP.update({old: [new] for old, new in MERGES.items()})
GROUP_OF = {child: group for group, children in FINAL_GROUPS for child in children}
PLACEHOLDER = 'surface-rename-in-progress'  # a tag no product has

DEFINITION = '''{ metafieldDefinitions(first: 5, ownerType: PRODUCT, namespace: "custom", key: "surface") {
  nodes { id validations { name value } } } }'''
PRODUCTS = '''query($after: String) { products(first: 100, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id title metafield(namespace: "custom", key: "surface") { value compareDigest } } } }'''
COLLECTIONS = '''query($after: String) { collections(first: 50, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id title handle descriptionHtml templateSuffix sortOrder productsCount { count }
    image { url altText } seo { title description }
    ruleSet { appliedDisjunctively rules { column relation condition
      conditionObject { ... on CollectionRuleMetafieldCondition { metafieldDefinition { id } } } } }
    resourcePublicationsV2(first: 10) { nodes { isPublished publication { id name } } }
    metafields(first: 50) { nodes { namespace key type value } } } } }'''
COUNTS = '''{ collections(first: 100) { nodes { id handle productsCount { count } } } }'''
ITEM = 'id title type url resourceId tags'
MENU = '''{ menus(first: 30) { nodes { id handle title
  items { %s items { %s items { %s } } } } } }''' % (ITEM, ITEM, ITEM)
ARTICLES = '''query($after: String) { articles(first: 100, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id title tags } } }'''
REDIRECTS = '''query($after: String) { urlRedirects(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id path target } } }'''

SET_CHOICES = '''mutation($definition: MetafieldDefinitionUpdateInput!) {
  metafieldDefinitionUpdate(definition: $definition) { updatedDefinition { id } userErrors { field message } } }'''
SET_FIELDS = '''mutation($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) { metafields { id } userErrors { field message code } } }'''
SET_COLLECTION = '''mutation($input: CollectionInput!) {
  collectionUpdate(input: $input) { collection { id handle title } userErrors { field message } } }'''
ADD_COLLECTION = '''mutation($input: CollectionInput!) {
  collectionCreate(input: $input) { collection { id handle title } userErrors { field message } } }'''
PUBLISH = '''mutation($id: ID!, $input: [PublicationInput!]!) {
  publishablePublish(id: $id, input: $input) { userErrors { field message } } }'''
DELETE_COLLECTION = '''mutation($input: CollectionDeleteInput!) {
  collectionDelete(input: $input) { deletedCollectionId userErrors { field message } } }'''
SET_MENU = '''mutation($id: ID!, $title: String!, $handle: String!, $items: [MenuItemUpdateInput!]!) {
  menuUpdate(id: $id, title: $title, handle: $handle, items: $items) { menu { id } userErrors { field message } } }'''
SET_TAGS = '''mutation($id: ID!, $article: ArticleUpdateInput!) {
  articleUpdate(id: $id, article: $article) { article { id } userErrors { field message } } }'''
ADD_REDIRECT = '''mutation($urlRedirect: UrlRedirectInput!) {
  urlRedirectCreate(urlRedirect: $urlRedirect) { urlRedirect { id } userErrors { field message } } }'''
SET_REDIRECT = '''mutation($id: ID!, $urlRedirect: UrlRedirectInput!) {
  urlRedirectUpdate(id: $id, urlRedirect: $urlRedirect) { urlRedirect { id } userErrors { field message } } }'''


def every(query, key):
    nodes, after = [], None
    while True:
        page = graphql(query, {'after': after})[key]
        nodes += page['nodes']
        if not page['pageInfo']['hasNextPage']:
            return nodes
        after = page['pageInfo']['endCursor']


SEND = True  # False for --rehearse: the apply path is walked, and every write is listed, not sent
SENT = []


def errors_of(mutation, variables, key):
    SENT.append(key)
    if not SEND:
        return []
    return graphql(mutation, variables)[key]['userErrors']


def run(mutation, variables, key):
    errors = errors_of(mutation, variables, key)
    if errors:
        sys.exit('Stopped: %s' % json.dumps(errors))


def mapped(values, table):
    """A list of ticks or tags with every old name replaced, in place, without repeats."""
    result = []
    for value in values:
        for new in table.get(value, [value]):
            if new not in result:
                result.append(new)
    return result


def in_list_order(values):
    return sorted(values, key=FINAL_CHOICES.index)


def ticks_of(product):
    return json.loads(product['metafield']['value']) if product['metafield'] else []


def new_ticks(product):
    """What a product should have ticked, and a note when Floorseal's own list was not used."""
    now = ticks_of(product)
    wanted = TICKS.get(product['title'])
    if wanted:
        if set(mapped(now, TICK_MAP)) == set(wanted['to']):
            return mapped(now, TICK_MAP), None  # Floorseal has already set it by hand
        if set(now) == set(wanted['was']):
            return wanted['to'], None
        return mapped(now, TICK_MAP), 'edited since 15 December, so only renamed; Floorseal\'s list is not applied'
    return mapped(now, TICK_MAP), None


def conditions(collection):
    return [rule['condition'] for rule in (collection['ruleSet'] or {}).get('rules', [])]


def uses(collection, definition_id):
    return any((rule.get('conditionObject') or {}).get('metafieldDefinition', {}).get('id') == definition_id
               for rule in (collection['ruleSet'] or {}).get('rules', []))


def final_name(collection):
    """The surface a collection will be, from its address: None when it is not in the plan."""
    for group, children in FINAL_GROUPS:
        for name in [group] + children:
            if handle_of(name) == collection['handle']:
                return name
    for old, new in list(RENAMES.items()) + list(MERGES.items()):
        if handle_of(old) == collection['handle']:
            return new
    return None


def final_conditions(collection):
    name = final_name(collection)
    children = dict(FINAL_GROUPS).get(name)
    if children:
        return list(children)
    if name:
        return [name]
    return mapped(conditions(collection), TICK_MAP)  # a collection of somebody's own


def rule_set(values, definition_id):
    return {'appliedDisjunctively': len(values) > 1,
            'rules': [{'column': 'PRODUCT_METAFIELD_DEFINITION', 'relation': 'EQUALS', 'condition': value,
                       'conditionObjectId': definition_id} for value in values]}


def menu_items(items, top=True):
    """The Surfaces menu as menuUpdate wants it, with the plan applied."""
    result = []
    for item in items:
        if item['title'] in MERGES:
            continue
        title = RENAMES.get(item['title'], item['title'])
        entry = {'id': item['id'], 'title': title, 'type': item['type'], 'tags': item['tags'],
                 'items': menu_items(item.get('items') or [], False)}
        if item['resourceId']:
            entry['resourceId'] = item['resourceId']
        else:
            entry['url'] = item['url']
        result.append(entry)
    return result


def titles(items):
    return [[item['title'], [child['title'] for child in item.get('items') or []]] for item in items]


def main():
    args = sys.argv[1:]
    keep = None
    if '--keep' in args:
        at = args.index('--keep')
        keep = args[at + 1]
        del args[at:at + 2]
    global SEND
    apply = '--apply' in args
    rehearse = '--rehearse' in args
    if [a for a in args if a not in ('--apply', '--rehearse')] or (apply and rehearse):
        sys.exit(__doc__)
    SEND = not rehearse
    if apply and not keep:
        keep = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data',
                            'surfaces-before-%s.json' % time.strftime('%Y%m%d-%H%M%S'))
    print('Applying.\n' if apply else 'Dry run: nothing will be changed.\n')

    # ----- read -----
    definition = graphql(DEFINITION)['metafieldDefinitions']['nodes'][0]
    choices = json.loads(next(v['value'] for v in definition['validations'] if v['name'] == 'choices'))
    products = every(PRODUCTS, 'products')
    collections = every(COLLECTIONS, 'collections')
    by_handle = {c['handle']: c for c in collections}
    using = [c for c in collections if uses(c, definition['id'])]
    menu = next(m for m in graphql(MENU)['menus']['nodes'] if m['handle'] == 'surfaces')
    guides = every(ARTICLES, 'articles')
    redirects = every(REDIRECTS, 'urlRedirects')

    # ----- check, before anything is written -----
    known = set(FINAL_CHOICES) | set(TICK_MAP)
    stop = []
    for value in choices:
        if value not in known:
            stop.append('the Surfaces field has a choice the plan does not know: "%s"' % value)
    for product in products:
        for value in ticks_of(product):
            if value not in known:
                stop.append('%s has "%s" ticked, which the plan does not know' % (product['title'], value))
    moves = {}  # old address -> new address
    for old, new in RENAMES.items():
        if handle_of(old) in by_handle:
            if handle_of(new) in by_handle:
                stop.append('/collections/%s is already taken' % handle_of(new))
            moves[handle_of(old)] = handle_of(new)
        elif handle_of(new) not in by_handle:
            stop.append('no collection at /collections/%s or /collections/%s' % (handle_of(old), handle_of(new)))
    for collection in using:
        if not final_name(collection):
            stop.append('the collection "%s" uses the Surfaces field and is not in the plan' % collection['title'])
    for group, children in FINAL_GROUPS:
        if handle_of(group) not in by_handle and handle_of(group) not in moves.values():
            stop.append('no collection for the group "%s"' % group)
    if stop:
        sys.exit('Stopped, nothing changed:\n  ' + '\n  '.join(stop))

    if keep:
        with open(keep, 'w') as out:
            json.dump({'choices': choices, 'collections': collections, 'menu': menu, 'redirects': redirects,
                       'products': [{'id': p['id'], 'title': p['title'], 'surface': ticks_of(p)} for p in products],
                       'guides': [g for g in guides if set(g['tags']) & set(TAG_MAP)]},
                      out, indent=1, ensure_ascii=False)
        print('What the store holds now is saved in %s\n' % os.path.normpath(keep))

    # ----- say what will happen -----
    print('SURFACES FIELD: %d choices become %d' % (len(choices), len(FINAL_CHOICES)))
    for value in choices:
        if value in TICK_MAP:
            print('    %-24s -> %s' % (value, ' + '.join(TICK_MAP[value])))
    for value in FINAL_CHOICES:
        if value not in choices and value not in [n for new in TICK_MAP.values() for n in new if len(new) == 1]:
            print('    %-24s    new' % value)

    changing = []
    for product in products:
        now = ticks_of(product)
        then, note = new_ticks(product)
        if then != now:
            changing.append((product, now, then, note))
    print('\nPRODUCTS: %d of %d get their ticks changed; no other part of a product is touched' % (
        len(changing), len(products)))
    for product, now, then, note in changing:
        if product['title'] in TICKS:
            base = mapped(now, TICK_MAP)
            print('    %s: set to Floorseal\'s list%s' % (product['title'], ' (NOT: %s)' % note if note else ''))
            if not note:
                print('        ticked as well: %s' % (', '.join(v for v in then if v not in base) or 'nothing'))
                print('        unticked:       %s' % (', '.join(v for v in base if v not in then) or 'nothing'))
        else:
            swaps = ['%s -> %s' % (v, ' + '.join(TICK_MAP[v])) for v in now if v in TICK_MAP]
            print('    %s: %s' % (product['title'], '; '.join(swaps)))

    print('\nCOLLECTIONS')
    for old, new in RENAMES.items():
        collection = by_handle.get(handle_of(old))
        if not collection:
            print('    %s: already at /collections/%s' % (new, handle_of(new)))
            continue
        short = SHORT_NAMES.get(new)
        was = next((m['value'] for m in collection['metafields']['nodes'] if m['key'] == 'short_name'), '')
        print('    %-24s -> %-26s /collections/%s -> /collections/%s%s' % (
            collection['title'], new, collection['handle'], handle_of(new),
            ', short name "%s" -> "%s"' % (was, short) if short and short != was else ''))
    for old, new in MERGES.items():
        gone, kept = by_handle.get(handle_of(old)), by_handle.get(handle_of(RENAMES_BACK[new])) or by_handle.get(handle_of(new))
        if gone:
            add = [g for g in guide_list(gone) if g not in guide_list(kept)]
            print('    %-24s DELETED after its %d guides are added to "%s" (%d are not there yet); '
                  '/collections/%s forwarded to /collections/%s' % (
                      gone['title'], len(guide_list(gone)), new, len(add), gone['handle'], handle_of(new)))
    for group, entries in NEW.items():
        for name, short in entries:
            state = 'exists' if handle_of(name) in by_handle else 'created'
            print('    %-24s %s under %s, /collections/%s, short name "%s", no products%s' % (
                name, state, group, handle_of(name), short,
                '' if name not in SPLITS['Wood & decking'] else ' until the ticks move'))
    print('    Every surface collection\'s rule is rewritten in the new names (%d collections).' % len(using))

    wanted_menu = titles(planned_menu(menu, by_handle, {}))
    print('\nSURFACES MENU')
    for group, children in wanted_menu:
        print('    %s: %s' % (group, ', '.join(children) or '(no list)'))

    retag = [(g, mapped(g['tags'], TAG_MAP)) for g in guides]
    retag = [(g, tags) for g, tags in retag if tags != g['tags']]
    print('\nGUIDES: %d of %d get surface tags renamed (%d tags)' % (
        len(retag), len(guides), sum(len([t for t in g['tags'] if t in TAG_MAP]) for g, _ in retag)))

    merged = {handle_of(old): handle_of(new) for old, new in MERGES.items() if handle_of(old) in by_handle}
    repoint = repointed(redirects, dict(moves, **merged))
    print('\nREDIRECTS: %d old addresses forwarded to new ones; %d existing redirects re-pointed' % (
        len(moves) + len(merged), len(repoint)))
    for redirect, target in repoint:
        print('    %s -> %s (was %s)' % (redirect['path'], target, redirect['target']))

    print('\nWHILE IT RUNS: all %d surface collections are empty, then get their rules back.' % len(using))
    expected = {}
    for collection in using:
        values = final_conditions(collection)
        expected[collection['id']] = sum(1 for p in products if set(new_ticks(p)[0]) & set(values))
    print('AFTERWARDS, products in each collection that changes size:')
    for collection in using:
        if collection['handle'] in merged:
            continue
        if expected[collection['id']] != collection['productsCount']['count']:
            print('    %-24s %d -> %d' % (final_name(collection), collection['productsCount']['count'],
                                         expected[collection['id']]))

    if not apply and not rehearse:
        print('\nNothing was changed. Run again with --apply to make these changes.')
        return
    if rehearse:
        print('\nREHEARSAL: the steps below are walked through, and nothing is sent to the store.')

    def set_choices(values):
        run(SET_CHOICES, {'definition': {'ownerType': 'PRODUCT', 'namespace': 'custom', 'key': 'surface',
                                         'validations': [{'name': 'choices',
                                                          'value': json.dumps(values, ensure_ascii=False)}]}},
            'metafieldDefinitionUpdate')

    def set_rules(entry, rules):
        run(SET_COLLECTION, {'input': {'id': entry['id'], 'ruleSet': rules}}, 'collectionUpdate')

    def own_rules(entry):
        rules = []
        for rule in entry['ruleSet']['rules']:
            item = {'column': rule['column'], 'relation': rule['relation'], 'condition': rule['condition']}
            if (rule.get('conditionObject') or {}).get('metafieldDefinition'):
                item['conditionObjectId'] = rule['conditionObject']['metafieldDefinition']['id']
            rules.append(item)
        return {'appliedDisjunctively': entry['ruleSet']['appliedDisjunctively'], 'rules': rules}

    # ----- 1. the field and the products -----
    # Skipped when a run before this one already got that far.
    if choices != FINAL_CHOICES or changing:
        stage = 'before'
        failed = []
        try:
            for entry in using:
                set_rules(entry, {'appliedDisjunctively': False,
                                  'rules': [{'column': 'TAG', 'relation': 'EQUALS', 'condition': PLACEHOLDER}]})
            print('\nCollections: %d given the placeholder rule' % len(using))

            # Old and new names are both allowed while the products move over
            set_choices(choices + [value for value in FINAL_CHOICES if value not in choices])
            stage = 'during'
            print('Surfaces field: the new names added')

            # Products are read again now, so a tick changed in the admin since the start is kept.
            # compareDigest makes Shopify refuse a write if the field changed after this read; a
            # refused batch is read again and tried again.
            done = 0
            for attempt in range(4):
                todo = [(p, new_ticks(p)[0]) for p in every(PRODUCTS, 'products')]
                todo = [(p, then) for p, then in todo if then != ticks_of(p)]
                if not todo or (rehearse and attempt):
                    break
                for at in range(0, len(todo), 25):
                    fields = [{'ownerId': p['id'], 'namespace': 'custom', 'key': 'surface',
                               'type': 'list.single_line_text_field',
                               'compareDigest': p['metafield']['compareDigest'],
                               'value': json.dumps(then, ensure_ascii=False)} for p, then in todo[at:at + 25]]
                    errors = errors_of(SET_FIELDS, {'metafields': fields}, 'metafieldsSet')
                    if errors:
                        print('    a batch was refused and will be read again: %s' % json.dumps(errors)[:300])
                    else:
                        done += len(fields)
            if todo and not rehearse:
                sys.exit('Stopped: %d products could not be changed: %s' % (
                    len(todo), ', '.join(p['title'] for p, _ in todo)))
            print('Products: %d changed' % done)

            set_choices(FINAL_CHOICES)
            stage = 'after'
            print('Surfaces field: the old names taken away')
        finally:
            # Always give the collections a rule back that fits what the products now hold
            for entry in using:
                try:
                    if stage == 'before':
                        set_rules(entry, own_rules(entry))
                    elif stage == 'during':
                        both = conditions(entry) + [v for v in final_conditions(entry) if v not in conditions(entry)]
                        set_rules(entry, rule_set(both, definition['id']))
                    else:
                        set_rules(entry, rule_set(final_conditions(entry), definition['id']))
                except SystemExit as error:
                    failed.append('%s: %s' % (entry['title'], error))
            print('Collections: %d of %d have a rule back (%s)' % (len(using) - len(failed), len(using), {
                'before': 'their old rules: nothing was moved',
                'during': 'rules naming old and new names: it stopped half way',
                'after': 'their new rules'}[stage]))
            for line in failed:
                print('    NOT RESTORED  %s' % line)
        if failed:
            sys.exit('Stopped: restore the rules above from the --keep file before anything else')
        if stage != 'after':
            sys.exit('Stopped before the collections, menu and guides were renamed. It can be run again.')
    else:
        print('\nSurfaces field and products: already done')

    # ----- 2. the collections -----
    for old, new in RENAMES.items():
        collection = by_handle.get(handle_of(old))
        if not collection:
            continue
        run(SET_COLLECTION, {'input': {'id': collection['id'], 'title': new, 'handle': handle_of(new),
                                       'redirectNewHandle': True}}, 'collectionUpdate')
        by_handle[handle_of(new)] = collection
        if new in SHORT_NAMES:
            run(SET_FIELDS, {'metafields': [{'ownerId': collection['id'], 'namespace': 'custom', 'key': 'short_name',
                                             'type': 'single_line_text_field', 'value': SHORT_NAMES[new]}]},
                'metafieldsSet')
    print('Collections: %d renamed, each old address forwarded' % len(moves))

    created = {}
    for group, entries in NEW.items():
        home = by_handle.get(handle_of(group)) or {}
        shown_on = [{'publicationId': node['publication']['id']}
                    for node in (home.get('resourcePublicationsV2') or {}).get('nodes', []) if node['isPublished']]
        for name, short in entries:
            if handle_of(name) in by_handle:
                continue
            if rehearse:
                SENT.append('collectionCreate')
                created[name] = {'id': 'gid://rehearsal/' + handle_of(name)}
            else:
                result = graphql(ADD_COLLECTION, {'input': {
                    'title': name, 'handle': handle_of(name), 'templateSuffix': 'surface',
                    'ruleSet': rule_set([name], definition['id'])}})['collectionCreate']
                if result['userErrors']:
                    sys.exit('Stopped: %s' % json.dumps(result['userErrors']))
                created[name] = result['collection']
            run(SET_FIELDS, {'metafields': [{'ownerId': created[name]['id'], 'namespace': 'custom',
                                             'key': 'short_name', 'type': 'single_line_text_field',
                                             'value': short}]}, 'metafieldsSet')
            if shown_on:
                run(PUBLISH, {'id': created[name]['id'], 'input': shown_on}, 'publishablePublish')
    print('Collections: %d created, on the surface page template, published where their group is' % len(created))

    # ----- 3. the merge -----
    for old, new in MERGES.items():
        gone, kept = by_handle.get(handle_of(old)), by_handle.get(handle_of(new))
        if not gone:
            continue
        # The kept collection's guide list is read again just before it is written
        fresh = {c['id']: c for c in every(COLLECTIONS, 'collections')}
        have = guide_list(fresh.get(kept['id'], kept))
        add = [guide for guide in guide_list(gone) if guide not in have]
        if add:
            run(SET_FIELDS, {'metafields': [{'ownerId': kept['id'], 'namespace': 'custom', 'key': 'guides',
                                             'type': 'list.article_reference',
                                             'value': json.dumps(have + add)}]}, 'metafieldsSet')
        run(DELETE_COLLECTION, {'input': {'id': gone['id']}}, 'collectionDelete')
        run(ADD_REDIRECT, {'urlRedirect': {'path': '/collections/' + handle_of(old),
                                           'target': '/collections/' + handle_of(new)}}, 'urlRedirectCreate')
        print('Merge: %d guides added to "%s"; "%s" deleted and its address forwarded' % (len(add), new, old))

    # ----- 4. the menu, the guides and the redirects, each read again just before it is written -----
    menu = next(m for m in graphql(MENU)['menus']['nodes'] if m['handle'] == 'surfaces')
    items = planned_menu(menu, by_handle, created)
    if titles(items) != titles(menu['items']):
        run(SET_MENU, {'id': menu['id'], 'title': menu['title'], 'handle': menu['handle'], 'items': items},
            'menuUpdate')
    print('Surfaces menu: %s' % ('rewritten' if titles(items) != titles(menu['items']) else 'already done'))

    count = 0
    for guide in every(ARTICLES, 'articles'):
        tags = mapped(guide['tags'], TAG_MAP)
        if tags != guide['tags']:
            run(SET_TAGS, {'id': guide['id'], 'article': {'tags': tags}}, 'articleUpdate')
            count += 1
    print('Guides: %d retagged' % count)

    repoint = repointed(every(REDIRECTS, 'urlRedirects'), dict(moves, **merged))
    for redirect, target in repoint:
        run(SET_REDIRECT, {'id': redirect['id'], 'urlRedirect': {'target': target}}, 'urlRedirectUpdate')
    print('Redirects: %d re-pointed' % len(repoint))

    if rehearse:
        print('\nRehearsal over. Nothing was sent. Writes it would have sent, by kind:')
        for key in sorted(set(SENT)):
            print('    %-28s %d' % (key, SENT.count(key)))
        return

    # ----- 5. Shopify fills the collections again in its own time -----
    products = every(PRODUCTS, 'products')
    want = {}
    for group, children in FINAL_GROUPS:
        for name in [group] + children:
            values = children if name == group and children else [name]
            want[handle_of(name)] = sum(1 for p in products if set(ticks_of(p)) & set(values))
    for _ in range(60):
        have = {c['handle']: c['productsCount']['count'] for c in graphql(COUNTS)['collections']['nodes']}
        short_of = ['%s (%s of %d)' % (h, have.get(h, 'missing'), n) for h, n in want.items() if have.get(h) != n]
        if not short_of:
            break
        time.sleep(5)
    print('Collections: %s' % ('all %d hold the products their ticks say' % len(want) if not short_of
                               else 'still filling, or not as expected: %s' % ', '.join(short_of)))
    print('\nDone. Now change tools/surfaces.py to FINAL_GROUPS and the Help & advice link to /collections/wood.')


RENAMES_BACK = {new: old for old, new in RENAMES.items()}


def guide_list(collection):
    for field in collection['metafields']['nodes']:
        if field['namespace'] == 'custom' and field['key'] == 'guides':
            return json.loads(field['value'])
    return []


def repointed(redirects, moves):
    """Existing redirects whose target is a collection address that changes, with the new target."""
    result = []
    for redirect in redirects:
        target = redirect['target'].rstrip('/')
        if '/collections/' in target and target.rsplit('/collections/', 1)[1] in moves:
            result.append((redirect, '/collections/' + moves[target.rsplit('/collections/', 1)[1]]))
    return result


def planned_menu(menu, by_handle, created):
    """The menu's items after the plan: renamed, Ceramic gone, the new surfaces added."""
    items = menu_items(menu['items'])
    for entry in items:
        have = [child['title'] for child in entry['items']]
        for name, _ in NEW.get(entry['title'], []):
            if name not in have:
                collection = by_handle.get(handle_of(name)) or created.get(name) or {}
                entry['items'].append({'title': name, 'type': 'COLLECTION', 'tags': [], 'items': [],
                                       'resourceId': collection.get('id')})
    return items


if __name__ == '__main__':
    main()
