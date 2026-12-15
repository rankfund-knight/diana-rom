# Metric-matched fallback fonts, so text doesn't jump when the web fonts finish loading (CLS).
# While Assistant / Frank Ruhl Libre download, the browser shows a system font. System fonts
# are wider, so paragraphs wrap onto more lines and then shrink back when the web font arrives.
# Each fallback face below is a system font scaled (size-adjust) to the web font's average width,
# measured on the site's own Hebrew text. local() is skipped when a font isn't installed, so each
# platform lands on the first face it has: Android (Noto), Windows/macOS (Arial / Times New Roman),
# Linux (Liberation = Arial/Times metrics, FreeSerif, DejaVu).
# Applied at build time by _build_package.py: sync(html) adds the faces to <style id="fonts">
# and appends the fallback families to every Assistant / Frank Ruhl Libre font stack.
import re

_SANS = [  # (family, size-adjust vs Assistant, regular local() names, bold local() names)
    ('AsFb-Noto', '87.1%', ['Noto Sans Hebrew', 'NotoSansHebrew-Regular'], ['Noto Sans Hebrew Bold', 'NotoSansHebrew-Bold']),
    ('AsFb-Arial', '87.1%', ['Arial', 'ArialMT', 'Liberation Sans', 'Arimo'], ['Arial Bold', 'Arial-BoldMT', 'Liberation Sans Bold', 'Arimo Bold']),
    ('AsFb-DejaVu', '84.3%', ['DejaVu Sans'], ['DejaVu Sans Bold']),
]
_SERIF = [  # vs Frank Ruhl Libre
    ('FrFb-Noto', '90.4%', ['Noto Serif Hebrew', 'NotoSerifHebrew-Regular'], ['Noto Serif Hebrew Bold', 'NotoSerifHebrew-Bold']),
    ('FrFb-Times', '95.1%', ['Times New Roman', 'TimesNewRomanPSMT', 'Liberation Serif', 'Tinos'], ['Times New Roman Bold', 'TimesNewRomanPS-BoldMT', 'Liberation Serif Bold', 'Tinos Bold']),
    ('FrFb-Free', '94.5%', ['FreeSerif'], ['FreeSerif Bold']),
    ('FrFb-DejaVu', '91.6%', ['DejaVu Serif'], ['DejaVu Serif Bold']),
]
SANS_STACK = 'Assistant,' + ','.join(f for f, *_ in _SANS) + ',sans-serif'
SERIF_STACK = "'Frank Ruhl Libre'," + ','.join(f for f, *_ in _SERIF) + ',serif'


def _faces():
    out = []
    for fam, adj, reg, bold in _SANS + _SERIF:
        for weight, names in (('300 500', reg), ('600 800', bold)):
            src = ','.join(f"local('{n}')" for n in names)
            out.append(f"@font-face{{font-family:'{fam}';font-weight:{weight};src:{src};size-adjust:{adj}}}")
    return ''.join(out)


FACES = '/*fallbacks*/' + _faces() + '/*/fallbacks*/'
# A font stack (has a comma) that starts with Assistant or Frank Ruhl Libre. Single-family
# declarations are the @font-face rules themselves and are left alone. Escaped quotes (\') are JS strings.
_STACK = re.compile(r"font-family:\s*(?:'Assistant'|Assistant|(?<!\\)'Frank Ruhl Libre')\s*,[^;}\"!]*")


def _stack(m):
    return 'font-family:' + (SERIF_STACK if 'Frank' in m.group(0) else SANS_STACK)


def sync(html):
    html = re.sub(r'/\*fallbacks\*/.*?/\*/fallbacks\*/', '', html, flags=re.S)
    if '<style id="fonts">' in html:
        html = html.replace('<style id="fonts">', '<style id="fonts">' + FACES, 1)
    return _STACK.sub(_stack, html)
