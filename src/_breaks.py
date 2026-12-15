# שורה חדשה אחרי כל משפט בטקסטים של האתר (שלומית, 13.12.2026).
# רץ בבנייה על פסקאות <p> ופריטי רשימה <li> בלבד, ורק על הטקסט עצמו (לא על תגיות ולא על סקריפטים).
import re

_BLOCK = re.compile(r'(<(p|li)\b[^>]*>)(.*?)(</\2>)', re.S)
_SCRIPT = re.compile(r'<(script|style)\b.*?</\1>', re.S)
# סוף משפט: . ! ? (גם עם מרכאות או סוגר אחריו), ואחריו רווח והמשך טקסט.
# לא שוברים אחרי ראשי תיבות כמו U.V. (אות לטינית גדולה בודדת לפני הנקודה).
_END = re.compile(r'(?<![A-Z]\.[A-Z])(?<!\b[A-Z])([.!?]["\'”)]?)[ \t]+(?=\S|$)')

def _text_only(inner):
    parts = re.split(r'(<[^>]+>)', inner)
    return ''.join(p if p.startswith('<') else _END.sub(r'\1<br>', p) for p in parts)

def add_breaks(html):
    keep = {}
    def stash(m):
        k = f'\x00{len(keep)}\x00'; keep[k] = m.group(0); return k
    html = _SCRIPT.sub(stash, html)
    html = _BLOCK.sub(lambda m: m.group(1) + _text_only(m.group(3)) + m.group(4), html)
    for k, v in keep.items():
        html = html.replace(k, v)
    return html
