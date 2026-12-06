"""Coordinates for interactive objects in the fullscreen scene (900 x 430)."""
from i18n import tr, component_language
from scene import animal_placements

def hotspots(g, inside=False):
    if inside and 'Гэр' in g['items']:
        return [('ger', 'Гарах', 245, 250, 95, 75)]
    result = []
    if 'Гэр' in g['items']:
        if g.get('ger_reward', True):
            result.append(('ger', 'Гэрт орох', 220, 245, 175, 130))
        result.append(('person', 'Хувцас', 30 + 513 * 0.69, 85 + 290 * 0.69, 54, 96))
        for i, (foot, asset, cx, w, h) in enumerate(animal_placements(g)):
            result.append(('animal_' + str(i), 'Бүтээгдэхүүн', 30 + cx * 0.69, 85 + (foot - h / 2) * 0.69, w * 0.69, h * 0.69))
    else:
        result.append(('person', 'Хувцас', 30 + 480 * 0.69, 85 + 293 * 0.69, 62, 103))
    return result

def interact(g, action, state):
    if action == 'ger' and 'Гэр' in g['items'] and g.get('ger_reward', True):
        state['nav'] = 'Миний гэр'
        state['inside'] = not state.get('inside', False)
        state['wardrobe_open'] = False
    elif action == 'person':
        state['nav'] = 'Миний гэр'
        state['wardrobe_open'] = not state.get('wardrobe_open', False)
    elif action.startswith('animal_'):
        from gameplay import harvest
        if g.get('campaign'):
            state['nav'] = 'Мал аж ахуй'
            return
        if not harvest(g):
            if g.get('campaign'):
                state['nav'] = 'Мал аж ахуй'
            else:
                from migration import harvest_interval
                g['notice'] = f'Бүтээгдэхүүнийг {harvest_interval(g)} өдөр тутам цуглуулна.'

def draw_hotspots(g, inside):
    import streamlit as st
    for key, label, x, y, w, h in hotspots(g, inside):
        left = (x - 450) / 900
        top = (y - 215) / 430
        css = f'.st-key-hit_{key} {{position:fixed!important;left:calc(50vw + {left} * max(100vw,209.302326vh));top:calc(50vh + {top} * max(100vh,47.777778vw));width:calc({w / 900} * max(100vw,209.302326vh))!important;height:calc({h / 430} * max(100vh,47.777778vw))!important;transform:translate(-50%,-50%);z-index:3;}}\n        .st-key-hit_{key} .stButton, .st-key-hit_{key} .stButton button {{width:100%!important;height:100%!important;min-height:0!important;}}\n        .st-key-hit_{key} .stButton button {{background:transparent!important;border:2px solid transparent!important;box-shadow:none!important;color:transparent!important;}}\n        .st-key-hit_{key} .stButton button p {{color:transparent!important;}}\n        .st-key-hit_{key} .stButton button:hover, .st-key-hit_{key} .stButton button:focus-visible {{background:#fff4d933!important;border-color:#ffe3a0!important;}}\n        .st-key-hit_{key} .stButton button:hover p, .st-key-hit_{key} .stButton button:focus-visible p {{color:#fff!important;text-shadow:0 1px 4px #102a15;background:#294f37dd;border-radius:8px;padding:3px 6px;}}\n        '
        st.markdown(tr('<style>' + css + '</style>'), unsafe_allow_html=True)
        with st.container(key='hit_' + key):
            st.button(tr(' ' if key.startswith('animal_') else label), key='object_' + key, on_click=interact, args=(g, key, st.session_state), help=tr(None if key.startswith('animal_') else label))
