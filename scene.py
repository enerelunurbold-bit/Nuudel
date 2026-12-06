from game import season
from wardrobe import CATALOG, culture_style
from html import escape
from pathlib import Path
from functools import lru_cache
from media import STATIC
import base64
import math
import random
import re
import json
SPRITE_SIZES=json.loads((Path(__file__).parent/"scene_sizes.json").read_text())

@lru_cache(maxsize=None)
def sprite_data(name):
    return base64.b64encode((STATIC / 'scene' / (name + '.webp')).read_bytes()).decode()

@lru_cache(maxsize=4)
def landscape_data(name):
    return base64.b64encode((STATIC / "assets" / (name + ".jpg")).read_bytes()).decode()

def sprite(name, x, y, w, h):
    return f'<image xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/webp;base64,{sprite_data(name)}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMax meet"/>'

def character(g):
    base = 'woman' if g.get('gender') == 'Эмэгтэй' else 'man'
    outfit = g.get('outfit')
    if outfit in CATALOG and outfit in g.get('wardrobe', []):
        return base + '_' + outfit
    style = g.get('initial_outfit') or culture_style(g.get('culture')) or 'ruby'
    if style not in CATALOG: style = 'ruby'
    return base + '_' + style


PALETTES = {
    'Хавар': {'sky1': '#d8ecff', 'sky2': '#fbfdf7', 'sun': '#fff3bf', 'mountain': '#89a4a0', 'hill': '#95bb72', 'land1': '#a3c977', 'land2': '#7fb660', 'accent': '#dca4bf', 'path': '#d8c2a4'},
    'Зун': {'sky1': '#bfe6ff', 'sky2': '#f9fcff', 'sun': '#ffe5a8', 'mountain': '#769792', 'hill': '#7caf5f', 'land1': '#8fbe64', 'land2': '#69a74d', 'accent': '#f7df8a', 'path': '#ceb08f'},
    'Намар': {'sky1': '#f2d9b5', 'sky2': '#fff6ea', 'sun': '#ffd18f', 'mountain': '#9c8f80', 'hill': '#be9565', 'land1': '#cfa55f', 'land2': '#b68445', 'accent': '#d8b06b', 'path': '#d9b188'},
    'Өвөл': {'sky1': '#dcecff', 'sky2': '#ffffff', 'sun': '#fff5d5', 'mountain': '#9ab0c5', 'hill': '#d6e1ea', 'land1': '#eef3f6', 'land2': '#dce7ef', 'accent': '#ffffff', 'path': '#dfe4ea'},
}

def animal_placements(g):
    animals = {'Хонь': 'sheep', 'Ямаа': 'goat', 'Адуу': 'horse', 'Үхэр': 'cow', 'Тэмээ': 'camel'}
    # Stable staggered pasture positions, sorted by depth; no objects below the canvas.
    slots=[(625,242),(765,254),(690,278),(810,295),(580,294),(745,326),(635,345),(825,365),(700,390),(565,390),(770,393),(860,325),(860,395),(595,220),(720,222),(835,225),(70,290),(100,350),(48,390),(145,390),(62,225),(115,240),(55,330),(180,380),(860,272)]
    animals_to_draw=[]
    for animal,n in g['herd'].items():
        for k in range(min(n,5)):
            animals_to_draw.append(animals[animal])
    placements=[]
    for asset,(cx,foot) in zip(animals_to_draw,slots):
        factor=.72+(foot-220)/400
        w=({'horse':88,'camel':90,'cow':84,'sheep':65,'goat':64}[asset])*factor
        h=({'horse':89,'camel':92,'cow':76,'sheep':65,'goat':72}[asset])*factor
        placements.append((foot,asset,cx,w,h))
    return sorted(placements)

def scene(g, inside=False, show_label=True, duo=False, world_layout=False, motion=False, overlay=False):
    s = season(g)
    p = PALETTES[s]
    a = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 430">
<defs>
 <linearGradient id="skygrad" x2="0" y2="1"><stop stop-color="{p['sky1']}"/><stop offset="1" stop-color="{p['sky2']}"/></linearGradient>
 <linearGradient id="groundgrad" x2="0" y2="1"><stop stop-color="{p['land1']}"/><stop offset="1" stop-color="{p['land2']}"/></linearGradient>
 <radialGradient id="woodfloor"><stop stop-color="#f4d4a1"/><stop offset="1" stop-color="#bd824d"/></radialGradient>
</defs>
<rect width="900" height="430" fill="url(#skygrad)"/>
<circle cx="760" cy="70" r="34" fill="{p['sun']}"/>
<path d="M0 195 L120 85 250 155 420 55 600 170 770 78 900 170 V430 H0Z" fill="{p['mountain']}"/>
<path d="M90 112 L120 85 155 112 122 100Z M392 83 L420 55 456 84 422 73Z M742 102 L770 78 804 102 770 95Z" fill="#f9f7f2" opacity=".85"/>
<path d="M0 225 Q140 175 260 220 T520 210 T900 198 V430 H0Z" fill="{p['hill']}" opacity=".55"/>
<path d="M0 255 Q170 210 350 248 T700 238 T900 228 V430 H0Z" fill="url(#groundgrad)"/>
<path d="M900 330 Q770 302 700 342 T525 430 H625 Q735 378 778 352 T900 345" fill="{p['path']}" opacity=".95"/>
<path d="M0 312 Q220 282 450 312 T900 300 V430 H0Z" fill="{p['land2']}" opacity=".35"/>
''']

    for x, y, sx in [(135, 72, 1.0), (325, 95, 0.82), (620, 62, 1.12)]:
        a.append(f'<g fill="#fffdf6" opacity=".82" transform="translate({x},{y}) scale({sx})"><ellipse cx="0" cy="0" rx="42" ry="12"/><ellipse cx="-16" cy="-8" rx="20" ry="15"/><ellipse cx="18" cy="-6" rx="22" ry="14"/></g>')

    rng = random.Random(54)
    for i in range(110):
        x, y = rng.randrange(900), rng.randrange(255, 430)
        scale = .45 + (y-250)/180
        if s == 'Өвөл':
            a.append(f'<ellipse cx="{x}" cy="{y}" rx="{7*scale}" ry="{2*scale}" fill="#a7c4d9" opacity=".28"/>')
        else:
            color = '#a17e43' if s == 'Намар' else '#587f43'
            a.append(f'<path d="M{x} {y} q-5 -{7*scale} -8 -{9*scale} M{x} {y} q0 -{12*scale} 3 -{14*scale} M{x} {y} q4 -{8*scale} 9 -{9*scale}" stroke="{color}" stroke-width="1.2" opacity=".48" fill="none"/>')
    if s in ('Хавар','Зун'):
        for i in range(48 if s=='Хавар' else 25):
            x,y=rng.randrange(900),rng.randrange(275,425)
            color=['#fff1bd','#fff9ee','#e7a7c3','#b7a6df'][i%4]
            a.append(f'<path d="M{x} {y} v-8" stroke="#63834b"/><g fill="{color}"><circle cx="{x-2}" cy="{y-8}" r="2.5"/><circle cx="{x+2}" cy="{y-8}" r="2.5"/><circle cx="{x}" cy="{y-11}" r="2.5"/></g><circle cx="{x}" cy="{y-8}" r="1.4" fill="#e5ab4a"/>')
    elif s=='Намар':
        for x,y in [(72,305),(830,288),(110,385)]:
            a.append(f'<ellipse cx="{x}" cy="{y+4}" rx="23" ry="7" fill="#806333" opacity=".19"/><path d="M{x-20} {y} Q{x-24} {y-14} {x-8} {y-22} Q{x} {y-30} {x+10} {y-22} Q{x+25} {y-14} {x+20} {y}Z" fill="#d9b46a" stroke="#a98346"/><path d="M{x-14} {y-3} l7 -18 m1 19 l6 -22 m1 22 l6 -19 m1 19 l6 -13" stroke="#f4d48e" fill="none"/>')
    else:
        for x,y in [(55,285),(780,265),(100,400),(840,393)]:
            a.append(f'<path d="M{x-35} {y} Q{x-15} {y-12} {x} {y-10} T{x+35} {y} Q{x} {y+9} {x-35} {y}Z" fill="#ffffff" opacity=".85"/>')
        for i in range(50):
            a.append(f'<circle cx="{rng.randrange(900)}" cy="{rng.randrange(430)}" r="{rng.choice([1,1.5,2])}" fill="#fff" opacity=".65"/>')

    if overlay:
        a = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 900 430">']
    if not overlay and not (inside and 'Гэр' in g['items']):
        from migration import camp_field
        data = landscape_data(camp_field(g))
        a.append(f'<image xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/jpeg;base64,{data}" width="900" height="430" preserveAspectRatio="xMidYMid slice"/>')
    if motion and not (inside and 'Гэр' in g['items']):
        # Ambient effects are browser-side SVG animations, not game ticks.
        for i,(x,y) in enumerate([(90,48),(340,70),(640,38)]):
            a.append(f'<g opacity=".28"><ellipse cx="{x}" cy="{y}" rx="38" ry="9" fill="#fff"/><ellipse cx="{x-8}" cy="{y-6}" rx="22" ry="12" fill="#fff"/><animateTransform attributeName="transform" type="translate" values="0 0;55 0;0 0" dur="{38+i*9}s" repeatCount="indefinite"/></g>')
    if world_layout and not (inside and 'Гэр' in g['items']):
        a.append('<g transform="translate(30 85) scale(.69)">')
    if inside and 'Гэр' in g['items']:
        if not overlay:
            data=landscape_data('ger_interior')
            a.append(f'<image xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/jpeg;base64,{data}" width="900" height="430" preserveAspectRatio="none"/>')
        furniture=[('Хивс','rug',286,318,300,109),('Авдар','chest',318,205,115,110),('Ор','bed',35,218,195,160),('Ширээ','table',489,245,130,116),('Зуух','stove',389,143,122,230)]
        for item,asset,x,y,w,h in furniture:
            if item in g['items']:
                if asset=='stove':
                    a.append('<path d="M450 0 V180" stroke="#443b32" stroke-width="14"/><path d="M447 0 V180" stroke="#77685a" stroke-width="3"/>')
                a.append(sprite(asset,x,y,w,h))
                if asset=='stove' and motion:
                    a.append('<ellipse cx="450" cy="337" rx="12" ry="9" fill="#ffb83f" opacity=".08"><animate attributeName="opacity" values=".08;.32;.12;.26;.08" dur="1.7s" repeatCount="indefinite"/></ellipse>')
    elif 'Гэр' in g['items']:
        step=g.get('ger_step',6)
        if step:
            a.append(sprite('ger' if step>=6 else f'ger_stage_{step}', 145, 86, 410, 270))
        else:
            a.append(sprite('ger_kit', 225, 222, 200, 130))
        if motion and 'Зуух' in g['items'] and step>=6:
            for i in range(3):
                a.append(f'<circle cx="376" cy="86" r="5" fill="#e3e0d7" opacity="0"><animate attributeName="cy" values="88;38" dur="4s" begin="-{i*1.3}s" repeatCount="indefinite"/><animate attributeName="cx" values="376;399" dur="4s" begin="-{i*1.3}s" repeatCount="indefinite"/><animate attributeName="r" values="4;12" dur="4s" begin="-{i*1.3}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.48;0" dur="4s" begin="-{i*1.3}s" repeatCount="indefinite"/></circle>')
        if duo:
            a.append('<ellipse cx="478" cy="355" rx="28" ry="9" fill="#415e39" opacity=".16"/>')
            a.append('<ellipse cx="533" cy="355" rx="28" ry="9" fill="#415e39" opacity=".16"/>')
            a.append(sprite('woman_ruby', 445, 218, 74, 138))
            a.append(sprite('man_teal', 502, 215, 76, 140))
        else:
            a.append('<ellipse cx="508" cy="355" rx="34" ry="10" fill="#415e39" opacity=".18"/>')
            a.append(sprite(character(g), 474, 220, 78, 140))
        placements = animal_placements(g)
        for i,(foot,asset,cx,w,h) in enumerate(sorted(placements)):
            if motion: a.append('<g>')
            a.append(f'<ellipse cx="{cx}" cy="{foot-2}" rx="{w*.34}" ry="{w*.09}" fill="#425d37" opacity=".22"/>')
            a.append(sprite(asset,cx-w/2,foot-h,w,h))
            if motion:
                a.append(f'<animateTransform attributeName="transform" type="translate" values="0 0;3 -1;0 0;-3 0;0 0" dur="{7+i%5}s" begin="-{i*.7}s" repeatCount="indefinite"/></g>')
    else:
        a.append(sprite(character(g), 435, 218, 90, 150))

    if world_layout and not (inside and 'Гэр' in g['items']):
        a.append('</g>')
    if motion and s == 'Өвөл' and not (inside and 'Гэр' in g['items']):
        flakes = random.Random(91)
        for i in range(35):
            x=flakes.randrange(900); duration=flakes.randrange(9,18)
            a.append(f'<circle cx="{x}" cy="-10" r="{flakes.choice([1,1.5,2])}" fill="white" opacity=".68"><animate attributeName="cy" values="-10;440" dur="{duration}s" begin="-{i*.71}s" repeatCount="indefinite"/><animate attributeName="cx" values="{x};{x+24}" dur="{duration}s" begin="-{i*.71}s" repeatCount="indefinite"/></circle>')
    if show_label:
        a.append(f'<text x="25" y="36" fill="#32463a" font-size="19" font-weight="bold">{escape(g["place"])} · {s}</text>')
    a.append('</svg>')
    svg = ''.join(a)
    if overlay:
        defs = {}
        def reuse(match):
            data, x, y, w, h = match.groups()
            if data not in defs:
                # Match the precomputed natural dimensions without runtime image decoding.
                # Data strings are already cached by sprite_data().
                name = next(k for k in SPRITE_SIZES if k not in ('world','ger_interior','spring','summer','autumn','winter','spring_alternate','summer_alternate','autumn_alternate','winter_alternate') and sprite_data(k)==data)
                nw, nh = SPRITE_SIZES[name]
                ident = 'sprite-' + name
                defs[data] = (ident, f'<symbol id="{ident}" viewBox="0 0 {nw} {nh}" preserveAspectRatio="xMidYMax meet"><image xlink:href="data:image/webp;base64,{data}" width="{nw}" height="{nh}"/></symbol>')
            return f'<use xlink:href="#{defs[data][0]}" x="{x}" y="{y}" width="{w}" height="{h}"/>'
        svg = re.sub(r'<image xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="data:image/webp;base64,([A-Za-z0-9+/=]+)" x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)" preserveAspectRatio="xMidYMax meet"/>', reuse, svg)
        if defs:
            i=svg.index('>')+1
            svg=svg[:i]+'<defs>'+''.join(d[1] for d in defs.values())+'</defs>'+svg[i:]
    return svg


@lru_cache(maxsize=64)
def _overlay_cached(start, cycle, choice, items, herd, gender, outfit, culture, initial_outfit, ger_step, inside):
    g=dict(start=start, camp_cycle=cycle, camp_choice=choice, campaign=True, day=0, items=list(items), herd=dict(herd), gender=gender, outfit=outfit, culture=culture, initial_outfit=initial_outfit, wardrobe=[outfit], ger_step=ger_step)
    return base64.b64encode(scene(g, inside=inside, show_label=False, world_layout=True, motion=True, overlay=True).encode()).decode()

def world_overlay(g, inside=False):
    return _overlay_cached(g['start'],g.get('camp_cycle',0),g.get('camp_choice',0),tuple(g['items']),tuple(g['herd'].items()),g.get('gender'),g.get('outfit'),g.get('culture'),g.get('initial_outfit'),g.get('ger_step',6),inside)
