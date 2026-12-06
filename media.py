"""Browser-cacheable static artwork and small scene overlays."""
from pathlib import Path
from functools import lru_cache
import hashlib
ROOT=Path(__file__).parent
STATIC=ROOT/'static'
@lru_cache(maxsize=None)
def url(relative, component=False, absolute=False):
    path=STATIC/relative
    version=hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    return ('../../' if component else '/' if absolute else '')+'app/static/'+relative+'?v='+version
@lru_cache(maxsize=2)
def stylesheet():
    return (ROOT/'style.css').read_text(encoding='utf-8')
