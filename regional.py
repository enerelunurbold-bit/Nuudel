from livestock_market import order_reward
from pathlib import Path
import csv
from gameplay import tick
ROOT=Path(__file__).parent
with (ROOT/'regional_missions.csv').open(encoding='utf-8') as f:
    REGIONS={r['province']:r for r in csv.DictReader(f)}
GRID=[['Баян-Өлгий', 'Увс', 'Завхан', 'Хөвсгөл', 'Булган', 'Сэлэнгэ', 'Дархан-Уул', 'Хэнтий', 'Дорнод'], ['Ховд', 'Говь-Алтай', 'Баянхонгор', 'Архангай', 'Орхон', 'Төв', 'Говьсүмбэр', 'Сүхбаатар', ''], ['', '', 'Өвөрхангай', 'Дундговь', 'Өмнөговь', 'Дорноговь', '', '', '']]
def regional_upgrade(g):
    g.setdefault('regional_done',[])
    g.setdefault('regional_items',{})
    return g

def finish_local(g):
    regional_upgrade(g)
    p=g['place']
    r=REGIONS[p]
    n=int(r['quantity'])
    if len(g['items'])<6 or p in g['regional_done'] or g['stock'][r['product']]<n:
        return False
    g['stock'][r['product']]-=n
    g['regional_done'].append(p)
    g['regional_items'][p]=r['souvenir']
    if p not in g['collection']: g['collection'].append(p)
    reward=order_reward(p,r['product'])
    g['money']+=reward
    g['xp']+=60
    tick(g,0)
    g['notice']='Нутгийн захиалга биеллээ!'
    return True
