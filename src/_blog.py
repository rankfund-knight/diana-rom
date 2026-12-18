# Builds the blog from src/blog-md/*.md into blog.html (list) and blog/<slug>.html (articles).
# Run by _build_package.py after the other pages are copied. Article text lives in the .md files.
import re, html, json, pathlib, urllib.parse

D = pathlib.Path(__file__).parent
DOMAIN = 'https://dianarom.co.il'
WA = 'https://wa.me/972524339725?text='

# order on the list page; file -> (slug, short title for lists, publish date)
POSTS = [
    ('01-pigmentation.md', 'pigmentation', '2026-12-18'),
    ('02-acne-scars.md', 'acne-scars', '2026-12-18'),
    ('03-lashes.md', 'eyelash-extensions-vs-lash-lift', '2026-12-18'),
    ('04-pores.md', 'enlarged-pores', '2026-12-18'),
    ('05-firming.md', 'skin-firming', '2026-12-18'),
    ('06-adult-acne.md', 'adult-acne', '2026-12-18'),
]

CSS = '''<style id="blog">
.post{max-width:760px;margin:0 auto;text-align:right}
.post .meta{font-size:15px;color:var(--c-ink);opacity:.8;margin-top:14px}
.post h1{font-size:50px;line-height:1.15}
.prose{margin-top:34px;color:var(--c-ink);font-size:19px;line-height:1.85}
.prose p{margin:0 0 20px}
.prose .post-lead{max-width:none;font-weight:400;font-size:21px;line-height:1.75;color:var(--c-plum);border-right:3px solid var(--c-mauve);padding-right:20px;margin-bottom:30px}
.prose h2{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-size:34px;font-weight:400;line-height:1.2;color:var(--c-plum);margin:52px 0 16px}
.prose h2::after{display:none!important}
.prose h3{font-size:22px;font-weight:700;color:var(--c-plum);margin:32px 0 10px}
.prose ul{margin:0 0 22px;padding-right:22px}
.prose li{margin-bottom:10px}
.prose li::marker{color:var(--c-accent)}
.prose strong{font-weight:700;color:var(--c-plum)}
.prose a{color:var(--c-accent);text-decoration:underline;text-underline-offset:3px}
.prose .faq p strong{display:block;margin-bottom:4px}
.prose .faq p{padding:16px 0;border-bottom:1px solid var(--line);margin:0}
.post-cta{margin:46px 0 0;padding:30px 28px;background:rgba(var(--c-mauve-2-rgb),.22);text-align:center}
.post-cta p{font-size:20px;line-height:1.6;color:var(--c-plum);margin:0 0 18px;font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif}
.post-cta .btn{display:inline-block;font-size:17px;letter-spacing:.04em}
.rel-t{font-size:15px;letter-spacing:.06em;color:var(--c-accent);margin-top:56px}
.post .list{margin-top:12px;max-width:none}
@media (max-width:600px){.post h1{font-size:34px!important}.prose{font-size:17.5px;line-height:1.8}.prose .post-lead{font-size:18.5px;padding-right:14px}.prose h2{font-size:27px;margin-top:42px}.prose h3{font-size:19.5px}.post-cta{padding:24px 18px}.post-cta p{font-size:18px}}
</style>'''

def inline(t):
    t = html.escape(t, quote=False).replace('\\[', '[').replace('\\]', ']')
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    def link(m):
        u = m.group(2)
        if u.startswith(DOMAIN): u = u[len(DOMAIN):] or '/'
        ext = not u.startswith('/')
        return f'<a href="{u}"' + (' target="_blank" rel="noopener"' if ext else '') + f'>{m.group(1)}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, t)

def parse(path):
    raw = path.read_text(encoding='utf-8').replace('\r\n', '\n')
    head, body = raw.split('\n---\n', 1)
    title = re.search(r'^# (.+)$', head, re.M).group(1).strip()
    gt = re.search(r'\*\*כותרת לגוגל:\*\*\s*(.+)', head).group(1).strip()
    gd = re.search(r'\*\*תיאור לגוגל:\*\*\s*(.+)', head).group(1).strip()
    # join markdown hard breaks ("\" at line end)
    body = re.sub(r'\\\n', '\n', body)
    blocks = [b.strip() for b in re.split(r'\n\s*\n', body) if b.strip()]
    out, cta, related, faq = [], None, [], False
    first = True
    for b in blocks:
        if 'כפתור וואטסאפ' in b:
            cta = re.sub(r'^\*\*\\?\[?כפתור וואטסאפ\\?\]?\s*', '', b).rstrip('*').strip(); continue
        if b.startswith('לקריאה נוספת'):
            related = [(t, u.replace(DOMAIN, '')) for t, u in re.findall(r'\[([^\]]+)\]\(([^)]+)\)', b)]; continue
        if b.startswith('## '):
            if faq: out.append('</div>'); faq = False
            h = b[3:].strip()
            out.append(f'<h2>{inline(h)}</h2>')
            if h.startswith('שאלות'): out.append('<div class="faq">'); faq = True
            continue
        if b.startswith('### '):
            out.append(f'<h3>{inline(b[4:].strip())}</h3>'); continue
        lines = b.split('\n')
        if all(l.startswith('- ') for l in lines):
            out.append('<ul>' + ''.join(f'<li>{inline(l[2:].strip())}</li>' for l in lines) + '</ul>'); continue
        if faq and b.startswith('**') and len(lines) > 1:
            out.append('<p>' + inline(lines[0]) + ' ' + ' '.join(inline(l) for l in lines[1:]) + '</p>'); continue
        if faq and b.startswith('**'):
            m = re.match(r'\*\*(.+?)\*\*\s*(.*)', b, re.S)
            out.append(f'<p><strong>{inline(m.group(1))}</strong> {inline(m.group(2))}</p>'); continue
        cls = ' class="post-lead"' if first else ''
        first = False
        out.append(f'<p{cls}>' + '<br>'.join(inline(l) for l in lines) + '</p>')
    if faq: out.append('</div>')
    words = len(re.findall(r'\S+', re.sub(r'<[^>]+>', ' ', ' '.join(out))))
    return dict(title=title, gtitle=gt, gdesc=gd, body='\n'.join(out), cta=cta, related=related, words=words)

def template():
    s = (D / 'treatments.html').read_text(encoding='utf-8')
    head = s[:s.find('<title>')]
    after = s[s.find('<link rel="icon"'):s.find('</head>')]
    body0 = s[s.find('</head>'):s.find('<a class="back"')]
    tail = s[s.find('<p style="margin-top:56px"><a class="ig-ft"'):]
    return head, after, body0, tail

def meta(title, desc, url, typ='website'):
    e = lambda x: html.escape(x)
    return (f'<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="{typ}"><meta property="og:locale" content="he_IL"><meta property="og:site_name" content="דיאנה רום, בית של יופי">\n'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">\n'
            '<meta property="og:image" content="https://dianarom.co.il/og-share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
            '<meta name="twitter:card" content="summary_large_image">\n')

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'

def wa(text):
    return WA + urllib.parse.quote(text)

def card(n, slug, p):
    return (f'<a href="/blog/{slug}"><b>{n:02d}</b><span class="tt"><span class="nm">{html.escape(p["title"])}</span>'
            f'<span class="ds">{html.escape(p["gdesc"])}</span></span></a>')

def build(out):
    head, after, body0, tail = template()
    posts = [(slug, date, parse(D / 'blog-md' / f)) for f, slug, date in POSTS]
    pub = {'@type': 'Organization', 'name': 'דיאנה רום, בית של יופי', 'url': DOMAIN + '/'}
    (out / 'blog').mkdir(exist_ok=True)
    for i, (slug, date, p) in enumerate(posts):
        url = f'{DOMAIN}/blog/{slug}'
        mins = max(1, round(p['words'] / 200))
        crumbs = ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'בית', 'item': DOMAIN + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'בלוג', 'item': DOMAIN + '/blog'},
            {'@type': 'ListItem', 'position': 3, 'name': p['title'], 'item': url}]})
        art = ld({'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'], 'description': p['gdesc'],
                  'datePublished': date, 'dateModified': date, 'inLanguage': 'he', 'mainEntityOfPage': url,
                  'image': DOMAIN + '/og-share.jpg', 'author': pub, 'publisher': pub})
        rel = ''
        if p['related']:
            rel = '<p class="rel-t">הטיפולים שהזכרנו במאמר</p><div class="list">' + ''.join(
                f'<a href="{u}"><span class="tt"><span class="nm">{html.escape(t)} ←</span></span></a>' for t, u in p['related']) + '</div>'
        others = [(j, s2, q) for j, (s2, d2, q) in enumerate(posts) if s2 != slug][:3]
        more = '<p class="rel-t">עוד מהבלוג</p><div class="list">' + ''.join(card(j + 1, s2, q) for j, s2, q in others) + '</div>'
        cta_text = p['cta'] or 'רוצה לדעת מה מתאים לעור שלך? כתבי לנו בוואטסאפ'
        btn_q, _, btn_t = cta_text.partition('?')
        cta = (f'<div class="post-cta"><p>{html.escape(btn_q.strip())}{"?" if _ else ""}</p>'
               f'<a class="btn" href="{wa("היי, קראתי באתר את המאמר \"" + p["title"].split(":")[0] + "\" ואשמח להתייעץ.")}" target="_blank" rel="noopener">'
               f'{html.escape(btn_t.strip() or "כתבי לנו בוואטסאפ")}</a></div>')
        page = (head + meta(p['gtitle'], p['gdesc'], url, 'article') + after + CSS + crumbs + art + body0
                + '<a class="back" href="/blog">→ לכל המאמרים</a>'
                + f'<nav class="crumbs" aria-label="פירורי לחם"><a href="/">בית</a><span aria-hidden="true">›</span><a href="/blog">בלוג</a><span aria-hidden="true">›</span>{html.escape(p["title"].split(":")[0])}</nav>'
                + f'<article class="post"><p class="eyebrow" style="margin-top:40px">בלוג · דיאנה רום</p><h1 class="serif">{html.escape(p["title"])}</h1>'
                + f'<p class="meta">{mins} דקות קריאה</p><div class="prose">{p["body"]}</div>{cta}{rel}{more}</article>' + tail)
        (out / 'blog' / f'{slug}.html').write_text(page, encoding='utf-8')
    # list page
    url = DOMAIN + '/blog'
    title = 'בלוג: מדריכים לטיפוח העור | דיאנה רום, עדי'
    desc = 'מדריכים ותשובות מהקליניקה בעדי: פיגמנטציה, צלקות אקנה, נקבוביות, מיצוק העור, אקנה בבגרות והלחמת ריסים.'
    crumbs = ld({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'בית', 'item': DOMAIN + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'בלוג', 'item': url}]})
    blog = ld({'@context': 'https://schema.org', '@type': 'Blog', 'name': 'הבלוג של דיאנה רום', 'url': url, 'inLanguage': 'he', 'publisher': pub,
               'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': f'{DOMAIN}/blog/{s}', 'datePublished': d} for s, d, p in posts]})
    page = (head + meta(title, desc, url) + after + CSS + crumbs + blog + body0
            + '<a class="back" href="/">→ חזרה לדף הבית</a>'
            + '<nav class="crumbs" aria-label="פירורי לחם"><a href="/">בית</a><span aria-hidden="true">›</span>בלוג</nav>'
            + '<p class="eyebrow" style="margin-top:40px">בלוג</p><h1 class="serif" style="font-size:52px;font-weight:300">מהקליניקה אלייך</h1>'
            + '<p class="intro">תשובות לשאלות שאנחנו שומעות הכי הרבה בקליניקה: מה עומד מאחורי בעיות עור נפוצות, מה באמת עוזר, ומה אפשר לעשות כבר בבית.</p>'
            + '<div class="grp"><div class="list">' + ''.join(card(i + 1, s, p) for i, (s, d, p) in enumerate(posts)) + '</div></div>'
            + '<div class="list-cta"><p>יש לך שאלה על העור שלך? נשמח לענות.</p><a class="btn" href="' + wa('היי, הגעתי מהבלוג באתר ואשמח להתייעץ.') + '" target="_blank" rel="noopener">להתייעצות אישית בוואטסאפ</a></div>'
            + tail)
    (out / 'blog.html').write_text(page, encoding='utf-8')
    link_from_treatments(out, posts)
    return ['/blog'] + [f'/blog/{s}' for s, d, p in posts], {s: p['words'] for s, d, p in posts}


def link_from_treatments(out, built):
    """Adds a 'from the blog' line to each treatment page that an article links to."""
    by = {}
    for f, slug, date in POSTS:
        p = parse(D / 'blog-md' / f)
        for t, u in p['related']:
            by.setdefault(u.strip('/'), []).append((slug, p['title'].split(':')[0]))
    for page, arts in by.items():
        fp = out / f'{page}.html'
        if not fp.exists(): continue
        t = fp.read_text(encoding='utf-8')
        if 'class="blog-rel"' in t or '<div class="end">' not in t: continue
        links = ' · '.join(f'<a href="/blog/{s}">{html.escape(n)}</a>' for s, n in arts)
        block = ('<style>.blog-rel{max-width:900px;margin-top:34px;font-size:18px;line-height:1.8;color:var(--c-ink)}'
                 '.blog-rel b{display:block;font-weight:600;color:var(--c-accent);font-size:15px;letter-spacing:.06em}'
                 '.blog-rel a{color:var(--c-accent);text-decoration:underline;text-underline-offset:3px}</style>'
                 f'<p class="blog-rel"><b>לקריאה נוספת בבלוג</b>{links}</p>\n  ')
        t = t.replace('<div class="end">', block + '<div class="end">', 1)
        fp.write_text(t, encoding='utf-8')
