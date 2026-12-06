"""Guided virtual dairy workshop. Quantities and accelerated steps are game abstractions."""
from i18n import tr, component_language
from pathlib import Path
from gameplay import RECIPES, craft, collect_finished
from interactive_activities import art, PRODUCT_ART
STEPS = {'Ааруул': [('milk', 'pot', 'Сүүгээ саванд юүлэх', 'Ааруулыг аарцаар бэлтгэдэг.'), ('pot', 'stove', 'Сүүг хөөрүүлэх', 'Тоглоомд хөөрүүлэх, хөргөхийг товчилсон.'), ('starter', 'pot', 'Хөрөнгө хийх', 'Бүлээн сүүнд хөрөнгө хийж тараг бүрнэ.'), ('pot', 'stove', 'Бүрэлдсэн таргийг боловсруулах', 'Таргийг буцалгаж цагаа гарган авдаг.'), ('curd', 'cloth', 'Цагааг шүүх', 'Шар сүүг шүүж аарц гарган авна.'), ('curd', 'mold', 'Аарцаа хэвлэх', 'Аарцыг шахаж хэлбэржүүлнэ.'), ('shaped', 'board', 'Ааруулаа дэлгэх', 'Хэвлэсэн аарцыг хатаана.')], 'Өрөм': [('milk', 'pot', 'Сүүгээ саванд юүлэх', 'Өрмийг сүүний тослог давхаргаас авна.'), ('pot', 'stove', 'Сүүг хөөрүүлэх', 'Тоглоомд хөөрүүлэх үйл явцыг товчилсон.'), ('pot', 'rest', 'Тунгаах', 'Тослог давхарга тогтоно.'), ('cream', 'bowl', 'Өрмөө авах', 'Тогтсон өрмийг салгаж авна.')], 'Тараг': [('milk', 'pot', 'Сүүгээ саванд юүлэх', 'Сүүг хөөрүүлнэ.'), ('pot', 'stove', 'Сүүг хөөрүүлэх', 'Тоглоомд хөөрүүлэх, хөргөхийг товчилсон.'), ('starter', 'pot', 'Хөрөнгө нэмэх', 'Бүлээн сүүнд хөрөнгө хольж бүрнэ.'), ('pot', 'wrap', 'Дулаан хучих', 'Дулаан орчинд тараг бүрэлдэнэ.')]}

def dairy_args(g):
    return dict(context=str(g['crafted']), milk=g['stock']['Сүү'], products=[dict(name=p, cost=cost, image=art('product_' + PRODUCT_ART[p]), steps=[dict(source=s, target=t, title=title, info=info) for s, t, title, info in STEPS[p]]) for p, (cost, _) in RECIPES.items()], milkArt=art('product_milk'), stoveArt=art('stove'), bowlArt=art('product_cream'), ready=g.get('finished_goods', {}))

def apply_dairy(g, event):
    if not isinstance(event, dict) or not g.get('campaign') or g['place'] != g['home'] or g.get('migration'):
        return False
    if event.get('context') != str(g['crafted']):
        return False
    p = event.get('product')
    if not isinstance(p, str) or p not in STEPS:
        return False
    if event.get('action') == 'take':
        return collect_finished(g, p)
    if event.get('action') != 'finish' or event.get('steps') != [s + ':' + t for s, t, _, _ in STEPS[p]]:
        return False
    if not craft(g, p):
        return False
    collect_finished(g, p)
    g['xp'] += 15
    return True

def draw_dairy(g):
    import streamlit as st
    import streamlit.components.v1 as components
    comp = components.declare_component('nuudel_dairy', path=str(Path(__file__).parent / 'dairy_component'))
    notice = st.session_state.pop('dairy_notice', None)
    if notice:
        st.toast(tr(notice))
    event = comp(**dairy_args(g), **component_language(), key='dairy_workshop', default=None)
    if not isinstance(event, dict) or not isinstance(event.get('nonce'), str) or event['nonce'] == st.session_state.get('dairy_nonce'):
        return
    st.session_state.dairy_nonce = event['nonce']
    if apply_dairy(g, event):
        st.session_state.dairy_notice = f"{event['product']} +1 · Агуулахад нэмэгдлээ!"
    else:
        st.session_state.dairy_notice = 'Сүү болон нөөцөө шалгаарай.'
    st.rerun()
