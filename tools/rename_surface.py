#!/usr/bin/env python3
"""
Renames one surface everywhere the store names it.

    python3 tools/rename_surface.py "OLD NAME" "NEW NAME" --short-name "short name" [--apply]

Without --apply it reads the store and lists what it would do. --keep FILE saves what the store
holds now, so the rename can be undone by hand.

The theme matches a surface by its name, so every one of these has to say the same thing:

  - the choices of the product "Surfaces" field (custom.surface)
  - that field on every product that has the surface ticked
  - the surface's collection: its rule, its title, its address (the handle, which the
    "Suitable for" tile uses to find the photo) and its short name (custom.short_name)
  - the item in the Surfaces menu, which names the mega menu link and groups both filters
  - the tag on every guide filed under the surface

The collection's old address is forwarded to the new one. Product names, guide titles and
written text that mention the old name are left alone: they are content, not the surface.

Shopify will not change the choices of a field while any collection's rule uses it ("This
metafield definition is being used in a smart collection"), and every surface collection's
rule does. So for the minute or two the rename takes, every surface collection is given a
placeholder rule that matches no product, and is empty. Each gets its own rule back at the
end, also if a step in between fails, and Shopify then fills it again.

People edit the store while this runs. Each product's ticks, the menu and the guides' tags are
read again just before they are written, and a product whose ticks change in that moment is
refused by Shopify rather than overwritten. A collection's rule is put back as it was read at
the start, so nobody should edit a surface collection's rule during the run.

After a rename, change the name in tools/surfaces.py and the files that follow it.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shopify_admin import graphql  # noqa: E402
from surfaces import handle as handle_of  # noqa: E402

DEFINITION = '''{ metafieldDefinitions(first: 5, ownerType: PRODUCT, namespace: "custom", key: "surface") {
  nodes { id validations { name value } } } }'''
PRODUCTS = '''query($after: String) { products(first: 100, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id title metafield(namespace: "custom", key: "surface") { value compareDigest } } } }'''
COLLECTIONS = '''query($after: String) { collections(first: 100, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id title handle productsCount { count }
    ruleSet { appliedDisjunctively rules { column relation condition
      conditionObject { ... on CollectionRuleMetafieldCondition { metafieldDefinition { id } } } } }
    metafield(namespace: "custom", key: "short_name") { value type } } } }'''
COUNTS = '''{ collections(first: 100) { nodes { id productsCount { count } } } }'''
PLACEHOLDER = 'surface-rename-in-progress'  # a tag no product has
ITEM = 'id title type url resourceId tags'
MENU = '''{ menus(first: 30) { nodes { id handle title
  items { %s items { %s items { %s } } } } } }''' % (ITEM, ITEM, ITEM)
ARTICLES = '''query($after: String) { articles(first: 100, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id title tags } } }'''

SET_CHOICES = '''mutation($definition: MetafieldDefinitionUpdateInput!) {
  metafieldDefinitionUpdate(definition: $definition) { updatedDefinition { id } userErrors { field message } } }'''
SET_FIELDS = '''mutation($metafields: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $metafields) { metafields { id } userErrors { field message } } }'''
SET_COLLECTION = '''mutation($input: CollectionInput!) {
  collectionUpdate(input: $input) { collection { id handle title } userErrors { field message } } }'''
SET_MENU = '''mutation($id: ID!, $title: String!, $handle: String!, $items: [MenuItemUpdateInput!]!) {
  menuUpdate(id: $id, title: $title, handle: $handle, items: $items) { menu { id } userErrors { field message } } }'''
SET_TAGS = '''mutation($id: ID!, $article: ArticleUpdateInput!) {
  articleUpdate(id: $id, article: $article) { article { id } userErrors { field message } } }'''


def every(query, key):
    nodes, after = [], None
    while True:
        page = graphql(query, {'after': after})[key]
        nodes += page['nodes']
        if not page['pageInfo']['hasNextPage']:
            return nodes
        after = page['pageInfo']['endCursor']


def run(mutation, variables, key):
    errors = graphql(mutation, variables)[key]['userErrors']
    if errors:
        sys.exit('Stopped: %s' % json.dumps(errors))


def swap(values, old, new):
    return [new if value == old else value for value in values]


def rule_set(collection, old=None, new=None):
    """A collection's own rules as collectionUpdate wants them, with the one condition changed."""
    rules = []
    for rule in collection['ruleSet']['rules']:
        entry = {'column': rule['column'], 'relation': rule['relation'],
                 'condition': new if rule['condition'] == old else rule['condition']}
        if (rule.get('conditionObject') or {}).get('metafieldDefinition'):
            entry['conditionObjectId'] = rule['conditionObject']['metafieldDefinition']['id']
        rules.append(entry)
    return {'appliedDisjunctively': collection['ruleSet']['appliedDisjunctively'], 'rules': rules}


def uses(collection, definition_id):
    return any((rule.get('conditionObject') or {}).get('metafieldDefinition', {}).get('id') == definition_id
               for rule in (collection['ruleSet'] or {}).get('rules', []))


def menu_items(items, old, new):
    """The menu's items as menuUpdate wants them, with the one title changed."""
    result = []
    for item in items:
        entry = {'id': item['id'], 'title': new if item['title'] == old else item['title'], 'type': item['type'],
                 'tags': item['tags'], 'items': menu_items(item.get('items') or [], old, new)}
        if item['resourceId']:
            entry['resourceId'] = item['resourceId']
        else:
            entry['url'] = item['url']
        result.append(entry)
    return result


def titles(items):
    return [title for item in items for title in [item['title']] + titles(item.get('items') or [])]


def main():
    args = sys.argv[1:]
    options = {}
    for name in ('--short-name', '--keep'):
        if name in args:
            at = args.index(name)
            options[name] = args[at + 1]
            del args[at:at + 2]
    apply = '--apply' in args
    args = [a for a in args if a != '--apply']
    if len(args) != 2 or '--short-name' not in options or any(a.startswith('--') for a in args):
        sys.exit(__doc__)
    old, new = args
    old_handle, new_handle = handle_of(old), handle_of(new)
    print('Applying.\n' if apply else 'Dry run: nothing will be changed.\n')

    definition = graphql(DEFINITION)['metafieldDefinitions']['nodes'][0]
    choices = json.loads(next(v['value'] for v in definition['validations'] if v['name'] == 'choices'))
    products = [p for p in every(PRODUCTS, 'products') if p['metafield'] and old in json.loads(p['metafield']['value'])]
    collections = every(COLLECTIONS, 'collections')
    using = [c for c in collections if uses(c, definition['id'])]
    named = [c for c in using if old in [r['condition'] for r in c['ruleSet']['rules']]]
    collection = next((c for c in collections if c['handle'] == old_handle), None)
    menu = next(m for m in graphql(MENU)['menus']['nodes'] if m['handle'] == 'surfaces')
    guides = [a for a in every(ARTICLES, 'articles') if old in a['tags']]

    if old not in choices:
        sys.exit('Stopped: "%s" is not one of the choices of the Surfaces field' % old)
    if new in choices:
        sys.exit('Stopped: "%s" is already one of the choices of the Surfaces field' % new)
    if not collection:
        sys.exit('Stopped: no collection at /collections/%s' % old_handle)
    if new_handle != old_handle and any(c['handle'] == new_handle for c in collections):
        sys.exit('Stopped: /collections/%s is already taken' % new_handle)
    if [r['condition'] for r in collection['ruleSet']['rules']] != [old]:
        sys.exit('Stopped: the collection\'s rule is not the one expected: %s' % json.dumps(collection['ruleSet']))
    if titles(menu['items']).count(old) != 1:
        sys.exit('Stopped: the Surfaces menu has %d items called "%s"' % (titles(menu['items']).count(old), old))

    if '--keep' in options:
        with open(options['--keep'], 'w') as out:
            json.dump({'choices': choices, 'collections': using, 'menu': menu,
                       'products': [{'id': p['id'], 'title': p['title'], 'surface': json.loads(p['metafield']['value'])}
                                    for p in products],
                       'guides': guides}, out, indent=1, ensure_ascii=False)
        print('What the store holds now is saved in %s\n' % options['--keep'])

    short = collection['metafield']
    print('Surfaces field: the choice "%s" becomes "%s", in the same place in the list' % (old, new))
    print('Products: %d have "%s" ticked; each gets "%s" in its place' % (len(products), old, new))
    for product in products:
        print('    %s' % product['title'])
    print('Collections: %d have a rule that names "%s"; it becomes "%s"' % (len(named), old, new))
    for entry in named:
        print('    %s (%d rules)' % (entry['title'], len(entry['ruleSet']['rules'])))
    print('Collection "%s":' % collection['title'])
    print('    address: /collections/%s -> /collections/%s, with the old address forwarded' % (old_handle, new_handle))
    print('    title: %s' % ('already "%s"' % new if collection['title'] == new else '"%s" -> "%s"' % (collection['title'], new)))
    print('    short name: "%s" -> "%s"' % (short['value'] if short else '', options['--short-name']))
    print('Surfaces menu: the item "%s" becomes "%s"' % (old, new))
    print('Guides: %d are tagged "%s"; each gets the tag "%s" in its place' % (len(guides), old, new))
    for guide in guides:
        print('    %s' % guide['title'])
    print('While it runs: all %d collections with a Surfaces rule are empty for a minute or two, then get '
          'their own rules back' % len(using))
    if not apply:
        print('\nNothing was changed. Run again with --apply to make these changes.')
        return

    def set_choices(values):
        run(SET_CHOICES, {'definition': {'ownerType': 'PRODUCT', 'namespace': 'custom', 'key': 'surface',
                                         'validations': [{'name': 'choices', 'value': json.dumps(values, ensure_ascii=False)}]}},
            'metafieldDefinitionUpdate')

    def set_rules(entry, rules):
        run(SET_COLLECTION, {'input': {'id': entry['id'], 'ruleSet': rules}}, 'collectionUpdate')

    # Free the field: no collection's rule may use it while its choices change
    moved = False
    try:
        for entry in using:
            set_rules(entry, {'appliedDisjunctively': False,
                              'rules': [{'column': 'TAG', 'relation': 'EQUALS', 'condition': PLACEHOLDER}]})
        print('\nCollections: %d given the placeholder rule' % len(using))

        # Both names are allowed while the products move over, then the old one is taken away
        set_choices([value for choice in choices for value in ([new, old] if choice == old else [choice])])
        print('Surfaces field: "%s" added' % new)
        # Read the products again now, so a tick changed in the admin since the start is kept.
        # compareDigest makes Shopify refuse the write if the field changed after this read.
        products = [p for p in every(PRODUCTS, 'products')
                    if p['metafield'] and old in json.loads(p['metafield']['value'])]
        fields = [{'ownerId': p['id'], 'namespace': 'custom', 'key': 'surface', 'type': 'list.single_line_text_field',
                   'compareDigest': p['metafield']['compareDigest'],
                   'value': json.dumps(swap(json.loads(p['metafield']['value']), old, new), ensure_ascii=False)}
                  for p in products]
        for at in range(0, len(fields), 25):
            run(SET_FIELDS, {'metafields': fields[at:at + 25]}, 'metafieldsSet')
        moved = True
        print('Products: %d changed' % len(fields))
        set_choices(swap(choices, old, new))
        print('Surfaces field: "%s" taken away' % old)
    finally:
        # Always put the rules back, naming whichever value the products now hold
        failed = []
        for entry in using:
            try:
                set_rules(entry, rule_set(entry, old, new) if moved else rule_set(entry))
            except SystemExit as error:
                failed.append('%s: %s' % (entry['title'], error))
        print('Collections: %d of %d have their own rules back%s' % (
            len(using) - len(failed), len(using), '' if moved else ' (unchanged: the products were not moved)'))
        for line in failed:
            print('    NOT RESTORED  %s' % line)
    if failed:
        sys.exit('Stopped: restore the rules above from the --keep file before anything else')

    run(SET_COLLECTION, {'input': {'id': collection['id'], 'title': new, 'handle': new_handle,
                                   'redirectNewHandle': True}}, 'collectionUpdate')
    run(SET_FIELDS, {'metafields': [{'ownerId': collection['id'], 'namespace': 'custom', 'key': 'short_name',
                                     'type': 'single_line_text_field', 'value': options['--short-name']}]}, 'metafieldsSet')
    print('Collection: address and short name changed')

    # The menu and the guides are read again just before they are written, for the same reason
    menu = next(m for m in graphql(MENU)['menus']['nodes'] if m['handle'] == 'surfaces')
    run(SET_MENU, {'id': menu['id'], 'title': menu['title'], 'handle': menu['handle'],
                   'items': menu_items(menu['items'], old, new)}, 'menuUpdate')
    print('Surfaces menu: item renamed')

    guides = [a for a in every(ARTICLES, 'articles') if old in a['tags']]
    for guide in guides:
        run(SET_TAGS, {'id': guide['id'], 'article': {'tags': swap(guide['tags'], old, new)}}, 'articleUpdate')
    print('Guides: %d retagged' % len(guides))

    # Shopify fills the collections again in its own time
    want = {c['id']: c['productsCount']['count'] for c in using}
    for _ in range(40):
        have = {c['id']: c['productsCount']['count'] for c in graphql(COUNTS)['collections']['nodes']}
        short_of = [c['title'] for c in using if have.get(c['id']) != want[c['id']]]
        if not short_of:
            break
        time.sleep(5)
    print('Collections: %s' % ('all %d hold the same number of products as before' % len(using) if not short_of
                               else 'still filling or different from before: %s' % ', '.join(short_of)))
    print('\nDone. Now change the name in tools/surfaces.py and the files that follow it.')


if __name__ == '__main__':
    main()
