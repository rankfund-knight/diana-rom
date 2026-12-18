# בונה את תיקיית ההעלאה (לשליחה-לצוות) מתוך חלקים. מריצים: py -I _build_package.py
# PROD=1 בונה גרסה לפרסום סופי בתיקייה לפרסום-סופי (בלי noindex, עם robots ו-sitemap פתוחים).
import os, re, shutil, sys, pathlib, urllib.parse, datetime

D = pathlib.Path(__file__).parent
SITE = D.parent
PROD = os.environ.get('PROD') == '1'
OUT = SITE / (os.environ.get('OUTDIR') or ('לפרסום-סופי' if PROD else 'לשליחה-לצוות'))
DOMAIN = 'https://dianarom.co.il'
TODAY = datetime.date.today().isoformat()

PAGES = ['hair-removal-shr', 'teen-acne-treatment', 'before-aging', 'aging-time', 'lets-glow', 'rf-radio-frequency',
         'dermapen-exosomes', 'pdrn-skin-longevity', 'geneo-oxygen-facial', 'chemical-peel', 'bridal-glow-casmara',
         'eyelash-extensions']
LEGAL = ['accessibility', 'privacy', 'terms']
OLD = {
    'דף-הבית-שזיף.html': '/',
    'דפי-הטיפולים.html': '/treatments',
    'דף-טיפול-SHR-שזיף.html': '/hair-removal-shr',
    'דף-טיפול-אקנה-נוער-שזיף.html': '/teen-acne-treatment',
    'דף-טיפול-before-aging-שזיף.html': '/before-aging',
    'דף-טיפול-aging-time-שזיף.html': '/aging-time',
    'דף-טיפול-lets-glow-שזיף.html': '/lets-glow',
    'דף-טיפול-rf-שזיף.html': '/rf-radio-frequency',
    'דף-טיפול-דרמה-פן-שזיף.html': '/dermapen-exosomes',
    'דף-טיפול-pdrn-שזיף.html': '/pdrn-skin-longevity',
    'דף-טיפול-geneo-שזיף.html': '/geneo-oxygen-facial',
    'דף-טיפול-פילינג-שזיף.html': '/chemical-peel',
    'דף-טיפול-כלות-שזיף.html': '/bridal-glow-casmara',
    'דף-טיפול-ריסים-שזיף.html': '/eyelash-extensions',
    'הצהרת-נגישות.html': '/accessibility',
    'מדיניות-פרטיות.html': '/privacy',
    'תנאי-שימוש.html': '/terms',
}

if OUT.exists():
    for x in OUT.iterdir():
        if x.is_dir(): shutil.rmtree(x)
        else: x.unlink()
OUT.mkdir(exist_ok=True)

# נכסים: בלי קובצי jpg מקוריים (הוחלפו ב-webp)
shutil.copytree(D / 'נכסים', OUT / 'נכסים', ignore=shutil.ignore_patterns('*.jpg', '*.jpeg', 'Thumbs.db'))
shutil.copy(D / 'דף-הבית-שזיף.html', OUT / 'index.html')
for n in ['treatments'] + PAGES + LEGAL:
    shutil.copy(D / f'{n}.html', OUT / f'{n}.html')
for n in ['og-share.jpg', 'favicon.ico', 'favicon.svg', 'apple-touch-icon.png']:
    shutil.copy(D / n, OUT / n)

# פלטת הצבעים: מסנכרן את בלוק ה-:root בכל דף מתוך _palette.py (מקור אמת יחיד לצבעים)
sys.path.insert(0, str(D)); import _palette, _fonts, _lightbox, _analytics, _google_rating, _readable, _blog
# בלוג: blog.html + blog/<slug>.html מתוך blog-md/*.md
BLOG_URLS, BLOG_WORDS = _blog.build(OUT)
def ALL(): return list(OUT.glob('*.html')) + list(OUT.glob('blog/*.html'))
for f in ALL():
    f.write_text(_readable.sync(_google_rating.sync(_analytics.sync(_lightbox.sync(_fonts.sync(_palette.sync(f.read_text(encoding='utf-8'))))))), encoding='utf-8')

# קישורים פנימיים ישירות לכתובות הנקיות (בלי .html ובלי הפניות מיותרות)
SLUGS = set(['index', 'treatments', 'blog'] + PAGES + LEGAL)
def _href(m):
    slug, frag = m.group(1), m.group(2) or ''
    return m.group(0) if slug not in SLUGS else 'href="' + ('/' if slug == 'index' else '/' + slug) + frag + '"'
def _js(m):
    return m.group(0) if m.group(1) not in SLUGS else "'/" + m.group(1) + "'"
for f in ALL():
    t = f.read_text(encoding='utf-8')
    t = re.sub(r'href="([a-z0-9\-]+)\.html((?:#[^"]*)?)"', _href, t)
    t = re.sub(r"'([a-z0-9\-]+)\.html'", _js, t)
    f.write_text(t, encoding='utf-8')

for f in OUT.glob('blog/*.html'):
    t = f.read_text(encoding='utf-8')
    t = re.sub(r'(["(])נכסים/', r'\1/נכסים/', t)
    f.write_text(t, encoding='utf-8')

if PROD:
    for f in ALL():
        t = f.read_text(encoding='utf-8')
        t = t.replace('<meta name="robots" content="noindex">', '')
        f.write_text(t, encoding='utf-8')

# מזהה גרסה ייחודי: מחושב מתוכן כל קובצי ה-HTML וה-CSS/JS שבתוכם, ומוזרק לכל עמוד, ל-version.txt ולכותרת X-Build-Version
import hashlib
_h = hashlib.sha256()
for f in sorted(ALL()):
    _h.update(f.name.encode()); _h.update(f.read_bytes())
VERSION = 'v' + TODAY.replace('-', '') + '-' + _h.hexdigest()[:8] + ('-prod' if PROD else '-test')
for f in ALL():
    t = f.read_text(encoding='utf-8')
    t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="build-version" content="' + VERSION + '">', 1) if '<meta charset="utf-8">' in t else t.replace('<head>', '<head><meta name="build-version" content="' + VERSION + '">', 1)
    f.write_text(t, encoding='utf-8')
(OUT / 'version.txt').write_text(VERSION + '\n' + ('production build (indexable)' if PROD else 'test build (noindex)') + '\nbuilt ' + datetime.datetime.now().isoformat(timespec='seconds') + '\n', encoding='utf-8')

urls = ['/'] + ['/treatments'] + ['/' + n for n in PAGES] + BLOG_URLS + ['/' + n for n in LEGAL]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>{DOMAIN}{u if u != "/" else "/"}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n'
(OUT / 'sitemap.xml').write_text(sm, encoding='utf-8')
if PROD:
    SEARCH = ['Googlebot', 'Google-Extended', 'Bingbot', 'OAI-SearchBot', 'ChatGPT-User', 'PerplexityBot', 'Perplexity-User', 'Claude-SearchBot', 'Claude-User', 'Applebot']
    TRAIN = ['GPTBot', 'CCBot', 'ClaudeBot', 'anthropic-ai', 'Applebot-Extended', 'Bytespider', 'Meta-ExternalAgent', 'cohere-ai']
    rb = '# חיפוש ותשובות AI: מותר (מופיעים בהמלצות ובתשובות)\n' + ''.join(f'User-agent: {b}\n' for b in SEARCH) + 'Allow: /\n\n'
    rb += '# אימון מודלים: חסום. להחלטה של בעלת העסק. כדי לאפשר, מוחקים את הבלוק הזה.\n' + ''.join(f'User-agent: {b}\n' for b in TRAIN) + 'Disallow: /\n\n'
    rb += f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n'
    (OUT / 'robots.txt').write_text(rb, encoding='utf-8')
    KEY = '8f3c1d7a52e94b6aa0d3c5e7b91f2a64'
    (OUT / f'{KEY}.txt').write_text(KEY, encoding='utf-8')
    (OUT / '_headers').write_text('/*\n  X-Build-Version: ' + VERSION + '\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/נכסים/*\n  Cache-Control: public, max-age=2592000\n', encoding='utf-8')
else:
    SEARCH = ['Googlebot', 'Google-Extended', 'Bingbot', 'OAI-SearchBot', 'ChatGPT-User', 'PerplexityBot', 'Perplexity-User', 'Claude-SearchBot', 'Claude-User', 'Applebot']
    TRAIN = ['GPTBot', 'CCBot', 'ClaudeBot', 'anthropic-ai', 'Applebot-Extended', 'Bytespider', 'Meta-ExternalAgent', 'cohere-ai']
    rb = '# סביבת בדיקות: סורקי חיפוש וכלי ביקורת מורשים לגשת (כולל Google-Extended). האינדוקס נחסם בנפרד: X-Robots-Tag noindex ב-_headers ו-meta noindex בדפים.\n'
    rb += ''.join(f'User-agent: {b}\n' for b in SEARCH) + 'Allow: /\n\n'
    rb += '# אימון מודלים: חסום\n' + ''.join(f'User-agent: {b}\n' for b in TRAIN) + 'Disallow: /\n\n'
    rb += 'User-agent: *\nAllow: /\n'
    (OUT / 'robots.txt').write_text(rb, encoding='utf-8')
    (OUT / '_headers').write_text('/*\n  X-Build-Version: ' + VERSION + '\n  X-Robots-Tag: noindex, nofollow\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/נכסים/*\n  Cache-Control: public, max-age=2592000\n', encoding='utf-8')

red = ''.join(f'{urllib.parse.quote(o)}  {n}  301\n' for o, n in OLD.items())
if PROD:
    # הפניות מכתובות האתר הישן (וורדפרס), לפי תוכנית המעבר, סעיף 1
    LEGACY = [('/מדיוניות-פרטיות', '/privacy'), ('/צור-קשר', '/'), ('/diana-rom', '/'), ('/sample-page', '/'), ('/פוסט-לדוגמא-עם-תוכן', '/'), ('/פוסט-לדוגמא-עם-תוכן-2', '/'), ('/פוסט-לדוגמא-עם-תוכן-3', '/'), ('/category/uncategorized', '/'), ('/author/admin_wbtq5ps1', '/')]
    for src, dst in LEGACY:
        q = urllib.parse.quote(src)
        red += f'{q}  {dst}  301\n{q}/  {dst}  301\n'
(OUT / '_redirects').write_text(red, encoding='utf-8')

(OUT / '404.html').write_text('''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>העמוד לא נמצא | דיאנה רום, עדי</title>
<style>@font-face{font-family:'Frank Ruhl Libre';font-weight:300 700;src:url("/%D7%A0%D7%9B%D7%A1%D7%99%D7%9D/%D7%92%D7%95%D7%A4%D7%A0%D7%99%D7%9D/frankruhl-he.woff2") format('woff2');unicode-range:U+0590-05FF}
body{margin:0;min-height:100vh;display:grid;place-items:center;background:var(--c-plum);color:var(--c-cream);font-family:Assistant,'Noto Sans Hebrew',sans-serif;text-align:center;padding:24px}
h1{font-family:'Frank Ruhl Libre',serif;font-weight:300;font-size:44px;margin:0 0 14px}p{font-size:19px;line-height:1.7;margin:0 0 28px}
a{display:inline-block;background:var(--c-cream);color:var(--c-plum);text-decoration:none;font-weight:700;padding:15px 30px}</style></head>
<body><main><h1>העמוד הזה לא נמצא</h1><p>ייתכן שהקישור ישן או שהכתובת הוקלדה אחרת.</p><a href="/">לדף הבית</a></main></body></html>''', encoding='utf-8')

(OUT / '404.html').write_text(_palette.sync((OUT / '404.html').read_text(encoding='utf-8')), encoding='utf-8')

# בדיקות
bad = []
for f in ALL():
    t = f.read_text(encoding='utf-8')
    for m in re.finditer(r'(?:src|href|srcset|data-src)="/?(נכסים/[^"\s,]+)', t):
        if not (OUT / m.group(1)).exists(): bad.append((f.name, m.group(1)))
    for m in re.finditer(r'href="/([a-z0-9\-]*(?:/[a-z0-9\-]+)?)(?:#[^"]*)?"', t):
        p = m.group(1)
        if p and not (OUT / (p + '.html')).exists(): bad.append((f.name, '/' + p))
print('built', OUT.name, len(list(OUT.glob('*.html'))), 'html', 'broken:', bad[:10], len(bad))

