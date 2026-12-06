from i18n import tr, component_language
import json
from regional import GRID
import unicodedata
from pathlib import Path
from urllib.request import urlopen
import streamlit as st
import streamlit.components.v1 as components
map_picker = components.declare_component('nuudel_province_picker', path=str(Path(__file__).parent / 'map_component'))
NAMES = ['Архангай', 'Баян-Өлгий', 'Баянхонгор', 'Булган', 'Говь-Алтай', 'Говьсүмбэр', 'Дархан-Уул', 'Дорноговь', 'Дорнод', 'Дундговь', 'Завхан', 'Орхон', 'Өвөрхангай', 'Өмнөговь', 'Сүхбаатар', 'Сэлэнгэ', 'Төв', 'Увс', 'Ховд', 'Хөвсгөл', 'Хэнтий']
ALIASES = ['arkhangai|arhangai|arhangay', 'bayanolgii|bayanulgii|bayanolgiy', 'bayankhongor|bayanhongor', 'bulgan', 'govialtai|govialtay|gobialtai', 'govisumber|gobisumber|govisumber', 'darkhanuul|darhanuul', 'dornogovi|dornogobi', 'dornod', 'dundgovi|dundgobi', 'zavkhan|zavhan', 'orkhon|orhon', 'ovorkhangai|uvurkhangai|ovurhangai|ovorhangai', 'omnogovi|umnugovi|omnogobi', 'sukhbaatar|suhbaatar', 'selenge', 'tov|tuv', 'uvs', 'khovd|hovd', 'khovsgol|khuvsgul|hovsgol|khovsgul|huvsgul', 'khentii|hentii|khentiy']

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return ''.join((c for c in s if c.isalnum())).replace('aimag', '').replace('province', '')

@st.cache_data(ttl=3600, show_spinner=False)
def boundaries():
    path = Path(__file__).parent / 'mongolia_adm1.geojson'
    if path.exists():
        data = json.loads(path.read_text(encoding='utf-8'))
    else:
        with urlopen('https://www.geoboundaries.org/api/current/gbOpen/MNG/ADM1/', timeout=8) as r:
            meta = json.load(r)
        with urlopen(meta['simplifiedGeometryGeoJSON'], timeout=15) as r:
            data = json.load(r)
        try:
            path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass
    lookup = {norm(alias): name for name, aliases in zip(NAMES, ALIASES) for alias in aliases.split('|') + [name]}
    features = []
    for f in data['features']:
        name = lookup.get(norm(f['properties']['shapeName']))
        if not name:
            name = lookup.get(norm(f['properties']['shapeName']).replace('aymag', ''))
        if name:
            f['id'] = name
            features.append(f)
    if set((f['id'] for f in features)) != set(NAMES):
        raise ValueError('21 аймгийн нэр бүрэн тохирсонгүй')
    return {'type': 'FeatureCollection', 'features': features}

def province_color(g, p):
    return '#dc9551' if p == g['place'] else '#76b9ca' if p == g['home'] else '#a9cc81' if p in g['visited'] else '#e9d6a2'

def map_shapes(geo, g):
    polygons = []
    for f in geo['features']:
        geom = f['geometry']
        coords = geom['coordinates']
        parts = [coords] if geom['type'] == 'Polygon' else coords
        polygons.append((f['id'], parts))
    all_points = [xy for _, parts in polygons for poly in parts for ring in poly for xy in ring]
    import math

    def project(xy):
        return (xy[0], math.degrees(math.log(math.tan(math.pi / 4 + math.radians(xy[1]) / 2))))
    pts = [project(xy) for xy in all_points]
    xmin = min((x for x, y in pts))
    xmax = max((x for x, y in pts))
    ymin = min((y for x, y in pts))
    ymax = max((y for x, y in pts))
    scale = min(718 / (xmax - xmin), 328 / (ymax - ymin))
    ox = (760 - (xmax - xmin) * scale) / 2
    oy = (370 - (ymax - ymin) * scale) / 2

    def px(xy):
        x, y = project(xy)
        return (ox + (x - xmin) * scale, oy + (ymax - y) * scale)
    result = []
    for name, parts in polygons:
        rings = [[px(xy) for xy in ring] for poly in parts for ring in poly]
        path = ' '.join(('M' + ' L'.join((f'{x:.1f},{y:.1f}' for x, y in ring)) + ' Z' for ring in rings if ring))
        largest = max(rings, key=len)
        cx = sum((x for x, y in largest)) / len(largest)
        cy = sum((y for x, y in largest)) / len(largest)
        result.append(dict(name=name, path=path, cx=cx, cy=cy, color=province_color(g, name)))
    return result

def schematic_shapes(g):
    result = []
    for i, row in enumerate(GRID):
        for j, p in enumerate(row):
            if p:
                x = 15 + j * 81
                y = 55 + i * 85
                result.append(dict(name=p, x=x, y=y, w=77, h=75, cx=x + 38.5, cy=y + 37.5, color=province_color(g, p)))
    return result

def choose_province(g):
    if st.session_state.get('destination') not in NAMES:
        st.session_state['destination'] = g['place']
    shapes = json.loads((Path(__file__).parent / 'reference_map.json').read_text(encoding='utf-8'))
    for shape in shapes:
        shape['color'] = province_color(g, shape['name']) if shape['name'] in NAMES else '#b4a99b'
        shape['disabled'] = shape['name'] not in NAMES
    st.caption(tr('Аймаг дээр дарж сонгоно. Хил зааг: лавлах зургаас буулгасан тойм.'))
    value = map_picker(**component_language(), provinces=shapes, selected=st.session_state['destination'], key='province_svg', default=None)
    if isinstance(value, dict) and value.get('province') in NAMES and (value.get('nonce') != st.session_state.get('map_nonce')):
        st.session_state['map_nonce'] = value.get('nonce')
        st.session_state['destination'] = value['province']
        st.rerun()
    return st.selectbox(tr('Аялах аймаг'), NAMES, key='destination', format_func=tr)
