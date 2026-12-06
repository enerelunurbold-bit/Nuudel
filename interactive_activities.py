"""Server-validated activities. The browser only proposes an action; it never sets money or inventory."""
from i18n import tr, component_language
from pathlib import Path
from media import url
from functools import lru_cache
from gameplay import current_order, deliver
from progression import care, CARE, upgrade_progress
from game import season
from unlocks import available
ROOT = Path(__file__).parent
ANIMAL_ART = dict(zip(('Хонь', 'Ямаа', 'Адуу', 'Үхэр', 'Тэмээ'), ('sheep', 'goat', 'horse', 'cow', 'camel')))
PRODUCT_ART = dict(zip(('Сүү', 'Ноос', 'Ноолуур', 'Ааруул', 'Өрөм', 'Тараг'), ('milk', 'wool', 'cashmere', 'aaruul', 'cream', 'yogurt')))

@lru_cache(maxsize=20)
def art(name, ext='png'):
    return url(f'assets/{name}.{ext}', component=True)

def activity_args(g, mode):
    if mode == 'care':
        done = g.get('care_actions', []) if g.get('campaign') or g.get('care_day') == g['day'] else []
        from migration import camp_field
        field = camp_field(g)
        return dict(mode=mode, context=str(g.get('care_round', g['day'])), live=bool(g.get('campaign')), hay=g['hay'], done=done, field='' if g.get('campaign') else art(field, 'jpg'), harvested=g.get('harvested_species', []), milk=g['stock']['Сүү'], stock={k: g['stock'][k] for k in ('Сүү', 'Ноос', 'Ноолуур')}, animals=[dict(name=a, count=n, image=art(ANIMAL_ART[a]), product=__import__('gameplay').PRODUCTS[a]) for a, n in g['herd'].items() if n])
    name, required, reward = current_order(g)
    return dict(mode='order', context=f"{g['order_index']}:{g['place']}", name=name, reward=reward, products=[dict(name=p, required=n, stock=g['stock'][p], image=art('product_' + PRODUCT_ART[p])) for p, n in required.items()])

def apply_activity(g, mode, event):
    if not isinstance(event, dict):
        return False
    if mode == 'care':
        if 'Мал аж ахуй' not in available(g) or event.get('context') != str(g.get('care_round', g['day'])):
            return False
        if event.get('action') == 'collect_species':
            from gameplay import harvest_species
            return harvest_species(g, event.get('animal'))
        if event.get('action') == 'harvest' and g.get('campaign'):
            from gameplay import harvest
            return harvest(g)
        action = {'hay': CARE[1], 'water': CARE[0]}.get(event.get('action')) if isinstance(event.get('action'), str) else None
        return bool(action and care(g, action))
    if g.get('campaign') and g['place'] != g['home']:
        return False
    if mode != 'order' or 'Зах' not in available(g):
        return False
    if event.get('context') != f"{g['order_index']}:{g['place']}" or event.get('action') != 'deliver':
        return False
    packed = event.get('packed')
    _, required, _ = current_order(g)
    if not isinstance(packed, dict) or set(packed) != set(required):
        return False
    if any((type(packed[p]) is not int or packed[p] != n or g['stock'][p] < n for p, n in required.items())):
        return False
    return deliver(g)

def draw_activity(g, mode):
    import streamlit as st
    import streamlit.components.v1 as components
    component = components.declare_component('nuudel_activity', path=str(ROOT / 'activity_component'))
    args = activity_args(g, mode)
    if mode == 'care':
        args['feedback'] = st.session_state.pop('care_feedback', '')
    result = component(**args, **component_language(), key='activity_' + mode, default=None)
    if not isinstance(result, dict) or not isinstance(result.get('nonce'), str):
        return
    key = 'activity_last_' + mode
    if result['nonce'] == st.session_state.get(key):
        return
    st.session_state[key] = result['nonce']
    before = dict(g['stock'])
    ok = apply_activity(g, mode, result)
    if mode == 'care':
        if not ok:
            feedback = 'Үйлдэл боломжгүй байна. Нөөцөө шалгаарай.'
        elif result.get('action') == 'collect_species':
            gains = [f'{name} +{count - before.get(name, 0)}' for name, count in g['stock'].items() if count > before.get(name, 0)]
            feedback = ' · '.join(gains) + ' · Агуулахад нэмэгдлээ'
        else:
            feedback = 'Өвс өглөө' if result.get('action') == 'hay' else 'Усаллаа'
        st.session_state['care_feedback'] = feedback
    elif not ok:
        st.session_state['activity_error'] = 'Нөөцөө шалгаарай.'
    st.rerun()

def automatic_rewards(g):
    """Goals recognize actual gameplay; only level-up remains a separate claim popup."""
    from game import missions, claim
    from progression import claim_daily
    upgrade_progress(g)
    for i, (_, ready, _) in enumerate(missions(g)):
        if ready:
            claim(g, i)
    claim_daily(g)
