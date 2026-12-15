import re, sys, os, shutil
D = sys.argv[1]; LIVE = sys.argv[2]; BK = sys.argv[3]
parts = [('p1', 'פתיחה-אלגנטי-ב-שזיף.html'), ('p2', 'חלק2-מה-העור-צריך-שזיף.html'),
         ('p3', 'חלק3-טיפולים-שזיף.html'), ('p4', 'חלק4-למה-דיאנה-רום-שזיף.html'),
         ('p5', 'חלק5-תהליך-שזיף.html'), ('p6', 'חלק6-המלצות-שזיף.html'),
         ('p7', 'חלק7-בוטיק-שזיף.html'), ('p7b', 'חלק7ב-שאלות-נפוצות-שזיף.html'),
         ('p8', 'חלק8-9-מיקום-ופוטר-שזיף.html')]
os.makedirs(BK, exist_ok=True)
for _, fn in parts + [(None, '_shell.html'), (None, 'דף-הבית-שזיף.html')]:
    shutil.copy2(os.path.join(D, fn), os.path.join(BK, fn))

live = open(LIVE, encoding='utf-8').read()
css = re.search(r'<style>\n(.*?)</style>', live, re.S).group(1)
marks = list(re.finditer(r'^/\* ---- .*? ---- \*/\n', css, re.M))
assert len(marks) == 9, len(marks)
acc = css.index('  /* נגישות */')
shell_pre, shell_post = css[:marks[0].start()], css[acc:]
pcss = {}
for i, (pid, _) in enumerate(parts):
    end = marks[i+1].start() if i < 8 else acc
    c = css[marks[i].end():end]
    c = re.sub(r'#%s(?![\w-])(?=\s*[{,])' % pid, 'body', c)
    c = re.sub(r'#%s(?![\w-]) ' % pid, '', c)
    assert ('#%s' % pid) not in re.sub(r'#p\d+b?\w', '', c) or True
    pcss[pid] = c

main = re.search(r'<main>\n(.*)\n</main>', live, re.S).group(1)
starts = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r'<div id="(p\d+b?)" class="part ?([^"]*)" data-anchor="[^"]*">\n<span id="[^"]*" class="anchor"></span>', main)]
assert sorted(s[1] for s in starts) == sorted(p for p, _ in parts), starts
print('body order:', [s[1] for s in starts])
bodies = {}
for i, (pos, pid, cls) in enumerate(starts):
    seg = main[pos: starts[i+1][0] if i < 8 else len(main)]
    seg = re.sub(r'^<div[^>]*>\n<span[^>]*></span>', '', seg)
    seg = re.sub(r'\n</div>\n?$', '', seg)
    bodies[pid] = (cls.strip(), seg)

js = re.search(r'<script>\n(.*?)\n</script>', live, re.S).group(1)
def cut(a, b):
    i = js.index(a); j = js.index(b) if b else len(js); return js[i:j].strip('\n')
K2, K5, KT, KH = "(function(){\n  const L=t=>", "(()=>{\n  /* לפני ואחרי", "(()=>{\n  /* ציר הזמן", "(()=>{\n  /* חזרה לדף הבית"
pjs = {'p2': [cut(K2, K5)], 'p5': [cut(K5, KT), cut(KT, KH)]}
home_js = cut(KH, None)
shell_js = js[:js.index(K2)].strip('\n')

for pid, fn in parts:
    path = os.path.join(D, fn)
    old = open(path, encoding='utf-8').read()
    head = old[:old.index('<style>')]
    cls, body = bodies[pid]
    scripts = ''.join('\n<script>\n%s\n</script>' % s for s in pjs.get(pid, []))
    new = '%s<style>\n%s</style>\n</head>\n<body%s>%s%s\n</body>\n</html>\n' % (head, pcss[pid], (' class="%s"' % cls) if cls else '', body, scripts)
    open(path, 'w', encoding='utf-8').write(new)

sh = open(os.path.join(D, '_shell.html'), encoding='utf-8').read()
s_head = sh[:sh.index('<style>')]
s_mid = live[live.index('</style>'):live.index('<main>')+len('<main>\n')]
s_tail = live[live.index('</main>'):live.index('<script>')]
sh_new = s_head + '<style>\n' + shell_pre + '/*PARTS_CSS*/\n' + shell_post + s_mid + '<!--PARTS-->\n' + s_tail + '<script>\n' + shell_js + '\n/*PARTS_JS*/\n\n' + home_js + '\n</script>\n</body>\n</html>\n'
open(os.path.join(D, '_shell.html'), 'w', encoding='utf-8').write(sh_new)
print('written')
