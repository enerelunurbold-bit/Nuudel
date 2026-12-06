from gameplay import tick

CATALOG = {
    'ruby':   {'name': 'Халх дээл',       'culture': 'Халх',      'province': 'Төв',    'price': 75000},
    'teal':   {'name': 'Казах дээл',      'culture': 'Казах',     'province': 'Баян-Өлгий', 'price': 75000},
    'violet': {'name': 'Дөрвөд дээл',     'culture': 'Дөрвөд',    'province': 'Увс',         'price': 75000},
    'gold':   {'name': 'Баяд дээл',       'culture': 'Баяд',      'province': 'Увс',        'price': 75000},
    'jade':   {'name': 'Буриад дээл',     'culture': 'Буриад',    'province': 'Дорнод',      'price': 75000},
    'plum':   {'name': 'Дарьганга дээл',  'culture': 'Дарьганга', 'province': 'Сүхбаатар',   'price': 75000},
}
CULTURE_STYLE = {
    'Халх': 'ruby', 'Казах': 'teal', 'Дөрвөд': 'violet', 'Баяд': 'gold',
    'Буриад': 'jade', 'Дарьганга': 'plum', 'Бусад': None
}
DEFAULTS = []

def upgrade_wardrobe(g):
    start = g.get('initial_outfit')
    if start not in CATALOG:
        owned = [k for k in g.get('wardrobe', []) if k in CATALOG]
        start = owned[0] if owned else (culture_style(g.get('culture')) or 'ruby')
    g['initial_outfit'] = start
    g['wardrobe'] = list(dict.fromkeys([start] + [k for k in g.get('wardrobe', []) if k in CATALOG]))
    if g.get('outfit') not in g['wardrobe']:
        g['outfit'] = start
    return g

def buy_outfit(g, key):
    upgrade_wardrobe(g)
    item = CATALOG.get(key)
    if not item or key in g['wardrobe'] or g['place'] != item['province'] or g['money'] < item['price'] or len(g['items']) < 6:
        return False
    g['money'] -= item['price']
    g['wardrobe'].append(key)
    tick(g,0)
    g['notice']=''
    return True

def wear(g, key):
    upgrade_wardrobe(g)
    if key in CATALOG and key in g['wardrobe']:
        g['outfit'] = key
        return True
    return False

def outfit_name(key):
    return CATALOG[key]['name'] if key in CATALOG else key

def outfit_asset(g, key):
    base = 'woman' if g.get('gender') == 'Эмэгтэй' else 'man'
    return base + '_' + key

def culture_style(culture):
    return CULTURE_STYLE.get(culture, 'ruby')
