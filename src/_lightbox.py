# Photo lightbox (_lightbox.js): content photos open full size in a popup with swipe/keyboard.
# Applied at build time by _build_package.py: sync(html) inlines the script before </body> on
# every page that has a <main>. Inline and tiny (~2 KB gzipped), runs after parsing, adds no request.
import pathlib, re

_SRC = (pathlib.Path(__file__).parent / '_lightbox.js').read_text(encoding='utf-8')
_MIN = re.sub(r'/\*.*?\*/', '', _SRC, flags=re.S)
_MIN = '\n'.join(l.strip() for l in _MIN.splitlines() if l.strip())
TAG = '<script id="lightbox">' + _MIN + '</script>'


def sync(html):
    html = re.sub(r'<script id="lightbox">.*?</script>', '', html, flags=re.S)
    if '<main' not in html or '</body>' not in html:
        return html
    i = html.rfind('</body>')
    return html[:i] + TAG + html[i:]
