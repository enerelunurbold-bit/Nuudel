"""Compact campaign map. Read-only presentation of the campaign state."""
from media import url
from functools import lru_cache
from html import escape
from pathlib import Path
import campaign

ART = ('ger', 'sheep', 'camel', 'product_aaruul', 'menu_map', 'collect_wool_goods', 'collect_saddle', 'menu_quest')


@lru_cache(maxsize=8)
def icon(index):
    return url(f'assets/journey/{index}.webp')


def next_action(g):
    """Suggest a reachable page for the first unmet objective, without changing state."""
    from unlocks import available
    stage = g['stage']
    page = None
    if stage == 1:
        page = 'Миний гэр'
    elif stage == 2:
        page = 'Зах' if any(v < n for _,v,n in campaign.goals(g)[:2]) or (not g.get('hay') and 'Өвс өгөх' not in g.get('care_actions',[]) and not g.get('care_count')) else 'Мал аж ахуй'
    elif stage in (3, 7, 8):
        page = 'Нүүдэл'
    elif stage == 4:
        from gameplay import current_order
        _, required, _ = current_order(g)
        page = 'Мал аж ахуй' if not g.get('crafted') or any(g['stock'][p]<n for p,n in required.items()) else 'Зах'
    elif stage == 5:
        goals = campaign.goals(g)
        if g['place'] != g['home']:
            page = 'Зах'
        elif goals[0][1] < goals[0][2]:
            page = 'Нүүдэл'
        else:
            page = 'Аялал'
    elif stage == 6:
        page = 'Зах' if g.get('hay',0) < 5 else 'Мал аж ахуй'
    return page if page in available(g) else None


def board_html(g):
    stage = int(g['stage'])
    completed = max(0,min(8,stage-1))
    pct = completed/8*100
    top = f'<div class="journey-summary"><div><span class="journey-kicker">НҮҮДЛИЙН ЗАМНАЛ</span><strong>{completed}/8 түвшин дууссан</strong></div><div class="journey-total"><div style="width:{pct:g}%"></div></div></div>'
    if 1 <= stage <= 8:
        rows = []
        for title,value,total in campaign.goals(g):
            have = max(0,min(value,total)); done = have >= total
            rows.append(f'<div class="journey-goal {"done" if done else ""}"><span class="journey-check">{"✓" if done else "○"}</span><div><div class="journey-goal-label"><span>{escape(title)}</span><b>{have}/{total}</b></div><div class="journey-goal-bar"><i style="width:{have/total*100:g}%"></i></div></div></div>')
        hero = f'<div class="journey-current"><div class="journey-current-art"><img alt="" src="{icon(stage-1)}"><span>ТҮВШИН {stage}</span></div><div class="journey-current-body"><div class="journey-current-status">ОДООГИЙН ДААЛГАВАР</div><h3>{escape(campaign.TITLES[stage-1])}</h3>{"".join(rows)}<div class="journey-pay">★ Шагнал <b>₮{campaign.REWARDS[stage-1]:,}</b></div></div></div>'
    else:
        hero = '<div class="journey-finish">★ <b>Баяр хүргэе!</b><br>Нүүдлийн нэг жилийн аяллаа дуусгалаа.</div>'
    cards = []
    for i,title in enumerate(campaign.TITLES,1):
        state = 'complete' if i < stage else 'current' if i==stage else 'locked'
        label = {'complete':'✓ Дууссан','current':'▶ Үргэлжилж байна','locked':'🔒 Түгжээтэй'}[state]
        cards.append(f'<div class="journey-node {state}" aria-label="{i}. {escape(title)}. {label}"><div class="journey-number">{i}</div><img alt="" src="{icon(i-1)}"><div class="journey-node-name">{escape(title)}</div><div class="journey-node-state">{label}</div></div>')
    return '<section class="journey-board">'+top+hero+'<div class="journey-map">'+''.join(cards)+'</div></section>'
