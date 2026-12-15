# פלטת הצבעים של האתר, מותאמת לאתר הנוכחי dianarom.co.il (צבעי Elementor הגלובליים שלו:
# primary #5F4258, secondary #D2C3C8, text #FFFFFF, accent #233136).
# זה המקום היחיד לשנות בו צבעים. _build_package.py מסנכרן את בלוק ה-:root שבין הסימונים
# /* palette:start */ ... /* palette:end */ בכל דף לפי הקובץ הזה.
# recolor() ממיר צבעים ישנים (קבועים בקוד) למשתנים. מריצים: python -I -X utf8 _palette.py
import re, pathlib

# תפקיד: (ערך, הסבר)
PALETTE = {
    'plum':      ('#5F4258', 'רקע כהה ראשי, כותרות וכפתורים (primary באתר הנוכחי)'),
    'plum-2':    ('#523A4C', 'גוון שני של הרקע הכהה'),
    'deep':      ('#233136', 'פוטר וצללים עמוקים (accent באתר הנוכחי)'),
    'deep-2':    ('#172125', 'הצללה כהה מאוד על תמונות'),
    'ink':       ('#233136', 'טקסט גוף על רקע בהיר (צבע הטקסט באתר הנוכחי)'),
    'rose':      ('#7A5A72', 'טקסט משני ומספרים על רקע בהיר'),
    'mauve':     ('#D2C3C8', 'הדגשה על רקע כהה, קווים (secondary באתר הנוכחי)'),
    'mauve-2':   ('#B9A4AC', 'מסגרות ומיקוד'),
    'mauve-hi':  ('#E6DCE0', 'מצב ריחוף של הדגשה'),
    'cream':     ('#FFFFFF', 'טקסט על רקע כהה ורקע בהיר ראשי'),
    'ivory':     ('#F3EDEF', 'רקע בהיר של מקטעים'),
    'sand':      ('#E4D9DD', 'רקע בהיר משני'),
    # הדגשה שלא מתהפכת במקטעים הבהירים (כפתורים ראשיים, מצב פעיל)
    'accent':       ('#5F4258', 'כפתור ראשי ומצב פעיל'),
    'accent-hover': ('#493447', 'ריחוף על כפתור ראשי'),
    'accent-press': ('#3E2D3C', 'לחיצה על כפתור ראשי'),
    'card-line':    ('#C9BBC5', 'מסגרת דקה לכרטיסים וסרגלים: שזיף בכ-35% על לבן'),
}

# צבע ישן (RGB) -> תפקיד
OLD = {
    (43, 24, 35): 'plum', (94, 53, 80): 'plum', (110, 68, 87): 'plum',
    (58, 34, 48): 'plum-2', (52, 29, 42): 'plum-2', (67, 40, 54): 'plum-2', (67, 35, 58): 'plum-2',
    (33, 18, 27): 'deep', (20, 8, 14): 'deep-2', (15, 6, 11): 'deep-2',
    (75, 61, 68): 'ink',
    (123, 80, 101): 'rose', (138, 95, 114): 'rose',
    (231, 185, 204): 'mauve', (206, 170, 160): 'mauve',
    (199, 155, 174): 'mauve-2',
    (246, 214, 226): 'mauve-hi', (242, 207, 220): 'mauve-hi',
    (239, 230, 220): 'cream', (251, 247, 242): 'cream', (241, 233, 223): 'cream',
    (243, 236, 228): 'ivory', (245, 234, 230): 'ivory',
    (230, 220, 209): 'sand',
}

def _rgb(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# האתר הנוכחי בהיר: רקע לבן וורוד-אפרפר, טקסט בצפחה כהה, והשזיף רק כהדגשה (כפתורים, פס יצירת קשר).
# מקטעים שעוצבו כהים הופכים כאן לבהירים, בלי לגעת בעיצוב שלהם: מחליפים את משתני הצבע בתוך המקטע.
# (רקע, רקע משני) -> בוררים
LIGHT = [
    (('#FFFFFF', '#F3EDEF'), '#p2,.dark,.foot,.sq,.jump'),
    (('#D2C3C8', '#C9B8BE'), '#p1,#p4,#p8 footer,.hero.dark'),
    (('#F3EDEF', '#EAE1E4'), '#p3 .sq'),
]
# נשארים בשזיף (מעט, כמו באתר הנוכחי): #p8 .loc (מיקום ויצירת קשר) והכפתור הצף של וואטסאפ.

# כפתורים ראשיים בשזיף, כרטיסים עם מסגרת דקה, סרגל קפיצה לבן עם סימון פעיל בשזיף.
# הקידומת html body נותנת עדיפות על פני כללי הדף שמופיעים אחרי הבלוק הזה.
UI = '''
html body :is(#p1 .btn,#p1 .wa-btn,#p2 .btn:not(.ghost),.btn:not(.ghost),.wa-btn){background:var(--c-accent);color:#fff!important;transition:background-color .18s ease}
html body :is(#p1 .btn,#p1 .wa-btn,#p2 .btn:not(.ghost),.btn:not(.ghost),.wa-btn,.wa-float):hover{background:var(--c-accent-hover)}
html body :is(#p1 .btn,#p1 .wa-btn,#p2 .btn:not(.ghost),.btn:not(.ghost),.wa-btn,.wa-float):active{background:var(--c-accent-press)}
html body #p2 .qbtn:hover:not(:disabled){background:var(--c-accent-hover)}
html :is(body,#p1,#p2,#p3,#p4,#p5,#p6,#p7,#p7b,#p8 footer,.dark,.sq,.jump,.foot,.hero){--line:rgba(var(--c-accent-rgb),.35);--dline:rgba(var(--c-accent-rgb),.35);--ap:var(--c-accent)}
html body #p8 .loc{--ap:var(--c-mauve)}
html body .sq::after{border-color:rgba(var(--c-accent-rgb),.35)}
html body #p2 .opt:not(.sel){border-color:rgba(var(--c-accent-rgb),.75)}
html body #p2 .opt:not(.sel):hover{border-color:var(--c-accent)}
html body :is(#p5 .ba-ctl,#p7 .pics,.back,#p2 .result,#p7b details,#faq details,#p6 .q,#p6 .head){border-color:rgba(var(--c-accent-rgb),.35)}
html body .sq{border:1px solid var(--c-card-line)}
html body .sq::before{display:none}
html body .jump{border-bottom:1px solid var(--c-card-line)}
html body .jump a:is(:hover,.on){color:var(--c-accent);border-bottom:2px solid var(--c-accent)}
'''.replace('\n', '')

def _vars(d):
    return ';'.join(f'--c-{k}:{v};--c-{k}-rgb:{",".join(map(str, _rgb(v)))}' for k, v in d.items())

def root_css():
    css = ':root{' + _vars({k: v for k, (v, _) in PALETTE.items()}) + '}'
    ink, accent = PALETTE['ink'][0], PALETTE['plum'][0]
    for (bg, bg2), sel in LIGHT:
        css += sel + '{' + _vars({'plum': bg, 'plum-2': bg2, 'deep': bg, 'deep-2': '#FFFFFF', 'cream': ink,
                                   'mauve': accent, 'mauve-2': accent, 'mauve-hi': accent, 'ivory': accent})
        # משתנים מקומיים שהוגדרו ברמה גבוהה יותר עוברים בירושה כערך מחושב, לכן מגדירים אותם מחדש
        css += (';--plum:var(--c-plum);--plum2:var(--c-plum-2);--deep:var(--c-deep);--cream:var(--c-cream);'
                '--mauve:var(--c-mauve);--ap:var(--c-accent);--line:rgba(var(--c-cream-rgb),.2);--dline:rgba(var(--c-cream-rgb),.2);color:var(--c-cream)}')
    return '/* palette:start */' + css + UI + '/* palette:end */'

PAL_RE = re.compile(r'/\* palette:start \*/.*?/\* palette:end \*/', re.S)

def sync(text):
    """מעדכן את בלוק הפלטה בדף (או מוסיף אותו בתחילת ה-<style> הראשון)."""
    if PAL_RE.search(text):
        return PAL_RE.sub(lambda m: root_css(), text)
    i = text.index('<style>') + len('<style>')
    return text[:i] + root_css() + '\n' + text[i:]

def recolor(text):
    """ממיר צבעים ישנים קבועים למשתני הפלטה."""
    def rgba(m):
        rgb = tuple(int(x) for x in m.group(1, 2, 3))
        role = OLD.get(rgb)
        return m.group(0) if not role else f'rgba(var(--c-{role}-rgb),{m.group(4)})'
    text = re.sub(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)', rgba, text)
    # meta theme-color לא תומך במשתנים
    text = re.sub(r'(theme-color" content=")#[0-9A-Fa-f]{6}', lambda m: m.group(1) + PALETTE['mauve'][0], text)
    def hexc(m):
        role = OLD.get(_rgb(m.group(1)))
        return m.group(0) if not role else f'var(--c-{role})'
    return re.sub(r'(?<![\w&])#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![\w-])', hexc, text)

if __name__ == '__main__':
    D = pathlib.Path(__file__).parent
    import sys
    files = sys.argv[1:] or [p.name for p in D.glob('*.html')]
    for n in files:
        f = D / n
        t = open(f, encoding='utf-8', newline='').read()
        out = recolor(t)
        if '<style>' in out and f.suffix == '.html':
            out = sync(out)
        if out != t:
            open(f, 'w', encoding='utf-8', newline='').write(out); print('updated', n)
