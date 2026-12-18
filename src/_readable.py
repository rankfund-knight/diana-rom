# Phone readability layer (small screens only), added to every page at build time.
#
# On a ~360px phone the site's thin type (font-weight 300), faded text (opacity .6-.85),
# wide letter-spacing and 12.5-14px labels were hard to read on the mauve backgrounds.
# This block, placed last in <head>, raises them on screens up to 600px wide:
#  - body text: regular weight (400), full opacity, ink colour;
#  - small labels (breadcrumbs, eyebrows, buttons, links, tabs, footer): at least 15px,
#    less letter-spacing (wide tracking breaks up Hebrew words);
#  - footer/legal lines: no fading, so they reach WCAG AA (4.5:1) on mauve.
# Every rule is prefixed with "html body" so it outranks the page's own rules without !important.
# Desktop is untouched. The home quiz (#p2) is left alone on purpose.
import re

_BODY_TEXT = [
    # home page
    '#p4 .text p', '#p4 .facts p', '#p4 .crew li span', '#p4 .crew .others', '#p3 .sq .ds',
    '#p5 .lead', '#p5 .how-lead', '#p5 .proccta p', '#p8 .from', '#p8 .hours span', '#p8 .ft .addr',
    '#p8 .tl li', '#p8 .ft ul.plain li', '#p8 .mapask p',
    # treatment pages
    '.lead', '.about .txt p', '.half p', '.laser p', '.flow p', '.rel p', '.sq p', '.end .from',
]
_LABELS = [
    # treatment pages
    '.crumbs', '.sub', '.link', '.back', '.about .kw span', '.sq .areas', '.rel span', '.facts div>span',
    '.jump a', '.foot', '.foot span', '.foot nav a', '.foot a',
    # home page
    '#p3 .sr-c .lbl', '#p5 .tline .when', '#p5 .nav .count', '#p5 .pair figcaption span', '#p6 .q figcaption',
    '#p8 .map .note', '#p8 .bottom', '#p8 .bottom a', '#p8 .credit',
    # reels, before/after tags and notes, legal pages
    '.reels .ig', '.ba .two span', '.ba .note', '.legal .upd', '.lnav a',
    '.cookies', '.cookies button', '.cookies a',
]


def _sel(items):
    # :not(#p2 *) keeps the home quiz out of it (another change owns that area)
    return ','.join('html body ' + s + ':not(#p2 *)' for s in items)


CSS = ('<style id="readable">@media (max-width:600px){'
       + _sel(_BODY_TEXT) + '{font-weight:400;opacity:1}'
       + _sel(_LABELS) + '{font-size:15px;letter-spacing:.02em;opacity:1}'
       # titles: the 300 weight reads thin at phone sizes; big decorative numbers stay light
       + 'html body :is(h1,h2):not(#p2 *){font-weight:400}'
       # treatment hero: the WhatsApp button and the kicker line under the title
       + 'html body :is(.hero,.list-cta,.fit) .btn{font-size:15.5px;letter-spacing:.03em}'
       + 'html body .crumbs span{opacity:1}'
       # small text links get a taller tap area (WCAG 2.2: at least 24px)
       + 'html body :is(.crumbs a,.foot a,.lnav a,#p8 .bottom a){display:inline-block;padding-block:6px}'
       + 'html body .jump a{color:var(--c-ink,#233136)}'
       + 'html body :is(.eyebrow,#p4 .eyebrow){letter-spacing:.04em}'
       # home footer legal line was faded to 60% (3.1:1 on mauve)
       + 'html body #p8 .bottom,html body #p8 .bottom a,html body #p8 .credit{color:var(--c-ink,#233136)}'
       + '}'
       # 320px phones: header (logo + Instagram + WhatsApp) was ~40px wider than the screen
       + '@media (max-width:600px){html body :is(.top,#p1 header) :is(.wa-btn,.ig-btn){gap:0}html body #p1 header{column-gap:18px}html body .top{column-gap:16px}html body :is(.hero,.wrap) .top img{height:44px}}'
       + '@media (max-width:340px){html body .hero.r1 .top img,html body #p1 header img{height:44px}}'
       + '@media (min-width:1001px) and (max-width:1279px){html body .top nav{gap:24px;letter-spacing:.08em}html body .top nav a{white-space:nowrap}html body #p1 nav{gap:22px;font-size:15px;letter-spacing:.02em}html body #p1 nav a{white-space:nowrap}html body #p1 header{padding-inline:40px}html body #p1 header img{height:76px}}'
       + '</style>')


# FAQ questions are flex rows (number, question, +). When a question holds a <bdi> (e.g. "SHR"),
# each text run became its own flex item, so phones showed the question split into columns with
# gaps ("מה זה הסרת / שיער בשיטת · SHR · ?"). Wrapping the question text in one span keeps it a
# single item. Applies on every screen size; nothing changes visually where it already fit.
_SUMMARY = re.compile(r'<summary>((?:(?!</summary>).)*?<bdi(?:(?!</summary>).)*?)</summary>', re.S)


def _wrap_summary(m):
    inner = m.group(1)
    # only plain question text: leave rows that hold their own layout (h3, icons, spans) alone
    if inner.startswith('<') or re.search(r'<(?!/?bdi\b)', inner):
        return m.group(0)
    return '<summary><span class="q-t">' + inner + '</span></summary>'


def sync(html):
    html = _SUMMARY.sub(_wrap_summary, html)
    html = re.sub(r'<style id="readable">.*?</style>', '', html, flags=re.S)
    if '</head>' in html:
        html = html.replace('</head>', CSS + '</head>', 1)
    return html
