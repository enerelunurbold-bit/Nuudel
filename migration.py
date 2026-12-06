"""Seasonal migration is separate from province-market travel."""
from game import DAYS_PER_SEASON, SEASONS

CAMPS = {
    'Хавар': [('Хаваржаа · Нөмөр энгэр', 100, 'Салхинаас нөмөртэй'), ('Хаваржаа · Голын хөндий', 90, 'Усанд ойр')],
    'Зун': [('Зуслан · Голын хөндий', 100, 'Ус, шинэ өвс элбэг'), ('Зуслан · Уулын бэл', 90, 'Сэрүүн бэлчээр')],
    'Намар': [('Намаржаа · Өргөн тал', 100, 'Намрын бэлчээр'), ('Намаржаа · Уулын хормой', 90, 'Нөмөртэй газар')],
    'Өвөл': [('Өвөлжөө · Нөмөр хөндий', 100, 'Салхинаас хамгаалсан'), ('Өвөлжөө · Энгэр газар', 90, 'Нарлаг энгэр')],
}
UNBUILD = ['Бүс тайлах', 'Эсгий хуулах', 'Унь буулгах', 'Тооно буулгах', 'Хаалга авах', 'Хана эвхэх']


def init(g):
    g.setdefault('camp_cycle', 0)
    g.setdefault('camp_name', CAMPS[SEASONS[g['start']]][0][0])
    g.setdefault('camp_day', 0)
    g.setdefault('camp_choice', int(g.get('camp_quality',100)==90))
    g.setdefault('camp_quality', 100)
    g.setdefault('camp_decay', 7)
    g.setdefault('migration', None)
    g.setdefault('moves', 0)
    return g


def target_cycle(g):
    init(g)
    if g.get('campaign'):return g['camp_cycle']+1
    cycle, day = divmod(g['day'], DAYS_PER_SEASON)
    return max(cycle, cycle + int(day >= DAYS_PER_SEASON-3))


def target_season(g, cycle=None):
    return SEASONS[(g['start'] + (target_cycle(g) if cycle is None else cycle)) % 4]


def can_start(g):
    if g.get('campaign'):
        from campaign import move_ready
        return bool(g.get('ger_reward') and not init(g)['migration'] and move_ready(g))
    return bool(g.get('ger_reward') and not init(g)['migration'] and target_cycle(g)>g['camp_cycle'])


def pasture(g):
    init(g)
    if g.get('campaign'):return max(20,g['camp_quality']-g['camp_decay']*max(0,g.get('harvests',0)-g.get('camp_harvests',0)))
    return max(20, g['camp_quality'] - g['camp_decay'] * max(0, g['day'] - g['camp_day']))


def harvest_interval(g):
    # At low pasture, products take longer, but no animals or money are lost.
    return 4 if pasture(g) < 45 else 3


def begin(g):
    if not can_start(g): return False
    g['migration'] = {'cycle':target_cycle(g), 'phase':'unbuild', 'step':6, 'choice':None}
    g['ger_step'] = 6
    return True


def unbuild(g, step):
    m=init(g)['migration']
    if not m or m['phase']!='unbuild' or type(step) is not int or step != m['step']: return False
    m['step']-=1; g['ger_step']=m['step']
    if m['step']==0: m['phase']='pack'
    return True


def packing_items(g, phase):
    if phase=='pack': return [('Гэр','ger_kit',1)]+[(n,a,1) for n,a in [('Ор','bed'),('Зуух','stove'),('Ширээ','table'),('Авдар','chest'),('Хивс','rug')] if n in g['items']]
    return [(n,a,k) for n,a in [('Хонь','sheep'),('Ямаа','goat'),('Адуу','horse'),('Үхэр','cow'),('Тэмээ','camel')] if (k:=g['herd'][n])>0]


def pack(g, phase, items):
    m=init(g)['migration']
    if not m or phase not in ('pack','gather') or m['phase']!=phase: return False
    required={n for n,_,_ in packing_items(g,phase)}
    if not isinstance(items,list) or any(not isinstance(n,str) for n in items) or len(items)!=len(required) or set(items)!=required: return False
    m['phase']='gather' if phase=='pack' and sum(g['herd'].values()) else 'choose'
    return True


def choose(g,index):
    m=init(g)['migration']
    if not m or m['phase']!='choose' or type(index) is not int or not 0<=index<len(CAMPS[target_season(g,m['cycle'])]): return False
    m['choice']=index;m['phase']='journey'
    return True


def arrive(g):
    m=init(g)['migration']
    if not m or m['phase']!='journey': return False
    name,quality,_=CAMPS[target_season(g,m['cycle'])][m['choice']]
    g.update(camp_choice=m['choice'],camp_cycle=m['cycle'],camp_name=name,camp_quality=quality,camp_decay=7 if m['choice']==0 else 5,camp_day=g['day'],ger_step=0)
    g['camp_harvests']=g.get('harvests',0)
    m['phase']='build';m['step']=0
    return True


def rebuild(g,step):
    m=init(g)['migration']
    if not m or m['phase']!='build' or type(step) is not int or step!=m['step']: return False
    m['step']+=1;g['ger_step']=m['step']
    if m['step']==6:
        g['migration']=None;g['moves']+=1;g['xp']+=40;g['notice']='Шинэ нутагт буулаа!'
    return True


FIELDS = dict(zip(SEASONS, ('spring','summer','autumn','winter')))
def camp_art(g, target=None, choice=None):
    from game import season
    s=target or season(g)
    if choice is None: choice=g.get('camp_choice', int(g.get('camp_quality',100)==90))
    return FIELDS[s]+('_alternate' if choice==1 else '')

def camp_field(g):
    return camp_art(g)
