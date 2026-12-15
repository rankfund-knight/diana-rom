import re, sys, os
d = sys.argv[1]; out = sys.argv[2]
parts = [('p1', 'פתיחה-אלגנטי-ב-שזיף.html', 'top'),
         ('p2', 'חלק2-מה-העור-צריך-שזיף.html', 'quiz'),
         ('p3', 'חלק3-טיפולים-שזיף.html', 'treatments'),
         ('p4', 'חלק4-למה-דיאנה-רום-שזיף.html', 'why'),
         ('p5', 'חלק5-תהליך-שזיף.html', 'process'),
         ('p6', 'חלק6-המלצות-שזיף.html', 'reviews'),
         ('p7b', 'חלק7ב-שאלות-נפוצות-שזיף.html', 'faq'),
         ('p7', 'חלק7-בוטיק-שזיף.html', 'boutique'),
         ('p8', 'חלק8-9-מיקום-ופוטר-שזיף.html', 'contact')]

def split_rules(css):
    i, n, res = 0, len(css), []
    while i < n:
        j = css.find('{', i)
        if j < 0: break
        sel = css[i:j].strip()
        depth, k = 1, j + 1
        while depth and k < n:
            if css[k] == '{': depth += 1
            elif css[k] == '}': depth -= 1
            k += 1
        res.append((sel, css[j+1:k-1])); i = k
    return res

def pre(sel, pid):
    outs = []
    for s in sel.split(','):
        s = s.strip()
        if not s: continue
        if s in (':root', 'body', 'html'): outs.append('#' + pid)
        elif s.startswith('body'): outs.append('#' + pid + s[4:])
        else: outs.append('#%s %s' % (pid, s))
    return ','.join(outs)

def scope(css, pid):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    o = []
    for sel, body in split_rules(css):
        if sel.startswith('@keyframes'): o.append('%s{%s}' % (sel, body))
        elif sel.startswith('@media'): o.append('%s{%s}' % (sel, scope(body, pid)))
        else: o.append('%s{%s}' % (pre(sel, pid), body))
    return '\n'.join(o)

styles, bodies, scripts = [], [], []
for pid, fn, anchor in parts:
    h = open(os.path.join(d, fn), encoding='utf-8').read()
    css = re.search(r'<style>(.*?)</style>', h, re.S).group(1)
    m = re.search(r'<body([^>]*)>(.*?)</body>', h, re.S)
    battrs, body = m.group(1), m.group(2)
    js = re.findall(r'<script>(.*?)</script>', body, re.S)
    body = re.sub(r'<script>.*?</script>', '', body, flags=re.S)
    cls = re.search(r'class="([^"]*)"', battrs)
    styles.append('/* ---- %s ---- */\n' % fn + scope(css, pid))
    bodies.append('<div id="%s" class="part %s" data-anchor="%s">\n<span id="%s" class="anchor"></span>%s\n</div>' % (pid, cls.group(1) if cls else '', anchor, anchor, body))
    scripts += js

html = open(os.path.join(d, '_shell.html'), encoding='utf-8').read()
html = html.replace('/*PARTS_CSS*/', '\n'.join(styles)).replace('<!--PARTS-->', '\n'.join(bodies)).replace('/*PARTS_JS*/', '\n'.join(scripts))
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from _breaks import add_breaks
open(out, 'w', encoding='utf-8').write(add_breaks(html))
print('ok', len(html))
