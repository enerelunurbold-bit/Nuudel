from i18n import tr, language, language_button
from progression import *
from interactive_activities import draw_activity
from collection import items_for, all_items, owned, total_owned, art_for, buy_collectible
from migration import init as init_migration, pasture
from migration_ui import draw_migration
import campaign as journey
from progression import assemble_home
from world_interaction import draw_hotspots
import streamlit as st
from pathlib import Path
from game import *
from gameplay import *
from scene import world_overlay, character
from media import url, stylesheet, STATIC
from regional import REGIONS, GRID, regional_upgrade, finish_local
from province_map import choose_province
from local_market import upgrade_market, sell_local
from wardrobe import CATALOG, DEFAULTS, upgrade_wardrobe, buy_outfit, wear, outfit_name, outfit_asset
ROOT = Path(__file__).parent
st.set_page_config(page_title=tr('НҮҮДЭЛ'), page_icon='🏕️', layout='wide')
st.markdown(stylesheet(), unsafe_allow_html=True)
from base64 import b64encode
from wardrobe import culture_style

def reset_session():
    for key in list(st.session_state.keys()):
        if key != 'language':
            del st.session_state[key]
if 'game' not in st.session_state:
    st.markdown(f'<style>.stApp{{background:linear-gradient(#102c3812,#102c3822),url({url("assets/world.jpg")}) center center / cover fixed !important}}</style>', unsafe_allow_html=True)
    with st.container(key='welcome'):
        with st.container(key='language_start'):
            language_button('switch_start')
        st.markdown(tr('<div class="launch-title">НҮҮДЭЛ</div>'), unsafe_allow_html=True)
    with st.container(border=True, key='setup'):
        st.caption(tr('Өөрийн нутаг, ястан, дээлээ сонгоод нүүдэлчин ахуйгаа эхлүүлээрэй.'))
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input(tr('Нэр'), key='setup_name', placeholder=tr('Нэрээ оруулна уу'))
            home = st.selectbox(tr('Төрсөн нутаг'), PROVINCES, key='setup_home', format_func=tr)
        with c2:
            gender = st.radio(tr('Дүр'), ['Эмэгтэй', 'Эрэгтэй'], horizontal=True, key='setup_gender', format_func=tr)
            culture = st.selectbox(tr('Ястан'), ['Халх', 'Казах', 'Дөрвөд', 'Баяд', 'Буриад', 'Дарьганга', 'Бусад'], key='setup_culture', format_func=tr)
        start = st.radio(tr('Эхлэх улирал'), SEASONS, horizontal=True, key='setup_season', format_func=tr)
        st.markdown(tr('<div class="setup-deel-label">Дээл</div>'), unsafe_allow_html=True)
        keys = list(CATALOG)
        if st.session_state.get('start_deel') not in CATALOG or st.session_state.get('last_setup_culture') != culture:
            st.session_state.start_deel = culture_style(culture) or 'ruby'
        st.session_state.last_setup_culture = culture
        for offset in (0,):
            for col, k in zip(st.columns(len(keys)), keys):
                with col:
                    with st.container(border=True):
                        st.image(str(STATIC / ('assets/' + (outfit_asset({'gender': gender}, k) + '.png'))), width=64)
                        st.button(tr(('✓ ' if st.session_state.start_deel == k else '') + CATALOG[k]['culture']), key='pick_' + k, use_container_width=True, on_click=lambda selected=k: st.session_state.update(start_deel=selected))
        choice = st.session_state.start_deel
        st.markdown(tr('<div class="setup-choice">Сонгосон: ' + CATALOG[choice]['culture'] + '</div>'), unsafe_allow_html=True)
        if st.button(tr('Тоглох'), use_container_width=True, type='primary'):
            g = upgrade(new(name.strip() or 'Тоглогч', home, start, culture))
            g['gender'] = gender
            g['default_name'] = not name.strip()
            chosen = choice if choice in CATALOG else culture_style(culture) or 'ruby'
            journey.enable(g)
            g['initial_outfit'] = chosen
            g['wardrobe'] = [chosen]
            g['outfit'] = chosen
            st.session_state.game = g
            st.rerun()
    st.stop()

def product_art(product):
    art = {'Сүү': 'milk', 'Ноос': 'wool', 'Ноолуур': 'cashmere', 'Ааруул': 'aaruul', 'Өрөм': 'cream', 'Тараг': 'yogurt'}[product]
    st.image(str(STATIC / ('assets/' + ('product_' + art + '.png'))), width=88)

def collection_card(g, item, shop=False):
    have = owned(g, item)
    with st.container(border=True, key=('shop_item_' if shop else 'album_item_') + item['id'].replace(':', '_')):
        st.image(str(STATIC / ('assets/' + (art_for(g, item) + '.png'))), width=90)
        st.markdown(tr('**' + item['name'] + '**'))
        if have:
            st.caption(tr('✓ Цуглуулсан'))
        elif shop:
            st.button(tr(f"Авах · ₮{item['price']:,}"), key='regional_buy_' + item['id'], disabled=g['money'] < item['price'], on_click=buy_collectible, args=(g, item['id']), use_container_width=True)
        else:
            st.markdown(tr('<span class="album-locked">🔒 Цуглуулаагүй</span>'), unsafe_allow_html=True)

@st.dialog(tr('ШИНЭ ТҮВШИН!'), dismissible=False)
def level_popup(g, level):
    language_button('switch_level_popup')
    st.markdown(tr(f'<div class="level-celebrate">★<br>ТҮВШИН {level} ДУУСЛАА!</div>'), unsafe_allow_html=True)
    st.markdown(tr(f'<div class="reward-amount">+₮{journey.REWARDS[level - 1]:,}</div>'), unsafe_allow_html=True)
    if st.button(tr('Шагнал авах'), key=f'popup_level_{level}', type='primary', use_container_width=True):
        journey.claim_stage(g, level)
        st.rerun()

@st.dialog(tr('ҮЙЛДВЭРЛЭЛ'), dismissible=False, width='large')
def production_popup(g):
    from dairy import draw_dairy
    language_button('switch_dairy_popup')
    if st.button(tr('← Буцах'), key='close_production'):
        st.session_state.production_open = False
        st.rerun()
    st.caption(tr('Сүүгээ цуглуулаад цагаан идээгээ сонго. Зураг дээрх эд зүйлийг заасан байр руу чирж, алхам бүрийг гүйцээ.'))
    st.caption(tr('Ааруул — хатаасан аарц. Өрөм — сүүний тослог давхарга. Тараг — исгэсэн сүүн бүтээгдэхүүн.'))
    if g['stock']['Сүү'] == 0:
        st.warning(tr('Шаардлагатай сүү байхгүй бол мал аж ахуйдаа буцаж, малаа арчилж сааль ав.'))
    draw_dairy(g)

def game_progress(value, text=''):
    from html import escape
    percent = max(0, min(100, float(value) * 100))
    st.markdown(tr(f'<div class="progress-label">{escape(str(text))}</div><div class="progress-track" role="progressbar" aria-valuenow="{percent:.1f}" aria-valuemin="0" aria-valuemax="100"><div class="progress-fill" style="width:{percent:.2f}%"></div></div>'), unsafe_allow_html=True)

def play():
    g = upgrade_wardrobe(upgrade_market(regional_upgrade(upgrade(st.session_state.game))))
    if st.session_state.get('activity_error'):
        st.toast(tr(st.session_state.pop('activity_error')))
    upgrade_progress(g)
    init_migration(g)
    from interactive_activities import automatic_rewards
    automatic_rewards(g)
    journey.update(g)
    latest = min(g['stage'], 8)
    previous_quiz = st.session_state.get('announced_quiz_level', latest)
    fresh_questions = journey.new_questions(g, previous_quiz)
    if fresh_questions:
        st.toast(tr(f'Монгол мэдлэг · Түвшин {fresh_questions[-1]}-ийн шинэ асуулт нээгдлээ!'), icon='✨')
        st.session_state.quiz_shown = fresh_questions[-1]
    st.session_state.announced_quiz_level = latest
    from html import escape
    with st.container(key='hud'):
        st.markdown(tr(f"""<div class="mini-hud"><span class="player-plaque">👤 {'__NUUDEL_PLAYER_NAME__'} · Түвшин {min(g['stage'], 8)}</span><strong>НҮҮДЭЛ</strong><span>🪙 ₮{g['money']:,}</span><span>🐑 {sum(g['herd'].values())}</span><span class="season-plaque">{season(g)} · {g.get('moves', 0)}/4 нүүдэл</span></div>""").replace('__NUUDEL_PLAYER_NAME__', escape(tr('Тоглогч') if g.get('default_name') else g['name'])), unsafe_allow_html=True)
        with st.container(key='shagai_hud'):
            with st.popover(tr('Шагай'), use_container_width=False):
                st.markdown(tr('**Дөрвөн бэрх**'))
                st.caption(tr('Түвшин бүрд нэг удаа шагай орхих боломжтой.'))
                if g['shagai_stage'] == g['stage'] and g.get('roll'):
                    for index, (col, face) in enumerate(zip(st.columns(4), g['roll'])):
                        with col, st.container(key=f'shagai_face_{index}'):
                            st.image(str(STATIC / ('assets/' + ({'Морь': 'horse', 'Тэмээ': 'camel', 'Хонь': 'sheep', 'Ямаа': 'goat'}[face] + '.png'))), width=48)
                            st.caption(tr(face))
                    st.caption(tr('Дөрвөн бэрх буулаа!' if len(set(g['roll'])) == 4 else 'Дараагийн түвшинд дахин орхиорой.'))
                st.button(tr('Шагай орхих'), key='daily_shagai', disabled=g['stage'] == g['shagai_stage'], on_click=shagai, args=(g,))
        with st.container(key='language_game'):
            language_button('switch_game')
        with st.container(key='quick_controls'):
            if st.button(tr('Гарах'), key='exit_confirm', use_container_width=True):
                st.session_state.exit_pending = True
            if st.session_state.get('exit_pending'):
                st.caption(tr('Гарвал тоглоомын явц устна.'))
                if st.button(tr('Гарахыг баталгаажуулах'), key='confirm_exit'):
                    reset_session()
                    st.rerun(scope='app')
                if st.button(tr('Үргэлж тоглох'), key='cancel_exit'):
                    st.session_state.exit_pending = False
                    st.rerun()
    from unlocks import available, REQUIREMENTS, PAGES, reward_events, newly_unlocked
    unlocked = available(g)
    previous = st.session_state.get('reward_snapshot')
    if previous:
        for event in reward_events(dict(previous, unlocked=list(unlocked)), g):
            st.toast(tr(event), icon='✨')
    st.session_state.reward_snapshot = {'money': g['money'], 'xp': g['xp'], 'unlocked': list(unlocked)}
    new_pages, seen = newly_unlocked(g, st.session_state.get('seen_unlocks'))
    st.session_state.seen_unlocks = seen
    for feature in new_pages:
        st.toast(tr(f'Шинэ боломж нээгдлээ! · {feature}'), icon='🔓')
    if new_pages:
        nav_art = dict(zip(PAGES, ['home', 'market', 'farm', 'map', 'quest', 'culture', 'move']))
        selectors = ','.join(('.st-key-menu_' + nav_art[p] + ' button' for p in new_pages))
        st.markdown(tr('<style>@keyframes unlockGlow{0%,100%{filter:none}50%{filter:brightness(1.2);box-shadow:0 0 18px #f7ce66}}' + selectors + '{animation:unlockGlow .8s ease-in-out 3!important}</style>'), unsafe_allow_html=True)
    page = st.session_state.get('nav', 'Миний гэр')
    if g['migration']:
        page = 'Нүүдэл'
        st.session_state.update(nav=page, inside=False, wardrobe_open=False)
    if page not in unlocked:
        page = 'Зах' if g['place'] != g['home'] else 'Миний гэр'
        st.session_state.nav = page
    with st.container(key='navigation'):
        for col, p, asset in zip(st.columns(len(PAGES)), PAGES, ['home', 'market', 'farm', 'map', 'quest', 'culture', 'move']):
            with col, st.container(key='menu_' + asset):
                st.button(tr(('🔒 ' if p not in unlocked else '') + p + (f' · {len(journey.pending_questions(g))}' if p == 'Даалгавар' and journey.pending_questions(g) else '')), key='go_' + asset, disabled=p not in unlocked or (bool(g['migration']) and p != 'Нүүдэл'), help=tr('Түгжээтэй: ' + REQUIREMENTS.get(p, 'Нутагтаа буцах') if p not in unlocked else p), type='primary' if p == page else 'secondary', on_click=lambda target=p: st.session_state.update(nav=target, assembly_first=False), use_container_width=True)
    full_world = page == 'Миний гэр'
    room = page == 'Миний гэр' and st.session_state.get('inside', False) and g['ger_reward']
    tint = '#ffffff00'
    from migration import camp_field
    if full_world:
        artwork = world_overlay(g, inside=room)
        field = 'ger_interior' if room else camp_field(g)
        background = url(f'scene/{field}.webp')
        st.markdown(f'<style>.stApp{{background: url(data:image/svg+xml;base64,{artwork}) center center / cover fixed, url({background}) center center / cover fixed !important}}</style>', unsafe_allow_html=True)
    elif page == 'Нүүдэл':
        st.markdown('<style>.stApp{background:#8cae79!important}</style>', unsafe_allow_html=True)
    else:
        from migration import camp_art
        field = camp_art(g, choice=g.get('travel_rest',0)) if g['place'] != g['home'] else camp_field(g)
        backdrop = url(f'assets/{field}.jpg')
        st.markdown(f'<style>.stApp{{background: url({backdrop}) center center / cover fixed !important}}</style>', unsafe_allow_html=True)
    if st.session_state.get('travel_arrival'):
        st.toast(tr(st.session_state.pop('travel_arrival') + ' · Аймгийн зах нээгдлээ!'), icon='✅')
    if g['notice'].endswith((' авлаа.', ' цуглуулгад нэмэгдлээ.', ' шүүгээнд нэмэгдлээ.')):
        g['notice'] = ''
    if g['notice'] in ('Дарааллыг дахин шалгаарай.', 'Дахин оролдоорой.', 'Бүтээгдэхүүнийг 3 өдөр тутам цуглуулна.', 'Бүтээгдэхүүнийг 4 өдөр тутам цуглуулна.') and g['notice'] != st.session_state.get('last_hint'):
        st.toast(tr(g['notice']))
        st.session_state.last_hint = g['notice']
    g['notice'] = ''
    for message in st.session_state.pop('animal_purchase_notices', []):
        st.toast(tr(message), icon='✅')

    def buy_with_feedback(item):
        if item in ANIMALS:
            message = animal_purchase_message(g, item)
            if message:
                st.session_state.setdefault('animal_purchase_notices', []).append(message)
        else:
            purchase(g, item)

    def buy_button(item):
        price = ITEMS[item] if item in ITEMS else animal_price(g, item)
        owned = item in g['items']
        locked = item in ITEMS and item != 'Гэр' and (not g['ger_reward']) or (item in ANIMALS and ('Зах' not in unlocked or len(g['items']) < 6))
        st.button(tr('✓ ' + item if owned else f'{item} · ₮{price:,}'), key='buy_' + item, disabled=owned or locked or g['money'] < price, use_container_width=True, on_click=buy_with_feedback, args=(item,), help=tr('Авах боломжгүй: мөнгө хүрэлцэхгүй.' if g['money'] < price and (not owned) else None))
    if page == 'Миний гэр':
        left, right = st.columns([2.5, 1], gap='medium')
        with left:
            with st.container(key='world_controls'):
                st.caption(tr(f"{g['place']} · {g['culture']}"))
            if not room:
                with st.container(key='wardrobe_controls'):
                    st.button(tr('Хувцас хаах' if st.session_state.get('wardrobe_open', False) else 'Хувцас'), key='open_wardrobe', on_click=lambda: st.session_state.update(wardrobe_open=not st.session_state.get('wardrobe_open', False)), use_container_width=True)
            if not room and st.session_state.get('wardrobe_open', False):
                with st.container(border=True, key='wardrobe_panel'):
                    head, close = st.columns([5, 1])
                    head.markdown(tr('<div class="wardrobe-heading">ХУВЦАСНЫ ТӨРӨЛ</div>'), unsafe_allow_html=True)
                    close.button(tr('✕'), key='close_wardrobe', on_click=lambda: st.session_state.update(wardrobe_open=False), use_container_width=True)
                    a, b = st.columns([1, 2])
                    with a, st.container(key='wardrobe_preview'):
                        st.image(str(STATIC / ('assets/' + (character(g) + '.png'))), width=155)
                        st.markdown(tr('<div class="wardrobe-worn">Өмссөн: ' + outfit_name(g['outfit']) + '</div>'), unsafe_allow_html=True)
                    with b:
                        options = list(CATALOG)
                        for idx in range(0, len(options), 3):
                            for col, key in zip(st.columns(3), options[idx:idx + 3]):
                                with col, st.container(key='outfit_card_' + key):
                                    current = g['outfit'] == key
                                    locked = key not in g['wardrobe']
                                    st.markdown(tr('<span class="outfit-state ' + ('selected' if current else 'locked' if locked else 'owned') + '">' + ('✓' if current else '🔒' if locked else ' ') + '</span>'), unsafe_allow_html=True)
                                    st.image(str(STATIC / ('assets/' + (outfit_asset(g, key) + '.png'))), width=85)
                                    st.button(tr(CATALOG[key]['culture']), key='wear_' + key, disabled=current or locked, on_click=wear, args=(g, key), use_container_width=True, help=tr('Нутгийн захаас авна' if locked else None))
        with right, st.container(key='world_right'):
            with st.container(border=True, key='world_shop'):
                st.subheader(tr('Тавилгын зах'))
                if 'Гэр' not in g['items']:
                    st.caption(tr('Гэрээ худалдаж аваад угсар. Дараа нь таван тавилга авч гэрээ тохижуул.'))
                elif not g['ger_reward']:
                    st.caption(tr('Гэрээ угсрах: сумаар заасан товчийг дарааллаар дарна.'))
                elif len(g['items']) < 6:
                    st.caption(tr('Таван тавилгаа худалдаж авбал зах нээгдэнэ.'))
                else:
                    st.caption(tr('Мал худалдаж авах, өвс авах бол Зах руу очно.'))
                game_progress(len(g['items']) / 6, text=f"Тохижилт {len(g['items'])}/6")
                asset_names = {'Гэр': 'ger', 'Ор': 'bed', 'Зуух': 'stove', 'Ширээ': 'table', 'Авдар': 'chest', 'Хивс': 'rug'}
                with st.container(border=True, key='ger_purchase_card'):
                    st.image(str(STATIC / ('assets/ger.png')), width=86)
                    a, b, c = st.columns(3)
                    with a:
                        st.button(tr('Гэрээс гарах' if room else 'Гэрт орох'), key='enter_ger', disabled=not g['ger_reward'], on_click=lambda: st.session_state.update(inside=not st.session_state.get('inside', False), wardrobe_open=False), use_container_width=True)
                    with b:
                        buy_button('Гэр')
                    with c:
                        st.button(tr('✓ Угсарсан' if g['ger_reward'] else 'Гэр угсрах'), key='go_assembly', disabled='Гэр' not in g['items'] or g['ger_reward'], on_click=lambda: st.session_state.update(assembly_open=True, inside=False, wardrobe_open=False), use_container_width=True, type='primary')
                    if 'Гэр' in g['items'] and (not g['ger_reward']):
                        st.caption(tr('Гэрээ угсарсны дараа тавилга авах боломжтой.'))
                if 'Гэр' in g['items'] and (not g['ger_reward']) and st.session_state.get('assembly_open'):
                    with st.container(border=True, key='home_assembly'):
                        st.markdown(tr('**Гэр угсрах**'))
                        game_progress(g['ger_step'] / 6, text=f"Угсралт {g['ger_step']}/6")
                        for step, label in enumerate(GER_STEPS):
                            if step < g['ger_step']:
                                st.markdown(tr(f'<div class="assembly-done">✓ {step + 1}. {label}</div>'), unsafe_allow_html=True)
                            elif step == g['ger_step']:
                                st.markdown(tr('<div class="assembly-arrow">↓</div>'), unsafe_allow_html=True)
                                st.button(tr(f'{step + 1}. {label}'), key=f'ger_step_{step}', on_click=assemble_home, args=(g, step), type='primary', use_container_width=True)
                            else:
                                st.button(tr(f'{step + 1}. {label}'), key=f'ger_step_{step}', disabled=True, use_container_width=True)
                furniture = list(ITEMS)[1:]
                for offset in range(0, len(furniture), 2):
                    for col, item in zip(st.columns(2), furniture[offset:offset + 2]):
                        with col, st.container(border=True):
                            st.image(str(STATIC / ('assets/' + (asset_names[item] + '.png'))), width=56)
                            buy_button(item)
    elif page == 'Нүүдэл':
        with st.container(key='migration_world'):
            draw_migration(g)
    elif page == 'Мал аж ахуй':
        with st.container(key='farm_activity'):
            left, right = st.columns(2)
            left.button(tr('Зах руу очих'), key='farm_market', on_click=lambda: st.session_state.update(nav='Зах'), use_container_width=True)
            right.button(tr('Үйлдвэрлэл'), key='open_production_button', on_click=lambda: st.session_state.update(production_open=True), use_container_width=True, type='primary')
            st.caption(tr(f'Бэлчээр: {pasture(g)}% · ' + 'Өвс, ус хоёрыг саванд өг. Дараа нь мал бүрийн зураг дээр дарж бүтээгдэхүүн ав. Бүгдээс авбал дахин арчилж болно.'))
            draw_activity(g, 'care')
    elif page == 'Зах':
        with st.container(key='market_page'):
            if g['place'] != g['home']:
                st.markdown(tr(f"""<div class="section-plaque">{escape(g['place'].upper())} · АЙМГИЙН ЗАХ</div>"""), unsafe_allow_html=True)

                def go_home():
                    journey.return_home(g)
                    st.session_state.update(nav='Миний гэр', inside=False)
                st.button(tr('← Нутаг буцах'), key='market_return_home', on_click=go_home)
                with st.container(border=True, key='regional_shop'):
                    st.markdown(tr('### ' + g['place'] + ' · Аймгийн онцлох бүтээгдэхүүн'))
                    st.caption(tr('Энэ захад зөвхөн тухайн аймгийн онцлох бараа байна. Мал, өвс, үйлдвэрлэл авах бол нутагтаа буц.'))
                    entries = items_for(g['place'])
                    game_progress(sum((owned(g, item) for item in entries)) / len(entries), text=f'Цуглуулга {sum((owned(g, item) for item in entries))}/{len(entries)}')
                    for col, item in zip(st.columns(len(entries)), entries):
                        with col:
                            collection_card(g, item, shop=True)
                    st.caption(tr('Барааны үнэ, худалдах боломж нь тоглоомын зохиомж.'))
            else:
                st.markdown(tr('<div class="section-plaque">ЗАХ</div>'), unsafe_allow_html=True)
                st.button(tr('← Буцах'), key='market_back', on_click=lambda: st.session_state.update(nav='Миний гэр'))
                market_section = st.segmented_control('', ['Мал ба өвс', 'Захиалга', 'Агуулах ба борлуулалт', 'Нутгийн бараа'], default='Мал ба өвс', key='market_section', format_func=tr, label_visibility='collapsed', selection_mode='single') or 'Мал ба өвс'
                if market_section == 'Мал ба өвс':
                    with st.container(border=True, key='market_panel'):
                        st.subheader(tr('Таван хошуу мал'))
                        st.caption(tr('Нэг удаа дарахад нэг мал худалдаж авна. Өвс нь мал арчлахад хэрэглэгдэнэ.'))
                        st.markdown(tr(f"**Нийт мал: {sum(g['herd'].values())}**"))
                        st.caption(tr(g['place'] + ' · Нутгийн малын зах'))
                        if len(g['items']) < 6:
                            st.caption(tr('Гэрээ бүрэн тохижуулсны дараа нээгдэнэ.'))
                        animal_art = dict(zip(['Хонь', 'Ямаа', 'Адуу', 'Үхэр', 'Тэмээ'], ['sheep', 'goat', 'horse', 'cow', 'camel']))
                        for offset in range(0, len(ANIMALS), 3):
                            for col, a in zip(st.columns(3), list(ANIMALS)[offset:offset + 3]):
                                with col:
                                    with st.container(border=True):
                                        st.image(str(STATIC / ('assets/' + (animal_art[a] + '.png'))), width=86)
                                        st.markdown(tr(f"**Тоо: {g['herd'][a]}**"))
                                        buy_button(a)
                                        discount = animal_discount(g['place'], a)
                                        if discount:
                                            st.caption(tr('Нутгийн хямдрал ✓'))

                        def hay():
                            if g['money'] >= 25000:
                                g['money'] -= 25000
                                g['hay'] += 10
                                tick(g, 0)
                                g['notice'] = ''
                                st.session_state.hay_notice = True
                        st.caption(tr(f"Нөөцөд байгаа өвс: {g['hay']}"))
                        if st.session_state.pop('hay_notice', False):
                            st.toast(tr('+10 нэгж өвс · −₮25,000'), icon='🌾')
                        st.button(tr('10 нэгж өвс · ₮25,000'), disabled=g['money'] < 25000, on_click=hay, use_container_width=True)
                if market_section == 'Захиалга':
                    with st.container(border=True, key='order_board'):
                        st.caption(tr(f"Хүргэсэн захиалга: {g['orders_done']}"))
                        st.caption(tr('Захиалгын хэрэгцээ болон агуулахын нөөцөө харьцуул. Бүтээгдэхүүнээ хайрцагт хийж, бүгд бүрдсэн үед хүргэ.'))
                        _, required, _ = current_order(g)
                        missing = {p: n - g['stock'][p] for p, n in required.items() if g['stock'][p] < n}
                        if missing:
                            st.markdown(tr('**Дутуу бүтээгдэхүүн:** ' + ', '.join((f'{p} × {n}' for p, n in missing.items()))))
                            st.caption(tr('Сүү, ноос, ноолуурыг мал аж ахуйгаас авна. Ааруул, өрөм, таргийг үйлдвэрлэлийн хэсэгт хийнэ.'))
                            if 'Мал аж ахуй' in unlocked:
                                a, b = st.columns(2)
                                a.button(tr('Малаа арчилж бүтээгдэхүүн авах →'), key='order_go_farm', on_click=lambda: st.session_state.update(nav='Мал аж ахуй', production_open=False), use_container_width=True)
                                if any((p in RECIPES for p in missing)):
                                    b.button(tr('Цагаан идээ хийх →'), key='order_go_dairy', on_click=lambda: st.session_state.update(nav='Мал аж ахуй', production_open=True), use_container_width=True)
                        else:
                            st.caption(tr('Бүх бүтээгдэхүүн хүрэлцэж байна. Хайрцгаа дүүргээд хүргээрэй.'))
                        draw_activity(g, 'order')
                if market_section == 'Агуулах ба борлуулалт':
                    with st.container(border=True, key='stock_board'):
                        st.markdown(tr('### Агуулах'))
                        st.caption(tr('Агуулахаас бүтээгдэхүүн тус бүрийг шууд зарж болно. Захиалгад хэрэгтэй бүтээгдэхүүнээ хадгалаарай.'))
                        for offset in range(0, len(g['stock']), 3):
                            for col, (product, n) in zip(st.columns(3), list(g['stock'].items())[offset:offset + 3]):
                                with col, st.container(border=True, key='stock_card_' + str(list(g['stock']).index(product))):
                                    product_art(product)
                                    st.markdown(tr('**' + product + '** · ' + str(n)))
                                    price = 28000 if REGIONS[g['place']]['product'] == product else 18000
                                    st.caption(tr(f'₮{price:,} / нэгж'))
                                    st.button(tr('Борлуулах'), key='market_sell_' + product, disabled=n < 1, on_click=sell_local, args=(g, product), use_container_width=True)
                if market_section == 'Нутгийн бараа':
                    with st.container(border=True, key='home_specialties'):
                        st.markdown(tr('### ' + g['home'] + ' · Нутгийн онцлох бүтээгдэхүүн'))
                        entries = items_for(g['home'])
                        for col, item in zip(st.columns(len(entries)), entries):
                            with col:
                                collection_card(g, item, shop=True)
    elif page == 'Аялал':
        from travel_adventure import draw_trip, can_travel
        left, right = st.columns([1.35, 1], gap='medium')
        with left, st.container(border=True, key='travel_panel'):
            st.subheader(tr('Монгол орноор аялах'))
            st.caption(tr('Аймгаа газрын зураг дээр сонго. Баруун талд аяллаа бэлтгэнэ. Нутаг буцах үнэгүй.'))
            destination = choose_province(g)
            game_progress(len(g['visited']) / 21, text=f"Аялсан аймаг {len(g['visited'])}/21")
            if g['place'] != g['home']:
                def travel_home():
                    journey.return_home(g)
                    st.session_state.update(nav='Миний гэр', inside=False)
                st.button(tr('Нутаг буцах'), key='travel_return', on_click=travel_home)
        with right, st.container(border=True, key='local_panel'):
            st.markdown(tr('### ' + destination + ' · Аймгийн зах'))
            entries = items_for(destination)
            for col, item in zip(st.columns(len(entries)), entries):
                with col:
                    st.image(str(STATIC / ('assets/' + art_for(g,item) + '.png')), width=68)
                    st.caption(tr(item['name'] + ' · ' + f"₮{item['price']:,}"))
            if destination == g['place']:
                st.caption(tr('Та энэ аймагт байна. Өөр аймаг сонгоорой.'))
                st.button(tr('Аймгийн зах'), key='visit_market', on_click=lambda: st.session_state.update(nav='Зах'))
            elif destination == g['home']:
                st.caption(tr('Нутаг буцах товчийг ашиглана уу.'))
            elif can_travel(g,destination):
                draw_trip(g,destination)
            else:
                st.warning(tr('Аяллын төлбөр ₮100,000. Мөнгөө болон түвшний шаардлагаа шалгаарай.'))
    elif page == 'Даалгавар':
        with st.container(key='quest_page'):
            st.markdown(tr('<div class="section-plaque">ДААЛГАВАР</div>'), unsafe_allow_html=True)
            st.button(tr('← Буцах'), key='quest_back', on_click=lambda: st.session_state.update(nav='Зах' if g['place'] != g['home'] else 'Миний гэр'))
            quest_section = st.segmented_control('', ['Аяллын түвшин', 'Монгол мэдлэг'], default='Аяллын түвшин', key='quest_section', format_func=lambda label: tr(label + (f' · {len(journey.pending_questions(g))} шинэ' if label == 'Монгол мэдлэг' and journey.pending_questions(g) else '')), label_visibility='collapsed', selection_mode='single') or 'Аяллын түвшин'
            if quest_section == 'Аяллын түвшин':
                st.caption(tr('Зорилгоо биелүүлж түвшин ахина. Цаг хүлээхгүй. Дараагийн хийх үйлдлээ доорх товчоор нээнэ.'))
                from journey_board import board_html, next_action
                st.markdown(tr(board_html(g)), unsafe_allow_html=True)
                destination = next_action(g)
                if destination:
                    with st.container(key='journey_continue'):
                        st.button(tr('Үргэлжлүүлэх · ' + destination + ' →'), key='journey_continue_button', on_click=lambda target=destination: st.session_state.update(nav=target, assembly_first=False), type='primary', use_container_width=True)
            else:
                with st.container(border=True, key='daily_board'):
                    latest = min(g['stage'], 8)
                    pending = journey.pending_questions(g)
                    stage = st.session_state.get('quiz_shown')
                    if stage not in range(1, latest + 1) or (st.session_state.get('quiz_latest') != latest and stage in g['quiz_answers']):
                        stage = pending[0] if pending else latest
                    st.session_state.quiz_latest = latest
                    st.session_state.quiz_shown = stage
                    q, options, correct, explanation = journey.QUESTIONS[stage - 1]
                    st.markdown(tr('<div class="knowledge-plaque">МОНГОЛ МЭДЛЭГ</div>'), unsafe_allow_html=True)
                    st.caption(tr('Түвшин ахих бүрд шинэ асуулт нээгдэнэ. Нэг асуултад нэг удаа хариулна.'))
                    game_progress(len(g['quiz_answers']) / 8, text=f"Мэдлэгийн аялал · {len(g['quiz_answers'])}/8")
                    st.markdown(tr(f"""<div class="knowledge-question"><small>Түвшин {stage} {('· ШИНЭ' if stage in pending else '')}</small><br>{escape(q)}</div>"""), unsafe_allow_html=True)
                    answered = g['quiz_answers'].get(stage)
                    for i, (col, option) in enumerate(zip(st.columns(3), options)):
                        with col, st.container(key=f"quiz_{('correct' if answered is not None and i == correct else 'wrong' if answered == i else 'choice')}_{stage}_{i}"):
                            st.button(tr(('✓ ' if answered is not None and i == correct else '✕ ' if answered == i else '') + option), key=f'quiz_{stage}_{i}', disabled=answered is not None, on_click=journey.answer, args=(g, stage, i), use_container_width=True)
                    if answered is not None:
                        st.markdown(tr(f"""<div class="knowledge-feedback {('right' if answered == correct else 'wrong')}"><b>{('Зөв! +10 XP' if answered == correct else 'Зөв хариулт: ' + escape(options[correct]))}</b><br>{escape(explanation)}</div>"""), unsafe_allow_html=True)
                        if pending:
                            st.button(tr('Дараагийн асуулт →'), key='quiz_next', on_click=lambda target=pending[0]: st.session_state.update(quiz_shown=target), type='primary')
                        else:
                            st.caption(tr('Бүх асуултад хариулсан!' if latest == 8 else 'Дараагийн түвшинд шинэ асуулт нээгдэнэ.'))
    else:
        with st.container(key='collection_page'):
            st.markdown(tr('<div class="section-plaque">ЦУГЛУУЛГА</div>'), unsafe_allow_html=True)
            st.button(tr('← Буцах'), key='album_back', on_click=lambda: st.session_state.update(nav='Миний гэр'))
            game_progress(total_owned(g) / len(all_items()), text=f'Нийт {total_owned(g)}/{len(all_items())}')
            st.caption(tr('Аялж худалдаж авсан бараа энд цугларна. Дээл авбал хувцасны шүүгээнд нэмэгдэнэ.'))
            st.caption(tr('Зөвхөн тухайн аймгийн захаас худалдаж авсан зүйлс цуглуулгад тооцогдоно. Эхний дээл тооцогдохгүй.'))
            province = st.selectbox(tr('Аймаг'), PROVINCES, index=PROVINCES.index(g['place']), key='album_province', format_func=tr)
            entries = items_for(province)
            game_progress(sum((owned(g, item) for item in entries)) / len(entries), text=f'{province} · {sum((owned(g, item) for item in entries))}/{len(entries)}')
            for col, item in zip(st.columns(len(entries)), entries):
                with col:
                    collection_card(g, item)
            st.caption(tr('Бүрэн цуглуулсан аймагт 25 XP нэг удаа олгоно.'))
            for offset in range(0, 21, 3):
                for col, province in zip(st.columns(3), PROVINCES[offset:offset + 3]):
                    with col, st.container(border=True):
                        entries = items_for(province)
                        n = sum((owned(g, item) for item in entries))
                        st.markdown(tr('**' + province + '**'))
                        game_progress(n / len(entries), text=f'{n}/{len(entries)}')
            st.caption(tr('Зураг болон захын бараа нь тоглоомын зориулалттай; албан ёсны аймгийн брэндийн жагсаалт биш.'))
    if g['stage_rewards']:
        level_popup(g, g['stage_rewards'][0])
    elif page == 'Мал аж ахуй' and st.session_state.get('production_open'):
        production_popup(g)
    if page == 'Миний гэр':
        with st.container(key='world_hotspots'):
            draw_hotspots(g, room)
play()
