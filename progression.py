from game import ANIMALS

GER_STEPS = ['Хана дэлгэх', 'Хаалга байрлуулах', 'Тооно өргөх', 'Унь угсрах', 'Эсгий бүрэх', 'Бүс татах']
GER_CHOICES = [3, 0, 5, 1, 4, 2]
LEVEL_REWARDS = {2:30000,3:50000,5:80000,10:150000}
CARE = ['Услах', 'Өвс өгөх']

def upgrade_progress(g):
    for key, value in {'ger_step':0, 'ger_reward':False, 'care_day':-1, 'care_actions':[], 'care_count':0, 'daily_day':-1, 'daily_count':0, 'badges':[], 'level_rewards':[]}.items():
        g.setdefault(key, value)
    return g

def assemble(g, step):
    upgrade_progress(g)
    if 'Гэр' not in g['items'] or g['ger_reward']:
        return False
    if step != g['ger_step']:
        g['notice'] = 'Дарааллыг дахин шалгаарай.'
        return False
    g['ger_step'] += 1
    if g['ger_step'] == len(GER_STEPS):
        g['ger_reward'] = True
        g['money'] += 40000
        g['xp'] += 80
        g['notice'] = 'Гэр угсарч дууслаа! ₮40,000 · 80 XP'
    else:
        g['notice'] = GER_STEPS[step] + ' ✓'
    return True

def care(g, action):
    upgrade_progress(g)
    if g.get('campaign') and (g['place']!=g['home'] or g.get('migration')):return False
    if action not in CARE or not sum(g['herd'].values()):
        return False
    if not g.get('campaign') and g['care_day'] != g['day']:
        g['care_day'] = g['day']
        g['care_actions'] = []
    if action in g['care_actions'] or (action == CARE[1] and g['hay'] < 1):
        return False
    if action == CARE[1]:
        g['hay'] -= 1
    g['care_actions'].append(action)
    g['notice'] = action + ' ✓'
    if len(g['care_actions']) == 2:
        g['care_count'] += 1
        g['xp'] += 20
        g['notice'] = 'Малаа арчиллаа! 20 XP'
    return True

DAILY_REWARD = 10000
DAILY_XP = 15

def daily(g):
    upgrade_progress(g)
    if 'Гэр' not in g['items']:
        return 'Гэр авах мөнгөө бэлтгэх', False
    if not sum(g['herd'].values()):
        return 'Анхны малаа аваад өдөр тутмын арчилгаагаа эхлүүлэх', False
    return 'Малаа усалж, өвс өгөх', g['care_day'] == g['day'] and len(g['care_actions']) == 2


def claim_daily(g):
    title, ready = daily(g)
    if g.get('campaign'):return False
    if not ready or g['daily_day'] == g['day']:
        return False
    g['daily_day'] = g['day']
    g['daily_count'] += 1
    g['money'] += DAILY_REWARD
    g['xp'] += DAILY_XP
    g['notice'] = title + f' — ₮{DAILY_REWARD:,} · {DAILY_XP} XP'
    return True

def level_reward(level):
    if level<2:return 0
    return LEVEL_REWARDS.get(level,min(150000,20000+10000*level))

def pending_levels(g):
    upgrade_progress(g)
    return [n for n in range(2,2+g['xp']//200) if n not in g['level_rewards']]

def claim_level(g, level):
    upgrade_progress(g)
    if level < 2 or 1+g['xp']//200 < level or level in g['level_rewards']:
        return False
    g['level_rewards'].append(level)
    g['money'] += level_reward(level)
    g['notice'] = f'Түвшин {level} — шагнал авлаа!'
    return True


def assemble_home(g, step):
    """Guided home assembly; claim the existing build mission once."""
    from game import claim
    changed = assemble(g, step)
    if changed and g['ger_reward']:
        claim(g, 0)
    return changed
