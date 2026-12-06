"""Direct-manipulation migration scene. Python owns every phase and reward."""
from i18n import tr, component_language
from pathlib import Path
from game import season
from migration import init, can_start, begin, unbuild, pack, choose, arrive, rebuild, packing_items, target_season, CAMPS, pasture, camp_art
from scene import character
ROOT = Path(__file__).parent
FIELDS = {'Хавар': 'spring', 'Зун': 'summer', 'Намар': 'autumn', 'Өвөл': 'winter'}

def migration_args(g):
    m = init(g)['migration']
    if not m:
        return None
    target = target_season(g, m['cycle'])
    return dict(context=f"{m['cycle']}:{m['phase']}:{m['step']}", phase=m['phase'], step=m['step'], background=camp_art(g), destination=camp_art(g, target, m['choice'] if m['choice'] is not None else 0), season=season(g), nextSeason=target, character=character(g), camp=g['camp_name'], pasture=pasture(g), items=[dict(name=n, art=a, count=k) for n, a, k in packing_items(g, 'pack')], animals=[dict(name=n, art=a, count=k) for n, a, k in packing_items(g, 'gather')], camps=[dict(name=n, quality=q, detail=d, art=camp_art(g, target, i)) for i, (n, q, d) in enumerate(CAMPS[target])], choice=m['choice'])

def apply_migration_event(g, event):
    """Reject stale phases, wrong assembly steps, incomplete cargo and repeated arrivals."""
    args = migration_args(g)
    if not args or not isinstance(event, dict) or event.get('context') != args['context']:
        return False
    phase = args['phase']
    action = event.get('action')
    if phase in ('unbuild', 'build') and action == 'parts_complete':
        # Validate the whole ordered sequence before changing any game state.
        start = args['step']
        expected = list(range(start, 0, -1)) if phase == 'unbuild' else list(range(start, 6))
        steps = event.get('steps')
        if not isinstance(steps, list) or not expected or any(type(i) is not int for i in steps) or steps != expected:
            return False
        advance_part = unbuild if phase == 'unbuild' else rebuild
        return all(advance_part(g, step) for step in expected)
    if phase in ('pack', 'gather') and action == 'packed':
        return pack(g, phase, event.get('items'))
    if phase == 'choose' and action == 'choose':
        return choose(g, event.get('index'))
    if phase == 'journey' and action == 'arrive':
        return arrive(g)
    return False

def draw_migration(g):
    import streamlit as st
    import streamlit.components.v1 as components
    if not init(g)['migration']:
        if not begin(g):
            st.session_state.nav = 'Миний гэр'
            st.rerun()
            return
    component = components.declare_component('nuudel_migration_world', path=str(ROOT / 'migration_component'))
    event = component(**migration_args(g), **component_language(), key='migration_live_world', default=None)
    if not isinstance(event, dict) or not isinstance(event.get('nonce'), str):
        return
    if st.session_state.get('migration_nonce') == event['nonce']:
        return
    st.session_state.migration_nonce = event['nonce']
    if not apply_migration_event(g, event):
        st.toast(tr('Үйлдлийг дахин оролдоорой.'))
    if not g['migration']:
        st.session_state.update(nav='Миний гэр', inside=False, wardrobe_open=False)
    st.rerun()
