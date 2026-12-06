"""Presentation-only localization. Game keys and event IDs always stay Mongolian."""
from pathlib import Path
from functools import lru_cache
import json, re

TRANSLATIONS=json.loads((Path(__file__).parent/'translations.json').read_text(encoding='utf-8'))
CYR='А-Яа-яЁёӨөҮү'
PATTERN=re.compile(r'(?<!['+CYR+r'])('+'|'.join(re.escape(k) for k in sorted(TRANSLATIONS,key=len,reverse=True))+r')(?!['+CYR+r'])')

def language():
    try:
        import streamlit as st
        return st.session_state.get('language','mn')
    except ImportError:
        return 'mn'

def translate(text,lang='mn'):
    if not isinstance(text,str) or lang!='en':return text
    if not re.search('['+CYR+']',text):return text
    # Explicitly preserve English stage terminology and translate only display strings.
    return PATTERN.sub(lambda match:TRANSLATIONS[match.group(0)],text)

def tr(text):
    return translate(text,language())

def component_language():
    return dict(lang=language(),translations=TRANSLATIONS)

def toggle_language():
    import streamlit as st
    st.session_state.language='en' if language()=='mn' else 'mn'

def language_button(key):
    import streamlit as st
    # Both labels are meaningful in the language that the button switches to.
    if 'popup' in key:
        if st.button('English' if language()=='mn' else 'Монгол',key=key,help='Switch to English' if language()=='mn' else 'Монгол хэл рүү шилжих',use_container_width=True):
            toggle_language()
            st.rerun()
    else:
        st.button('English' if language()=='mn' else 'Монгол',key=key,help='Switch to English' if language()=='mn' else 'Монгол хэл рүү шилжих',use_container_width=True,on_click=toggle_language)
