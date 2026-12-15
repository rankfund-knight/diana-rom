# סבב עיצוב 1 (15.12.2026): מחיל את שינויי העיצוב על דף הבית.
# קורא את הגרסה המקורית מהגיבוי (גיבוי\לפני-סבב-עיצוב-1-14.12) וכותב את דף-הבית-שזיף.html. אפשר להריץ שוב ושוב.
# מריצים: py -I -X utf8 _round1_home.py
import re, pathlib
D = pathlib.Path(__file__).parent
SRC = D / 'גיבוי' / 'לפני-סבב-עיצוב-1-14.12' / 'דף-הבית-שזיף.html'
DST = D / 'דף-הבית-שזיף.html'
h = SRC.read_text(encoding='utf-8')

def sub1(pat, repl, s, flags=re.S):
    out, n = re.subn(pat, lambda m: repl, s, count=1, flags=flags)
    assert n == 1, ('no match', pat[:70])
    return out
def rep1(old, new, s):
    assert s.count(old) == 1, ('count', s.count(old), old[:70])
    return s.replace(old, new)

def RM(target, more, less='קראי פחות', extra=''):
    return (f'<button type="button" class="rm" aria-expanded="false" aria-controls="{target}" data-more="{more}" data-less="{less}"{extra}>'
            f'<span class="rm-t">{more}</span><span class="rm-i" aria-hidden="true"></span></button>')

# ------------------------------------------------------------------ 1. פתיחה
# כפתור עצירה בלבד במקום סרגל הנקודות
m = re.search(r'<div class="dots"><button type="button" class="pp".*?</button>(?:<button type="button" aria-label="תמונה.*?</button>)+</div>', h, re.S)
assert m
pp = re.search(r'<button type="button" class="pp".*?</button>', m.group(0), re.S).group(0)
h = h.replace(m.group(0), pp)
# ------------------------------------------------------------------ 2. הסרת באנר הניווט
h = sub1(r'<nav class="cats".*?</nav>\n\n', '\n', h)
h = h.replace('#p1 .cats a{font-size:16px;padding:10px 6px;gap:5px;min-height:52px}#p1 .cats a::after{display:none}', '')
h = re.sub(r'^#p1 \.cats[^\n]*\n', '', h, flags=re.M)
# ------------------------------------------------------------------ 3. שאלון חדש
QUIZ = '''<section class="quiz grain" aria-labelledby="q-h">
  <div>
    <p class="eyebrow">איזה טיפול מתאים לי?</p>
    <h2 id="q-h" class="serif">בואי נכיר את העור שלך.</h2>
    <p class="lead">שתי שאלות קצרות שיעזרו לנו לכוון אותך לטיפולים שכדאי לך להכיר.</p>
    <div class="qprog"><span class="qp-t" id="qpT">שלב 1 מתוך 2</span><span class="qp-bar" aria-hidden="true"><i class="on"></i><i></i></span></div>

    <div class="q" id="q1">
      <fieldset>
        <legend class="qh">מה היית רוצה לשפר בעור שלך?</legend>
        <p class="qs">לחצי על כל האפשרויות שמתאימות לך. ניתן לבחור יותר מאחת.</p>
        <div class="opts" id="o1"></div>
      </fieldset>
      <div class="qnav"><span class="qsel" id="qSel" aria-live="polite"></span><button type="button" class="qbtn" id="next" disabled>לשאלה הבאה<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 8 12l7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>
    </div>

    <div class="q" id="q2" hidden>
      <fieldset>
        <legend class="qh">באיזה גיל את?</legend>
        <p class="qs">העור צריך דברים שונים בכל שלב בחיים. בחרי אפשרות אחת.</p>
        <div class="opts ages" id="o2">
          <label class="opt"><input type="radio" name="age" value="teen" data-l="נוער וחיילים, עד גיל 21"><span class="cb" aria-hidden="true"></span><span class="tx"><b>עד 21</b><small>נוער וחיילים</small></span></label>
          <label class="opt"><input type="radio" name="age" value="25" data-l="גיל 22–29"><span class="cb" aria-hidden="true"></span><span class="tx"><b dir="ltr">22–29</b></span></label>
          <label class="opt"><input type="radio" name="age" value="30" data-l="גיל 30–39"><span class="cb" aria-hidden="true"></span><span class="tx"><b dir="ltr">30–39</b></span></label>
          <label class="opt"><input type="radio" name="age" value="40" data-l="גיל 40 ומעלה"><span class="cb" aria-hidden="true"></span><span class="tx"><b>40 ומעלה</b></span></label>
        </div>
      </fieldset>
      <div class="qnav"><button type="button" class="qback" id="back"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>חזרה</button><button type="button" class="qbtn" id="show" disabled>להצגת ההמלצה<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 8 12l7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>
    </div>

    <article class="result" id="res" aria-live="polite" hidden>
      <p class="tag">טיפול שכדאי להכיר</p>
      <h3 class="serif" id="rTitle"></h3>
      <p class="for" id="rFor"></p>
      <p class="why" id="rWhy"></p>
      <div class="rmore" id="rMoreWrap" hidden>__RMORE__</div>
      <p class="sec" id="rSec" hidden></p>
      <h4>מה אפשר לעשות כבר בבית</h4>
      <ol id="rTips"></ol>
      <div class="ctas">
        <a class="btn" id="rWa" href="https://wa.me/972524339725?text=%D7%94%D7%99%D7%99%2C%20%D7%94%D7%92%D7%A2%D7%AA%D7%99%20%D7%9E%D7%94%D7%90%D7%AA%D7%A8%20%D7%95%D7%90%D7%A9%D7%9E%D7%97%20%D7%9C%D7%A7%D7%91%D7%95%D7%A2%20%D7%AA%D7%95%D7%A8." target="_blank" rel="noopener">להתאמה אישית מול הקליניקה</a>
        <a class="btn ghost" id="rGo" href="#">לפרטים על הטיפול ←</a>
        <button type="button" class="again" id="again">להתחיל מחדש</button>
      </div>
    </article>
    <p class="fine">זו הכוונה ראשונית ולא אבחון מקצועי. את הטיפול המתאים לך נבחר לאחר היכרות מקצועית עם העור, מצבו והצרכים שלך.</p>
  </div>
</section>'''.replace('__RMORE__', RM('rMore', 'קראי עוד'))
h = sub1(r'<section class="quiz grain" aria-labelledby="q-h">.*?</section>', QUIZ, h)

# ------------------------------------------------------------------ 4. הסיפור שלנו: בלי "הנשים בבית"
h = sub1(r'    <button type="button" class="more" aria-expanded="false" aria-controls="story-text".*?</button>\n    <div class="crew".*?</ul>\n      <p class="others">.*?</p>\n    </div>\n',
         '    ' + RM('story-text', 'קראי את הסיפור המלא') + '\n', h)
# מידע על המטפלות עובר לתוך הסיפור המורחב
h = rep1('''<p>הידע שצברנו לאורך השנים מאפשר לנו לבנות תהליכי טיפול אישיים, מתוך היכרות עם העור, אורח החיים והצרכים המשתנים של כל אישה.</p>''',
 '''<p>הידע שצברנו לאורך השנים מאפשר לנו לבנות תהליכי טיפול אישיים, מתוך היכרות עם העור, אורח החיים והצרכים המשתנים של כל אישה.</p>
      <p>את הטיפולים מעבירות דיאנה, מייסדת הקליניקה והבוטיק מאז 1994, מיכל ושלומית, כולן קוסמטיקאיות, ולירי, שמתמחה בהלחמת ריסים. לצידן עובדת בקליניקה קרינה, קוסמטיקאית.</p>''', h)
h = rep1('''<p>מתוך העולמות האלה נולד טיפול המשלב מגע עמוק, צלילים ומים, ומתמקד בקרקפת, בראש, בפנים, בצוואר ובשכמות. זמן המוקדש להרפיה, לשקט ולהתכנסות פנימה.</p>''',
 '''<p>מתוך העולמות האלה נולד טיפול המשלב מגע עמוק, צלילים ומים, ומתמקד בקרקפת, בראש, בפנים, בצוואר ובשכמות. זמן המוקדש להרפיה, לשקט ולהתכנסות פנימה.</p>
      <p><a href="https://mayachen.co.il" target="_blank" rel="noopener">מאיה חן</a> מעבירה ספא ראש יפני ועיסוי פנים קובידו, שטיפה אנרגטית בשיטת נאדר בוטו וליווי רגשי משולב עם מגע, מים וצלילים.</p>''', h)

# ------------------------------------------------------------------ 7. סדרות: בלי "3–6 מפגשים" ובלי הכדורים
h, n = re.subn(r'<span class="dots" aria-label="3 עד 6 מפגשים">.*?מפגשים</span></span>', '', h, flags=re.S)
assert n == 5, n

# ------------------------------------------------------------------ 14. תהליך טיפולי: גרפי, מרווח, עם הרחבה מתקפלת
HOW = '''<div class="how">
    <h3>איך אנחנו בונות תהליך טיפולי?</h3>
    <p class="how-lead">לכל עור יש היסטוריה משלו. גם הדרך לטפל בו היא אישית.</p>
    <ol class="hsteps" id="procTl">
      <li><b class="num" aria-hidden="true">01</b><strong>היכרות ואבחון</strong><span class="sh">מכירות את העור שלך.</span></li>
      <li><b class="num" aria-hidden="true">02</b><strong>התאמה אישית</strong><span class="sh">בונות תוכנית טיפול.</span></li>
      <li><b class="num" aria-hidden="true">03</b><strong>שגרת טיפוח בבית</strong><span class="sh">ממשיכות את התהליך בבית.</span></li>
      <li><b class="num" aria-hidden="true">04</b><strong>ליווי ומעקב</strong><span class="sh">מדייקות לאורך הדרך.</span></li>
    </ol>
    __RM__
    <div class="how-more collapsed" id="how-more">
      <div class="hp"><p>אחד הדברים שלמדנו לאורך השנים הוא שלכל עור יש היסטוריה משלו. הטיפולים שעבר, החשיפה לשמש, השינויים ההורמונליים, אורח החיים ושגרת הטיפוח שלו.</p><p>כל אלה נלקחים בחשבון כשאנחנו בונות תהליך טיפולי.</p></div>
      <dl class="hlong">
        <div><dt>היכרות ואבחון העור</dt><dd>הכל מתחיל בשיחה ובהסתכלות מקצועית על העור. נבין מה היית רוצה לשפר, נבחן את מצב העור ונגדיר יחד את מטרות הטיפול.</dd></div>
        <div><dt>בניית תוכנית טיפול אישית</dt><dd>מתוך מגוון הטכנולוגיות, החומרים הפעילים והמעבדות המקצועיות שאיתן אנחנו עובדות, נבחר את הטיפולים ואת השילובים המתאימים לעור שלך.</dd></div>
        <div><dt>שגרת טיפוח ביתית</dt><dd>לעבודה שנעשית בבית, בין המפגשים, יש משמעות גדולה. נתאים לך שגרת טיפוח מדויקת ופשוטה ליישום, שתשתלב בחיים שלך ותתמוך בתהליך המקצועי.</dd></div>
        <div><dt>ליווי ומעקב</dt><dd>לאורך התהליך אנחנו בוחנות את השינויים בעור, את תגובתו לטיפולים ואת הצורך בהתאמות. העור משתנה, ואיתו גם ההחלטות המקצועיות שלנו.</dd></div>
      </dl>
    </div>
    <a class="go"'''.replace('__RM__', RM('how-more', 'קראי עוד על הגישה הטיפולית שלנו'))
h = sub1(r'<div class="how">.*?<a class="go"', HOW, h)

# ------------------------------------------------------------------ 8. לפני ואחרי: בקרת מעבר ברורה
ARR_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ARR_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5 8 12l7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
BACTL = f'''<div class="ba-ctl" role="group" aria-label="מעבר בין המטופלות">
    <p class="lab">עוד מטופלות ותהליכים</p>
    <div class="ba-row">
      <button type="button" class="arr" id="baPrev" aria-label="המטופלת הקודמת">{ARR_R}<span>הקודמת</span></button>
      <div class="ba-info"><span class="count" id="baCount"></span><span class="ba-case" id="baCase"></span></div>
      <button type="button" class="arr" id="baNext" aria-label="המטופלת הבאה"><span>הבאה</span>{ARR_L}</button>
    </div>
  </div>'''
h = sub1(r'<div class="nav"><button type="button" id="baPrev">.*?</div>\n', BACTL + '\n', h)

# ------------------------------------------------------------------ 9. ביקורות
h = rep1('יש נשים שהכרנו לפני יותר מ-15 שנה.', 'יש נשים שהכרנו לפני יותר מ-25 שנה.', h)
Q = '''<div class="quotes">
    <figure class="q">
      <span class="mark" aria-hidden="true">״</span>
      <blockquote><span class="rv-a">אין הרבה אנשי מקצוע כמו מיכל שמשלבים בין ידיים זהב, ידע מתקדם ולב ענק — אבל את בדיוק כזו.<br>לאורך השנים את תמיד מחדשת, מתקדמת ומתעדכנת, ולא מתפשרת על המקצועיות הכי גבוהה שיש.</span><span class="rv-b collapsed" id="rv1"><br>מעבר לטיפולים המדויקים והתוצאות הנהדרות, היחס האישי, ההקשבה והאכפתיות שלך הופכים כל מפגש לחוויה מיוחדת.<br>זה הרבה מעבר לקוסמטיקה — זו דרך, זו תחושה, זו חברות אמיתית שנבנתה עם השנים.<br>זכיתי בך — גם לפנים וגם לנפש 💖‏.</span></blockquote>
      __RM1__
      <figcaption><b dir="ltr">Iris Alon</b>ביקורת בגוגל</figcaption>
    </figure>
    <figure class="q">
      <span class="mark" aria-hidden="true">״</span>
      <blockquote>אין מילים לתאר את המקצועיות של הבית של יופי , מביאות טכניקות מתקדמות ומוצרים תומכים, בגדים מחמיאים ותמיד עם חיוך מכל הלב וחיבוק ❤️עצום, מחבקות, קליניקה מקצועית שהיא גם בית.</blockquote>
      <figcaption><b dir="ltr">Debbie Gindi</b>ביקורת בגוגל</figcaption>
    </figure>
    <figure class="q">
      <span class="mark" aria-hidden="true">״</span>
      <blockquote><span class="rv-a">אני לקוחה של מיכלי שלומית ודיאנה למעלה מ 15 שנה..מקום שהוא כבר משפחה. טיפולי הפנים ואיכות המוצרים בהן הם משתמשות הם מהטובים שפגשתי.</span><span class="rv-b collapsed" id="rv3"> יש לי מענה 24/7 לכל בעיה שיש בעור או שאלה בנוגע לטיפול או מוצר..אין עליהן!</span></blockquote>
      __RM3__
      <figcaption><b>דנה פרידמן</b>ביקורת בגוגל</figcaption>
    </figure>
  </div>'''.replace('__RM1__', RM('rv1', 'קראי עוד')).replace('__RM3__', RM('rv3', 'קראי עוד'))
h = sub1(r'<div class="quotes">.*?</div></section>', Q + '</section>', h)

# ------------------------------------------------------------------ 10. שאלות נפוצות: הכול סגור
h = rep1('<details open><summary>איך אדע איזה טיפול פנים מתאים לי?</summary>', '<details><summary>איך אדע איזה טיפול פנים מתאים לי?</summary>', h)

# ------------------------------------------------------------------ 11. אופנה: "האהבה הנוספת שלנו"
BQ = '''<section class="bq" aria-labelledby="b-h">
  <div>
    <p class="eyebrow">אופנה וסטיילינג אישי</p>
    <h2 id="b-h" class="serif">האהבה הנוספת שלנו</h2>
    <p class="t">האופנה היא אהבה משותפת של שלושתנו, דיאנה, מיכל ושלומית. לצד עולם הקוסמטיקה, כמעט שני עשורים שאנחנו עוסקות גם בה.</p>
    <p class="t">אנחנו אוהבות בגדים, בדים, צבעים ושילובים מעניינים, ועם השנים האהבה הזאת קיבלה מקום משלה בתוך הקליניקה.</p>
    <p class="t">כך נולד הבוטיק שלנו, עם פריטים שאנחנו בוחרות בקפידה ומגיעים מאירופה ומארצות הברית, מתוך הטעם האישי שלנו ומההיכרות שלנו עם נשים וסגנונות שונים.</p>
    <p class="t">יש נשים שמגיעות במיוחד בשביל הבוטיק, ויש כאלה שנכנסות להציץ אחרי טיפול ויוצאות עם משהו יפה שלא תכננו לקנות.</p>
    <p class="t">גם זה חלק מהבית שיצרנו כאן. מקום שבו קוסמטיקה, אסתטיקה, אופנה ואיכות חיים נפגשים באופן טבעי.</p>
    <a class="go" href="https://www.instagram.com/diana_rom_beauty/" target="_blank" rel="noopener">הבוטיק שלנו באינסטגרם ←</a>
  </div>
  <div class="pics">
    <img src="נכסים/boutique9.webp" alt="הבוטיק של דיאנה רום: מתלים עם בגדים, פוף ורוד ושטיח" loading="lazy">
    <img src="נכסים/boutique-7-043.webp" alt="חולצה מכופתרת בהדפס פרחים כתום-ורוד עם שרשרת אלמוגים" loading="lazy">
    <img src="נכסים/boutique-7-057.webp" alt="חולצת כותנה תכלת רקומה עם ג׳ינס ותיק עור חרדל" loading="lazy">
    <img src="נכסים/boutique-5-059.webp" alt="וסט ומכנסיים רקומים בצבע שמנת, ביד זר פרחים אדומים" loading="lazy">
  </div>
</section>'''
h = sub1(r'<section class="bq" aria-labelledby="b-h">.*?</section>', BQ, h)

# ------------------------------------------------------------------ 12. פוטר: רשימת הטיפולים מתקפלת (הקישורים נשארים ב-HTML)
m = re.search(r'<div>\n      <h3>טיפולים</h3>\n      <ul class="tl">(.*?)</ul>\n    </div>', h, re.S)
assert m
h = h.replace(m.group(0), '<div class="tlcol">\n      <details class="tl-d"><summary><h3>טיפולים</h3><span class="pl" aria-hidden="true"></span></summary>\n      <ul class="tl">' + m.group(1) + '</ul>\n      </details>\n    </div>')

# ------------------------------------------------------------------ CSS
CSS = r'''
/* ===== סבב עיצוב 1 (15.12.2026) ===== */
:root{--ap:var(--c-mauve);--apl:var(--c-ivory);--pu:var(--c-plum)}
/* 1. פתיחה: כותרת בולטת, לוגו גדול, החלפה רכה כל 4 שניות, כפתור עצירה בלבד */
#p1 .photo{width:54%}
#p1 .photo img{transition:opacity 1.4s ease}
#p1 .photo img.on{animation:none}
#p1 header::before{content:"";position:absolute;inset:0 0 -50px;background:linear-gradient(to bottom,rgba(var(--c-deep-rgb),.6),rgba(var(--c-deep-rgb),0));z-index:-1;pointer-events:none}
#p1 header{padding-top:24px}
#p1 header img{height:96px;filter:drop-shadow(0 2px 12px rgba(var(--c-deep-2-rgb),.5))}
#p1 .copy{width:640px;z-index:4}
#p1 .copy::before{content:"";position:absolute;inset:-80px -80px -80px -170px;background:radial-gradient(ellipse at 52% 50%,rgba(var(--c-plum-rgb),.94) 0,rgba(var(--c-plum-rgb),.8) 46%,rgba(var(--c-plum-rgb),0) 74%);z-index:-1;pointer-events:none}
#p1 .eyebrow{font-size:18px;color:var(--c-mauve-hi)}
#p1 .display{font-size:clamp(46px,5vw,78px);line-height:1.04;font-weight:500;text-shadow:0 2px 26px rgba(var(--c-deep-2-rgb),.7),0 1px 3px rgba(var(--c-deep-2-rgb),.6)}
#p1 .display i{color:var(--c-mauve-hi);font-weight:600}
#p1 .sub{font-size:22px;max-width:42ch}
#p1 .photo .pp{position:absolute;z-index:4;left:22px;bottom:26px;width:46px;height:46px;padding:0;border-radius:50%;border:1px solid rgba(var(--c-cream-rgb),.7);background:rgba(var(--c-plum-rgb),.6);cursor:pointer;display:block;backdrop-filter:blur(4px)}
#p1 .photo .pp svg{position:absolute;left:50%;top:50%;width:15px;height:15px;margin:-7.5px 0 0 -7.5px;fill:var(--c-cream)}
#p1 .photo .pp .b{display:none}#p1 .photo .pp.is-p .a{display:none}#p1 .photo .pp.is-p .b{display:inline}
#p1 .photo .pp:hover{background:rgba(var(--c-plum-rgb),.85)}
#p1 .photo .pp:focus-visible{outline:2px solid var(--c-mauve);outline-offset:3px}
@media (max-width:980px){
#p1 .photo{width:100%}
#p1 header img{height:62px}
#p1 .copy{width:auto}
#p1 .copy::before{display:none}
#p1 .display{font-size:clamp(40px,10.5vw,54px)}
#p1 .sub{font-size:18px}
#p1 .photo .pp{left:16px;bottom:auto;top:96px;width:42px;height:42px}}
@media (max-width:600px){#p1 header img{height:54px}}

/* 13. מרכיבי עיצוב משותפים: קו ורוד עתיק מתחת לכותרות */
#p2 h2::after,#p3 h2::after,#p4 h2::after,#p5 h2::after,#p6 h2::after,#p7 h2::after,#p7b h2::after,#p8 h2::after{content:"";display:block;width:76px;height:3px;background:var(--ap);margin-top:26px}
#p2 h2::after{margin-inline:auto}

/* 5. "קראי עוד": שפה אחידה */
.rm{--rmc:var(--c-plum);display:inline-flex;align-items:center;gap:12px;min-height:52px;padding:6px 0;background:none;border:0;color:var(--rmc);font:inherit;font-size:20px;font-weight:700;line-height:1.3;cursor:pointer;text-align:right}
.rm .rm-t{border-bottom:2px solid currentColor;padding-bottom:3px}
.rm .rm-i{position:relative;flex:none;width:34px;height:34px;border:2px solid currentColor;border-radius:50%}
.rm .rm-i::before,.rm .rm-i::after{content:"";position:absolute;left:50%;top:50%;background:currentColor;transform:translate(-50%,-50%)}
.rm .rm-i::before{width:14px;height:2.5px}
.rm .rm-i::after{width:2.5px;height:14px}
.rm[aria-expanded="true"] .rm-i::after{display:none}
.rm:hover .rm-t{border-bottom-width:3px}
.rm:focus-visible{outline:2px solid var(--rmc);outline-offset:4px}
#p4 .rm,#p2 .rm{--rmc:var(--c-mauve)}
.collapsed.rest,.how-more.collapsed,.rv-b.collapsed{display:none}

/* 6. כותרות גדולות והיררכיה */
#p2 h2{font-size:64px}
#p2 .qh{font-size:38px}
#p3 h2{font-size:74px}
#p3 .eyebrow,#p2 .eyebrow,#p4 .eyebrow,#p5 .eyebrow,#p6 .eyebrow,#p7 .eyebrow,#p7b .eyebrow,#p8 .eyebrow{font-size:18px;font-weight:600}
#p3 .gh{font-size:52px;line-height:1.12}
#p3 .pt{font-size:21px;font-weight:700;letter-spacing:.1em;color:var(--pu);margin-bottom:14px}
#p3 .gs{font-size:19px}
#p3 .head .lead{font-size:20px}
#p3 .group{padding:72px 0}
#p3 .stage .t{font-size:28px}
#p3 .stage .a{font-size:17px}
#p3 .sr-c .nm{font-size:34px}
#p3 .sq .nm{font-size:31px}
#p4 h2{font-size:66px}
#p5 h2{font-size:70px}
#p5 .how h3{font-size:50px;line-height:1.1}
#p6 h2{font-size:54px;line-height:1.12}
#p7b h2{font-size:62px}
#p7 h2{font-size:60px;font-weight:300}
#p8 h2{font-size:70px}
#p8 .ft h3{font-size:18px}
@media (max-width:980px){
#p2 h2{font-size:42px}#p2 .qh{font-size:29px}
#p3 h2{font-size:46px}#p3 .gh{font-size:35px}#p3 .pt{font-size:18px}#p3 .sr-c .nm{font-size:28px}#p3 .stage .t{font-size:22px}
#p4 h2{font-size:42px}
#p5 h2{font-size:44px}#p5 .how h3{font-size:34px}
#p6 h2{font-size:32px}
#p7b h2{font-size:42px}
#p7 h2{font-size:38px}
#p8 h2{font-size:44px}
.rm{font-size:18px}}

/* 7. סדרות: קו ורוד דק במקום כדורים ומספר מפגשים */
#p3 .sr-c .nm::before{content:"";display:block;width:52px;height:2px;background:var(--ap);margin-bottom:20px}
#p3 .sr-c .top{justify-content:flex-start}

/* 3. שאלון חדש */
#p2 .qprog{display:flex;justify-content:center;align-items:center;gap:16px;margin-top:38px}
#p2 .qp-t{font-size:16px;font-weight:700;letter-spacing:.08em;color:var(--ap)}
#p2 .qp-bar{display:flex;gap:8px}
#p2 .qp-bar i{display:block;width:64px;height:3px;background:rgba(var(--c-cream-rgb),.25)}
#p2 .qp-bar i.on{background:var(--ap)}
#p2 fieldset{border:0;padding:0;margin:0;min-width:0}
#p2 legend{display:block;width:100%;padding:0;text-align:center}
#p2 .q{margin-top:40px}
#p2 .opts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:30px auto 0;max-width:980px;text-align:right}
#p2 .opts.ages{grid-template-columns:repeat(4,minmax(0,1fr))}
#p2 .opt{position:relative;display:flex;align-items:flex-start;gap:16px;padding:24px 22px;min-height:118px;background:rgba(var(--c-ivory-rgb),.05);border:1px solid rgba(var(--c-mauve-rgb),.6);cursor:pointer;transition:background .25s,color .25s,border-color .25s,box-shadow .25s;animation:none}
#p2 .opt:hover{border-color:var(--c-ivory);background:rgba(var(--c-ivory-rgb),.1)}
#p2 .opt input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer}
#p2 .opt .cb{position:relative;flex:none;width:28px;height:28px;margin-top:3px;border:2px solid var(--ap);transition:background .2s,border-color .2s}
#p2 .ages .opt .cb{border-radius:50%}
#p2 .opt .cb::after{content:"";position:absolute;left:50%;top:44%;width:13px;height:7px;border:solid var(--c-plum);border-width:0 0 3px 3px;transform:translate(-50%,-50%) rotate(-45deg) scale(0);transition:transform .2s}
#p2 .opt .tx{display:flex;flex-direction:column;gap:5px}
#p2 .opt b{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:500;font-size:23px;line-height:1.2}
#p2 .opt small{font-size:15.5px;line-height:1.45;opacity:.85}
#p2 .opt.sel{background:var(--c-ivory);color:var(--c-plum);border-color:var(--c-ivory);box-shadow:0 0 0 4px rgba(var(--c-mauve-rgb),.5)}
#p2 .opt.sel .cb{background:var(--c-plum);border-color:var(--c-plum)}
#p2 .opt.sel .cb::after{border-color:var(--c-ivory);transform:translate(-50%,-50%) rotate(-45deg) scale(1)}
#p2 .opt:focus-within{outline:2px solid var(--c-mauve);outline-offset:3px}
#p2 .qnav{display:flex;align-items:center;justify-content:space-between;gap:16px;max-width:980px;margin:30px auto 0;flex-wrap:wrap}
#p2 .qsel{font-size:16.5px;color:var(--ap);min-height:1em}
#p2 .qbtn{display:inline-flex;align-items:center;gap:12px;min-height:54px;padding:0 30px;border:0;background:var(--ap);color:var(--c-plum);font:inherit;font-size:18px;font-weight:700;cursor:pointer;margin-inline-start:auto;transition:background .25s,opacity .25s}
#p2 .qbtn svg{width:20px;height:20px}
#p2 .qbtn:hover:not(:disabled){background:var(--c-ivory)}
#p2 .qbtn:disabled{opacity:.38;cursor:not-allowed}
#p2 .qback{display:inline-flex;align-items:center;gap:8px;min-height:54px;padding:0 4px;background:none;border:0;color:var(--c-mauve);font:inherit;font-size:18px;font-weight:600;cursor:pointer;border-bottom:0}
#p2 .qback svg{width:20px;height:20px}
#p2 .qback:hover{color:var(--c-ivory)}
#p2 .result .tag{color:var(--ap)}
#p2 .result .for{border-radius:0;background:rgba(var(--c-mauve-rgb),.18);color:var(--c-ivory);font-size:17px}
#p2 .result .why{font-size:22px;margin-top:20px}
#p2 .result .rmore{margin-top:8px}
#p2 .result .sec{margin-top:22px;padding:16px 20px;border-right:3px solid var(--ap);background:rgba(var(--c-ivory-rgb),.06);font-size:18px;line-height:1.6}
#p2 .result .sec a{color:var(--c-mauve-hi);font-weight:700;border-bottom:1px solid currentColor}
#p2 .result h4{font-size:26px}
#p2 .result ol{grid-template-columns:repeat(3,minmax(0,1fr))}
#p2 .result li::before{border-radius:50%;border-color:var(--ap);color:var(--ap)}
#p2 .btn{padding:17px 28px}
#p2 .result .ctas .btn:first-child{background:var(--ap);color:var(--c-plum)}
#p2 .fine{font-size:16px}
@media (max-width:980px){
#p2 .opts,#p2 .opts.ages{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
#p2 .opt{padding:18px 14px;gap:12px;min-height:0}
#p2 .opt b{font-size:19px}#p2 .opt small{font-size:14.5px}
#p2 .qnav{flex-direction:column-reverse;align-items:stretch}
#p2 .qbtn{justify-content:center;margin-inline-start:0}
#p2 .qback{justify-content:center}
#p2 .qsel{text-align:center}
#p2 .result ol{grid-template-columns:1fr}}
@media (max-width:480px){#p2 .opts{grid-template-columns:1fr}#p2 .opts.ages{grid-template-columns:repeat(2,minmax(0,1fr))}}

/* 4. סיפור: כפתור פתיחה בולט */
#p4 .rm{margin-top:20px;font-size:22px}
#p4 .rm .rm-i{width:38px;height:38px}

/* 14. תהליך טיפולי: גרפי */
#p5 .how-lead{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:300;font-size:32px;line-height:1.35;margin-top:16px;max-width:30ch}
#p5 .hsteps{list-style:none;padding:0;margin:48px 0 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
#p5 .hsteps li{padding:0 30px 6px;border-inline-start:1px solid var(--line)}
#p5 .hsteps li:first-child{padding-inline-start:0;border:0}
#p5 .hsteps .num{display:block;font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:300;font-size:88px;line-height:1;color:var(--pu)}
#p5 .hsteps .num::after{content:"";display:block;width:46px;height:3px;background:var(--ap);margin-top:18px}
#p5 .hsteps strong{display:block;font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:400;font-size:29px;margin-top:22px;line-height:1.2}
#p5 .hsteps .sh{display:block;font-size:19px;color:var(--ink);margin-top:8px;line-height:1.5}
#p5 .how>.rm{margin-top:34px}
#p5 .how-more{margin-top:20px;padding:34px 36px;background:var(--apl)}
#p5 .how-more .hp{margin-top:0;font-size:18px}
#p5 .hlong{margin:26px 0 0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 40px}
#p5 .hlong dt{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-size:23px;color:var(--pu)}
#p5 .hlong dd{margin:6px 0 0;font-size:17px;line-height:1.65;color:var(--ink)}
#p5 .proccta{margin-top:44px}
@media (max-width:980px){
#p5 .how-lead{font-size:25px}
#p5 .hsteps{grid-template-columns:repeat(2,minmax(0,1fr));gap:34px 0;margin-top:34px}
#p5 .hsteps li{padding:0 16px}
#p5 .hsteps li:nth-child(odd){padding-inline-start:0;border:0}
#p5 .hsteps .num{font-size:58px}
#p5 .hsteps strong{font-size:23px}
#p5 .hsteps .sh{font-size:17px}
#p5 .how-more{padding:24px 20px}
#p5 .hlong{grid-template-columns:1fr}}

/* 8. לפני ואחרי: בקרת מעבר בין מטופלות, נפרדת מהשוואת התמונות */
#p5 .ba-ctl{display:flex;flex-direction:column;align-items:center;gap:14px;margin:30px auto 0;padding:22px 20px 24px;max-width:660px;background:var(--apl);border:1px solid rgba(var(--c-mauve-rgb),.7)}
#p5 .ba-ctl .lab{font-size:16px;font-weight:700;letter-spacing:.08em;color:var(--pu)}
#p5 .ba-row{display:flex;align-items:center;justify-content:center;gap:14px;width:100%}
#p5 .ba-row .arr{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;min-width:54px;padding:0 24px;border:0;border-radius:54px;background:var(--pu);color:var(--c-ivory);font:inherit;font-size:17px;font-weight:700;cursor:pointer;transition:background .25s}
#p5 .ba-row .arr:hover{background:var(--c-plum-2)}
#p5 .ba-row .arr svg{width:20px;height:20px;flex:none}
#p5 .ba-row .arr:focus-visible{outline:3px solid var(--c-plum);outline-offset:3px}
#p5 .ba-info{min-width:150px;text-align:center;display:flex;flex-direction:column;gap:2px}
#p5 .ba-info .count{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-size:28px;color:var(--plum)}
#p5 .ba-info .ba-case{font-size:15px;color:var(--ink)}
#p5 .consent{margin-top:20px}
@media (max-width:600px){#p5 .ba-row .arr{padding:0;width:56px;height:56px}#p5 .ba-row .arr span{display:none}#p5 .ba-info{min-width:0;flex:1}#p5 .ba-ctl{padding:18px 12px 20px}}

/* 9. ביקורות: רקע ורוד עתיק בהיר */
#p6 .rev{background-color:var(--apl);background-image:none;color:var(--plum)}
#p6 .head{border-bottom-color:rgba(var(--c-plum-rgb),.22)}
#p6 .score span,#p6 .eyebrow{color:var(--pu)}
#p6 .all{border-bottom-color:var(--pu);color:var(--pu);font-weight:700;font-size:17px}
#p6 .rtext{color:var(--plum)}
#p6 .quotes{grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;margin-top:34px}
#p6 .q,#p6 .q:first-child,#p6 .q:last-child{padding:30px 30px 24px;border:1px solid rgba(var(--c-plum-rgb),.2);background:rgba(255,255,255,.6)}
#p6 .q .mark{color:var(--ap)}
#p6 .q blockquote{color:var(--plum);opacity:1;font-size:20px;line-height:1.6}
#p6 .q .rm{margin-top:10px;font-size:19px;min-height:48px}
#p6 .q figcaption{color:var(--pu);font-size:16px}
#p6 .q figcaption b{color:var(--plum)}
@media (max-width:980px){
#p6 .quotes{display:grid;grid-template-columns:1fr;overflow:visible;margin:22px 0 0;padding:0;gap:14px}
#p6 .q,#p6 .q:first-child,#p6 .q:last-child{flex:none;padding:20px 20px 16px}
#p6 .q blockquote{font-size:18px}
#p6 .q figcaption{font-size:15px}}

/* 10. שאלות נפוצות: פלוס גדול וסגול, כל השורה לחיצה */
#p7b summary{min-height:72px}
#p7b summary::after{content:"+";width:50px;height:50px;border:0;border-radius:50%;background:var(--pu);color:var(--c-ivory);font-size:34px;font-weight:400;line-height:1;padding-bottom:4px}
#p7b details[open] summary::after{content:"\2212";background:var(--pu);border:0;color:var(--c-ivory);transform:none}
#p7b summary:hover::after{background:var(--c-plum-2)}
@media (max-width:980px){#p7b summary::after{width:42px;height:42px;font-size:28px}}

/* 11. אופנה: "האהבה הנוספת שלנו", גלריה בלי חללים */
#p7 .bq{padding:96px 64px;gap:48px;background:var(--ivory)}
#p7 p.t{font-size:19px;max-width:62ch}
#p7 .go{font-size:18px;font-weight:700;color:var(--pu);border-bottom:2px solid var(--pu);margin-top:24px}
#p7 .pics{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;padding:20px;background:var(--apl);border:1px solid rgba(var(--c-mauve-rgb),.55)}
#p7 .pics img{aspect-ratio:3/4}
#p7 .pics img:first-child{grid-column:1/-1;aspect-ratio:21/9}
@media (max-width:980px){
#p7 .bq{padding:60px 22px}
#p7 p.t{font-size:17px}
#p7 .pics{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;padding:12px;margin:0;overflow:visible}
#p7 .pics img,#p7 .pics img:first-child{flex:none;aspect-ratio:3/4;width:100%}
#p7 .pics img:first-child{grid-column:1/-1;aspect-ratio:16/10}
#p7 .pics img:last-child{grid-column:1/-1;aspect-ratio:4/3;object-position:50% 30%}}

/* 12. פוטר: טיפולים במקטע מתקפל */
#p8 .tl-d summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:52px;border-bottom:1px solid var(--line)}
#p8 .tl-d summary::-webkit-details-marker{display:none}
#p8 .tl-d summary h3{margin:0;font-size:22px;letter-spacing:.04em;font-weight:600}
#p8 .tl-d .pl{position:relative;flex:none;width:44px;height:44px;border-radius:50%;background:var(--mauve)}
#p8 .tl-d .pl::before,#p8 .tl-d .pl::after{content:"";position:absolute;left:50%;top:50%;background:var(--c-plum);transform:translate(-50%,-50%)}
#p8 .tl-d .pl::before{width:18px;height:3px}
#p8 .tl-d .pl::after{width:3px;height:18px}
#p8 .tl-d[open] .pl::after{display:none}
#p8 .tl-d summary:focus-visible{outline:2px solid var(--mauve);outline-offset:4px}
#p8 .tl-d .tl{margin-top:16px}
@media (min-width:1101px){#p8 .tlcol{max-width:520px}}
'''
h = rep1('</style>\n</head>\n<body>', CSS + '</style>\n</head>\n<body>', h)

# ------------------------------------------------------------------ JS
# 1. קרוסלת הפתיחה: 4 שניות, החלפה רכה, כפתור עצירה בלבד
i0 = h.index("(function(){var w=[].slice.call(document.querySelectorAll('.hero .photo img'))")
i1 = h.index('auto()})();', i0) + len('auto()})();')
HERO_JS = '''(function(){var w=[].slice.call(document.querySelectorAll('.hero .photo img')),pp=document.querySelector('.hero .photo .pp'),ph=document.querySelector('.hero .photo');if(w.length<2||!ph)return;
var reduce=matchMedia('(prefers-reduced-motion:reduce)').matches,k=0,tm,paused=reduce;
function load(i){if(w[i].dataset.src){if(w[i].dataset.srcset){w[i].srcset=w[i].dataset.srcset;w[i].removeAttribute('data-srcset')}w[i].src=w[i].dataset.src;w[i].removeAttribute('data-src')}}
addEventListener('load',function(){w.forEach(function(x,i){load(i)})});
function show(n){n=(n+w.length)%w.length;if(n===k)return;load(n);w[k].classList.remove('on');w[n].classList.add('on');k=n}
function auto(){clearInterval(tm);if(paused)return;tm=setInterval(function(){var n=(k+1)%w.length;if(!w[n].complete||!w[n].naturalWidth)return;show(n)},4000)}
function setP(v){paused=v;if(pp){pp.setAttribute('aria-pressed',v?'true':'false');pp.setAttribute('aria-label',v?'הפעלת החלפת התמונות':'עצירת החלפת התמונות');pp.classList.toggle('is-p',v)}auto()}
if(pp){pp.addEventListener('click',function(){setP(!paused)});if(reduce)setP(true)}
var x0=null,y0=0;
ph.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});
ph.addEventListener('touchend',function(e){if(x0===null)return;var t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;x0=null;if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)){show(k+(dx<0?1:-1));auto()}},{passive:true});
auto()})();'''
h = h[:i0] + HERO_JS + h[i1:]

# כפתורי "קראי עוד" אחידים
RM_JS = '''document.addEventListener('click',function(e){var b=e.target.closest('button.rm');if(!b)return;var t=document.getElementById(b.getAttribute('aria-controls'));if(!t)return;var open=b.getAttribute('aria-expanded')!=='true';b.setAttribute('aria-expanded',open?'true':'false');t.classList.toggle('collapsed',!open);var s=b.querySelector('.rm-t');if(s)s.textContent=open?(b.dataset.less||'קראי פחות'):(b.dataset.more||'קראי עוד')});
'''
h = rep1("document.querySelectorAll('a[data-open]').forEach(", RM_JS + "document.querySelectorAll('a[data-open]').forEach(", h)

# 3. שאלון: לוגיקה חדשה (המילונים Z, T, M נשארים כפי שאושרו)
a = h.index("  const $=id=>document.getElementById(id);\n  const q1=$('q1')")
b = h.index("})();\n\n\n(()=>{\n  /* לפני ואחרי", a)
QUIZ_JS = r'''  const $=id=>document.getElementById(id);
  const q1=$('q1'),q2=$('q2'),o1=$('o1'),o2=$('o2'),res=$('res'),nx=$('next'),go=$('show'),pt=$('qpT'),bar=[...document.querySelectorAll('#p2 .qp-bar i')];
  let picked=[],age=null,ageL='';
  o1.innerHTML=Object.entries(Z).map(([k,v])=>'<label class="opt"><input type="checkbox" name="c" value="'+k+'"><span class="cb" aria-hidden="true"></span><span class="tx"><b>'+v[0]+'</b><small>'+v[1]+'</small></span></label>').join('');
  const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const show=el=>{el.hidden=false;el.classList.remove('fade');void el.offsetWidth;el.classList.add('fade');};
  const step=n=>{pt.textContent=n<2?'שלב '+(n+1)+' מתוך 2':'ההמלצה שלך';bar.forEach((i,k)=>i.className=k<=Math.min(n,1)?'on':'');};
  const sp=s=>s.replace(/([^A-Z][.!?])\s+(?=\S)/g,'$1|').split('|');
  o1.addEventListener('change',e=>{
    const i=e.target;if(!i.matches('input'))return;
    i.closest('.opt').classList.toggle('sel',i.checked);
    picked=picked.filter(x=>x!==i.value);if(i.checked)picked.push(i.value);
    nx.disabled=!picked.length;
    $('qSel').textContent=picked.length?(picked.length===1?'נבחרה אפשרות אחת':'נבחרו '+picked.length+' אפשרויות'):'';
  });
  nx.addEventListener('click',()=>{q1.hidden=true;res.hidden=true;show(q2);step(1);q2.querySelector('input').focus({preventScroll:true});$('q-h').scrollIntoView({behavior:RM?'auto':'smooth',block:'start'});});
  $('back').addEventListener('click',()=>{q2.hidden=true;res.hidden=true;show(q1);step(0);o1.querySelector('input').focus({preventScroll:true});});
  o2.addEventListener('change',e=>{
    const i=e.target;if(!i.matches('input'))return;
    o2.querySelectorAll('.opt').forEach(x=>x.classList.remove('sel'));i.closest('.opt').classList.add('sel');
    age=i.value;ageL=i.dataset.l;go.disabled=false;
  });
  /* המלצה משולבת ומתועדפת: מקבצים את הצרכים שנבחרו לפי הטיפול שמתאים להם בגיל הזה, ומציגים בראש את זה שעונה על הכי הרבה מהם */
  function plan(){
    const g={};picked.forEach((c,i)=>{const key=M[age][Z[c][4]];(g[key]=g[key]||{key,cs:[],i}).cs.push(c)});
    let a=Object.values(g);const real=a.filter(x=>x.key!=='teenLines');if(real.length)a=real;
    return a.sort((x,y)=>y.cs.length-x.cs.length||x.i-y.i);
  }
  go.addEventListener('click',()=>{
    if(!picked.length||!age)return;
    const a=plan(),m=a[0],t=T[m.key],tn=m.key==='teenLines',names=m.cs.map(c=>Z[c][0]);
    $('rTitle').innerHTML=tn?'בגיל הזה, אין צורך לטפל בזה':t[0];
    $('rFor').textContent='בשבילך: '+names.join(' · ')+' · '+ageL;
    $('rTips').hidden=tn;$('rTips').previousElementSibling.hidden=tn;
    const mw=$('rMoreWrap'),mb=mw.querySelector('button');
    mw.hidden=true;mb.setAttribute('aria-expanded','false');mb.querySelector('.rm-t').textContent='קראי עוד';
    if(tn){
      $('rWhy').textContent='בשלב הזה בחיים, הדגש הוא על שמירה על עור בריא ושגרת טיפוח שמתאימה לצרכיו: ניקוי עדין, לחות והגנה מהשמש.';$('rTips').innerHTML='';
    }else{
      const s=sp(Z[m.cs[0]][2]),rest=s.slice(2).join('<br>');
      $('rWhy').innerHTML=s.slice(0,2).join('<br>')+(rest?'<span class="rest collapsed" id="rMore"><br>'+rest+'</span>':'');
      mw.hidden=!rest;
      const tips=[];
      if(picked.length===1)Z[picked[0]][3].forEach(x=>tips.push(x));
      else{picked.slice(0,3).forEach(c=>tips.push(Z[c][3][0]));if(tips.length<3)tips.push(Z[picked[0]][3][1]);}
      $('rTips').innerHTML=tips.map(x=>'<li>'+x.replace(/([^A-Z][.!?])\s+(?=\S)/g,'$1<br>')+'</li>').join('');
    }
    const sc=$('rSec');
    if(a[1]){const t2=T[a[1].key];sc.innerHTML='לגבי '+a[1].cs.map(c=>Z[c][0]).join(' ו')+', שווה להכיר גם: <a href="'+t2[1]+'">'+t2[0]+' ←</a>';sc.hidden=false}else{sc.hidden=true;sc.textContent=''}
    $('rGo').href=t[1];$('rGo').hidden=tn;
    $('rWa').href='https://wa.me/972524339725?text='+encodeURIComponent('היי, מילאתי באתר את השאלון "בואי נכיר את העור שלך": '+picked.map(c=>Z[c][0]).join(', ')+'. '+ageL+'. אשמח להתאמה אישית.');
    q2.hidden=true;show(res);step(2);
    res.scrollIntoView({behavior:RM?'auto':'smooth',block:'nearest'});
  });
  $('again').addEventListener('click',()=>{
    picked=[];age=null;ageL='';nx.disabled=true;go.disabled=true;$('qSel').textContent='';
    document.querySelectorAll('#p2 .opt').forEach(x=>{x.classList.remove('sel');x.querySelector('input').checked=false});
    res.hidden=true;q2.hidden=true;show(q1);step(0);o1.querySelector('input').focus({preventScroll:true});
  });
'''
h = h[:a] + QUIZ_JS + h[b:]

# 8. לפני ואחרי: מונה + שם הטיפול
h = rep1("    $('baCount').textContent=(i+1)+' מתוך '+ALL.length;", "    $('baCount').textContent=(i+1)+' מתוך '+ALL.length;$('baCase').textContent=x.n+' · '+x.s;", h)

# 14. ציר הזמן הישן יורד (העיצוב החדש סטטי)
t0 = h.index("(()=>{\n  /* ציר הזמן נדלק")
t1 = h.index("})();", t0) + len("})();")
h = h[:t0] + h[t1:]

import sys; sys.path.insert(0, str(D)); from _breaks import add_breaks
h = add_breaks(h)
DST.write_text(h, encoding='utf-8')
print('home ok', len(h))

