# Google rating badge ("5.0 ★★★★★ · 71 ביקורות בגוגל"), static and script-free so PageSpeed stays at 100.
#
# The numbers live in _google_rating.json (last-known values, committed). At build time, if the
# GOOGLE_PLACES_API_KEY env var is set, refresh() asks the Google Places API (New) for the listing's
# current rating and review count and saves them back to the JSON. If the key is missing or the call
# fails for any reason, the build carries on with the last-known values.
#
# Cost: one Place Details call per build (rating + userRatingCount = "Place Details Enterprise",
# 1,000 free calls a month). The place ID is looked up once by text search and matched to the
# listing's CID; set GOOGLE_PLACE_ID to skip that lookup.
#
# sync(html) is applied to every page by _build_package.py:
#  - adds the badge right after the hero's first <div class="ctas">…</div> (home + treatment pages),
#  - fills every <span data-gr="rating|count|reviews|asof">…</span> with the current values,
#  - adds the badge CSS to the page's <head>.
import datetime, json, os, pathlib, re, sys, urllib.parse, urllib.request

_D = pathlib.Path(__file__).parent
DATA = _D / '_google_rating.json'
CID = '16064700612492489538'  # the Diana Rom Google Business listing
LISTING = 'https://www.google.com/maps?cid=' + CID
QUERY = 'דיאנה רום בית של יופי עדי'
MONTHS = ['ינואר', 'פברואר', 'מרץ', 'אפריל', 'מאי', 'יוני', 'יולי', 'אוגוסט', 'ספטמבר', 'אוקטובר', 'נובמבר', 'דצמבר']


def _load():
    return json.loads(DATA.read_text(encoding='utf-8'))


def _api(url, key, fields, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={'X-Goog-Api-Key': key, 'X-Goog-FieldMask': fields,
                                          'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())


def refresh():
    """Fetch fresh numbers from Google if a key is set. Returns the data to use (never raises)."""
    data = _load()
    key = os.environ.get('GOOGLE_PLACES_API_KEY', '').strip()
    if not key:
        print('google rating: no GOOGLE_PLACES_API_KEY, using last-known', data['rating'], data['count'])
        return data
    try:
        pid = os.environ.get('GOOGLE_PLACE_ID', '').strip() or data.get('place_id') or ''
        if not pid:
            res = _api('https://places.googleapis.com/v1/places:searchText', key, 'places.id,places.googleMapsUri',
                       {'textQuery': QUERY, 'languageCode': 'iw', 'regionCode': 'IL'})
            hits = [p for p in res.get('places', []) if 'cid=' + CID in p.get('googleMapsUri', '')]
            if not hits:
                raise ValueError('listing not found by text search; set GOOGLE_PLACE_ID')
            pid = hits[0]['id']
        p = _api('https://places.googleapis.com/v1/places/' + urllib.parse.quote(pid), key, 'rating,userRatingCount')
        rating, count = float(p['rating']), int(p['userRatingCount'])
        if not (1 <= rating <= 5 and count > 0):
            raise ValueError(f'implausible values {rating} {count}')
        data.update(rating=rating, count=count, place_id=pid, updated=datetime.date.today().isoformat())
        DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('google rating: fetched', rating, count)
    except Exception as e:  # network, quota, bad key: keep the last-known values
        print('google rating: fetch failed (' + type(e).__name__ + ': ' + str(e)[:200] + '), using last-known',
              data['rating'], data['count'], file=sys.stderr)
    return data


def _texts(d):
    rating = f"{d['rating']:.1f}"
    count = f"{d['count']:,}"
    reviews = 'ביקורת אחת' if d['count'] == 1 else count + ' ביקורות'
    y, m, _ = d['updated'].split('-')
    return {'rating': rating, 'count': count, 'reviews': reviews, 'asof': MONTHS[int(m) - 1] + ' ' + y}


_STAR = 'M12 2.2l2.9 6.6 7.1.6-5.4 4.7 1.6 7-6.2-3.7-6.2 3.7 1.6-7L1.9 9.4l7.1-.6z'
CSS = ('<style id="grb">'
       '.grb{display:inline-flex;align-items:center;gap:10px;padding:8px 14px;'
       'border:1px solid rgba(95,66,88,.3);border-radius:999px;background:rgba(255,255,255,.6);'
       'color:var(--c-accent,#5F4258);text-decoration:none;font-size:16px;line-height:1.2;white-space:nowrap}'
       '.grb,#p1 .grb{margin-top:22px}'  # #p1 resets margins on all its children
       '.grb:hover,.grb:focus-visible{background:#fff;border-color:var(--c-accent,#5F4258)}'
       '.grb b{font-weight:700;font-size:17px;color:var(--c-ink,#233136)}.grb svg{width:92px;height:18px;flex:none;display:block}'
       '.grb .g{font-weight:600;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}'
       '@media (max-width:600px){.grb{font-size:15px;gap:8px;padding:7px 12px}.grb svg{width:80px;height:16px}}'
       '</style>')


def badge(d):
    t = _texts(d)
    pct = max(0.0, min(1.0, d['rating'] / 5))
    stars = ''.join(f'<path transform="translate({i * 24} 0)" d="{_STAR}"/>' for i in range(5))
    # Gold stars clipped to the rating over pale stars, so 4.6 shows 4.6 stars. The clip rect starts on the
    # left: SVG coordinates are not mirrored in RTL, and stars fill left to right as Google shows them.
    svg = (f'<svg viewBox="0 0 120 24" aria-hidden="true" focusable="false">'
           f'<defs><clipPath id="grb-c"><rect width="{120 * pct:.1f}" height="24"/></clipPath></defs>'
           f'<g fill="rgba(95,66,88,.22)">{stars}</g><g fill="#E9A100" clip-path="url(#grb-c)">{stars}</g></svg>')
    # starts with the visible words, so voice-control users can say what they see (WCAG 2.5.3)
    label = f"{t['rating']} {t['reviews']} בגוגל: דירוג {t['rating']} מתוך 5. נפתח בחלון חדש"
    return (f'<a class="grb" href="{LISTING}" target="_blank" rel="noopener" aria-label="{label}">'
            f'<b dir="ltr">{t["rating"]}</b>{svg}<span>{t["reviews"]} <span class="g">בגוגל</span></span></a>')


_DATA = None


def sync(html):
    global _DATA
    if _DATA is None:
        _DATA = refresh()
    d, t = _DATA, _texts(_DATA)
    html = re.sub(r'<a class="grb".*?</a>', '', html, flags=re.S)
    html = re.sub(r'<style id="grb">.*?</style>', '', html, flags=re.S)
    html = re.sub(r'(<span data-gr="(rating|count|reviews|asof)">)[^<]*(</span>)',
                  lambda m: m.group(1) + t[m.group(2)] + m.group(3), html)
    m = re.search(r'<div class="ctas">.*?</div>', html, flags=re.S)
    if m and '<main' in html:
        html = html[:m.end()] + badge(d) + html[m.end():]
        html = html.replace('</head>', CSS + '</head>', 1)
    return html
