"""A short, browser-local excursion. Household migration remains separate."""
from pathlib import Path
from game import PROVINCES, travel
from gameplay import tick
from migration import camp_art
from media import url

COST = 100000
SUPPLIES = {'shelter': {'food', 'felt'}, 'river': {'food', 'water'}}

def can_travel(g, destination):
    return (destination in PROVINCES and destination not in (g['home'], g['place'])
            and g['money'] >= COST and len(g['items']) == 6
            and not g.get('migration') and (not g.get('campaign') or g['stage'] >= 5))

def finish_trip(g, destination, event):
    if not can_travel(g, destination) or not isinstance(event, dict): return False
    if event.get('destination') != destination or event.get('origin') != g['place']: return False
    camp = event.get('camp'); packed = event.get('packed')
    if not isinstance(camp, str) or camp not in SUPPLIES or not isinstance(packed, list): return False
    if any(not isinstance(i, str) for i in packed) or len(packed) != 2 or set(packed) != SUPPLIES[camp]: return False
    if not travel(g, destination): return False
    tick(g, 0)
    g['travel_rest'] = 0 if camp == 'shelter' else 1
    return True

def draw_trip(g, destination):
    import streamlit as st
    import streamlit.components.v1 as components
    from i18n import language, tr
    comp = components.declare_component('nuudel_travel_adventure', path=str(Path(__file__).parent/'travel_component'))
    if not can_travel(g, destination): return False
    event = comp(lang=language(), destination=destination, destination_label=tr(destination), origin=g['place'],
                 cost=COST, fields=[url('assets/'+camp_art(g, choice=i)+'.jpg', component=True) for i in range(2)],
                 horse=url('assets/horse.png', component=True), food=url('assets/product_aaruul.png', component=True),
                 key='travel_adventure_'+g['place']+'_'+destination, default=None)
    if isinstance(event,dict) and isinstance(event.get('nonce'),str) and event['nonce'] != st.session_state.get('travel_nonce'):
        st.session_state.travel_nonce=event['nonce']
        if finish_trip(g,destination,event):
            st.session_state.update(nav='Зах',inside=False,travel_arrival=destination)
            st.rerun()
        else:
            st.warning(tr('Үйлдэл боломжгүй байна. Нөөцөө шалгаарай.'))
    return False
