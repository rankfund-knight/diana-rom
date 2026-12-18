# מחולל דפי הטיפולים של דיאנה רום (תבנית SHR גרסה 2).
# מריצים: python -I _treatments.py
# כל התוכן של כל דף נמצא כאן, במילון P. משנים פה ומריצים שוב, וכל 14 הדפים נבנים מחדש.
# מקורות התוכן: האתר הישן dianarom.co.il, אתרי היצרנים, ומחקר כללי (12.12.2026).
# הפירוט נמצא ב-אתר\תוכן-דפי-טיפולים-לבדיקה.md. טקסט בתוך T("...") יוצא בדף מסומן "לאישור".
import re, json, html, pathlib, urllib.parse
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); from _breaks import add_breaks
from PIL import Image

D = pathlib.Path(__file__).parent
A = D / 'נכסים'
SHR_FIT = '<div class="fit"><p class="whop">רוצה לדעת אם הטיפול מתאים לך? אפשר לכתוב לנו בוואטסאפ, ונשמח לתת פרטים נוספים ולתאם בדיקת התאמה אישית, לפי גוון העור וסוג השיער.</p><div class="ctas"><a class="btn" href="https://wa.me/972524339725?text=%D7%94%D7%99%D7%99%2C%20%D7%90%D7%A9%D7%9E%D7%97%20%D7%9C%D7%A4%D7%A8%D7%98%D7%99%D7%9D%20%D7%A0%D7%95%D7%A1%D7%A4%D7%99%D7%9D%20%D7%A2%D7%9C%20%D7%94%D7%A1%D7%A8%D7%AA%20%D7%A9%D7%99%D7%A2%D7%A8%20SHR%20%D7%95%D7%9C%D7%91%D7%93%D7%99%D7%A7%D7%AA%20%D7%94%D7%AA%D7%90%D7%9E%D7%94.">לפרטים ולבדיקת התאמה</a></div></div>'

CSS = re.search(r'<style>(.*?)</style>', (D / '_treatment-template.css.html').read_text(encoding='utf-8'), re.S).group(1)
def rid(u): return u.rstrip('/').split('/')[-1]
def emb(u): return u.rstrip('/') + '/embed/'
FLOWJS = r'''<script>{const J=[...document.querySelectorAll('.jump a')],T=J.map(a=>document.getElementById(a.hash.slice(1))).filter(Boolean);if('IntersectionObserver' in window){const s=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){J.forEach(a=>a.classList.toggle('on',a.hash==='#'+e.target.id))}})},{rootMargin:'-20% 0px -70% 0px'});T.forEach(x=>s.observe(x));if(!matchMedia('(prefers-reduced-motion: reduce)').matches){const R=document.querySelectorAll('.sq,.flow>div,.plan>div,.rel details,.rc');R.forEach((x,i)=>{x.classList.add('rv');x.style.transitionDelay=(i%4)*90+'ms'});const r=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');r.unobserve(e.target)}}),{threshold:.15});R.forEach(x=>r.observe(x))}}}</script>'''
REELFIX = r'''<script>{if(window.top===window.self){document.querySelectorAll('.frame a.play[data-embed]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();const f=document.createElement('iframe');f.src=a.dataset.embed;f.title=a.getAttribute('aria-label')||'רילס באינסטגרם';f.allowFullscreen=true;f.allow='autoplay; encrypted-media';a.replaceWith(f)}))}}</script>'''
EXTRA = '''
.frame{position:relative}
.frame a.play{position:absolute;inset:0;display:block;color:var(--cream);text-decoration:none;overflow:hidden}
.frame a.play img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform 1.2s}
.frame a.play::after{content:"";position:absolute;inset:0;background:linear-gradient(to top,rgba(var(--c-deep-rgb),.78) 0,rgba(var(--c-deep-rgb),0) 38%)}
.frame a.play i{position:absolute;top:50%;left:50%;z-index:1;width:70px;height:70px;transform:translate(-50%,-50%);border:1px solid rgba(var(--c-cream-rgb),.85);border-radius:52% 48% 50% 47%;background:rgba(var(--c-plum-rgb),.35);backdrop-filter:blur(3px);transition:background .3s}
.frame a.play i::after{content:"";position:absolute;top:50%;left:50%;transform:translate(-35%,-50%);border-style:solid;border-width:11px 0 11px 18px;border-color:transparent transparent transparent var(--cream)}
.frame a.play b{position:absolute;right:0;left:0;bottom:18px;z-index:1;text-align:center;font-weight:400;font-size:15px;letter-spacing:.08em}
.frame a.play:hover img{transform:scale(1.04)}
.frame a.play:hover i{background:rgba(var(--c-plum-rgb),.6)}
:focus-visible{outline:2px solid var(--c-mauve-2);outline-offset:3px}.facts div span{color:var(--c-plum)}.sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.top nav a,.foot nav a{display:inline-block;padding-block:4px}
.skip{position:absolute;right:16px;top:-60px;z-index:99;background:var(--plum);color:var(--cream);padding:10px 16px;font-size:15px}.skip:focus{top:16px}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}

.reel{display:grid;grid-template-columns:1fr 340px;gap:80px;align-items:center;text-align:right}
.reel .frame{aspect-ratio:9/16;width:340px;border:1px solid var(--mauve);background:rgba(var(--c-cream-rgb),.06);display:flex;align-items:center;justify-content:center;overflow:hidden}
.reel .frame iframe{width:100%;height:100%;border:0}
.reel .frame span{font-size:14px;letter-spacing:.1em;color:var(--mauve)}
.reel .ig{display:inline-flex;margin-top:28px;padding:14px 26px;border:1px solid var(--mauve);color:var(--cream);font-size:15px;letter-spacing:.08em}
.reel .ig:hover{background:rgba(var(--c-mauve-2-rgb),.15)}
.ba{padding:110px 64px;text-align:center;background:var(--ivory)}
.ba h2{font-size:44px;margin:10px 0 14px}
.ba .bap{max-width:620px;margin:0 auto 50px;font-size:18px;line-height:1.7}
.ba .pairs{display:flex;flex-wrap:wrap;justify-content:center;gap:56px 44px}
.ba .pair{margin:0;width:560px}
.ba .two{display:grid;grid-template-columns:1fr 1fr;gap:6px}
.ba .two div{position:relative;aspect-ratio:4/5;overflow:hidden}
.ba .two img{width:100%;height:100%;object-fit:cover;display:block}
.ba .two span{position:absolute;bottom:12px;right:12px;background:var(--plum);color:var(--cream);font-size:13px;letter-spacing:.12em;padding:5px 12px}
.ba figcaption{margin-top:14px;font-family:'Frank Ruhl Libre',serif;font-size:20px;color:var(--plum)}
.ba .note{margin-top:44px;font-size:14px;color:var(--rose)}
.reels .rgrid{display:flex;justify-content:center;gap:40px;margin-top:48px;flex-wrap:wrap}
.reels .rc{margin:0;display:flex;flex-direction:column;align-items:center;gap:14px}
.reels .frame{aspect-ratio:9/16;width:300px;border:1px solid var(--mauve);overflow:hidden;background:rgba(var(--c-cream-rgb),.06)}
.reels .frame iframe{width:100%;height:100%;border:0}
.reels figcaption{font-family:'Frank Ruhl Libre',serif;font-size:21px;color:var(--cream)}
.reels .ig{display:inline-flex;padding:12px 22px;border:1px solid var(--mauve);color:var(--cream);font-size:14px;letter-spacing:.08em}
.reels .ig:hover{background:rgba(var(--c-mauve-2-rgb),.15)}
.back{display:inline-flex;align-items:center;gap:10px;font-size:14px;letter-spacing:.1em;padding:10px 18px;border:1px solid var(--mauve);color:var(--cream);margin-bottom:26px}
.back:hover{background:rgba(var(--c-mauve-2-rgb),.15)}
.wrap .back{color:var(--plum)}
.about{display:grid;grid-template-columns:400px 1fr;gap:90px;margin:0 64px;padding:110px 0 100px;border-bottom:1px solid var(--line)}
.about h2{font-size:44px}
.about .txt p{font-size:18.5px;font-weight:300;line-height:1.9;color:var(--ink);margin-bottom:20px;max-width:64ch}
.about .txt p:first-child{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-size:23px;line-height:1.65;color:var(--plum)}
.about .kw{display:flex;flex-wrap:wrap;gap:10px;margin-top:30px}
.about .kw span{font-size:13px;letter-spacing:.06em;border:1px solid var(--line);padding:7px 14px;color:var(--rose)}
.half .big{font-size:84px !important;white-space:nowrap}
.end .from{font-size:15px;opacity:.7;margin-top:10px}
html,body{overflow-x:clip}
/* זרימה (13.12.2026) */
html{scroll-padding-top:64px}
.wrap{padding:88px 64px}
.laser{padding:88px 64px}.laser h2{font-size:46px}
.fit{margin-top:44px;text-align:center}.fit .whop{margin-inline:auto}.fit .ctas{justify-content:center;margin-top:22px}.who-grid{margin-top:40px}.sq{min-height:0}
.flow{margin-top:48px}
.about{padding:84px 0 72px}
.about .txt>p:first-child{max-width:70ch}
.more summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:10px;margin-top:6px;font-size:15.5px;letter-spacing:.06em;color:var(--plum);border-bottom:1px solid var(--plum);padding-bottom:4px}
.more summary::-webkit-details-marker{display:none}
.more summary::after{content:"+";font-size:20px;line-height:1;color:var(--rose);transition:transform .25s}
.more[open] summary::after{transform:rotate(45deg)}
.more .c,.more[open] .o{display:none}.more[open] .c{display:inline}
.more>div{padding-top:28px;animation:moreIn .45s ease-out}
.about .more p{font-family:Assistant,'Noto Sans Hebrew',sans-serif!important;font-size:18px!important;line-height:1.85!important;color:var(--ink)!important}
@keyframes moreIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.jump{position:sticky;top:0;z-index:20;display:flex;justify-content:center;gap:6px 30px;overflow-x:auto;padding:14px 64px;background:rgba(var(--c-plum-rgb),.95);backdrop-filter:blur(6px);border-bottom:1px solid rgba(var(--c-cream-rgb),.14);scrollbar-width:none}
.jump::-webkit-scrollbar{display:none}
.jump a{flex:none;font-size:15px;letter-spacing:.04em;color:rgba(var(--c-cream-rgb),.72);padding:6px 0;border-bottom:1px solid transparent;transition:color .25s,border-color .25s}
.jump a:hover,.jump a.on{color:var(--cream);border-color:var(--mauve)}
.plan{display:grid;grid-template-columns:auto minmax(0,1.3fr) minmax(0,1fr);gap:56px;align-items:center;padding:72px 64px;background-color:var(--cream)}
.plan .big{font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:300;font-size:84px;line-height:1;color:var(--rose);margin-top:8px;white-space:nowrap}
.plan h2{font-size:34px}
.plan p{font-size:17.5px;line-height:1.75;color:var(--ink);margin-top:10px;max-width:52ch}
.plan .aft{border-right:1px solid var(--line);padding-right:40px}
.plan ul{list-style:none;padding:0;margin-top:10px}
.plan li{font-size:16.5px;line-height:1.6;color:var(--ink);padding:8px 0}
.plan li+li{border-top:1px solid var(--line)}
.eyebrow{display:flex;align-items:center;gap:12px;font-size:20px;font-weight:600;letter-spacing:.04em}
.eyebrow::before{content:"";flex:none;width:32px;height:1px;background:currentColor;opacity:.7}
.center{text-align:right}
h2,.laser h2,.about h2{font-size:44px;line-height:1.12}
.about{display:block}
.about h2{max-width:24ch}
.about .txt{margin-top:26px}
.laser{text-align:right}
.laser p{margin:20px 0 0;max-width:62ch}
.faq{margin:44px 0 0;max-width:900px}
.reels .rgrid{justify-content:flex-start}
.reels p{max-width:62ch}
.rel{display:block;margin-top:34px;border-top:1px solid var(--dline);max-width:900px}
.rel details{border-bottom:1px solid var(--dline)}
.rel summary{list-style:none;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:22px 4px;cursor:pointer}
.rel summary::-webkit-details-marker{display:none}
.rel summary:hover h3{color:var(--mauve)}
.rel h3{font-size:30px;transition:color .3s}
.rel summary i{position:relative;flex:none;width:40px;height:40px;border:1px solid var(--mauve);border-radius:52% 48% 50% 47%;transition:transform .35s,background .35s}
.rel summary i::before,.rel summary i::after{content:"";position:absolute;left:50%;top:50%;width:14px;height:1.5px;background:var(--mauve);transform:translate(-50%,-50%)}
.rel summary i::after{transform:translate(-50%,-50%) rotate(90deg);transition:opacity .3s}
.rel details[open] summary i{transform:rotate(180deg);background:rgba(var(--c-mauve-rgb),.12)}
.rel details[open] summary i::after{opacity:0}
.rel details>div{padding:0 4px 26px;animation:skIn2 .4s ease-out}
.rel p{font-size:18px;line-height:1.7;opacity:.85;margin:0;max-width:60ch}
.rel details a{display:inline-block;min-height:0;border:0;background:none;padding:0 0 3px;margin-top:14px;font-size:16px;color:var(--mauve);border-bottom:1px solid var(--mauve);padding-bottom:3px}
@keyframes skIn2{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
.kwline{font-size:15px;letter-spacing:.04em;color:var(--c-mauve);margin-top:18px;max-width:52ch;line-height:1.9}.whop{max-width:56ch;margin:16px auto 0;font-size:18px;line-height:1.8;opacity:.9}.how-p{max-width:46ch;margin:22px auto 0;font-size:18px;line-height:1.8;opacity:.9}.how-tags{list-style:none;display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:34px 0 0;padding:0}.how-tags li{border:1px solid var(--mauve);border-radius:40px;padding:9px 20px;font-size:16px;color:var(--cream)}
.hb{display:inline-flex;align-items:center;gap:10px}.ig-btn{display:inline-flex;align-items:center;gap:8px;color:var(--cream)!important;text-decoration:none;font-size:16px;font-weight:600;padding:10px 18px;border-radius:40px;border:1px solid rgba(var(--c-cream-rgb),.55);letter-spacing:0;transition:background .3s,border-color .3s}.ig-btn:hover{background:rgba(var(--c-cream-rgb),.12);border-color:var(--cream)}.ig-btn svg{width:20px;height:20px;flex:none}@media (max-width:1100px){.ig-btn{padding:9px 10px}.ig-btn span{display:none}}.ig-ft{display:inline-flex;align-items:center;gap:9px;text-decoration:none;font-size:15px;border-bottom:1px solid rgba(var(--c-cream-rgb),.4);padding-bottom:3px}.ig-ft svg{width:19px;height:19px;flex:none}@media (max-width:600px){.top{padding:16px 0}.top img{height:38px}.hb{gap:8px}.ig-btn,.wa-btn{width:38px;height:38px;padding:0!important;justify-content:center;gap:0;overflow:hidden}.wa-btn{font-size:0!important}.ig-btn svg,.wa-btn svg{width:19px;height:19px}}
.wa-btn{display:inline-flex;align-items:center;gap:9px;background:var(--cream);color:var(--plum)!important;text-decoration:none;font-size:16px;font-weight:700;padding:11px 20px 11px 22px;border-radius:40px;border:0;letter-spacing:0;transition:background .3s,transform .3s}.wa-btn:hover{background:var(--mauve);transform:translateY(-1px)}.wa-btn svg{width:20px;height:20px;flex:none}@media (max-width:980px){.wa-btn{font-size:15px;padding:9px 16px 9px 18px}.wa-btn svg{width:18px;height:18px}}
.plan .big.long{font-size:58px;white-space:normal}
.rv{opacity:0;transform:translateY(16px);transition:opacity .7s ease-out,transform .7s ease-out}
.rv.in{opacity:1;transform:none}
/* טלפון */
@media (max-width:980px){
.wrap{padding:72px 22px}
h2{font-size:34px}
.hero{grid-template-columns:1fr;padding:0 22px;min-height:0}
.top{padding:18px 0}
.top img{height:44px}
.top nav{display:none}
h1{font-size:44px;margin-top:22px}
.sub{font-size:13px;letter-spacing:.14em}
.lead{font-size:17px}
.ctas{flex-wrap:wrap;gap:18px 26px;margin-top:30px}
.arch{height:400px;margin-top:10px}
.facts{grid-template-columns:1fr 1fr}
.facts div{padding:24px 14px;border-bottom:1px solid var(--line)}
.facts div:nth-child(2n){border-left:0}
.facts strong{font-size:22px}
.about{grid-template-columns:1fr;gap:20px;margin:0 22px;padding:64px 0 56px}
.about h2{font-size:34px}
.about .txt p{font-size:17px}
.about .txt p:first-child{font-size:20px}
.who-grid{grid-template-columns:1fr;margin-top:36px}
.sq{min-height:0;padding:34px 26px 30px}
.sq h3{font-size:28px}
.flow{grid-template-columns:1fr;gap:34px;margin-top:40px}
.flow::before{display:none}
.halves{grid-template-columns:1fr}
.half{padding:64px 22px}
.half .big{font-size:64px !important}
.laser{padding:80px 22px}
.wrap{padding:64px 22px}
.jump{justify-content:center;flex-wrap:wrap;overflow:visible;gap:0 11px;padding:7px 12px}.jump a{font-size:14px;letter-spacing:0;padding:5px 0}
.plan{grid-template-columns:1fr;gap:18px;padding:56px 22px}
.plan .aft{border-right:0;padding-right:0;border-top:1px solid var(--line);padding-top:18px}
.plan .big{font-size:64px}.plan .big.long{font-size:44px}
h2,.laser h2,.about h2{font-size:32px}
.rel h3{font-size:24px}
.eyebrow{font-size:17px}
.reels .rgrid{justify-content:center}
.about{padding:60px 0 52px}
.about .more p{font-size:16.5px!important}
.laser h2{font-size:38px}
.laser p{font-size:17.5px}
.faq summary{font-size:20px;gap:14px}
.faq details p{font-size:16.5px}
.rel{grid-template-columns:1fr}
.rel a{min-height:0;padding:26px 24px}
.end{flex-direction:column;align-items:flex-start;gap:24px;margin-top:56px}
.end h2{font-size:30px}
.foot{flex-direction:column;gap:14px;padding:26px 22px}
.foot nav{flex-wrap:wrap;gap:6px 18px}
.reel{grid-template-columns:1fr;gap:36px}
.reel .frame,.reels .frame{width:min(300px,100%)}
.ba{padding:72px 22px}
.ba h2{font-size:34px}
.ba .pair{width:100%}
.list{grid-template-columns:1fr !important;gap:0 !important}
.list a{font-size:22px !important}
.legal h1{font-size:38px !important}
}
/* ---- שאלות נפוצות בסגנון עמוד הבית (14.12.2026, שלומית: לכל הדפים) ---- */
#faq{position:relative;overflow:hidden}
#faq::before{content:"?";position:absolute;top:30px;left:40px;font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:300;font-size:300px;line-height:1;color:var(--rose);opacity:.13;pointer-events:none}
#faq>*{position:relative}
.faq{counter-reset:q}
.faq details{counter-increment:q;border-top:1.5px dashed rgba(var(--c-plum-rgb),.28);border-bottom:0;padding:0 6px;transition:background-color .4s}
.faq details:last-child{border-bottom:1.5px dashed rgba(var(--c-plum-rgb),.28)}
.faq details[open]{background:linear-gradient(to left,rgba(var(--c-mauve-rgb),.34),rgba(var(--c-mauve-rgb),.06));padding:0 22px}
.faq summary{justify-content:flex-start;gap:18px;font-size:24px;line-height:1.3;padding:26px 0}
.faq summary::before{content:counter(q,decimal-leading-zero);flex:none;font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-weight:300;font-size:34px;line-height:1;color:var(--rose);opacity:.75;min-width:1.4em}
.faq details[open] summary::before{color:var(--plum);opacity:1}
.faq summary::after{margin-inline-start:auto;flex:none;width:36px;height:36px;border:1px solid var(--rose);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;line-height:1;padding-bottom:3px}
.faq details[open] summary::after{background:var(--plum);border-color:var(--plum);color:var(--cream)}
.faq details p{padding:0 0 30px;padding-inline-start:calc(1.4em + 18px + 14px);font-size:18px;animation:faqIn .45s ease}
@keyframes faqIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.faq details p{animation:none}}
@media (max-width:980px){#faq::before{font-size:190px;top:20px;left:10px}
.faq summary{font-size:19px;gap:12px;padding:20px 0}
.faq summary::before{font-size:26px}
.faq summary::after{width:30px;height:30px;font-size:19px}
.faq details[open]{padding:0 14px}
.faq details p{padding-inline-start:0;font-size:17px}}

/* ===== סבב עיצוב 1 (15.12.2026) ===== */
:root{--ap:var(--c-mauve);--apl:var(--c-ivory);--pu:var(--c-plum)}
h2,.laser h2{font-size:56px}
.about h2,.ba h2{font-size:52px}
.about h2::after,.wrap>h2::after,.laser h2::after,.ba h2::after,.plan h2::after{content:"";display:block;width:76px;height:3px;background:var(--ap);margin-top:24px}
.facts,.plan{background-color:var(--apl)}
.sq .n{color:var(--ap);font-size:18px}
.flow b{border-color:var(--ap);color:var(--ap)}
.dark .eyebrow{color:var(--c-mauve)}
/* "קראי עוד": שפה אחידה */
.rm{--rmc:var(--c-plum);display:inline-flex;align-items:center;gap:12px;min-height:52px;padding:6px 0;background:none;border:0;color:var(--rmc);font:inherit;font-size:20px;font-weight:700;line-height:1.3;cursor:pointer;text-align:right}
.rm .rm-t{border-bottom:2px solid currentColor;padding-bottom:3px}
.rm .rm-i{position:relative;flex:none;width:34px;height:34px;border:2px solid currentColor;border-radius:50%}
.rm .rm-i::before,.rm .rm-i::after{content:"";position:absolute;left:50%;top:50%;background:currentColor;transform:translate(-50%,-50%)}
.rm .rm-i::before{width:14px;height:2.5px}
.rm .rm-i::after{width:2.5px;height:14px}
.rm[aria-expanded="true"] .rm-i::after{display:none}
.rm:hover .rm-t{border-bottom-width:3px}
.rm:focus-visible{outline:2px solid var(--rmc);outline-offset:4px}
.dark .rm{--rmc:var(--c-mauve)}
.lm.collapsed,.spm.collapsed,.who-grid.collapsed .sqm{display:none}
.more summary{font-size:20px;font-weight:700;color:var(--c-plum);border-bottom:0;gap:12px;min-height:52px;letter-spacing:0;padding-bottom:0}
.more summary .o,.more summary .c{border-bottom:2px solid currentColor;padding-bottom:3px}
.more summary::after{content:"+";display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border:2px solid currentColor;border-radius:50%;font-size:25px;line-height:1;color:var(--c-plum);padding-bottom:3px;transform:none}
.more[open] summary::after{content:"−";transform:none}
/* שאלות נפוצות: פלוס גדול וסגול, כל השורה לחיצה */
.faq summary{min-height:72px}
.faq summary::after{content:"+";width:50px;height:50px;border:0;border-radius:50%;background:var(--pu);color:var(--c-ivory);font-size:34px;font-weight:400;line-height:1;padding-bottom:4px}
.faq details[open] summary::after{content:"−";background:var(--pu);border:0;color:var(--c-ivory);transform:none}
.faq summary:hover::after{background:var(--c-plum-2)}
/* דפי הטיפול החדשים: תמונת פתיחה גדולה, פחות מלל גלוי */
.hero.r1{display:block;position:relative;min-height:760px;overflow:hidden;padding:0 64px}
.hero.r1 .top{position:relative;z-index:3}
.hero.r1 .top img{height:84px}
.hero.r1 #main{position:relative;z-index:2;width:min(640px,54%);padding-bottom:90px!important}
.hero.r1 .arch{position:absolute;left:0;top:0;bottom:0;width:46%;height:auto;border-radius:0;align-self:auto}
.hero.r1 .arch::before{display:none}
.hero.r1 .arch::after{content:"";position:absolute;inset:0;background:linear-gradient(to left,var(--c-plum) 0,rgba(var(--c-plum-rgb),.5) 32%,rgba(var(--c-plum-rgb),0) 68%),linear-gradient(to bottom,rgba(var(--c-deep-rgb),.5),transparent 25%)}
.hero.r1 h1{font-size:84px;font-weight:400;margin-top:26px}
.hero.r1 .lead{max-width:44ch;font-size:21px;opacity:.94}
.hero.r1 .sub{font-size:15.5px;letter-spacing:.14em}
.hero.r1 .btn{font-size:18px;letter-spacing:.02em;padding:19px 36px}
.hero.r1 .lm .lead:first-child{margin-top:20px}
.hero.r1 .rm{margin-top:14px}
.who-grid+.rm{margin-top:26px}
.who-grid .sq p+p{margin-top:10px}
.spm{margin-top:6px}
.laser .rm{margin-top:18px}
.end .btn{font-size:18px;padding:19px 34px}
@media (max-width:980px){
.hero.r1{display:flex;flex-direction:column;min-height:0;padding:0 22px}
.hero.r1 .top{order:0}
.hero.r1 .arch{position:relative;order:1;width:auto;height:380px;margin:6px -22px 0}
.hero.r1 .arch::after{background:linear-gradient(to top,var(--c-plum) 0,rgba(var(--c-plum-rgb),0) 35%)}
.hero.r1 #main{order:2;width:auto;padding-bottom:50px!important}
.hero.r1 h1{font-size:52px}
.hero.r1 .top img{height:56px}
h2,.laser h2{font-size:38px}.about h2,.ba h2{font-size:36px}
.rm{font-size:18px}
.faq summary::after{width:42px;height:42px;font-size:28px}
.more summary{font-size:18px}}

'''

def T(s): return f'<span class="tbd">{s}</span>'
def L(s): return f'<bdi dir="ltr">{s}</bdi>'

for src, dst in [('tile1-duo', 'tile1r-duo'), ('tile3-duo', 'tile3r-duo')]:
    im = Image.open(A / f'{src}.webp'); w, h = im.size
    im.crop((int(w * .48), 0, w, h)).save(A / f'{dst}.webp', quality=88)

WA = 'https://wa.me/972524339725'
SPF = 'קרם הגנה כל בוקר, גם בחורף'
STAGES = lambda name: dict(eyebrow='לפי שלב בחיים', h2='ארבעה שלבים, ארבעה טיפולים',
    p=f'{name} הוא אחד מארבעה טיפולי פנים שבנינו לפי שלב בחיים: נוער וחיילים, BEFORE AGING, AGING TIME ו-LET\'S GLOW. הגיל הוא נקודת התחלה, לא חוק. בשיחה הראשונה בודקות יחד איפה העור שלך נמצא באמת.')
BRAND = dict(eyebrow='מאז 1994', h2='ראינו הרבה טרנדים באים והולכים.', p='לכן אנחנו בוחרות מכשור וחומרים בזהירות, מתאימות כל סדרה לעור שמולנו, ואומרות גם מתי לא צריך.')

P = {}
REAL_IMGS = {'pdrn.webp', 'dermapen.webp', 'rf.webp', 'geneo.webp', 'peeling.webp', 'casmara.webp', 'shr.webp'}  # תמונות אמיתיות: בלי התווית "תמונה זמנית"
# ---------------------------------------------------------------- 1
P['shr'] = dict(file='hair-removal-shr.html', name='הסרת שיער SHR', img='shr.webp', pos='50% 45%',
  title='הסרת שיער בעמק יזרעאל | SHR של אלמה | דיאנה רום, עדי',
  desc='הסרת שיער SHR לנשים, לגברים ולנוער בעדי שבעמק יזרעאל. אפשר גם בקיץ, בהתאם למצב העור. מגיעות מעפולה, מטבעון ומכל העמק.',
  h1='הסרת שיער', h1b='בעמק יזרעאל', sub='SHR של אלמה · לנשים, לגברים ולנוער',
  lead='SHR מסירה שיער בהבזקי אור, בחימום הדרגתי ולא בפולס חזק אחד. לכן הטיפול מהיר יחסית ונעים, ואפשר לטפל גם בקיץ.',
  cta='לשאול בוואטסאפ על SHR',
  facts=[('למי', 'נשים, גברים ונוער'), ('מתי', 'כל השנה, גם בקיץ'), ('המכשיר', 'Alma Spa SHR'), ('כמה מפגשים', 'בדרך כלל 6–10')],
  about=('מה זה SHR', 'הסרת שיער, בלי לספור את השניות',
    ['SHR (Super Hair Removal) היא שיטה של חברת אלמה הישראלית. במקום פולס אחד חזק, המכשיר עובר על העור בתנועה רציפה ומחמם את זקיק השיער בהדרגה, עד שהוא מפסיק לייצר שיער.',
     'החימום ההדרגתי הוא מה שעושה את ההבדל: העור שמסביב נשאר בטמפרטורה נעימה, ולכן אפשר לטפל גם בעור שזוף ובאמצע הקיץ. לפי היצרנית, השיטה מתאימה לכל גווני העור.',
     'מטפלות בנשים, בגברים ובנוער, בגוף ובפנים. שיער גדל במחזורים, ובכל טיפול נתפס רק השיער שנמצא בשלב הגדילה. לכן הסרת שיער היא סדרה, ולא טיפול אחד.'],
    ['הסרת שיער לגברים', 'הסרת שיער בפנים', 'הסרת שיער בקיץ', 'עור שזוף']),
  who_e='למי זה מתאים', who_h='לכל מי שנמאס לו מגילוח ומשעווה',
  who=[('נשים', 'בגוף ובפנים.', ''), ('גברים', 'כן, גם הסרת שיער לגברים.', ''), ('נוער', 'בליווי הורה: מסבירות הכול, מוודאות שהכול ברור, וההורה חותם על הסכמה.', '')],
  flow=[('שיחה ובדיקה', 'מסתכלות על העור ועל השיער, ושואלות על תרופות ועל חשיפה לשמש.'), ('הכנה', 'לא דורשות להסיר את השיער מראש. ההכנה שונה מאחת לאחת, ולכן הכי נכון להתייעץ איתנו בטלפון לפני.'), ('הטיפול', 'המכשיר עובר על האזור בתנועות חוזרות ומחמם את הזקיק בהדרגה. מרגישים חום נעים.'), ('סדרה', 'חוזרות כל כמה שבועות, כדי לתפוס כל פעם את השיער שנמצא בשלב הגדילה.')],
  many_h='סדרה, ולא טיפול אחד', many_big='6–10', many_p='בדרך כלל 6 עד 10 טיפולים. המספר המדויק תלוי באזור, בצבע השיער ובהורמונים, ונקבע יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=dict(eyebrow='זה כמו לייזר?', h2='שאלה טובה.', p='SHR היא שיטה של חברת אלמה, והיא עובדת בהבזקי אור, בחימום הדרגתי. בלייזר דיודה קלאסי יש פולס חזק אחד. המכשיר שלנו, Alma Spa SHR, עובד באור (IPL) ולא בלייזר. בפועל המטרה זהה: לפגוע בזקיק כך שיפסיק לייצר שיער.'),
  faq=[('זה כואב?', 'לא. מרגישים חום נעים, וזהו. בגלל החימום ההדרגתי אפשר לטפל גם באזורים רגישים.'),
       ('כמה טיפולים צריך?', 'בדרך כלל 6 עד 10. זה תלוי באזור, בצבע השיער ובהורמונים.'),
       ('אפשר בקיץ ועל עור שזוף?', 'כן. זה אחד היתרונות של SHR. בימים שאחרי הטיפול רק שומרות על האזור משמש חזקה.'),
       ('מאיזה גיל?', 'מטפלות גם בנוער, בליווי הורה. מסבירות להורה את הטיפול, מוודאות שהכול ברור, וההורה חותם על הסכמה.'),
       ('יש הסרת שיער לגברים?', 'כן.'), ('צריך להוריד את השיער לפני?', 'לא דורשות. לכל אחת ההכנה שונה, ולכן הכי נכון להתייעץ איתנו בטלפון לפני הטיפול.')],
  rel=['acne', 'lashes', 'bride'])

# ---------------------------------------------------------------- 2
P['acne'] = dict(file='teen-acne-treatment.html', name='טיפולי אקנה לנוער', img='stage1.webp',
  title='טיפול אקנה לנוער ולחיילים בעמק יזרעאל | טיפולי פנים לנוער | דיאנה רום',
  desc='טיפולי פנים לנוער ולחיילים: ניקוי עמוק, אקנה, חטטים וכתמים, ובהמשך טיפול בצלקות אקנה. בעדי שבעמק יזרעאל, ליד עפולה וטבעון.',
  h1='טיפול אקנה', h1b='לנוער ולחיילים', sub='ניקוי עמוק · אקנה · חטטים · כתמים · צלקות',
  lead='ניקוי וטיהור עמוק של העור, טיפול באקנה, בחטטים ובכתמים, וחיזוק של מנגנון ההגנה של העור. כשהאקנה נרגע, אפשר לעבור לצלקות.',
  cta='לשאול בוואטסאפ על טיפול אקנה',
  facts=[('למי', 'נוער, חיילים וחיילות'), ('מה', 'ניקוי, אקנה וכתמים'), ('ובהמשך', 'צלקות אקנה'), ('כל כמה זמן', 'טיפול שגרה')],
  about=('טיפול פנים לנוער', 'אקנה זה לא עניין של היגיינה',
    ['אקנה בגיל ההתבגרות מגיע מהורמונים, משומן עודף ומחיידק שאוהב את הסביבה הזאת. לשפשף חזק יותר לא עוזר, ולפעמים מזיק. מה שעוזר זה ניקוי נכון, חומרים פעילים ומישהי שעוקבת.',
     'בטיפול אנחנו מנקות ומטהרות את העור לעומק, עם תכשירים פעילים שסופחים את עודפי השומן והלכלוך. במקביל מחזקות את מנגנון ההגנה של העור, כדי שיתמודד טוב יותר בפעם הבאה, ומבהירות את הכתמים שהפצעים השאירו.',
     'כשהדלקת נרגעת, אפשר לעבור לשלב הבא: טיפול בצלקות שהאקנה השאיר, בסדרת RF בשילוב פילינג. וחיילים וחיילות מקבלים אצלנו בדיוק את אותו טיפול, כי מדים, זיעה ושמש לא עושים טוב לעור.'],
    ['טיפולי פנים לנוער', 'טיפול פנים לנערות', 'טיפול אקנה בפנים', 'טיפול אקנה מבוגרים', 'טיפול אקנה בגב', 'צלקות אקנה']),
  who_e='למי זה מתאים', who_h='לעור שעוד מחליט מה הוא רוצה להיות',
  who=[('נוער', 'אקנה, חטטים, שחורים וכתמים שנשארו אחרי פצעים.', ''), ('חיילים וחיילות', 'אותו טיפול, גם למי שמגיעה הביתה רק בסופי שבוע.', ''), ('הורים', 'מסבירות להורים את התהליך, את הטיפול ואת השגרה בבית, ועונות על כל שאלה לפני שמתחילים.', 'אפשר לשאול גם בוואטסאפ')],
  flow=[('שיחה ובדיקה', 'מסתכלות על העור, שואלות מה כבר ניסיתם ואילו מוצרים יש בבית.'), ('ניקוי עמוק', 'ניקוי וטיהור עם תכשירים פעילים, שסופחים שומן ולכלוך מהנקבוביות.'), ('הרגעה והגנה', 'חומרים שמרגיעים את הדלקת ומחזקים את מנגנון ההגנה של העור.'), ('שגרה לבית', 'יוצאים עם שגרה קצרה וברורה. בלי עשרה מוצרים.')],
  many_h='טיפול שגרה, לפי העור', many_big='אישי', many_p='אלה טיפולי שגרה, לא סדרה. כל כמה זמן להגיע, זה משתנה מאחת לאחת, וקובעות את זה יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=dict(eyebrow='צלקות אקנה', h2='ומה עם הצלקות?', p='אחרי שהאקנה נרגע, אפשר לטפל גם בצלקות השקועות שהוא השאיר, בסדרת RF גלי רדיו בשילוב פילינג. הטיפול מעודד את העור לבנות קולגן חדש ולמלא את השקעים בהדרגה.'),
  faq=[('מאיזה גיל אפשר להגיע?', 'מהגיל שהאקנה מתחיל להציק.'),
       ('כמה טיפולים צריך?', 'זה משתנה מאדם לאדם. קובעות יחד אחרי הבדיקה, ומלוות לאורך כל הדרך. השגרה בבית חשובה לא פחות מהטיפול.'),
       ('צריך לקנות הרבה מוצרים?', 'לא. יוצאים עם שגרה קצרה של ניקוי, טיפול והגנה, שבאמת אפשר להתמיד בה.'),
       ('הורה צריך להגיע?', 'כן. הטיפול בנוער נעשה בליווי הורה.'),
       ('מטפלות גם באקנה של מבוגרות?', 'בוודאי. גם באקנה בגיל מבוגר ובאקנה הורמונלי.'), ('מטפלות גם באקנה בגב?', 'כן.')],
  ba=dict(eyebrow='לפני ואחרי', h2='זה לא רק אחרי. זה תהליך.', p='שנה וקצת של עבודה עקבית, בקליניקה ובבית.', pairs=[('מיושר/acne1-before','מיושר/acne1-after','מהצד'), ('מיושר/acne2-before','מיושר/acne2-after','מהצד השני')]),
  rel=['rf', 'peeling', 'before'])

# ---------------------------------------------------------------- 3
P['before'] = dict(file='before-aging.html', name='BEFORE AGING', img='stage3.webp',
  title='טיפול פנים לגיל 25–30 | BEFORE AGING | קוסמטיקאית בעמק יזרעאל | דיאנה רום',
  desc='טיפול פנים לגיל 25–30: כהויות ראשונות, קמטוטים, לחות וטקסטורה, ניקוי עמוק והבהרה. בעדי שבעמק יזרעאל.',
  h1='BEFORE AGING', h1b='טיפולי פנים לגיל ' + L('25–30'), sub='כהויות ראשונות · קמטוטים · לחות · טקסטורה',
  lead='השינויים הראשונים בעור מגיעים בשקט. BEFORE AGING בנוי בשבילם: ניקוי עמוק, הבהרה, לחות וטקסטורה.',
  cta='לשאול בוואטסאפ על BEFORE AGING',
  facts=[('גיל', L('25–30')), ('מה', 'לחות וטקסטורה'), ('וגם', 'כהויות וקמטוטים'), ('כל כמה זמן', 'טיפול שגרה')],
  about=('טיפול פנים בגיל 25', 'השינויים הראשונים, השקטים',
    ['אחרי גיל ההתבגרות העור נרגע, ואז מתחילים שינויים אחרים, שקטים יותר: כהות ראשונה על הלחיים, קו דק ליד העין, עור שמרגיש פחות רווי בסוף היום.',
     'BEFORE AGING בנוי בדיוק לשלב הזה. מנקות לעומק, מבהירות את הכהויות הראשונות, משפרות את הטקסטורה ומחזקות את מערך הלחות הטבעי של העור, כדי שיחזיק מים טוב יותר לבד. זו גם ההתחלה של ' + L('Skin Longevity') + ': טיפוח שמתחיל מוקדם, כדי שהעור ימשיך להתחדש היטב לאורך שנים.',
     'עובדות עם תכשירים ממעבדות מקצועיות, ומשלבות מכשור מוכר: אולטרסאונד שמחדיר את החומרים הפעילים לשכבות העמוקות של העור, טיפול חמצן שמרענן ומזין, ומסכת LED שתומכת בתהליכי ההתחדשות הטבעיים של העור ומאיצה אותם. את השילוב בוחרות לפי מה שהעור צריך באותו יום.'],
    ['טיפול פנים', 'טיפול פנים לגיל 25', 'טיפול חמצן לפנים', 'מסכת LED', 'קוסמטיקאית בעמק יזרעאל', 'Skin Longevity']),
  who_e='מה מטפלים בגיל הזה', who_h='השינויים הראשונים, בעדינות',
  who=[('כהויות ראשונות', 'הבהרה של הכתמים הראשונים, לפני שהם מתבססים.', ''), ('קמטוטים', 'הקווים הדקים הראשונים סביב העיניים והחיוך.', ''), ('לחות וטקסטורה', 'עור שמרגיש עייף, יבש או לא אחיד.', '')],
  flow=[('שיחה ובדיקה', 'מה מציק לך, ומה העור מראה בפועל.'), ('ניקוי עמוק', 'ניקוי והכנה של העור לחומרים הפעילים.'), ('טיפול ומכשור', 'אולטרסאונד להחדרת חומרים, חמצן ומסכת LED, לפי מה שהעור צריך.'), ('שגרה לבית', 'שגרה קצרה שתעבוד גם בבוקר עמוס.')],
  many_h='טיפול שגרה, לפי העור', many_big='אישי', many_p='אלה טיפולי שגרה, לא סדרה. כל כמה זמן להגיע, זה משתנה מאחת לאחת, וקובעות את זה יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=STAGES('BEFORE AGING'),
  faq=[('מאיזה גיל כדאי להתחיל טיפולי פנים?', 'אין גיל "נכון". BEFORE AGING בנוי לגיל 25–30, כשמופיעים השינויים הראשונים. לפני זה יש טיפול לנוער.'),
       ('כל כמה זמן מגיעים?', 'זה טיפול שגרה, והתדירות נקבעת לפי העור שלך.'),
       ('מה הכי חשוב לעשות בבית?', 'קרם הגנה כל יום. כל השאר בא אחריו.')],
  rel=['aging', 'peeling', 'geneo'])

# ---------------------------------------------------------------- 4
P['aging'] = dict(file='aging-time.html', name='AGING TIME', img='stage2.webp',
  title='טיפול לפיגמנטציה ולכתמים בפנים, גיל 30–40 | AGING TIME | דיאנה רום, עדי',
  desc='טיפול פנים לגיל 30–40: פיגמנטציה הורמונלית, כתמים אחרי הריון ולידה, כתמי שמש, יובש וכהויות מתחת לעיניים. בעדי שבעמק יזרעאל.',
  h1='AGING TIME', h1b='פיגמנטציה ושינויים הורמונליים', sub='גיל ' + L('30–40') + ' · כתמים · יובש · כהויות מתחת לעיניים',
  lead='שינויים הורמונליים, הריונות, כתמים שלא היו שם קודם, יובש וקמטי עומק ראשונים. בעשור הזה העור משתנה מהר, והטיפול משתנה איתו.',
  cta='לשאול בוואטסאפ על AGING TIME',
  facts=[('גיל', L('30–40')), ('מה', 'פיגמנטציה ויובש'), ('וגם', 'כהויות מתחת לעיניים'), ('כל כמה זמן', 'טיפול שגרה')],
  about=('פיגמנטציה בפנים', 'כתמים שלא היו שם לפני שנה',
    ['בשנות השלושים ההורמונים עושים הרבה עבודה, ובשביל חלק מהנשים זה מגיע עם הריונות. מה שרואים על העור: פיגמנטציה הורמונלית, כתמי שמש שפתאום מתבלטים, יובש, כהויות מתחת לעיניים וקמטי עומק ראשונים.',
     'בטיפול עוזרות לעור להיזכר בתהליכי ההתחדשות הטבעיים שלו. עובדות על הגוון ועל הבהירות, מזינות לעומק, ומלוות את העור בתקופה של שינויים מבפנים ומבחוץ. זה חלק מגישת ה-' + L('Skin Longevity') + ' שלנו: לתמוך בעור כך שימשיך להתחדש לאורך שנים.',
     'יש לנו ארגז כלים רחב: אולטרסאונד ומכשור אלקטרודי להחדרת חומרים לעומק, טיפול חמצן, מסכת LED, מזותרפיה, גלי רדיו, פילינג יהלום, מיצוק שרירי הפנים, הבזקי אור ואלמנטים של חום וקור. התכשירים ממעבדות מפריז, מארה"ב ומספרד. בכל טיפול בוחרות מה מתאים לעור שמולנו.'],
    ['פיגמנטציה בפנים', 'כתמים בפנים אחרי לידה', 'כתמים בפנים מהשמש', 'הבהרת כתמים בפנים', 'Skin Longevity']),
  who_e='מה מטפלים בגיל הזה', who_h='העור משתנה, ויחד איתו אנחנו נותנות מענה מדויק לשינוי שמתרחש בזמן הזה.',
  who=[('פיגמנטציה', 'כתמים הורמונליים, כתמים אחרי הריון וכתמי שמש.', ''), ('יובש וחוסר חיוניות', 'עור שפתאום צריך יותר, ונראה עייף גם אחרי שינה.', ''), ('כהויות מתחת לעיניים', 'האזור הכי עדין בפנים, ומטפלות בו בהתאם.', '')],
  flow=[('שיחה ובדיקה', 'מה השתנה, ממתי, ומה כבר ניסית.'), ('ניקוי והכנה', 'ניקוי עמוק, ולפעמים פילינג עדין שמכין את העור.'), ('הטיפול', 'הבהרה, הזנה והחדרת חומרים באולטרסאונד, חמצן ו-LED, לפי מה שמתאים לעור שלך.'), ('מעקב', 'בודקות מה השתנה, ומתאימות את הטיפול הבא.')],
  many_h='טיפול שגרה, לפי העור', many_big='אישי', many_p='אלה טיפולי שגרה, לא סדרה. כל כמה זמן להגיע, זה משתנה מאחת לאחת, וקובעות את זה יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=STAGES('AGING TIME'),
  faq=[('אפשר לטפל בהריון ובהנקה?', 'לא כל טיפול מתאים בהריון ובהנקה. על זה מדברות באופן אישי, לפני שמתחילות.'),
       ('הכתמים יורדים לגמרי?', 'לפעמים כן, ולפעמים מבהירים אותם מאוד. פיגמנטציה הורמונלית נוטה לחזור, ולכן השמירה בבית חשובה. לא נבטיח מה שאי אפשר.'),
       ('כל כמה זמן מגיעים?', 'זה משתנה מאחת לאחת, ומתעדכן לאורך הדרך.')],
  rel=['peeling', 'pdrn', 'dermapen'])

# ---------------------------------------------------------------- 5
P['glow'] = dict(file='lets-glow.html', name="LET'S GLOW", img='stage4.webp', pos='35% 45%',
  title="טיפול פנים אנטי אייג'ינג מגיל 40 | LET'S GLOW | דיאנה רום, עדי",
  desc="טיפול אנטי אייג'ינג מגיל 40: קמטים, רפיון, מיצוק פנים, צוואר ומחשוף, כתמי גיל וכלי דם. טרום גיל המעבר ואחריו. בעדי שבעמק יזרעאל.",
  h1="LET'S GLOW", h1b="אנטי אייג'ינג מגיל 40", sub='טרום גיל המעבר ואחריו · קמטים · רפיון · כתמי גיל · כלי דם',
  lead='לא כל דבר צריך לתקן. אבל אם משהו מציק לך כל בוקר מול המראה, אפשר לעשות לעצמך בוקר טוב יותר.',
  cta="לשאול בוואטסאפ על LET'S GLOW",
  facts=[('גיל', '40 ומעלה'), ('מה', 'קמטים ורפיון'), ('איפה', 'פנים, צוואר ומחשוף'), ('כל כמה זמן', 'טיפול שגרה')],
  about=("טיפול פנים מגיל 40", 'העור לא שכח איך לייצר קולגן. רק צריך להזכיר לו.',
    ['אחרי גיל 40, ובמיוחד סביב גיל המעבר, העור מייצר פחות קולגן ואלסטין. התוצאה מוכרת: קמטים, רפיון בפנים, בצוואר ובמחשוף, כתמי שמש וכתמי גיל, כלי דם מורחבים, יובש, ולפעמים גם התפרצויות הורמונליות.',
     'LET\'S GLOW עובד על גירוי העור, עם מכשור מתקדם וחומרים בריכוזים גבוהים, כדי להחיות תהליכים טבעיים של ייצור קולגן ואלסטין. משלבות אולטרסאונד להחדרת חומרים לעומק, טיפול חמצן ומסכת LED שמאיצה את תהליכי ההתחדשות. משתמשות בפפטידים, בחומצות פעילות, בפילינגים בעוצמות שונות, בחומצה היאלורונית, בוויטמינים ובשמנים ארומתרפיים.',
     'זו גישת ה-' + L('Skin Longevity') + ': לתמוך בעור כך שימשיך להתחדש לאורך שנים. המטרה היא עור בריא, מוצק, רווי ומלא ברק. להחזיר את הזמן אף אחת לא יודעת. לעבוד עם העור לאורך שנים, את זה אנחנו עושות מאז 1994.'],
    ["אנטי אייג'ינג", 'טיפול פנים גיל 40', 'טיפול פנים בגיל 50', 'מיצוק צוואר', 'Skin Longevity']),
  who_e='מה מטפלים בגיל הזה', who_h='טרום גיל המעבר, ואחריו',
  who=[('קמטים ורפיון', 'מיצוק של הפנים, הצוואר והמחשוף.', ''), ('כתמי גיל וכתמי שמש', 'מה שהשמש והשנים השאירו.', ''), ('כלי דם ויובש', 'אדמומיות, נימים ועור שצמא כל הזמן.', '')],
  flow=[('שיחה ובדיקה', 'מה מציק לך, ומה לא צריך לגעת בו.'), ('הכנה', 'ניקוי ופילינג בעוצמה שמתאימה לעור.'), ('מכשור וחומרים', 'גירוי לייצור קולגן, אולטרסאונד, חמצן ו-LED, וחומרים פעילים בריכוז גבוה.'), ('מעקב', 'בודקות מה השתנה, ומתאימות.')],
  many_h='טיפול שגרה, לפי העור', many_big='אישי', many_p='אלה טיפולי שגרה, לא סדרה. כל כמה זמן להגיע, זה משתנה מאחת לאחת, וקובעות את זה יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=dict(img='guinot-hydraderm.webp', eyebrow='GUINOT PARIS', h2="הידרה-דרמי סלולר אנרג'י", p='טיפול של GUINOT הצרפתית במכשיר שלהם: זרם חשמלי עדין שמעורר את שרירי הפנים, ניקוז לימפטי, חמצן והחדרת חומרים פעילים. מרגישים אותו מיד: עור מוצק ורענן יותר.'),
  faq=[('מתאים גם אחרי גיל המעבר?', 'כן. LET\'S GLOW נבנה בדיוק לטרום גיל המעבר ולאחריו.'),
       ('אפשר לטפל גם בצוואר ובמחשוף?', 'כן, וזה חלק מהטיפול. העור לא נגמר בקו הלסת.'),
       ('אפשר לשלב עם RF או עם PDRN?', 'כן. אחרי הבדיקה נמליץ אם כדאי לשלב, ומה.'),
       ('מה זה הידרה-דרמי?', 'טיפול של GUINOT בזרם חשמלי עדין, שמעורר את שרירי הפנים ומחדיר חומרים פעילים.')],
  rel=['rf', 'pdrn', 'dermapen'])

# ---------------------------------------------------------------- 6
P['pdrn'] = dict(file='pdrn-skin-longevity.html', name='PDRN · Skin Longevity', img='pdrn.webp', pos='50% 55%',
  title='טיפול PDRN לפנים | Skin Longevity בלי מחטים | pHformula | דיאנה רום, עדי',
  desc='טיפול Skin Longevity עם PDRN צמחי של pHformula: תמיכה בהתחדשות התאים ובבריאות העור לאורך שנים, אחרי MESORESURFACING במיקרו ספיקולות. בלי מחטים. בעדי שבעמק יזרעאל.',
  h1=L('PDRN'), h1b=L('Skin Longevity'), sub='טיפוח לטווח ארוך · ' + L('PDRN active cubes') + ' של ' + L('pHformula') + ' · בלי מחטים',
  lead=L('Longevity') + ' היא הגישה שמובילה היום את הקוסמטיקה המקצועית: לתמוך בעור כך שימשיך להתחדש ולתפקד היטב לאורך שנים. ' + L('PDRN') + ' הוא הלב שלה.',
  cta='לשאול בוואטסאפ על PDRN',
  facts=[('הגישה', L('Skin Longevity')), ('המעבדה', L('pHformula')), ('מקור', 'צמחי בלבד'), ('כמה מפגשים', '3–4, לפי הסדרה')],
  about=('PDRN מה זה', 'Skin Longevity: התחדשות מבפנים, ממקור צמחי',
    [L('Skin Longevity') + ' היא הגישה שמובילה היום את עולם הטיפוח המקצועי. במקום לתקן סימנים בדיעבד, תומכים בבריאות התאים ובתהליכי ההתחדשות הטבעיים של העור, כדי שימשיך לתפקד היטב לאורך שנים: מחסום עור חזק, גמישות, לחות וזוהר. ' + L('PDRN') + ' הוא אחד הרכיבים המרכזיים בגישה הזו, כי הוא פועל על ההתחדשות עצמה.',
     L('PDRN') + ' (Polydeoxyribonucleotide) הוא קומפלקס של מקטעי DNA, שפותח במקור ברפואה לתמיכה בתיקון רקמות. לפי ' + L('pHformula') + ', הוא פועל על מסלולי התקשורת התאית של העור, תומך בסינתזת DNA ומאיץ את תחלופת התאים, וכך מעודד התחדשות ותיקון מבני של העור.',
     'ב-' + L('pHformula') + ' משתמשים ב-' + L('PDRN') + ' צמחי בלבד (Sodium DNA), בקומפלקס מיובש בהקפאה: ' + L('PDRN active cubes') + '. לצידו פועלים נתרן היאלורונט ללחות עמוקה ולגמישות, פולולן שמעניק מתיחה והחלקה מיידיות של פני העור, וויטמין B12 בעל פעילות נוגדת חמצון. הקוביות מומסות רגע לפני היישום, כדי לשמור על שלמות הרכיבים ועל הזמינות הביולוגית שלהם.',
     'הטיפול בנוי כפרוטוקול חידוש (Resurfacing) רב-שלבי. קודם ' + L('MESORESURFACING™') + ': מיקרו ספיקולות מטוהרות וחומצה היאלורונית בחמישה משקלים מולקולריים, שיוצרות מיקרו-תעלות בעור ומעניקות תוצאה דומה למיקרונידלינג, בלי מחטים. דרך התעלות נכנס ה-' + L('PDRN') + ' בשלב השיקום, ובסיום ' + L('AZ BLUE drops') + ' מרגיעות ומרוות את העור. מולקולת ' + L('PDRN') + ' גדולה, ולכן מריחה בלבד לא מבטיחה שתגיע לשכבות החיות של העור. בשביל זה בדיוק פותחים קודם את המיקרו-תעלות. מתאים לכל גווני העור.'],
    ['טיפול PDRN', 'טיפול פנים PDRN', 'PDRN מה זה', 'Skin Longevity', 'לונג\'יביטי לעור', 'טיפול Longevity', 'מיקרו ספיקולות', 'MESORESURFACING']),
  who_e='למי זה מתאים', who_h='Longevity: לעור שרוצה להתחדש לאורך שנים',
  who=[('אובדן גמישות', 'ירידה מוקדמת עד בינונית בגמישות ובמוצקות העור.', ''), ('עקה סביבתית', 'עור שעבר שמש, זיהום, לחץ ושינה קצרה.', ''), ('עור עייף ודהוי', 'החזרת חיוניות, מרקם וזוהר.', '')],
  flow=[('שיחה ובדיקה', 'אבחון העור, ובדיקה שהפרוטוקול מתאים.'), ('MESORESURFACING™', 'מיקרו ספיקולות וחומצה היאלורונית פותחות מיקרו-תעלות בעור.'), ('PDRN active cubes', 'הקוביות מומסות ונמרחות במברשת על כל אזור הטיפול.'), ('AZ BLUE drops', 'שלב הרגעה ולחות שסוגר את הטיפול.')],
  many_h='Longevity היא תהליך, לא טיפול אחד', many_big='3–4', many_p='סדרה של 3 עד 4 טיפולים, ואחריה טיפולי תחזוקה ושגרת בית שממשיכים את העבודה. את המספר המדויק ואת המרווחים קובעות יחד בטיפול הראשון.',
  after=['ניקוי עדין עם E.X.F.O. cleanse של pHformula', 'קרם הגנה U.V. protect SPF 30, כל יום', 'להימנע מחשיפה ממושכת לשמש 14 יום לפני הטיפול ו-14 יום אחריו', 'שגרת הבית של pHformula שמותאמת לך'],
  special=None,
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2='PDRN ו-Longevity, מקרוב', p='מיכל מסבירה מה זה ' + L('PDRN') + ', מה הקשר לסלמון, ולמה ' + L('Skin Longevity') + ' היא הכיוון של הטיפוח היום.', items=[('מה זה PDRN', 'https://www.instagram.com/reel/DgJ-OmWAK7p/'), ('ומה עם הסלמון?', 'https://www.instagram.com/reel/DdBFOWJNoiQ/'), ('Skin Longevity', 'https://www.instagram.com/reel/DcQG6K_NUpP/')]),
  faq=[('PDRN מה זה?', 'קומפלקס של מקטעי DNA, שפותח במקור ברפואה לתמיכה בתיקון רקמות. בעור הוא תומך בהתחדשות התאים, בגמישות ובמרקם.'),
       ('מה זה Skin Longevity?', 'גישה לטיפוח שמתמקדת בבריאות העור לאורך זמן: תמיכה בהתחדשות התאים, במחסום העור ובגמישות, במקום תיקון של סימנים בדיעבד. טיפולי PDRN ואקסוזומים הם חלק מרכזי בה.'),
       ('זה מסלמון?', 'לא. ה-PDRN של pHformula צמחי בלבד.'),
       ('יש מחטים או זריקות?', 'לא. המיקרו-תעלות נוצרות בעזרת מיקרו ספיקולות, בלי מחטים.'),
       ('מה זה מיקרו ספיקולות?', 'מיקרו-מחטים טבעיות וזעירות, שיוצרות בעור מיקרו-תעלות ומעניקות תוצאה דומה למיקרונידלינג, בלי מחטים ובלי זמן החלמה ארוך.'),
       ('כמה טיפולים צריך?', 'בין 3 ל-6 טיפולים, תלוי בסדרה ובעור.')],
  rel=['dermapen', 'glow', 'geneo'])

P['pdrn'].update(
  h1='מה הקשר בין ' + L('DNA') + ' של סלמון<br>לבריאות העור שלך?', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px"><bdi dir="ltr">PDRN · Skin Longevity</bdi></span>',
  sub='<span style="display:inline-block">התחדשות העור ממקור צמחי</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('PDRN active cubes') + ' של ' + L('pHformula') + '</span> <span aria-hidden="true">|</span> <span style="display:inline-block">טיפול ללא מחטים והזרקות</span>',
  lead='אחרי יותר משלושה עשורים של עבודה עם העור, אנחנו יודעות שהשאלה המעניינת באמת היא איך לשמור על עור בריא, חיוני ואיכותי לאורך השנים.',
  lead_more=['עולם הקוסמטיקה המקצועית עובר בשנים האחרונות שינוי מרתק. יותר ויותר תשומת לב מופנית לבריאות התאים, למנגנוני התיקון הטבעיים של העור וליכולת שלו להתחדש.',
             'מתוך התפיסה הזאת התפתחה גישת ה-' + L('Skin Longevity') + ', ואחד המרכיבים המעניינים שנחקרים בהקשר הזה הוא ' + L('PDRN') + '.'],
  kwline=['תמיכה בתיקון תאי', 'חיזוק מבנה העור', 'שיפור איכות העור', 'בריאות העור לאורך זמן', 'זוהר'],
  about=(L('PDRN') + ' מה זה?', 'התחדשות העור מתחילה ברמה התאית',
    ['אם שמעת לאחרונה על טיפולי DNA של סלמון, סביר להניח ששמעת בעצם על ' + L('PDRN') + '.',
     'מדובר במקטעי DNA שהופקו במקור מדגי סלמון ופורל, ונחקרו בעולם הרפואה בהקשר של תיקון תאי, שיקום רקמות ותהליכי התחדשות.',
     'היום, בזכות התפתחויות בתחום הביוטכנולוגיה, קיימות גם פורמולות המבוססות על ' + L('PDRN') + ' ממקור צמחי.',
     'בקליניקה בחרנו לעבוד עם ' + L('PDRN active cubes') + ' של מעבדת ' + L('pHformula') + ', המשלבות ' + L('PDRN') + ' ממקור צמחי, חומצה היאלורונית, ויטמין B12 ופולולן.',
     'השילוב נועד לתמוך במנגנוני ההתחדשות והתיקון הטבעיים של העור, לשפר את איכותו, לחזק את מבנהו ולסייע בשמירה על לחות, גמישות וזוהר.',
     'זאת בדיוק המשמעות של ' + L('Skin Longevity') + ': השקעה בבריאות העור היום, מתוך מחשבה על השנים הבאות.'],
    ['טיפול PDRN', 'טיפול פנים PDRN', 'PDRN מה זה', 'Skin Longevity', 'לונג\'יביטי לעור', 'טיפול Longevity', 'מיקרו ספיקולות', 'MESORESURFACING']),
  about_split=2,
  who_e='למי הטיפול מתאים?', who_h='כשהעור זקוק לתמיכה נוספת',
  who_p=['לכל עור יש היסטוריה משלו. הגנטיקה, החשיפה לשמש, השינויים ההורמונליים, שעות השינה ואורח החיים משפיעים על האופן שבו הוא מתפקד ונראה.',
         'טיפול ' + L('PDRN') + ' עשוי להתאים במיוחד במצבים הבאים:'],
  who=[('אובדן גמישות ומוצקות', 'עור שעובר שינויים במבנהו ומאבד בהדרגה מהגמישות ומהמוצקות שלו.', ''),
       ('עקה סביבתית', 'עור המושפע מחשיפה לשמש, זיהום אוויר, מתח ושינה בלתי מספקת.', ''),
       ('עור עייף ודהוי', 'עור הזקוק לתמיכה בתהליכי ההתחדשות שלו, לשיפור המרקם, הלחות, החיוניות והזוהר.', '')],
  how_h='הכנה, התחדשות ושיקום',
  how_intro='הטיפול משלב כמה טכנולוגיות ורכיבים פעילים, כאשר לכל שלב יש תפקיד בתהליך.',
  flow=[('שיחה ואבחון העור', 'נכיר את העור שלך, את השינויים שחלו בו ואת שגרת הטיפוח שלך, ונבחן את התאמת הפרוטוקול לצרכיו.'),
        (L('MESORESURFACING™'), 'הכנת העור באמצעות מיקרו ספיקולות וחומצה היאלורונית. הספיקולות יוצרות גירוי מבוקר ומיקרו-תעלות בעור, שנועדו לסייע בספיגת הרכיבים הפעילים.'),
        (L('PDRN ACTIVE CUBES'), 'בשלב המרכזי של הטיפול אנחנו משתמשות בקוביות ' + L('PDRN') + ' ממקור צמחי, בשילוב חומצה היאלורונית, ויטמין B12 ופולולן. הקוביות מומסות בסמוך לשימוש ונמרחות על העור במברשת. הפורמולה מיועדת לתמיכה בתהליכי תיקון תאי, בהתחדשות העור ובשיפור איכותו.'),
        (L('RECOVERY'), 'שלב המוקדש להתאוששות העור. באמצעות ' + L('AZ BLUE drops') + ' אנחנו מסיימות את הטיפול בהענקת לחות, הרגעה ותמיכה במחסום העור.')],
  many_h='סדרת ' + L('PDRN CELL REPAIR'), many_big='3–4',
  many_p='בריאות העור היא תוצאה של עבודה מצטברת. תהליכי התחדשות דורשים זמן, עקביות והיכרות עם האופן שבו העור מגיב לטיפול.<br>סדרת ' + L('PDRN CELL REPAIR') + ' כוללת בדרך כלל שלושה עד ארבעה טיפולים, ובהמשך טיפולי תחזוקה ושגרת טיפוח ביתית.<br>את מספר המפגשים ואת המרווחים ביניהם נקבע בהתאם למצב העור שלך ולצרכיו.',
  after_h='ממשיכות לטפח את העור גם בבית',
  after_p='שגרת הטיפוח הביתית היא חלק בלתי נפרד מהתהליך המקצועי בקליניקה, במיוחד כשאנחנו מדברות על בריאות העור לאורך זמן.',
  after=['ניקוי עדין עם ' + L('E.X.F.O. cleanse') + ' של ' + L('pHformula') + '.', 'שימוש יומיומי בקרם הגנה ' + L('U.V. protect SPF 30') + '.', 'הימנעות מחשיפה ממושכת לשמש במשך 14 יום לפני הטיפול ו-14 יום אחריו.', 'שגרת טיפוח ביתית של ' + L('pHformula') + ', המותאמת באופן אישי לעור שלך.'],
  faq_h='קצת יותר לעומק',
  faq=[(L('PDRN') + ' מה זה?', L('PDRN') + ', או ' + L('Polydeoxyribonucleotide') + ', הוא קומפלקס של מקטעי DNA שנחקר בעולם הרפואה בהקשר של תיקון תאי ושיקום רקמות. כיום הוא משתלב גם בקוסמטיקה המקצועית, בפורמולות המיועדות לתמיכה בהתחדשות העור, בשיפור איכותו ובחיזוק מבנהו.'),
       ('מה זה ' + L('Skin Longevity') + '?', 'גישה לטיפוח מקצועי המתמקדת בבריאות העור לאורך שנים, בתהליכי ההתחדשות הטבעיים שלו, בשמירה על מחסום העור, בגמישות, במוצקות ובלחות.'),
       ('האם ' + L('PDRN') + ' מופק מסלמון?', 'באופן מסורתי, ' + L('PDRN') + ' הופק מדגי סלמון ופורל. הפורמולה שבה אנחנו משתמשות בקליניקה, מבית ' + L('pHformula') + ', מבוססת על ' + L('PDRN') + ' ממקור צמחי.'),
       ('האם הטיפול כולל מחטים או זריקות?', 'הטיפול מתבצע באמצעות מריחה של רכיבים פעילים ושימוש במיקרו ספיקולות, ללא מחטים רפואיות וללא הזרקות.'),
       ('מה זה מיקרו ספיקולות?', 'מבנים מיקרוסקופיים דמויי מחטים זעירות, היוצרים גירוי מבוקר ומיקרו-תעלות בעור ומסייעים בספיגת רכיבים פעילים. במהלך הטיפול עשויה להופיע תחושת עקצוץ.'),
       ('כמה טיפולי ' + L('PDRN') + ' צריך?', 'בדרך כלל שלושה עד ארבעה טיפולים, בהתאם למצב העור, לצרכיו ולתגובה שלו לאורך סדרת הטיפולים.')],
  rel_h='עוד טיפולים לבריאות העור',
  end_h='לכל עור יש סיפור משלו',
  end_p='נשמח להכיר את העור שלך, לשתף אותך בידע ובניסיון שלנו ולבחון יחד את הטיפול המתאים עבורך.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='התחדשות העור ממקור צמחי, בלי מחטים והזרקות.')

# ---------------------------------------------------------------- 7
P['dermapen'] = dict(file='dermapen-exosomes.html', name='דרמה פן ואקסוזומים', img='dermapen.webp', pos='50% 50%',
  title='דרמה פן ואקסוזומים | מזותרפיה לפנים, לצוואר ולמחשוף | דיאנה רום, עדי',
  desc='מזותרפיה בעט Dermapen עם אקסוזומים של Dermalogica: מיקרונידלינג בשילוב אקסוזומים, בפנים, בצוואר, במחשוף ובכפות הידיים. טיפול Skin Longevity בעדי שבעמק יזרעאל.',
  h1='דרמה פן', h1b='ואקסוזומים של ' + L('Dermalogica'), sub='מזותרפיה · מיקרונידלינג · פנים, צוואר, מחשוף וידיים · Skin Longevity',
  lead='מחטים זעירות פותחות בעור תעלות דקות, ודרכן האקסוזומים של ' + L('Dermalogica') + ' נכנסים לעומק במקום להישאר על פני העור. בפנים, בצוואר, במחשוף ובכפות הידיים.',
  cta='לשאול בוואטסאפ על דרמה פן',
  facts=[('הטכנולוגיה', 'מזותרפיה בעט Dermapen'), ('החומר', 'אקסוזומים של Dermalogica'), ('איפה', 'פנים, צוואר, מחשוף, ידיים'), ('כמה מפגשים', '3–4, לפי הסדרה')],
  about=('מזותרפיה ומיקרונידלינג', 'חורים קטנים, הבדל גדול',
    ['Dermapen הוא שם החברה האוסטרלית שפיתחה את עט המיקרונידלינג. 16 מחטים זעירות נכנסות לעור בניצב ויוצרות אלפי תעלות דקות. העור מגיב כמו לכל פציעה קטנה ומבוקרת: הוא מתחיל לבנות את עצמו מחדש, ומייצר קולגן, אלסטין ותאים חדשים. זו המזותרפיה שלנו.',
     'בזמן שהתעלות פתוחות, האקסוזומים נכנסים לעומק. אצלנו זה Exo Booster של ' + L('Dermalogica') + ': אקסוזומים טבעוניים, ממקור פרוביוטי. אקסוזומים הם "שליחים" זעירים שמעבירים חומרים פעילים בין תאים, ועוזרים לעור להתחדש ולהתאושש. לכן הם אחד מעמודי התווך של גישת ה-' + L('Skin Longevity') + ', שתומכת בבריאות העור לאורך שנים.',
     'העור לא נגמר בקו הלסת. בצוואר ובמחשוף העור דק יותר ומראה את הגיל מוקדם, ושם הטיפול נותן מיצוק ואפקט ליפטינג. ויש גם אנטי אייג\'ינג לכפות הידיים, להבהרה ולשיפור המרקם. המחסנית סטרילית וחד-פעמית, ועומק המחטים מכוון לפי האזור. מומלץ לקחת הביתה תכשיר משלים, שתומך בטיפול ומעמיק את ההטמעה שלו בעור.'],
    ['דרמה פן לפנים', 'דרמה פן אקסוזומים', 'טיפול אקסוזומים לפנים', 'טיפול אקסוזומים דרמלוג\'יקה', 'מזותרפיה לפנים', 'מיקרונידלינג', 'טיפול מיצוק צוואר', 'טיפול לידיים', 'Skin Longevity']),
  who_e='איפה מטפלים', who_h='העור לא נגמר בקו הלסת',
  who=[('פנים', 'מרקם, זוהר, קמטוטים, כתמים וצלקות שטחיות.', ''), ('צוואר ומחשוף', 'מיצוק ואפקט ליפטינג, איפה שהעור דק.', ''), ('כפות הידיים', "אנטי אייג'ינג: הבהרה ושיפור מרקם.", '')],
  flow=[('שיחה ובדיקה', 'בוחרות אזורים, בודקות שאין דלקת פעילה, ומכוונות את העומק.'), ('ניקוי והרדמה', 'ניקוי, חיטוי ומשחת הרדמה.'), ('דרמה פן ואקסוזומים', 'העט עובר על האזור, והאקסוזומים נכנסים דרך התעלות.'), ('הרגעה', 'שכבה מרגיעה שסוגרת את הטיפול.')],
  many_h='סדרה, ולא טיפול אחד', many_big='3–4', many_p='סדרה של 3 עד 4 טיפולים, תלוי בסדרה ובעור. את המספר המדויק ואת המרווחים קובעות יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד', 'מומלץ להמשיך בבית עם תכשיר משלים, שמעמיק את ההטמעה של הטיפול בעור'],
  special=dict(eyebrow='אקסוזומים, בעיקר בחורף', h2='עונה של אקסוזומים', p='את טיפולי האקסוזומים אנחנו עושות בעיקר בחורף, ויש גם סדרת אקסוזומים לחורף. ובנוסף, בכל חורף יש אצלנו סדרות עונתיות שמשתנות מעונה לעונה. שווה לשאול מה יש העונה.'),
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2='אקסוזומים, מקרוב', p='מה זה אקסוזומים, ואיך הם עובדים עם הדרמה פן.', items=[('אקסוזומים', 'https://www.instagram.com/reel/DVIap62DJhe/')]),
  faq=[('זה כואב?', 'מורחות לפני משחת הרדמה.'),
       ('מה זה מזותרפיה?', 'החדרה של חומרים פעילים לעומק העור. אצלנו היא נעשית בעט Dermapen, והחומר הוא האקסוזומים של Dermalogica.'),
       ('מתי עושים אקסוזומים?', 'בעיקר בחורף. יש גם סדרת אקסוזומים לחורף.'),
       ('מה זה אקסוזומים? זה תאי גזע?', 'אקסוזומים הם שליחים זעירים שמעבירים חומרים פעילים בין תאים. של Dermalogica הם טבעוניים, ממקור פרוביוטי, ולא תאי גזע.'),
       ('אפשר לטפל רק בצוואר או בידיים?', 'כן. אפשר לטפל בכל אזור לבד, או לשלב עם הפנים.'),
       ('מה ההבדל בין דרמה פן למיקרונידלינג?', 'מיקרונידלינג זו השיטה. דרמה פן זה שם החברה שפיתחה את העט.'),
       ('כמה טיפולים צריך?', 'בין 3 ל-6 טיפולים, תלוי בסדרה ובעור.')],
  rel=['pdrn', 'rf', 'glow'])

# ---------------------------------------------------------------- 8
P['rf'] = dict(file='rf-radio-frequency.html', name='RF · Divine PRO', img='rf.webp', pos='70% 40%',
  title='טיפול RF לפנים | Divine PRO דיווין פרו | מיצוק וצלקות אקנה | דיאנה רום, עדי',
  desc='טיפול RF גלי רדיו במכשיר Divine PRO של Pollogen: מיצוק פנים, צוואר ומחשוף, הפעלת שרירי הפנים, חידוש פני העור וטיפול בצלקות אקנה. בעדי שבעמק יזרעאל.',
  h1=L('RF') + ' גלי רדיו', h1b='ב-' + L('Divine PRO'), sub='דיווין פרו · מיצוק · הפעלת שרירים · חידוש פני העור · צלקות אקנה',
  lead='גלי רדיו מחממים את השכבה העמוקה של העור ומעודדים אותו לייצר קולגן ואלסטין. אצלנו זה נעשה במכשיר ' + L('Divine PRO') + ', שעובד על שלוש שכבות בטיפול אחד.',
  cta='לשאול בוואטסאפ על RF',
  facts=[('המכשיר', L('Divine PRO')), ('מה', 'מיצוק ומרקם'), ('וגם', 'צלקות אקנה שקועות'), ('כמה מפגשים', '3–4, לפי הסדרה')],
  about=('טיפול RF לפנים', 'חום עמוק, עור מוצק',
    ['RF (Radio Frequency) הוא חום. גלי רדיו מחממים את השכבה העמוקה של העור, הדרמיס, בזמן שפני העור נשארים בטמפרטורה נעימה. העור מגיב לחום בייצור של קולגן ואלסטין, החלבונים שאחראים על המוצקות והגמישות.',
     'אנחנו עובדות עם ' + L('Divine PRO') + ' של חברת Pollogen הישראלית, שמשלב כמה טכנולוגיות בפלטפורמה אחת. TriPollar RF מחמם את השכבה העמוקה. DMA מפעיל את שרירי הפנים בזרם עדין, כמו אימון קטן לשרירים שמחזיקים את העור. וטכנולוגיה פרקציונלית עובדת על פני העור ומשפרת מרקם וקמטוטים. בכל טיפול בוחרות את השילוב שהעור צריך.',
     'יש לנו שתי סדרות. סדרת המיצוק, לפנים, לצוואר ולמחשוף. וסדרה לצלקות אקנה שקועות, שמשלבת RF עם פילינג ומעודדת את העור לבנות רקמה חדשה ובריאה במקום השקעים. קולגן נבנה לאט, ולכן את התוצאה רואים בהדרגה, לאורך השבועות והחודשים שאחרי הסדרה.'],
    ['טיפול RF לפנים', 'גלי רדיו טיפול פנים', 'דיווין פרו', 'Divine PRO', 'מיצוק פנים', 'מיצוק צוואר ומחשוף', 'צלקות אקנה', 'Skin Longevity']),
  who_e='למי זה מתאים', who_h='שלוש שכבות, טיפול אחד',
  who=[('מיצוק', 'עור שאיבד מהמוצקות ומהגמישות שלו, בפנים, בצוואר ובמחשוף.', 'TriPollar RF + DMA'), ('מרקם וקמטוטים', 'חידוש פני העור, לעור חלק וקורן יותר.', 'טכנולוגיה פרקציונלית'), ('צלקות אקנה שקועות', 'השקעים שנשארו אחרי שהאקנה נרגע.', 'RF בשילוב פילינג')],
  flow=[('שיחה ובדיקה', 'איזו סדרה מתאימה, ואילו טכנולוגיות נכנסות לטיפול.'), ('ניקוי והכנה', 'ניקוי, ובחלק מהמפגשים פילינג.'), (L('Divine PRO'), 'אחרי משחת הרדמה: גלי רדיו והפעלת שרירים, לפעמים יחד.'), ('מעקב', 'בודקות את ההתקדמות לאורך הסדרה.')],
  many_h='סדרה, ולא טיפול אחד', many_big='3–4', many_p='סדרה של 3 עד 4 טיפולים, תלוי בסדרה ובעור. את המספר המדויק ואת המרווחים קובעות יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=None,
  faq=[('זה כואב?', 'מורחות לפני משחת הרדמה, ובודקות איתך שהכול בסדר לאורך כל הטיפול.'),
       ('מה זה Divine PRO?', 'מכשיר של חברת Pollogen הישראלית, שמשלב גלי רדיו (TriPollar RF), הפעלת שרירי הפנים (DMA) וחידוש פרקציונלי של פני העור.'),
       ('אפשר לטפל גם בצוואר ובמחשוף?', 'כן. העור שם דק, ומגיב יפה לחום.'),
       ('RF עוזר לצלקות אקנה?', 'בצלקות שקועות כן, בשילוב פילינג. הטיפול מעודד את העור לבנות קולגן חדש ולמלא את השקעים בהדרגה. לא מבטיחות היעלמות מלאה.'),
       ('יש ימי החלמה?', 'בדרך כלל לא. אפשר לחזור לשגרה באותו יום.'),
       ('מה ההבדל מ-Geneo+?', 'Geneo+ עובד על פני העור: זוהר, לחות ומרקם. RF ב-Divine PRO מוסיף מיצוק מבפנים, עם גלי רדיו והפעלת שרירים.'),
       ('כמה טיפולים צריך?', 'בין 3 ל-6 טיפולים, תלוי בסדרה ובעור.')],
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2='Divine PRO, מקרוב', p='ככה נראה טיפול RF במכשיר ' + L('Divine PRO') + '.', items=[('Divine PRO', 'https://www.instagram.com/reel/DJ8fRXwodJJ/')]),
  rel=['dermapen', 'glow', 'acne'])

# ---------------------------------------------------------------- 9
P['geneo'] = dict(file='geneo-oxygen-facial.html', name='Geneo+', img='geneo.webp', pos='45% 40%',
  title="טיפול ג'נאו Geneo+ | טיפול חמצן לפנים OxyGeneo | דיאנה רום, עדי",
  desc="טיפול ג'נאו (Geneo+) של Pollogen: טכנולוגיית OxyGeneo שמחמצנת את העור מבפנים, מקלפת ומחדירה חומרים פעילים מקפסולות OxyPod. זוהר, גם לפני אירוע. בעדי שבעמק יזרעאל.",
  h1=L('Geneo+'), h1b='חמצן, קילוף והזנה', sub="ג'נאו · טכנולוגיית OxyGeneo · שלושה שלבים בטיפול אחד",
  lead=L('Geneo+') + ' משלב שלושה טיפולים באחד: קילוף עדין, חמצון של העור מבפנים, והחדרה של חומרים פעילים, בהתאמה אישית לעור שלך.',
  cta='לשאול בוואטסאפ על Geneo+',
  facts=[('1', 'קילוף'), ('2', 'חמצון מבפנים'), ('3', 'הזנה'), ('התוצאה', 'שיפור מראה הזוהר והחיוניות של העור')],
  about=("טיפול ג'נאו", 'העור נושם מבפנים',
    [L('Geneo+') + " (בעברית: ג'נאו) הוא טיפול של חברת Pollogen הישראלית. הטכנולוגיה שלו, " + L('OxyGeneo') + ", נוצרה בהשראת המעיינות החמים, שידועים בכוח הריפוי שלהם בזכות ריכוז גבוה של פחמן דו-חמצני. במקום להזרים חמצן מבחוץ, היא מגייסת תהליך פיזיולוגי טבעי.",
     'כך זה עובד: ג\'ל פריימר מגיב על פני העור עם קפסולה ייעודית (' + L('OxyPod') + ') ויוצר בועות של פחמן דו-חמצני. לפי Pollogen, הגוף מגיב בהגברת זרימת הדם לאזור, ומשחרר חמצן אל העור מבפנים. זה נקרא אפקט בוהר. התוצאה: עור מחומצן, רענן וקורן, עם שיפור בזרימת הדם ובתהליכים המטבוליים הטבעיים שלו.',
     'במקביל ראש הטיפול מקלף את פני העור בעדינות, והחומרים הפעילים שבקפסולה נכנסים לעור. החומרים שמורים בקפסולה במצב יבש, ומופעלים רק כשהם פוגשים את הג\'ל. בסוף מגיע סרום משלים, שממשיך ומעמיק את התוצאה. הטיפול מתאים לכל סוגי העור, והתוצאה נראית מיד ונבנית גם לאורך זמן.'],
    ["טיפול ג'נאו", "ג'נאו", 'Geneo', 'OxyGeneo', 'טיפול חמצן לפנים', 'טיפול פנים לפני אירוע', 'Skin Longevity']),
  who_e='הקפסולות', who_h='קפסולה לכל עור',
  who=[('מיצוק', 'קפסולות עם חומרים שתומכים בייצור קולגן ואלסטין, לעור שמאבד גמישות.', ''),
       ('חידוש ואיזון', 'קפסולות עם חומצות עדינות לחידוש פני העור, וגם לעור שמן ונוטה לאקנה.', ''),
       ('הגנה וזוהר', 'קפסולות עם נוגדי חמצון, לחיזוק מחסום העור ולעור עייף שצריך זוהר.', '')],
  flow=[('שיחה ובדיקה', 'בוחרות את הקפסולה שמתאימה לעור שלך.'), ('ניקוי והכנה', 'ניקוי, ומריחת ג\'ל הפריימר.'), ('Geneo+', 'הראש עובר על הפנים: מקלף, מחמצן ומחדיר, הכול יחד. מרגישים בעבוע קל.'), ('סרום משלים', 'סרום שמעמיק את התוצאה. יוצאות עם זוהר.')],
  many_h='טיפול אחד או סדרה', many_big='3–4', many_p='טיפול אחד כבר נותן זוהר. כסדרה: בין 3 ל-6 טיפולים, תלוי בסדרה. את המספר ואת המרווחים קובעות יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=None,
  faq=[('מה זה טיפול ג\'נאו?', 'טיפול פנים של Pollogen שמשלב שלושה דברים: קילוף עדין, חמצון של העור מבפנים, והחדרת חומרים פעילים מקפסולה שמותאמת לעור.'),
       ('איך העור מקבל חמצן?', 'ג\'ל הפריימר מגיב עם הקפסולה ויוצר בועות של פחמן דו-חמצני. לפי Pollogen, הגוף מגיב בהגברת זרימת הדם, ומשחרר חמצן לעור מבפנים (אפקט בוהר).'),
       ('זה כואב?', 'לא, בכלל לא. מרגישים רק בעבוע קל על העור.'),
       ('אפשר לפני אירוע?', 'כן. הטיפול משפר את מראה הזוהר והחיוניות של העור, ולכן אפשר לעשות אותו גם לפני אירוע. כדאי לתאם איתנו את התזמון מראש.'),
       ('מה ההבדל מ-RF?', 'Geneo+ עובד על פני העור: זוהר, לחות ומרקם. RF ב-Divine PRO עובד בעומק, עם גלי רדיו למיצוק.'),
       ('כמה טיפולים צריך?', 'בין 3 ל-6 טיפולים, תלוי בסדרה ובעור.')],
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2=L('Geneo+') + ', מקרוב', p='ככה נראה טיפול ג\'נאו, מהבעבוע ועד הזוהר.', items=[('טיפול ג\'נאו', 'https://www.instagram.com/reel/DJYbg7ItMKM/'), ('עוד על Geneo+', 'https://www.instagram.com/reel/DTw4CCkDXwv/')]),
  rel=['rf', 'bride', 'peeling'])

# ---------------------------------------------------------------- 10

# ---------------------------------------------------------------- 11
P['peeling'] = dict(file='chemical-peel.html', name='פילינג והבהרה', img='peeling.webp', pos='35% 50%',
  title='פילינג לפנים | Pro Power Peel של Dermalogica | סדרות פילינג חורף | דיאנה רום, עדי',
  desc='סדרות פילינג חורף עם Pro Power Peel של Dermalogica: פילינג כימי מקצועי בחומצות גליקולית, סליצילית ומנדלית, להבהרת כתמים, לחידוש העור ולעור נוטה לאקנה. בעדי שבעמק יזרעאל.',
  h1='פילינג', h1b='חלון הזמן של החורף', sub=L('Pro Power Peel') + ' של ' + L('Dermalogica') + ' · הבהרת כתמים · חידוש העור · הבזקי אור',
  lead='בשבילנו החורף הוא חלון זמן: כשהשמש פחות חזקה והעור פחות חשוף, זה בדיוק הרגע לעבוד לעומק, להסיר שכבות עייפות ולאפשר לעור להתחיל מחדש.',
  cta='לשאול בוואטסאפ על פילינג',
  facts=[('מתי', 'בחורף'), ('המותג', L('Dermalogica PRO')), ('מה', 'כתמים, מרקם ואקנה'), ('כמה מפגשים', '3–4, לפי הסדרה')],
  about=('פילינג לפנים', 'פילינג כימי מקצועי, בהתאמה אישית',
    ['פילינג כימי מסיר בצורה מבוקרת את השכבה העליונה של העור, זו שעייפה, יבשה ומחזיקה את הכתמים. העור שמתחת חלק, בהיר ואחיד יותר, וקולט טוב יותר את מה שבא אחריו.',
     'אנחנו עובדות עם ' + L('Pro Power Peel') + ' של ' + L('Dermalogica') + ', מערכת פילינג מקצועית שנמכרת רק לקליניקות. היא בנויה משלבים: ' + L('One-Step Prep') + ' מנקה את העור משומנים ומכין אותו לחומצות. אחריו בוחרות את הפילינג לפי העור: ' + L('Advanced Renewal Peel') + ', עם 30% חומצה גליקולית, לחידוש העור, לקמטוטים ולמרקם. ' + L('PowerClear Peel') + ', עם חומצה סליצילית, 10% חומצה מנדלית וחומצה מאלית, לעור שנוטה לפצעונים ולכתמים שנשארים אחריהם. בסוף, תמיסה מנטרלת שמחזירה את העור לאיזון.',
     'אפשר לשלב כמה פילינגים בטיפול אחד, ולכתמים להוסיף הבזקי אור. סדרות החורף שלנו משתנות מעונה לעונה, ושווה לשאול מה יש השנה.'],
    ['פילינג לפנים', 'פילינג כימי', 'פילינג דרמלוג\'יקה', 'Pro Power Peel', 'פילינג לפנים קוסמטיקאית', 'הבהרת כתמים בפנים', 'כתמי גיל', 'פילינג לאקנה']),
  who_e='למי זה מתאים', who_h='פילינג לכל עור',
  who=[('חידוש ואנטי אייג\'ינג', 'קמטוטים, מרקם לא אחיד ועור עייף.', 'Advanced Renewal Peel'), ('פצעונים וכתמים אחריהם', 'עור שמן, נוטה לאקנה, וכתמים שהפצעים השאירו.', 'PowerClear Peel'), ('כתמי שמש והבהרה', 'כתמים וגוון לא אחיד. פילינג בשילוב הבזקי אור.', 'הבזקי אור')],
  flow=[('שיחה ובדיקה', 'בוחרות את הפילינג ואת העוצמה לפי העור.'), ('One-Step Prep', 'ניקוי והכנה של העור לחומצות.'), ('הפילינג', 'החומצה או השילוב שמתאים לעור, ובמפגשים המתאימים הבזקי אור.'), ('ניטרול והרגעה', 'תמיסה מנטרלת, לחות והגנה.')],
  many_h='סדרה, ולא טיפול אחד', many_big='3–4', many_p='סדרה של 3 עד 4 טיפולים, תלוי בסדרה ובעור. את המספר המדויק ואת המרווחים קובעות יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=dict(eyebrow='למה בחורף?', h2='כי יש עונה לכל דבר.', p='אחרי פילינג השכבה העליונה דקה יותר, והעור רגיש לשמש. בחורף השמש חלשה, ולכן זה הזמן הנכון לסדרה. סדרות החורף משתנות מעונה לעונה, ובקיץ יש טיפולים עדינים שמתאימים גם לו.'),
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2='פילינג חורף, מקרוב', p='הפילינגים המקצועיים של ' + L('Dermalogica') + ', ומה הם עושים לעור.', items=[('פילינג חורף', 'https://www.instagram.com/reel/DUNMT6ljaZ7/')]),
  faq=[('מה זה פילינג כימי?', 'חומצות שמסירות בצורה מבוקרת את השכבה העליונה של העור, ומעודדות אותו להתחדש. העור שמתחת חלק ובהיר יותר.'),
       ('איזה פילינג מתאים לי?', 'זה תלוי בעור. לחידוש ולקמטוטים חומצה גליקולית, לעור נוטה לאקנה חומצה סליצילית ומנדלית, ולכתמים פילינג בשילוב הבזקי אור. בוחרות יחד, אחרי שבודקות את העור.'),
       ('אפשר פילינג בקיץ?', 'פילינג עמוק עדיף בחורף. בקיץ עושות טיפולים עדינים יותר.'),
       ('הכתמים יורדים לגמרי?', 'חלקם מתבהרים מאוד וחלקם לגמרי. כתמים הורמונליים נוטים לחזור. לא נבטיח מה שאי אפשר.'),
       ('כמה מפגשים?', 'בין 3 ל-6 טיפולים, תלוי בסדרה ובעור.')],
  rel=['aging', 'geneo', 'acne'])

# ---------------------------------------------------------------- 12

# ---------------------------------------------------------------- 13
P['bride'] = dict(file='bridal-glow-casmara.html', name='טיפול יופי וזוהר', img='casmara.webp', pos='50% 50%',
  title='טיפול יופי וזוהר לפנים | מסכת זהב של CASMARA | דיאנה רום, עדי',
  desc='טיפול יופי לפנים: טיפול הזוהר של CASMARA הספרדית עם מסכת זהב 24 קראט. זוהר ומיצוק, לכלות ולפני אירוע. בעדי שבעמק יזרעאל.',
  h1='טיפול יופי', h1b='זוהר עם מסכת זהב', sub='טיפול הזוהר של ' + L('CASMARA') + ' · מסכת זהב 24 קראט · גם לכלות ולאירועים',
  lead='טיפול יופי של ' + L('CASMARA') + ' הספרדית: חומרים שמשפרים את מראה הזוהר והמוצקות של העור, ומסכת זהב 24 קראט. יוצאות עם עור רענן ונוצץ.',
  cta='לשאול בוואטסאפ על טיפול הזוהר',
  facts=[('מה', 'שיפור מראה הזוהר והמוצקות'), ('המעבדה', 'CASMARA, ספרד'), ('המסכה', 'זהב 24 קראט'), ('מתי', 'תמיד, וגם לפני אירוע')],
  about=('טיפול יופי לפנים', 'שעה של זוהר',
    ['טיפול הזוהר של ' + L('CASMARA') + ' הוא טיפול יופי, שנבנה כדי שהעור ייראה ויורגש במיטבו. הוא משלב אמפולה מרוכזת שמשפרת את מראה הזוהר והמוצקות של העור, עם מסכת אצות שמתקשה על הפנים, מתאימה את עצמה לכל קו, ויורדת בחתיכה אחת.',
     'במסכה יש אבקת זהב 24 קראט, מינרלים ותמצית אצות. התוצאה: עור רענן, אחיד ומלא ברק, בלי אדמומיות ובלי ימי החלמה, וגם בסיס מצוין לאיפור.',
     'אפשר להגיע אליו סתם כך, כי מתחשק. והוא גם הטיפול שכלות בוחרות לפני החתונה, ושנשים בוחרות לפני אירוע: בת מצווה, יום הולדת, או ערב שרוצים להגיע אליו נוצצות.'],
    ['טיפול יופי לפנים', 'טיפול פנים מפנק', 'מסכת זהב לפנים', 'טיפול פנים לכלה', 'טיפול פנים לפני אירוע', 'CASMARA']),
  who_e='למי זה מתאים', who_h='לכל אחת, ולכל סיבה',
  who=[('סתם כי מתחשק', 'שעה של טיפוח, ועור שיוצא זוהר.', ''), ('כלות', 'זוהר ומיצוק לפני החתונה, ובסיס מושלם לאיפור.', ''), ('לפני אירוע', 'בת מצווה, יום הולדת, או ערב חשוב.', '')],
  flow=[('שיחה', 'מה העור צריך היום.'), ('ניקוי והכנה', 'ניקוי, ואמפולה מרוכזת.'), ('מסכת הזהב', 'מסכה שמתקשה על הפנים ויורדת בחתיכה אחת.'), ('סיום', 'לחות וזוהר. אפשר להתאפר.')],
  many_h='כל כמה זמן', many_big='אישי', many_p='לפי הצורך. הזוהר נראה כבר אחרי טיפול אחד, ואפשר להגיע מתי שרוצים. לפני אירוע, את התזמון קובעות יחד בטיפול הראשון.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=dict(eyebrow='לכלות', h2='לפני החתונה', p='כלות שרוצות להגיע עם עור מוכן באמת מתחילות סדרה כמה חודשים לפני, ומסיימות בטיפול הזוהר כמה ימים לפני החתונה. את התזמון המדויק בונות יחד איתך.'),
  faq=[('מה זה טיפול הזוהר של CASMARA?', 'טיפול יופי עם אמפולה מרוכזת ומסכת אצות עם אבקת זהב 24 קראט. משפר את מראה הזוהר והמוצקות של העור.'),
       ('צריך סיבה מיוחדת?', 'לא. זה טיפול יופי, ואפשר להגיע אליו מתי שרוצים.'),
       ('כמה זמן לפני אירוע?', 'לפי האירוע ולפי העור. כדאי לתאם איתנו מראש.'),
       ('אפשר לשלב עם הלחמת ריסים?', 'כן. לירי מלחימה ריסים אצלנו באותה קליניקה. כדאי לתאם את שניהם לאותו שבוע.'),
       ('יש אדמומיות אחרי?', 'לא. יוצאות עם זוהר, ואפשר להתאפר.')],
  rel=['lashes', 'geneo', 'peeling'])

# ---------------------------------------------------------------- 14
P['lashes'] = dict(file='eyelash-extensions.html', name='הלחמת ריסים', img='tile3r-duo.webp',
  title='הלחמת ריסים בעמק יזרעאל | ליד עפולה ונוף הגליל | דיאנה רום, עדי',
  desc='הלחמת ריסים אצל לירי, הדור השלישי בדיאנה רום: מראה טבעי או נפח מלא. בעדי שבעמק יזרעאל, ליד עפולה, טבעון ונוף הגליל.',
  h1='הלחמת ריסים', h1b='אצל לירי', sub='הדור השלישי · מאוגוסט 2026',
  lead='לירי, הבת של מיכל, מלחימה ריסים אצלנו מאוגוסט 2026. ריס אחרי ריס, על הריס הטבעי שלך.',
  cta='לשאול בוואטסאפ על ריסים',
  facts=[('מי', 'לירי'), ('מאז', 'אוגוסט 2026'), ('המראה', 'טבעי או נפח'), ('מילוי', 'כל 3 שבועות')],
  about=('הלחמת ריסים', 'להתעורר עם ריסים',
    ['בהלחמת ריסים מצמידים לכל ריס טבעי ריס נוסף, אחד-אחד. התוצאה נראית כמו מסקרה טובה, רק שהיא לא נמרחת, לא מתקלפת ולא צריך להוריד אותה בערב.',
     'אפשר מראה קלאסי, ריס על ריס, שנראה טבעי ועדין. ואפשר נפח, שנותן מראה מלא ומודגש יותר. בשיחה הקצרה לפני בוחרות יחד מה מתאים לעיניים שלך ולשגרה שלך.',
     'הריסים הטבעיים מתחלפים כל הזמן, ואיתם נושרות גם התוספות. ההלחמה מחזיקה כמה שבועות, אבל כדי שהריסים ייראו מלאים מגיעים למילוי כל שלושה שבועות.'],
    ['הלחמת ריסים', 'הלחמת ריסים טבעית', 'הלחמת ריסים עפולה', 'הלחמת ריסים נוף הגליל']),
  who_e='שני סגנונות', who_h='מראה טבעי, או מלא ומודגש',
  who=[('קלאסי', 'ריס על ריס. נראה כמו הריסים שלך, ביום טוב במיוחד.', ''), ('נפח', 'כמה ריסים דקים על כל ריס. מראה מלא ומודגש.', ''), ('מילוי', 'השלמה של מה שנשר, כל שלושה שבועות.', '')],
  flow=[('שיחה', 'בוחרות סגנון, אורך ועובי.'), ('הכנה', 'ניקוי הריסים, ומדבקה עדינה על הריסים התחתונים.'), ('הלחמה', 'ריס אחרי ריס. עיניים עצומות, ואפשר גם לנמנם.'), ('סיום', 'סירוק, והסבר איך שומרים.')],
  many_h='כל כמה זמן', many_big='3 שבועות', many_p='ההלחמה מחזיקה כמה שבועות, אבל כדי שהריסים ייראו מלאים, מגיעים למילוי כל שלושה שבועות.',
  after=['ההנחיות לאחרי הטיפול ניתנות באופן אישי, עם ליווי צמוד'],
  special=dict(eyebrow='מי זאת לירי', h2='הדור השלישי.', p='דיאנה, מיכל ולירי: שלושה דורות באותה קליניקה. ' + T('כמה מילים של לירי על עצמה, לאישור.')),
  faq=[('כמה זמן זה מחזיק?', 'בעיקרון ההלחמה מחזיקה כמה שבועות, והריסים נושרים יחד עם הריסים הטבעיים. כדי שייראו מלאים, מגיעים למילוי כל שלושה שבועות.'),
       ('זה פוגע בריסים הטבעיים?', 'לא. ההלחמה לא פוגעת בריסים הטבעיים בכלל. כל ריס מוצמד לריס טבעי אחד, במשקל שמתאים לו.'),
       ('כמה זמן לוקח הטיפול?', 'סט ראשון מלא לוקח בין שעה וחצי לשעתיים וחצי, תלוי בכמות הריסים שלך. מילוי לוקח בין שעה לשעה וחצי. את המילוי חובה לחדש כל שלושה שבועות. אחרי יותר זמן כבר עושים סט חדש: יש יותר ריסים למלא, ולכן משתנים גם זמן העבודה וגם כמות החומר.'),
       ('אפשר עם עדשות מגע?', 'כן. החומר לא נכנס לעין, אז עדשות מגע לא אמורות להפריע.')],
  rel=['bride', 'shr', 'geneo'])

P['dermapen'].update(
  h1='דרמה פן ואקסוזומים', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">של <bdi dir="ltr">Dermalogica</bdi></span>',
  sub='<span style="display:inline-block">הדור החדש של טיפולי התחדשות העור</span><br><span style="display:inline-block">מזותרפיה</span> <span aria-hidden="true">|</span> <span style="display:inline-block">מיקרונידלינג</span> <span aria-hidden="true">|</span> <span style="display:inline-block">פנים, צוואר, מחשוף וכפות הידיים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='אחד הדברים המרתקים בעור שלנו הוא היכולת שלו לתקן ולחדש את עצמו.',
  lead_more=['היכולת הזאת עומדת בבסיס אחד הטיפולים המשמעותיים בעולם הקוסמטיקה המקצועית: מיקרונידלינג באמצעות דרמה פן.',
             'ההתפתחויות בחקר התקשורת הבין-תאית מאפשרות לנו היום לשלב בטיפול גם אקסוזומים, ולחבר בין טכנולוגיה המעודדת את מנגנוני התיקון הטבעיים של העור לבין פורמולות מתקדמות המיועדות לתמוך בתהליכי ההתחדשות וההתאוששות שלו.',
             'בקליניקה אנחנו משלבות את טכנולוגיית ' + L('Dermapen') + ' עם ' + L('Exo Booster') + ' של ' + L('Dermalogica') + '.'],
  kwline=['עידוד ייצור קולגן ואלסטין', 'תמיכה בהתחדשות התאית', 'שיפור מרקם העור', 'מיצוק וגמישות', 'שיפור מראה קמטוטים וצלקות', 'זוהר'],
  facts=[('הטכנולוגיה', 'מזותרפיה בעט ' + L('Dermapen')), ('הפורמולה', 'אקסוזומים של ' + L('Dermalogica')), ('אזורי הטיפול', 'פנים, צוואר, מחשוף וכפות הידיים'), ('סדרת טיפולים', '3–4 מפגשים, בהתאמה אישית')],
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2='אקסוזומים, מקרוב', p='מה הם אקסוזומים, מה הקשר שלהם להתחדשות העור ואיך אנחנו משלבות אותם בטיפולי הדרמה פן שלנו?', items=[('אקסוזומים', 'https://www.instagram.com/reel/DVIap62DJhe/')]),
  about=('מזותרפיה ומיקרונידלינג', 'היכולת המופלאה של העור להתחדש',
    ['כדי להבין את הטיפול בדרמה פן, כדאי להכיר את אחד המנגנונים המעניינים בגוף שלנו: מנגנון התיקון הטבעי של העור.',
     L('Dermapen') + ' הוא עט מיקרונידלינג מקצועי, שבאמצעות מחטים זעירות יוצר אלפי מיקרו-תעלות בעור באופן מבוקר.',
     'הגירוי מעורר תגובה טבעית של העור, הכוללת תהליכי תיקון רקמות ועידוד ייצור קולגן ואלסטין, שני חלבונים שיש להם תפקיד משמעותי במבנה העור, בגמישותו ובמוצקות שלו.',
     'באמצעות התאמת עומק המחטים לאזור המטופל ולמצב העור, ניתן לעבוד על מגוון רחב של מטרות טיפוליות: שיפור מרקם העור, קמטוטים, צלקות אקנה, כתמים ומראה עור שאיבד מחיוניותו.',
     '<b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:10px">אקסוזומים: השפה שבה התאים מתקשרים</b>',
     'בתוך הגוף שלנו מתקיימת כל הזמן תקשורת בין תאים. אחד האמצעים שבהם תאים מעבירים מידע זה לזה הוא אקסוזומים, שלפוחיות מיקרוסקופיות הנושאות מולקולות וחומרים המעורבים בתהליכים ביולוגיים שונים.',
     'המחקר סביב אקסוזומים פותח אפשרויות מעניינות בעולם האסתטיקה, הקוסמטיקה המשקמת ובריאות העור לאורך זמן.',
     'בקליניקה בחרנו לעבוד עם ' + L('Exo Booster') + ' של ' + L('Dermalogica') + ', פורמולה מקצועית המבוססת על אקסוזומים טבעוניים ממקור חיידקי פרוביוטי מסוג ' + L('Lactobacillus') + '.',
     'הפורמולה פותחה במיוחד לשילוב עם טיפולים אסתטיים מתקדמים, ובהם מיקרונידלינג, במטרה לתמוך בהתחדשות העור, בהתאוששות שלו ובשיפור המרקם, הגמישות והזוהר.',
     'החיבור בין דרמה פן לאקסוזומים משתלב בתפיסת ה-' + L('Skin Longevity') + ' שאנחנו מאמצות בקליניקה: טיפוח המבוסס על הבנת התהליכים המתרחשים בעור והשקעה בבריאותו לאורך השנים.'],
    ['דרמה פן לפנים', 'דרמה פן אקסוזומים', 'טיפול אקסוזומים לפנים', 'טיפול אקסוזומים דרמלוג\'יקה', 'מזותרפיה לפנים', 'מיקרונידלינג', 'טיפול מיצוק צוואר', 'טיפול לידיים', 'Skin Longevity']),
  about_split=2,
  who_e='אזורי הטיפול', who_h='גם לצוואר, למחשוף ולידיים מגיעה אותה תשומת לב',
  who_p=['במהלך השנים למדנו עד כמה חשוב להתייחס לעור כמכלול. הפנים מקבלות בדרך כלל את מרבית תשומת הלב שלנו, בעוד שהצוואר, המחשוף וכפות הידיים חשופים גם הם לשמש ולשינויים שמתרחשים עם הגיל.',
         'טיפולי דרמה פן ומיקרונידלינג מאפשרים לנו להתאים את העבודה לכל אחד מהאזורים האלה.'],
  who=[('דרמה פן לפנים', 'שיפור מרקם העור, טשטוש מראה קמטוטים וצלקות אקנה, טיפול במראה כתמים, שיפור הגמישות והחזרת חיוניות וזוהר.', ''),
       ('מיצוק הצוואר והמחשוף', 'העור באזורים האלה עדין ונוטה להראות שינויים במרקם ובמוצקות לאורך השנים. הטיפול מתמקד בשיפור איכות העור, הגמישות ומראה המיצוק.', ''),
       ("אנטי אייג'ינג לכפות הידיים", 'כפות הידיים מספרות לא מעט על השנים שעברו עלינו. החשיפה המצטברת לשמש והשינויים במבנה העור באים לידי ביטוי גם בהן. הטיפול מתמקד בשיפור המרקם, במראה אחיד יותר של גוון העור ובהפחתת מראה סימני הגיל.', '')],
  how_h='מהאבחון ועד להתאוששות העור',
  how_intro='הניסיון שלנו מאפשר לנו להתאים את הטכנולוגיה, עומק העבודה והרכיבים הפעילים למצב העור, לרגישותו ולאזור שבו אנחנו מטפלות.',
  flow=[('שיחה ואבחון העור', 'נכיר את העור שלך, נבחן את מצבו, את ההיסטוריה הטיפולית ואת שגרת הטיפוח שלך. בהתאם לכך נבחר את אזורי הטיפול ואת עומק העבודה המתאים.'),
        ('ניקוי והכנת העור', 'הכנה יסודית של אזור הטיפול, הכוללת ניקוי, חיטוי ובמידת הצורך שימוש בתכשיר אלחוש מתאים.'),
        ('דרמה פן ואקסוזומים של ' + L('Dermalogica'), 'עבודה עם עט המיקרונידלינג באמצעות מחסנית מחטים סטרילית וחד-פעמית, בשילוב ' + L('Exo Booster') + ' של ' + L('Dermalogica') + ', בהתאם לפרוטוקול המקצועי ולהתאמת הטיפול לעור.'),
        ('הרגעה והתאוששות', 'את הטיפול אנחנו מסיימות בשלב המוקדש להרגעת העור, להענקת לחות ולתמיכה במחסום העור ובתהליכי ההתאוששות שלו.')],
  many_h='לתת לעור את הזמן שהוא צריך', many_big='3–4',
  many_p='ייצור קולגן, התחדשות ושינויים במרקם העור הם תהליכים המתרחשים בהדרגה.<br>סדרת טיפולי דרמה פן ואקסוזומים כוללת בדרך כלל שלושה עד ארבעה מפגשים, בהתאם למצב העור, למטרות הטיפול ולתגובה שלו לאורך הדרך.<br>את מספר הטיפולים ואת המרווחים ביניהם נקבע באופן אישי, ובהמשך נבחן את הצורך בטיפולי תחזוקה ובשגרת טיפוח משלימה.',
  after_h='חלק חשוב מהטיפול מתרחש דווקא בבית',
  after_p='בימים שלאחר טיפול מיקרונידלינג העור עובר תהליכי התאוששות והתחדשות, ולכן יש חשיבות רבה לאופן שבו מטפלים בו בתקופה הזאת.<br>אדמומיות, רגישות ותחושת יובש עשויות להופיע לאחר הטיפול.<br>אנחנו מלוות אותך גם בשלב הזה, עם הנחיות אישיות לשגרת הטיפוח, להגנה מהשמש ולשימוש בתכשירים משלימים המתאימים לעור בתקופת ההתאוששות.',
  after=[],
  special=dict(eyebrow='טיפולי אקסוזומים בחורף', h2='החורף הוא זמן מצוין להשקיע באיכות העור',
    p='עונת החורף מאפשרת לנו להתמקד בטיפולי התחדשות, בשיפור מרקם העור ובטיפול בנזקי שמש שהצטברו לאורך השנים, תוך הקפדה על הגנה מהשמש.</p><p>זו גם התקופה שבה אנחנו מרבות לשלב טיפולי מיקרונידלינג ואקסוזומים בקליניקה.</p><p>בכל חורף אנחנו בונות סדרות טיפול עונתיות, מתוך היכרות עם הטכנולוגיות והפורמולות המקצועיות הקיימות ובהתאם לצרכים המשתנים של העור.</p><p>אפשר להתעדכן אצלנו בסדרות האקסוזומים ובטיפולים המוצעים העונה.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה מזותרפיה לפנים?', 'מזותרפיה היא מונח המתאר שיטות טיפול שונות המשלבות החדרה של חומרים לעור. הטיפול שאנחנו מציעות בקליניקה מבוסס על מיקרונידלינג באמצעות עט דרמה פן, בשילוב פורמולות מקצועיות המותאמות לטיפול, והוא שונה ממזותרפיה בהזרקות.'),
       ('מה זה אקסוזומים? האם מדובר בתאי גזע?', 'אקסוזומים הם שלפוחיות מיקרוסקופיות המשתתפות בתקשורת בין תאים. הם שונים מתאי גזע. האקסוזומים של ' + L('Dermalogica') + ' שבהם אנחנו משתמשות בקליניקה הם טבעוניים ומקורם בחיידקים פרוביוטיים מסוג ' + L('Lactobacillus') + '.'),
       ('מה ההבדל בין דרמה פן למיקרונידלינג?', 'מיקרונידלינג הוא שמה של טכנולוגיית הטיפול המבוססת על יצירת מיקרו-תעלות בעור באמצעות מחטים זעירות. ' + L('Dermapen') + ' הוא שם של מותג מכשור מקצועי המבוסס על הטכנולוגיה הזאת.'),
       ('האם טיפול דרמה פן כואב?', 'תחושת הטיפול משתנה בהתאם לרגישות האישית, לאזור המטופל ולעומק העבודה. במידת הצורך נעשה שימוש בתכשיר אלחוש מתאים להפחתת אי הנוחות.'),
       ('מתי מומלץ לעשות טיפול אקסוזומים?', 'אנחנו מעדיפות לבצע את טיפולי האקסוזומים המשולבים במיקרונידלינג בעיקר בחודשי החורף, שבהם קל יותר לצמצם חשיפה לשמש. בכל עונה יש להקפיד על הגנה מתאימה מהשמש.'),
       ('האם אפשר לטפל רק בצוואר, במחשוף או בכפות הידיים?', 'בהחלט. ניתן לבנות טיפול ממוקד לכל אחד מהאזורים, בהתאם למצב העור ולמטרות הטיפול.'),
       ('כמה טיפולי דרמה פן ואקסוזומים צריך?', 'בדרך כלל בין שלושה לשישה טיפולים. מספר המפגשים נקבע לאחר אבחון העור ובהתאם להתקדמות לאורך הסדרה.'),
       ('האם הטיפול מתאים לכל אחת?', 'התאמת הטיפול תלויה במצב העור וברקע הבריאותי. זיהומים ודלקות פעילות בעור, היריון, תרופות מסוימות ונטייה להצטלקות מחייבים בירור מקדים. בטיפול הראשון נבחן את ההתאמה ואת ההתוויות נגד.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='מתחילות בהיכרות עם העור שלך',
  end_p='אחרי יותר משלושה עשורים של עבודה עם העור, אנחנו יודעות כמה משמעות יש לבחירה נכונה של טיפול, לתזמון שלו ולליווי המקצועי לאורך הדרך.<br><br>נשמח לשתף אותך בידע ובניסיון שלנו ולבחון יחד מה מתאים לעור שלך בשלב הזה של החיים.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='אחד הדברים המרתקים בעור שלנו הוא היכולת שלו לתקן ולחדש את עצמו.')

def _bt(x):
    return '<b style="display:block;font-weight:600;font-size:19px;margin-top:10px">' + x + '</b>'

P['rf'].update(
  h1=L('RF') + ' גלי רדיו', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">במכשיר <bdi dir="ltr">Divine PRO</bdi></span>',
  sub='<span style="display:inline-block">מיצוק, התחדשות וחיזוק מבנה העור</span><br><span style="display:inline-block">דיווין פרו</span> <span aria-hidden="true">|</span> <span style="display:inline-block">טיפול ' + L('RF') + ' לפנים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">הפעלת שרירי הפנים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">חידוש פני העור</span> <span aria-hidden="true">|</span> <span style="display:inline-block">צלקות אקנה</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='השינויים שאנחנו רואות במראה הפנים לאורך השנים מתחילים הרבה מתחת לפני העור.',
  lead_more=['ייצור הקולגן והאלסטין משתנה, העור מאבד בהדרגה מהגמישות ומהמוצקות שלו, וגם השרירים והרקמות שמתחתיו עוברים שינויים המשפיעים על קווי המתאר של הפנים.',
             'ההבנה הזאת עומדת בבסיס הבחירה שלנו לעבוד עם ' + L('Divine PRO') + ' של חברת ' + L('Pollogen') + ' הישראלית, מערכת המאפשרת לשלב מספר טכנולוגיות ולהתייחס לעור ולמבנה הפנים בעומקים שונים.'],
  kwline=['עידוד ייצור קולגן ואלסטין', 'מיצוק והידוק העור', 'שיפור קווי המתאר של הפנים', 'חידוש מרקם העור', 'טשטוש קמטוטים וצלקות אקנה'],
  facts=[('המכשיר', L('Divine PRO')), ('מטרות הטיפול', 'מיצוק, גמישות וחידוש מרקם העור'), ('התמחות נוספת', 'טיפול בצלקות אקנה שקועות'), ('סדרת טיפולים', '3–4 מפגשים, בהתאמה אישית')],
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2=L('Divine PRO') + ', מקרוב', p='איך נראה טיפול בגלי רדיו, כיצד משלבים הפעלת שרירים ומה קורה לעור במהלך הטיפול?', items=[('Divine PRO', 'https://www.instagram.com/reel/DJ8fRXwodJJ/')]),
  about=('טיפול ' + L('RF') + ' לפנים', 'מה קורה לעור כשהקולגן מתחיל להשתנות?',
    ['קולגן ואלסטין הם שני חלבונים מרכזיים במבנה העור. הם מעניקים לו תמיכה, גמישות ומוצקות, ומשפיעים במידה רבה על האופן שבו הוא נראה לאורך השנים.',
     'עם הגיל, החשיפה לשמש והשינויים ההורמונליים, כמות הקולגן ואיכות הסיבים שלו משתנות. בהדרגה אנחנו מבחינות ברפיון העור, בקמטוטים ובשינויים בקווי המתאר של הפנים.',
     'טכנולוגיית ' + L('RF') + ', ראשי תיבות של ' + L('Radio Frequency') + ', עושה שימוש באנרגיית גלי רדיו ליצירת חימום מבוקר ברקמות העור.',
     'החימום מעורר תהליכים של ארגון מחדש של סיבי הקולגן ועידוד ייצור קולגן חדש. תהליכים אלה עשויים לתרום לאורך זמן לשיפור מוצקות העור, גמישותו ומרקמו.',
     '<b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:10px">' + L('Divine PRO') + ': להסתכל על העור מעבר לפני השטח</b>',
     'אחד היתרונות של מכשיר דיווין פרו הוא האפשרות לעבוד עם מספר טכנולוגיות באותה מערכת, ולבחור את השילוב הנכון בהתאם למצב העור ולמטרות הטיפול.',
     _bt(L('TriPollar RF') + ' | מיצוק באמצעות גלי רדיו') + 'חימום מבוקר של רקמת העור, במטרה לעודד תהליכי התחדשות קולגן ולשפר את מראה המוצקות והגמישות של העור.',
     _bt(L('DMA') + ' | הפעלת שרירי הפנים') + 'טכנולוגיית ' + L('Dynamic Muscle Activation') + ' עושה שימוש בגירוי חשמלי מבוקר, המעורר כיווץ של השרירים. השילוב שלה עם גלי רדיו מיועד לשיפור מראה המיצוק וקווי המתאר של הפנים.',
     _bt(L('Fractional RF') + ' | חידוש פני העור') + 'טכנולוגיית גלי רדיו פרקציונלית היוצרת מוקדי טיפול זעירים ומבוקרים בעור, במטרה לעודד תהליכי תיקון והתחדשות, לשפר את מרקם העור ולטפל במראה קמטוטים וצלקות אקנה.',
     'האפשרות לשלב בין הטכנולוגיות מאפשרת לנו לבנות תהליך טיפולי שמתייחס למספר היבטים של איכות העור במסגרת סדרה אחת.',
     'זהו גם חלק מתפיסת ה-' + L('Skin Longevity') + ' שלנו: להשקיע במבנה העור, בבריאותו וביכולת הטבעית שלו להתחדש לאורך השנים.'],
    ['טיפול RF לפנים', 'גלי רדיו טיפול פנים', 'דיווין פרו', 'Divine PRO', 'מיצוק פנים', 'מיצוק צוואר ומחשוף', 'צלקות אקנה', 'Skin Longevity']),
  about_split=2,
  who_e='למי הטיפול מתאים?', who_h='כשהעור זקוק לחיזוק, למיצוק ולהתחדשות',
  who=[('מיצוק הפנים, הצוואר והמחשוף', 'כשהעור מתחיל לאבד מהמוצקות ומהגמישות שלו, קווי המתאר של הפנים משתנים ולעיתים מופיע רפיון באזור קו הלסת והצוואר.<br>באמצעות שילוב של ' + L('TriPollar RF') + ' ו-' + L('DMA') + ' אנחנו מתמקדות בשיפור מראה המיצוק, ההידוק וקווי המתאר של הפנים.', ''),
       ('חידוש מרקם העור וטשטוש קמטוטים', 'מרקם עור לא אחיד, נקבוביות מורחבות וקמטוטים הם חלק מהשינויים שיכולים להופיע לאורך השנים.<br>טכנולוגיית ' + L('RF') + ' פרקציונלית מאפשרת להתמקד בחידוש פני העור ובשיפור איכותו ומרקמו.', ''),
       ('טיפול בצלקות אקנה שקועות', 'לפעמים, גם שנים אחרי שהאקנה חלף, העור עדיין נושא את הסימנים של אותה תקופה. צלקות אקנה שקועות נוצרות בעקבות פגיעה במבנה רקמת העור ושינויים בתהליכי תיקון הקולגן.<br>בקליניקה אנחנו מציעות סדרת טיפולים ייעודית לצלקות אקנה, המשלבת טכנולוגיית ' + L('RF') + ' פרקציונלית ופילינג בהתאם לאבחון העור. מטרת הסדרה היא לעודד תהליכי התחדשות וארגון מחדש של הקולגן, לשפר את מרקם העור ולהפחית בהדרגה את נראות הצלקות.', '')],
  how_h='הידע המקצועי שמאחורי הטכנולוגיה',
  how_intro='יותר משלושה עשורים של עבודה עם העור לימדו אותנו שהבחירה במכשיר היא רק חלק מהתהליך. ההתאמה של הטכנולוגיה, עוצמת העבודה ותזמון הטיפולים היא חלק משמעותי מהעשייה המקצועית שלנו.',
  flow=[('שיחה ואבחון העור', 'נכיר את העור שלך, את ההיסטוריה הטיפולית שלו ואת השינויים שאת מבחינה בהם. בהתאם לכך נבחר את סדרת הטיפולים ואת הטכנולוגיות המתאימות.'),
        ('ניקוי והכנת העור', 'ניקוי והכנת אזור הטיפול, ובחלק מהמפגשים שילוב פילינג בהתאם לפרוטוקול ולמצב העור. בטיפולים שבהם נדרש אלחוש, נעשה שימוש בתכשיר מתאים.'),
        ('טיפול במכשיר ' + L('Divine PRO'), 'בהתאם לסדרה שנבחרה, נשלב גלי רדיו, הפעלת שרירי הפנים או טכנולוגיית ' + L('RF') + ' פרקציונלית לחידוש מרקם העור.'),
        ('מעקב והתאמה לאורך הסדרה', 'נבחן את תגובת העור ואת השינויים שמתרחשים בו, ונתאים את המשך התהליך בהתאם להתקדמותו.')],
  many_h='לקולגן יש קצב משלו', many_big='3–4',
  many_p='אחד הדברים החשובים להבנה בטיפולי ' + L('RF') + ' הוא שתהליכי בנייה והתחדשות של קולגן מתרחשים בהדרגה.<br>השינויים במבנה העור עשויים להמשיך להתפתח לאורך השבועות והחודשים שלאחר הטיפולים.<br>סדרת ' + L('Divine PRO') + ' כוללת בדרך כלל שלושה עד ארבעה מפגשים, בהתאם למצב העור, לסוג הטיפול ולמטרות שהגדרנו יחד.<br>את מספר המפגשים, המרווחים ביניהם והצורך בטיפולי תחזוקה נקבע באופן אישי.',
  after_h='לתת לעור את התנאים הנכונים להתחדש',
  after_p='לכל אחת מהטכנולוגיות יש אופי טיפול שונה, ובהתאם לכך גם תהליך ההתאוששות של העור משתנה.<br>לאחר טיפול בגלי רדיו עשויות להופיע תחושת חמימות ואדמומיות זמנית. טיפולי ' + L('RF') + ' פרקציונליים עשויים להיות מלווים גם ברגישות, בנפיחות ובקילוף.<br>אנחנו מלוות אותך לאורך הסדרה עם הנחיות אישיות להתאוששות העור, לשגרת הטיפוח הביתית ולהגנה מהשמש.',
  after=[],
  special=dict(eyebrow='סדרות הטיפול שלנו', h2='שני מסלולים, מטרות טיפוליות שונות',
    p=_bt('סדרת מיצוק ואנטי אייג\'ינג') + 'מתמקדת במיצוק עור הפנים, הצוואר והמחשוף, בשיפור הגמישות, בטשטוש קמטוטים ובשיפור מראה קווי המתאר של הפנים.</p><p>' + _bt('סדרה לטיפול בצלקות אקנה שקועות') + 'מתמקדת בחידוש מרקם העור ובהפחתת נראות השקעים והצלקות שנותרו בעקבות האקנה, תוך שילוב טכנולוגיות ופרוטוקולים המותאמים לסוג הצלקת ולמצב העור.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה טיפול ' + L('RF') + ' בגלי רדיו לפנים?', 'טיפול המבוסס על אנרגיית גלי רדיו היוצרת חימום מבוקר ברקמות העור, במטרה לעודד תהליכי התחדשות קולגן ולשפר את מראה המוצקות, הגמישות ומרקם העור.'),
       ('מה זה ' + L('Divine PRO') + '?', 'דיווין פרו הוא מכשיר אסתטיקה מקצועי של חברת ' + L('Pollogen') + ' הישראלית, המשלב טכנולוגיות של גלי רדיו, הפעלת שרירים וחידוש העור באמצעות ' + L('RF') + ' פרקציונלי.'),
       ('האם גלי רדיו מעודדים ייצור קולגן?', 'החימום המבוקר הנוצר באמצעות אנרגיית ' + L('RF') + ' עשוי לעורר תהליכים של התחדשות וארגון מחדש של הקולגן בעור. השינויים מתפתחים בהדרגה ותלויים בטכנולוגיה, בפרוטוקול ובתגובת העור.'),
       ('האם אפשר לטפל גם בצוואר ובמחשוף?', 'בהחלט. סדרת המיצוק שלנו כוללת אפשרות לטיפול בפנים, בצוואר ובמחשוף, תוך התאמת הטכנולוגיה לאופי העור בכל אזור.'),
       ('האם ' + L('RF') + ' יכול לעזור לצלקות אקנה שקועות?', 'טכנולוגיית ' + L('RF') + ' פרקציונלית נחקרה בהקשר של טיפול בצלקות אקנה שקועות ושיפור מרקם העור. מידת השיפור תלויה בסוג הצלקות, בעומקן ובתגובת העור לאורך הסדרה.'),
       ('האם הטיפול כואב?', 'תחושת הטיפול משתנה בהתאם לטכנולוגיה שבה אנחנו משתמשות, לעוצמת העבודה ולרגישות האישית. בטיפולים הדורשים אלחוש נעשה שימוש בתכשיר מתאים, ואנחנו מקפידות לבדוק את תחושתך לאורך הטיפול.'),
       ('האם יש ימי החלמה?', 'טיפולי מיצוק בגלי רדיו שאינם פולשניים כרוכים בדרך כלל בהתאוששות קצרה. טיפולי ' + L('RF') + ' פרקציונליים עשויים לדרוש מספר ימי התאוששות, בהתאם לעוצמת הטיפול ולתגובת העור.'),
       ('מה ההבדל בין ' + L('Divine PRO') + ' ל-' + L('Geneo+') + '?', 'שני המכשירים משלבים טכנולוגיות מתקדמות מבית ' + L('Pollogen') + ', ולכל אחד מהם יתרונות ומטרות טיפוליות משלו.<br><br>טיפולי ' + L('Geneo+') + ' מתמקדים בחידוש פני העור, בשיפור הלחות, הזוהר ואיכות העור, וכוללים גם אפשרות לעבודה בגלי רדיו למיצוק.<br><br>' + L('Divine PRO') + ' מאפשר להרחיב את העבודה גם להפעלת שרירי הפנים ולטיפולי ' + L('RF') + ' פרקציונליים המיועדים לשיפור מרקם העור ולטיפול במראה צלקות וקמטוטים.'),
       ('כמה טיפולי ' + L('RF') + ' צריך?', 'בדרך כלל שלושה עד ארבעה מפגשים. את מספר הטיפולים נקבע לאחר אבחון העור ובהתאם למטרות הסדרה ולהתקדמות לאורך התהליך.'),
       ('האם הטיפול מתאים לכל אחת?', 'התאמת הטיפול תלויה במצב העור וברקע הבריאותי. היריון, קוצב לב, שתלים אלקטרוניים או מתכתיים באזור הטיפול ומצבים רפואיים מסוימים מחייבים בירור מקדים בהתאם לטכנולוגיה הנבחרת.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='הטכנולוגיה מתקדמת. הניסיון מצטבר.',
  end_p='מאז 1994 אנחנו ממשיכות ללמוד, להתמקצע ולהכיר את ההתפתחויות בעולם הקוסמטיקה והאסתטיקה.<br><br>הידע והניסיון שצברנו מאפשרים לנו לבחור מתוך מגוון הטכנולוגיות הקיימות את הטיפול המתאים לעור שלך ולשלב אותו בתהליך אישי, מתוך מחשבה גם על בריאות העור בשנים הבאות.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='השינויים שאנחנו רואות במראה הפנים לאורך השנים מתחילים הרבה מתחת לפני העור.')

P['geneo'].update(
  h1=L('Geneo+'), h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">טיפול חמצן לפנים</span>',
  sub='<span style="display:inline-block">חידוש העור, לחות וזוהר טבעי</span><br><span style="display:inline-block">ג\'נאו</span> <span aria-hidden="true">|</span> <span style="display:inline-block">טכנולוגיית ' + L('OxyGeneo') + '</span> <span aria-hidden="true">|</span> <span style="display:inline-block">קילוף, חמצון והזנה</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='יש תקופות שבהן העור נראה עייף יותר. המרקם משתנה, הלחות פוחתת והגוון הטבעי מאבד מהחיוניות שלו.',
  lead_more=['אחד הטיפולים שאנחנו אוהבות במיוחד במצבים האלה הוא ' + L('Geneo+') + ' של חברת ' + L('Pollogen') + ' הישראלית.',
             'הטכנולוגיה שעומדת בבסיס הטיפול משלבת שלוש פעולות המתרחשות במקביל: קילוף עדין של פני העור, עידוד אספקת החמצן מבפנים והזנה באמצעות רכיבים פעילים שנבחרים בהתאם לצורכי העור.',
             'טיפול אחד יכול להעניק לעור מראה רענן, חלק וקורן יותר, וסדרת טיפולים מאפשרת לנו להתמקד בשיפור איכותו לאורך זמן.'],
  kwline=['חמצון העור מבפנים', 'שיפור המיקרו-סירקולציה', 'חידוש פני העור', 'שיפור המרקם', 'לחות והזנה', 'שיפור מראה הזוהר והחיוניות של העור'],
  facts=[('01', 'קילוף וחידוש'), ('02', 'חמצון מבפנים'), ('03', 'הזנה ולחות'), ('התוצאה הרצויה', 'עור חיוני וקורן')],
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2=L('Geneo+') + ', מקרוב', p='מה קורה במפגש בין הקפסולה לג\'ל, איך העור מקבל חמצן ומה עומד מאחורי תחושת הבעבוע שמאפיינת את הטיפול?', items=[('טיפול ג\'נאו', 'https://www.instagram.com/reel/DJYbg7ItMKM/'), ('עוד על Geneo+', 'https://www.instagram.com/reel/DTw4CCkDXwv/')]),
  about=("טיפול ג'נאו", 'הסיפור המעניין שמאחורי החמצן',
    ['העיקרון המדעי שעליו מבוססת טכנולוגיית ' + L('OxyGeneo') + ' קשור לתופעה שמתרחשת גם בסביבה של מעיינות טבעיים העשירים בפחמן דו-חמצני.',
     'כאשר ריכוז הפחמן הדו-חמצני ברקמה עולה, ההמוגלובין משחרר חמצן ביתר קלות. התהליך הפיזיולוגי הזה מוכר בשם אפקט בוהר (' + L('Bohr Effect') + ').',
     'במהלך טיפול ג\'נאו, המפגש בין ג\'ל הפריימר לקפסולה הייעודית, ' + L('OxyPod') + ', יוצר בועות זעירות של פחמן דו-חמצני על פני העור.',
     'התגובה נועדה לעודד את זרימת הדם המקומית ואת זמינות החמצן ברקמה, תוך שימוש במנגנון הטבעי של הגוף.',
     'במקביל, ראש הטיפול מבצע קילוף מכני עדין, מסייע בהסרת תאי עור מתים ובהכנת העור לספיגת הרכיבים הפעילים.',
     'הרכיבים שבקפסולה נשמרים במצב יבש ומופעלים במפגש עם הג\'ל. בסיום הטיפול אנחנו משלבות סרום משלים, המותאם לקפסולה שנבחרה ולצורכי העור.',
     'החיבור בין שלוש הפעולות הופך את ' + L('Geneo+') + ' לטיפול פנים שמתייחס למספר היבטים של איכות העור בו-זמנית: מרקם, לחות, גוון, חיוניות וזוהר.'],
    ["טיפול ג'נאו", "ג'נאו", 'Geneo', 'OxyGeneo', 'טיפול חמצן לפנים', 'טיפול פנים לפני אירוע', 'Skin Longevity']),
  who_e='הקפסולות של ' + L('Geneo+'), who_h='העור משתנה, וכך גם הבחירות שלנו',
  who_p=['העור שלנו מושפע מעונות השנה, משינויים הורמונליים, מאורח החיים, מהחשיפה לשמש ומהגיל.',
         'אחד היתרונות שאנחנו אוהבות בטכנולוגיית ' + L('OxyGeneo') + ' הוא מגוון הקפסולות והרכיבים הפעילים, שמאפשר לנו להתאים את הטיפול למצב העור באותו הרגע.'],
  who=[('מיצוק ואנטי אייג\'ינג', 'קפסולות המשלבות רכיבים פעילים המיועדים לתמוך באיכות העור, לשפר את מראה הגמישות והמוצקות ולהתייחס לסימני הגיל ולקמטוטים.', ''),
       ('חידוש ואיזון העור', 'קפסולות המשלבות חומצות ורכיבים פעילים לחידוש עדין של פני העור, לשיפור המרקם ולאיזון עור שמן, מעורב או בעל נטייה לאקנה.', ''),
       ('הגנה, לחות וזוהר', 'קפסולות המבוססות על רכיבים מעניקי לחות ונוגדי חמצון, בהתאם לפורמולה הנבחרת, במטרה לתמוך במחסום העור, לשפר את מראה הגוון ולהעניק לעור עייף ודהוי מראה רענן וקורן יותר.', '')],
  how_h='מהקפסולה ועד לזוהר',
  flow=[('שיחה ואבחון העור', 'נכיר את מצב העור שלך, את שגרת הטיפוח ואת מטרת הטיפול. בהתאם לכך נבחר את הקפסולה ואת הסרום המשלים.'),
        ('ניקוי והכנת העור', 'ניקוי יסודי ועדין של הפנים ומריחת ג\'ל הפריימר, שיוצר את התגובה עם הקפסולה הפעילה.'),
        ('טיפול ' + L('OxyGeneo'), 'ראש הטיפול עובר על פני העור בתנועות מבוקרות. הקילוף העדין, תהליך החמצון וההזנה מתרחשים במקביל. בשלב הזה ניתן לחוש בעבוע קל, הנוצר כתוצאה מהתגובה בין הג\'ל לקפסולה.'),
        ('הזנה וסרום משלים', 'את הטיפול אנחנו מסיימות עם סרום המותאם לצורכי העור, להשלמת ההזנה, להענקת לחות ולשיפור מראה המרקם והזוהר.')],
  many_h='זוהר עכשיו, איכות עור לאורך זמן', many_big='1 או 3–4',
  many_p='טיפול בודד או סדרה של 3–4 טיפולים.<br>אחד היתרונות של טיפול ג\'נאו הוא האפשרות ליהנות ממראה עור רענן וקורן כבר לאחר המפגש הראשון.<br>כאשר המטרה היא להתמקד בשיפור מתמשך של מרקם העור, הלחות, הגוון או סימני הגיל, נוכל לבנות סדרת טיפולים המותאמת באופן אישי.<br>גם כאן אנחנו עובדות מתוך תפיסת ה-' + L('Skin Longevity') + ': טיפוח איכות העור ובריאותו לאורך השנים, באמצעות שילוב נכון של טיפולים מקצועיים ושגרת טיפוח ביתית.',
  after_h='לשמור על התחושה הטובה גם בבית',
  after_p='טיפול ' + L('OxyGeneo') + ' הוא טיפול בלתי פולשני, שבדרך כלל מאפשר חזרה לשגרה מיד לאחריו.<br>בהתאם לקפסולה שבה השתמשנו ולמצב העור, תקבלי מאיתנו הנחיות אישיות לשגרת הטיפוח, לשמירה על הלחות ולהגנה מהשמש.',
  after=[],
  special=dict(eyebrow='למי הטיפול מתאים?', h2='לפעמים העור פשוט זקוק לרענון',
    p='טיפול ג\'נאו יכול להשתלב בשגרת טיפוח מקצועית במגוון גילאים ומצבי עור.</p><p>אנחנו מתאימות אותו לנשים שמעוניינות בשיפור מרקם העור, בהענקת לחות, בטיפול במראה עור עייף ודהוי, באיזון עור שמן או בטיפוח מתמשך של עור שמתחיל להראות את סימני הגיל.</p><p>זה גם אחד הטיפולים שאנחנו אוהבות לשלב כהכנה לאירוע מיוחד, לחתונה או לקראת תקופה שבה חשוב לך שהעור ייראה במיטבו.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה טיפול ג\'נאו?', L('Geneo+') + ' הוא טיפול פנים מקצועי של חברת ' + L('Pollogen') + ', המבוסס על טכנולוגיית ' + L('OxyGeneo') + ' ומשלב קילוף עדין, עידוד חמצון העור מבפנים והזנה באמצעות רכיבים פעילים המותאמים לצורכי העור.'),
       ('איך העור מקבל חמצן במהלך הטיפול?', 'התגובה בין הקפסולה לג\'ל יוצרת בועות של פחמן דו-חמצני על פני העור. באמצעות מנגנון פיזיולוגי המכונה אפקט בוהר, הטכנולוגיה נועדה לעודד את שחרור החמצן מההמוגלובין ואת זמינותו ברקמה.'),
       ('האם טיפול ג\'נאו כואב?', 'הטיפול נחשב עדין ונעים בדרך כלל. במהלך העבודה עשויות להופיע תחושת בעבוע או עקצוץ קל, בהתאם לקפסולה ולרגישות העור.'),
       ('האם ג\'נאו מתאים לעור רגיש?', 'מגוון הקפסולות מאפשר להתאים את הטיפול גם לסוגי עור רגישים. ההתאמה נעשית לאחר אבחון ובהתחשב במצב מחסום העור וברגישות לרכיבים הפעילים.'),
       ('האם ג\'נאו מתאים כטיפול פנים לפני אירוע?', 'בהחלט. טיפול ג\'נאו הוא אפשרות מצוינת למי שמעוניינת במראה עור רענן, חלק, מלא לחות וקורן לקראת אירוע. את מועד הטיפול נתאים לרגישות העור, במיוחד אם זו הפעם הראשונה שלך.'),
       ('מה ההבדל בין טיפול ' + L('Geneo+') + ' לטיפול ' + L('RF') + ' בגלי רדיו?', 'טכנולוגיית ' + L('OxyGeneo') + ' מתמקדת בקילוף, בחמצון ובהזנת העור, בשיפור המרקם ובהענקת לחות וזוהר.<br><br>טכנולוגיית ' + L('RF') + ' מתמקדת בחימום מבוקר של רקמת העור, בעידוד תהליכי התחדשות קולגן ובשיפור מראה המוצקות והגמישות.<br><br>בהתאם למטרות הטיפול, ניתן לשלב בין הטכנולוגיות כחלק מתהליך טיפוח מקצועי.'),
       ('כמה טיפולי ג\'נאו צריך?', 'ניתן ליהנות מטיפול בודד לרענון העור, או לבנות סדרה של שלושה עד ארבעה טיפולים, בהתאם למצב העור ולמטרות שהגדרנו יחד.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='לפגוש את העור שלך בדיוק במקום שבו הוא נמצא',
  end_p='מאז 1994 אנחנו פוגשות נשים ואת העור שלהן בתקופות שונות בחיים. לפעמים הוא זקוק לתהליך טיפולי ממושך, ולפעמים טיפול מדויק אחד יכול לעשות הבדל במראה ובתחושה.<br><br>הידע והניסיון שלנו מאפשרים לנו לבחור יחד איתך את מה שמתאים לעור שלך היום, מתוך מחשבה גם על השנים הבאות.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='יש תקופות שבהן העור נראה עייף יותר. המרקם משתנה, הלחות פוחתת והגוון הטבעי מאבד מהחיוניות שלו.')

P['peeling'].update(
  h1='פילינג כימי לפנים', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">חלון הזמן של החורף</span>',
  sub='<span style="display:inline-block">חידוש העור, הבהרת כתמים וטיפול בפיגמנטציה</span><br><span style="display:inline-block">' + L('Pro Power Peel') + ' של ' + L('Dermalogica') + '</span> <span aria-hidden="true">|</span> <span style="display:inline-block">חומצות פעילות</span> <span aria-hidden="true">|</span> <span style="display:inline-block">פילינג מקצועי</span> <span aria-hidden="true">|</span> <span style="display:inline-block">הבזקי אור</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='יש תקופה בשנה שאנחנו מחכות לה במיוחד בקליניקה.',
  lead_more=['כשהימים מתקצרים והחשיפה לשמש פוחתת, נפתח עבורנו חלון הזדמנויות לעבוד עם העור על השינויים שהצטברו בו לאורך השנים: כתמי שמש, פיגמנטציה, קמטוטים, מרקם לא אחיד וסימנים שהותיר האקנה.',
             'החורף מאפשר לנו לבנות סדרות טיפול ממוקדות לחידוש העור, תוך שימוש בחומצות פעילות ובטכנולוגיות מתקדמות, בהתאמה אישית לכל עור.',
             'אחרי יותר משלושה עשורים של עבודה עם העור, אנחנו יודעות שבחירה נכונה של חומצות, שילובים ותזמון היא חלק משמעותי מהצלחת התהליך.'],
  kwline=['עידוד התחדשות תאי העור', 'הבהרת כתמי שמש ופיגמנטציה', 'שיפור מרקם העור', 'טשטוש קמטוטים', 'טיפול בעור הנוטה לאקנה', 'גוון אחיד וזוהר'],
  facts=[('עונת הטיפולים', 'בעיקר בחורף'), ('המותג', L('Dermalogica PRO')), ('מטרות הטיפול', 'חידוש העור, פיגמנטציה, כתמים ואקנה'), ('סדרת טיפולים', '3–4 מפגשים, בהתאמה אישית')],
  reels=dict(eyebrow='מהאינסטגרם שלנו', h2='פילינג חורף, מקרוב', p='מה ההבדל בין החומצות השונות, איך אנחנו בוחרות את הפילינג המתאים ומה קורה לעור במהלך תהליך ההתחדשות?', items=[('פילינג חורף', 'https://www.instagram.com/reel/DUNMT6ljaZ7/')]),
  about=('פילינג לפנים', 'מה קורה לעור כשההתחדשות הטבעית שלו מאטה?',
    ['העור שלנו מתחדש באופן טבעי לאורך כל החיים. תאים חדשים נוצרים, נעים בהדרגה אל פני העור ומחליפים את התאים הוותיקים.',
     'עם השנים, קצב ההתחדשות עשוי להאט. החשיפה המצטברת לשמש, השינויים ההורמונליים ותהליכי ההזדקנות משפיעים על מרקם העור, על אחידות הגוון ועל המראה הכללי שלו.',
     'פילינג כימי מקצועי עושה שימוש בחומצות פעילות כדי לעודד הסרה מבוקרת של תאים בשכבות החיצוניות של העור ולתמוך בתהליכי ההתחדשות הטבעיים שלו.',
     'לכל חומצה יש מאפיינים משלה, עומק פעולה שונה ומטרות טיפוליות אחרות. כאן נכנסים לתמונה הידע והניסיון המקצועי בבחירת הפורמולה, הריכוז וזמן החשיפה המתאימים.',
     '<b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:10px">' + L('Pro Power Peel') + ': עולם שלם של חומצות פעילות</b>',
     'בקליניקה אנחנו עובדות עם ' + L('Pro Power Peel') + ' של ' + L('Dermalogica') + ', מערכת פילינג מקצועית המאפשרת לנו להתאים את הרכיבים הפעילים למצב העור ולמטרות הטיפול.',
     _bt(L('Advanced Renewal Peel') + ' | חומצה גליקולית') + 'פילינג המבוסס על חומצה גליקולית בריכוז של 30%, ממשפחת חומצות האלפא הידרוקסי (' + L('AHA') + ').<br>הפורמולה מיועדת לחידוש פני העור, לשיפור המרקם, לטשטוש קמטוטים ולהפחתת מראה פיגמנטציה וגוון לא אחיד.',
     _bt(L('PowerClear Peel') + ' | חומצה סליצילית, מנדלית ומאלית') + 'שילוב של שלוש חומצות בעלות מאפיינים שונים, המאפשר להתמקד בעור שמן, בעור הנוטה לאקנה ובכתמים שנותרו בעקבות תהליכים דלקתיים ופצעונים.',
     'מערכת ' + L('Pro Power Peel') + ' מאפשרת לנו גם לשלב בין סוגי פילינג שונים במסגרת טיפול אחד, בהתאם לפרוטוקול המקצועי ולמצב העור.',
     'במקרים המתאימים, נשלב בסדרת הטיפולים גם טכנולוגיית הבזקי אור, כחלק מתהליך ממוקד להבהרת כתמים ולשיפור אחידות הגוון.'],
    ['פילינג לפנים', 'פילינג כימי', 'פילינג דרמלוג\'יקה', 'Pro Power Peel', 'פילינג לפנים קוסמטיקאית', 'הבהרת כתמים בפנים', 'כתמי גיל', 'פילינג לאקנה']),
  about_split=4,
  who_e='למי הטיפול מתאים?', who_h='לכל עור יש סיפור, ולכל חומצה יש תפקיד',
  who=[('חידוש העור ואנטי אייג\'ינג', 'עם השנים מופיעים שינויים במרקם העור, קמטוטים ולעיתים תחושה שהעור איבד מהחיוניות ומהזוהר שלו.<br>פילינג מקצועי המבוסס על חומצה גליקולית מאפשר לנו להתמקד בחידוש פני העור, בשיפור איכותו ובהענקת מראה חלק ואחיד יותר.', 'Advanced Renewal Peel'),
       ('טיפול באקנה ובכתמים שנותרו לאחר פצעונים', 'גם אחרי שהפצעונים נרגעים, לעיתים נשארים על העור כתמים, אדמומיות ומרקם לא אחיד.<br>באמצעות שילוב של חומצה סליצילית, חומצה מנדלית וחומצה מאלית, אנחנו מתמקדות בחידוש העור, באיזון עור שמן ובהפחתת מראה הפיגמנטציה שלאחר דלקת.', 'PowerClear Peel'),
       ('הבהרת כתמי שמש ופיגמנטציה', 'כתמי שמש, כתמי גיל ושינויים בגוון העור יכולים להיווצר מסיבות שונות.<br>השלב הראשון מבחינתנו הוא להבין את מקור הפיגמנטציה ואת אופי הכתמים. בהתאם לאבחון, נבנה סדרת טיפולים המשלבת חומצות פעילות ובמקרים המתאימים גם הבזקי אור.<br>המטרה היא להגיע בהדרגה לגוון עור אחיד יותר ולהפחית את נראות הכתמים.', 'פילינג מקצועי בשילוב הבזקי אור, בהתאם להתאמה')],
  how_h='האמנות שבבחירת החומצה הנכונה',
  how_intro='טיפול פילינג דורש הבנה של סוג העור, רמת הרגישות שלו, מצב מחסום העור והתגובה שלו לחומרים פעילים. כל אחד מהשלבים מאפשר לנו להתאים את הטיפול בצורה מדויקת ולבחון את תגובת העור לאורך הדרך.',
  flow=[('שיחה ואבחון העור', 'נכיר את העור שלך, את ההיסטוריה הטיפולית שלו, את שגרת הטיפוח ואת סוג הכתמים או השינויים במרקם. בהתאם לכך נבחר את הפילינג ואת עוצמת העבודה המתאימה.'),
        (L('One-Step Prep'), 'הכנת העור באמצעות תמיסה מקצועית המסירה עודפי שומן ומכינה את פני העור לשלב החומצות הפעילות.'),
        (L('Pro Power Peel'), 'מריחת הפילינג או שילוב החומצות שנבחר בהתאם למטרות הטיפול. לאורך השלב הזה אנחנו בוחנות את תגובת העור ומתאימות את העבודה בהתאם. במסגרת סדרות ייעודיות להבהרת כתמים, ניתן לשלב גם טיפולים בטכנולוגיית הבזקי אור, בתזמון המתאים לעור.'),
        ('ניטרול, הרגעה והגנה', 'סיום פעולת הפילינג באמצעות תמיסה מנטרלת בהתאם לפרוטוקול, ולאחר מכן הענקת לחות, הרגעת העור והגנה עליו.')],
  many_h='חורף אחד, תהליך של התחדשות', many_big='3–4',
  many_p='שיפור מרקם העור, הבהרת פיגמנטציה וטיפול בסימני הגיל הם תהליכים שנבנים בהדרגה.<br>סדרות הפילינג שלנו כוללות בדרך כלל שלושה עד ארבעה מפגשים, בהתאם למצב העור, לסוג הפיגמנטציה ולמטרות הטיפול.<br>בין המפגשים אנחנו בוחנות את תגובת העור, את תהליך ההתחדשות ואת הצורך בהתאמת החומצות או בשילוב טכנולוגיות נוספות.<br>גם לשגרת הטיפוח הביתית יש תפקיד משמעותי בתהליך ובשמירה על התוצאות לאורך זמן.',
  after_h='העור מתחדש גם בימים שאחרי המפגש',
  after_p='תהליך ההתחדשות ממשיך לאחר היציאה מהקליניקה. בהתאם לסוג הפילינג ולעוצמתו, עשויות להופיע אדמומיות, רגישות, יובש או התקלפות עדינה.<br>בתקופה הזאת אנחנו מקפידות על ליווי אישי ועל שגרת טיפוח שתומכת בהתאוששות העור ובמחסום ההגנה הטבעי שלו.<br>ההנחיות כוללות התאמה של תכשירי הלחות, שימוש יומיומי בקרם הגנה והפסקה זמנית של רכיבים פעילים מסוימים, בהתאם לסוג הטיפול שבוצע.',
  after=[],
  special=dict(eyebrow='סדרות החורף שלנו', h2='יש עונה שבה אנחנו אוהבות לעבוד קצת יותר לעומק',
    p='עולם הקוסמטיקה המקצועית מתקדם כל הזמן, ובכל שנה מתווספות אפשרויות חדשות, פורמולות מתקדמות ושילובים טיפוליים מעניינים.</p><p>בכל חורף אנחנו בונות סדרות עונתיות המשלבות את הידע שצברנו לאורך השנים עם החידושים המקצועיים שאנחנו בוחרות להכניס לקליניקה.</p><p>החשיפה המופחתת לשמש בחורף מקלה על תכנון טיפולים המחייבים הקפדה יתרה על הגנת העור מקרינת UV, במיוחד כשמדובר בחידוש העור ובהבהרת פיגמנטציה.</p><p>סדרות החורף שלנו משתנות משנה לשנה. במהלך הקיץ אנחנו מתמקדות בטיפולים ובפרוטוקולים המתאימים לעונה ולחשיפה המוגברת לשמש.</p><p>נשמח לספר לך על הסדרות שבנינו לחורף הנוכחי.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה פילינג כימי לפנים?', 'טיפול מקצועי המבוסס על שימוש בחומצות פעילות, המאפשרות הסרה מבוקרת של תאים בשכבות החיצוניות של העור ועידוד תהליכי ההתחדשות שלו. הטיפול מיועד לשיפור המרקם, הגוון, החיוניות ומראה סימני הגיל.'),
       ('מה ההבדל בין חומצה גליקולית לחומצה סליצילית?', 'חומצה גליקולית שייכת למשפחת חומצות ה-' + L('AHA') + ' ומשמשת בעיקר לחידוש פני העור, לשיפור המרקם ולטיפול במראה קמטוטים ופיגמנטציה.<br><br>חומצה סליצילית שייכת למשפחת חומצות ה-' + L('BHA') + '. היא מסיסה בשומן ולכן מתאימה במיוחד לעבודה עם עור שמן, נקבוביות חסומות ועור הנוטה לאקנה.'),
       ('איזה פילינג מתאים לעור שלי?', 'בחירת הפילינג תלויה בסוג העור, ברמת הרגישות שלו, במצב מחסום העור ובמטרה הטיפולית. בטיפול הראשון נבחן אילו חומצות ואילו שילובים מתאימים לך.'),
       ('אפשר לעשות פילינג בקיץ?', 'קיימים פילינגים עדינים ופרוטוקולים המתאימים גם לעונת הקיץ. את סדרות החידוש האינטנסיביות יותר אנחנו מעדיפות לתכנן בחורף, תוך הקפדה על הגנה מהשמש בכל עונות השנה.'),
       ('האם פילינג מעלים כתמי פיגמנטציה לחלוטין?', 'מידת ההבהרה תלויה בסוג הפיגמנטציה, בעומקה ובגורמים שהובילו להיווצרותה. במקרים רבים ניתן להפחית את נראות הכתמים ולשפר את אחידות הגוון. שמירה על התוצאות מחייבת גם הגנה מהשמש ושגרת טיפוח מתאימה.'),
       ('האם אפשר לשלב פילינג והבזקי אור?', 'ניתן לשלב בין הטכנולוגיות במסגרת סדרת טיפולים להבהרת כתמים, לאחר אבחון והתאמה לסוג הפיגמנטציה, לגוון העור ולרגישותו. את התזמון והשילוב בין הטיפולים נקבע באופן אישי.'),
       ('האם פילינג תמיד גורם להתקלפות?', 'עוצמת ההתקלפות משתנה בהתאם לסוג החומצות, לעוצמת הפילינג ולתגובת העור. תהליכי התחדשות יכולים להתרחש גם כאשר ההתקלפות אינה נראית לעין.'),
       ('כמה טיפולי פילינג צריך?', 'בדרך כלל בין שלושה לשישה מפגשים, בהתאם למטרות הטיפול ולתגובת העור לאורך הסדרה.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='כל חורף מביא איתו הזדמנות להתחדשות',
  end_p='מאז 1994 אנחנו מלוות נשים ואת העור שלהן לאורך תקופות שונות בחיים, לומדות להכיר את השינויים שמתרחשים בו ובוחרות עבורו את הטיפולים המתאימים בכל שלב.<br><br>הניסיון המצטבר, ההיכרות עם החומרים הפעילים וההבנה של תהליכי העור הם הבסיס לכל סדרת טיפול שאנחנו בונות.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='יש תקופה בשנה שאנחנו מחכות לה במיוחד בקליניקה.')

P['shr'].update(
  h1='הסרת שיער', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">בעמק יזרעאל</span>',
  sub='<span style="display:inline-block">טכנולוגיית ' + L('IPL') + ' בשיטת ' + L('SHR') + ' של אלמה</span><br><span style="display:inline-block">נשים, גברים ובני נוער</span> <span aria-hidden="true">|</span> <span style="display:inline-block">פנים וגוף</span><br><span style="display:inline-block">גם בקיץ, בהתאם לגוון העור ולחשיפה לשמש</span>',
  lead='לפעמים איכות חיים מתחילה דווקא בדברים הקטנים. בזמן שאנחנו מקדישות לגילוח, בתכנון סביב טיפולי שעווה ובתחושת הנוחות שלנו עם הגוף.',
  lead_more=['ההתפתחויות בתחום הסרת השיער מאפשרות לנו היום להציע תהליך טיפולי המבוסס על טכנולוגיה מתקדמת, תוך התייחסות לסוג העור, למאפייני השיער ולרגישות האישית.',
             'בקליניקה אנחנו עובדות עם ' + L('Alma Spa SHR') + ' של חברת אלמה הישראלית, בטכנולוגיה המבוססת על חימום הדרגתי של זקיקי השיער באמצעות הבזקי אור.'],
  kwline=['הפחתת צמיחת השיער לטווח ארוך', 'חימום הדרגתי ומבוקר', 'התאמה לגוון העור ולסוג השיער', 'נוחות במהלך הטיפול', 'ליווי אישי'],
  facts=[('למי', 'נשים, גברים ובני נוער'), ('מתי', 'לאורך כל השנה, גם בקיץ, בהתאם למצב העור'), ('המכשיר', L('Alma Spa SHR')), ('סדרת טיפולים', 'בדרך כלל 6–10 מפגשים')],
  about=('טכנולוגיית ' + L('SHR'), 'להבין איך השיער שלנו גדל',
    ['לכל שערה בגוף יש מחזור חיים משלה. היא עוברת שלבים של צמיחה, מעבר ומנוחה, כאשר בכל רגע נתון השערות באזור מסוים נמצאות בשלבים שונים.',
     'הבנת מחזור צמיחת השיער היא הבסיס לטיפולי הסרת שיער מקצועיים.',
     'טכנולוגיית ' + L('SHR') + ', ראשי תיבות של ' + L('Super Hair Removal') + ', פותחה על ידי חברת אלמה הישראלית ומבוססת על העברה חוזרת של אנרגיית אור בתנועה רציפה על פני העור.',
     'האנרגיה נספגת במלנין, הפיגמנט המצוי בשערה, ומומרת לחום. החימום ההדרגתי והמבוקר נועד לפגוע ביכולת של זקיק השיער להמשיך לייצר שיער.',
     'שיטת העבודה הזאת מאפשרת לפזר את האנרגיה לאורך מספר מעברים על האזור המטופל, תוך התמקדות בנוחות ובבטיחות במהלך הטיפול.',
     'מכיוון שהטיפול משפיע בעיקר על שערות הנמצאות בשלב הצמיחה הפעיל, אנחנו מתכננות סדרת מפגשים במרווחים המתאימים למחזורי הצמיחה של השיער.',
     'המטרה היא להגיע בהדרגה להפחתה משמעותית בצמיחת השיער ולשמור על התוצאה לאורך זמן.'],
    ['הסרת שיער לגברים', 'הסרת שיער בפנים', 'הסרת שיער בקיץ', 'עור שזוף']),
  about_split=3,
  reels=None,
  who_e='למי הטיפול מתאים?', who_h='הסרת שיער לכל המשפחה',
  who_p=['הבחירה להסיר שיער היא אישית, וכך גם הדרך שבה אנחנו בונות את הטיפול.',
         'לכל גיל, לכל אזור בגוף ולכל סוג שיער יש מאפיינים משלו, ואנחנו מתייחסות אליהם כבר במפגש הראשון.'],
  who=[('הסרת שיער לנשים', 'טיפולי הסרת שיער בפנים ובגוף, בהתאמה לאזור המטופל, לגוון העור, לעובי השערה ולשינויים הורמונליים שעשויים להשפיע על הצמיחה.', ''),
       ('הסרת שיער לגברים', 'טיפולי הסרת שיער בגב, בחזה, בכתפיים, בבטן ובאזורים נוספים בגוף, בהתאם להעדפה האישית ולמאפייני השיער.<br>אפשר להתמקד בהפחתת צפיפות השיער או לשאוף למראה חלק יותר, בהתאם למטרת הטיפול.', ''),
       ('הסרת שיער לבני נוער', 'גיל ההתבגרות מביא איתו לא מעט שינויים בגוף, ובהם גם שינויים בצמיחת השיער.<br>חשוב לנו במיוחד שהתהליך בגיל הזה ייעשה ברגישות, מתוך בחירה אישית של הנערה או הנער, הבנה של הטיפול ותיאום ציפיות לגבי התוצאות.<br>הטיפולים מתקיימים בליווי הורה ולאחר קבלת הסכמתו, תוך התייחסות לגיל, לשלב ההתפתחות ולשינויים ההורמונליים.', '')],
  how_h='ההיכרות עם העור חשובה לא פחות מהמכשיר',
  how_intro='הניסיון שלנו בעבודה עם סוגי עור שונים מאפשר לנו להתייחס לכל טיפול באופן אישי, החל מבחירת עוצמת העבודה ועד לקביעת המרווחים בין המפגשים.',
  flow=[('שיחה ואבחון', 'נבחן את גוון העור, צבע השיער, עוביו וצפיפות הצמיחה. נשוחח גם על הרקע הבריאותי, שימוש בתרופות, חשיפה לשמש וטיפולים קודמים להסרת שיער.'),
        ('הכנת האזור המטופל', 'ההכנה משתנה בהתאם לאזור ולמאפייני השיער. לפני ההגעה נדריך אותך באופן אישי כיצד להכין את העור והאם נדרש גילוח מקדים.'),
        ('טיפול בטכנולוגיית ' + L('SHR'), 'ראש המכשיר עובר בתנועות חוזרות על האזור המטופל, תוך העברת אנרגיית אור וחימום הדרגתי של זקיקי השיער. במהלך הטיפול עשויה להופיע תחושת חמימות או עקצוץ קל, בהתאם לרגישות האישית ולאזור שבו אנחנו מטפלות.'),
        ('מעקב לאורך הסדרה', 'בכל מפגש אנחנו בוחנות את השינויים בצפיפות השיער, בעובי השערה ובקצב הצמיחה, ומתאימות את המשך הטיפול בהתאם.')],
  many_h='לכל שערה יש קצב משלה', many_big='6–10',
  many_p='אחד הדברים החשובים להבנה בתהליך הסרת שיער הוא שמחזורי הצמיחה משתנים בין אזורים שונים בגוף ובין אדם לאדם.<br>בדרך כלל סדרת טיפולי ' + L('SHR') + ' כוללת בין שישה לעשרה מפגשים, כאשר מספר הטיפולים והמרווחים ביניהם מושפעים מצבע השיער, עוביו, האזור המטופל והפעילות ההורמונלית.<br>לאורך הסדרה ניתן להבחין בהפחתה הדרגתית בצפיפות השיער ובשינויים בעובי ובקצב הצמיחה שלו.<br>בהמשך, ובהתאם לצורך, ניתן לשלב טיפולי תחזוקה.',
  after_h='לשמור על העור לאורך התהליך',
  after_p='גם בטיפולי הסרת שיער, בריאות העור נמצאת במרכז העשייה שלנו.<br>לאחר הטיפול עשויות להופיע אדמומיות קלה, רגישות או תחושת חמימות זמנית באזור המטופל.<br>אנחנו מעניקות הנחיות אישיות לגבי חשיפה לשמש, שימוש בקרם הגנה, טיפוח העור והסרת שיער בין המפגשים.<br>הליווי שלנו ממשיך לאורך כל הסדרה, בהתאם לתגובת העור והשיער.',
  after=[],
  special=dict(eyebrow='הסרת שיער בקיץ', h2='החיים ממשיכים גם כשהשמש בחוץ',
    p='בישראל, הקיץ תופס חלק משמעותי מהשנה, ולכן האפשרות לתכנן סדרת הסרת שיער לאורך כל עונות השנה חשובה במיוחד.</p><p>טכנולוגיית ' + L('SHR') + ' מאפשרת לנו לשקול טיפולים גם בחודשי הקיץ, תוך התאמת העבודה לגוון העור ולמידת החשיפה לשמש.</p><p>לפני כל מפגש אנחנו בוחנות את מצב העור, את השיזוף ואת החשיפה האחרונה לשמש. במקרים שבהם העור שזוף לאחרונה, רגיש או צרוב מהשמש, ייתכן שנמליץ לדחות את הטיפול.</p><p>הקפדה על הגנה מהשמש היא חלק בלתי נפרד מהתהליך בכל עונות השנה.</p><p><b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:22px">מה ההבדל בין ' + L('IPL') + ' בשיטת ' + L('SHR') + ' להסרת שיער בלייזר?</b></p><p>אחת השאלות שאנחנו שומעות הרבה בקליניקה היא מה ההבדל בין הסרת שיער בלייזר להסרת שיער ב-' + L('SHR') + '.</p><p>לייזר ו-' + L('IPL') + ' הן שתי טכנולוגיות המבוססות על אנרגיית אור, במטרה לחמם את זקיק השיער ולהפחית את יכולתו לייצר שיער לאורך זמן.</p><p>לייזר פועל באמצעות אור באורך גל מוגדר, ואילו ' + L('IPL') + ', ראשי תיבות של ' + L('Intense Pulsed Light') + ', עושה שימוש בטווח של אורכי גל.</p><p>' + L('SHR') + ' היא שיטת העברת אנרגיה באמצעות חימום הדרגתי, שניתן ליישם הן במכשירי לייזר והן במכשירי ' + L('IPL') + '.</p><p>המכשיר שבו אנחנו עובדות בקליניקה, ' + L('Alma Spa SHR') + ', מבוסס על טכנולוגיית ' + L('IPL') + ' בשיטת ' + L('SHR') + '.</p><p>הבחירה בטכנולוגיה הזאת נעשתה מתוך התייחסות לנוחות הטיפול, לאפשרות להתאים את העבודה למאפייני העור והשיער ולבניית תהליך אישי לאורך זמן.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה הסרת שיער בשיטת ' + L('SHR') + '?', 'שיטה המבוססת על העברה חוזרת של אנרגיית אור וחימום הדרגתי ומבוקר של זקיקי השיער, במטרה להפחית את צמיחתו לאורך זמן.'),
       ('האם הסרת שיער ב-' + L('SHR') + ' כואבת?', 'החימום ההדרגתי נועד לשפר את נוחות הטיפול. בדרך כלל מורגשת חמימות, ולעיתים עקצוץ קל. התחושה משתנה בהתאם לאזור המטופל, לעוצמת העבודה ולרגישות האישית.'),
       ('מה ההבדל בין הסרת שיער בלייזר ל-' + L('IPL') + '?', 'ההבדל המרכזי הוא באופן שבו מיוצרת ומועברת אנרגיית האור. שתי הטכנולוגיות מיועדות להפחתת צמיחת השיער, וההתאמה ביניהן תלויה במאפייני העור והשערה ובמכשיר שבו משתמשים.'),
       ('האם אפשר לעשות הסרת שיער בקיץ ועל עור שזוף?', 'ניתן לשקול טיפול גם בקיץ, בהתאם לגוון העור, למידת השיזוף ולהוראות המכשיר. חשיפה משמעותית לשמש או שיזוף טרי מחייבים בדיקה והתאמה לפני הטיפול.'),
       ('מאיזה גיל אפשר להתחיל הסרת שיער?', 'ההתאמה לטיפול בגיל ההתבגרות תלויה בשלב ההתפתחות, במאפייני השיער ובפעילות ההורמונלית. אנחנו בוחנות כל מקרה באופן אישי, בשיתוף ההורה ובהתאם להוראות המכשיר.'),
       ('האם יש אצלכן הסרת שיער לגברים?', 'בהחלט. אנחנו מציעות טיפולי הסרת שיער לגברים במגוון אזורים בגוף, בהתאמה לצפיפות השיער ולתוצאה הרצויה.'),
       ('האם אפשר לעשות הסרת שיער בפנים?', 'ניתן לטפל באזורים שונים בפנים לאחר אבחון סוג השיער ומאפייני הצמיחה שלו. בשיער דק ופלומתי נדרשת בחינה מיוחדת של התאמת הטיפול.'),
       ('האם הטיפול מתאים גם לשיער בהיר?', 'יעילות הטיפול מושפעת מכמות המלנין בשערה. שיער לבן, אפור, בלונדיני בהיר מאוד או ג\'ינג\'י עשוי להגיב פחות טוב לטכנולוגיות המבוססות על אור.'),
       ('האם צריך לגלח לפני הטיפול?', 'ההכנה נקבעת בהתאם לאזור המטופל ולהוראות העבודה. לפני המפגש נדריך אותך כיצד להכין את האזור. בין הטיפולים חשוב להימנע מהסרת השיער מהשורש באמצעות שעווה או פינצטה, בהתאם להנחיות שתקבלי.'),
       ('האם הסרת שיער היא לצמיתות?', 'מטרת הטיפול היא הפחתת צמיחת השיער לטווח ארוך. שינויים הורמונליים, גיל ומאפיינים אישיים יכולים להשפיע על צמיחה עתידית, ולכן לעיתים נדרשים טיפולי תחזוקה.'),
       ('כמה טיפולי הסרת שיער צריך?', 'בדרך כלל בין שישה לעשרה טיפולים, בהתאם לאזור המטופל, למאפייני השיער ולתגובה שלו לאורך הסדרה.')],
  rel_h='עוד טיפולים בקליניקה',
  end_h='קרוב לבית, עם יחס אישי',
  end_p='כקליניקה משפחתית שפועלת מאז 1994, אנחנו מכירות את המשמעות של קשר אישי, אמון והיכרות שנבנית לאורך זמן.<br><br>גם בתהליך הסרת שיער, חשוב לנו שתהיה לך כתובת קבועה לשאלות, להתייעצות ולליווי לאורך כל הדרך.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעים אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='לפעמים איכות חיים מתחילה דווקא בדברים הקטנים.')

P['lashes'].update(
  h1='הלחמת ריסים', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">בעמק יזרעאל</span>',
  sub='<span style="display:inline-block">אצל לירי, הדור השלישי של דיאנה רום</span><br><span style="display:inline-block">הלחמת ריסים טבעית</span> <span aria-hidden="true">|</span> <span style="display:inline-block">הלחמה קלאסית</span> <span aria-hidden="true">|</span> <span style="display:inline-block">הלחמת ריסים בשיטת נפח</span> <span aria-hidden="true">|</span> <span style="display:inline-block">מילוי ריסים</span>',
  lead='יש משהו יפה בעסק משפחתי שגדל יחד עם הדורות שלו.',
  lead_more=['באוגוסט 2026 הצטרפה לירי, הבת של מיכל והנכדה של דיאנה, לעשייה המקצועית בקליניקה והביאה איתה תחום נוסף מעולם האסתטיקה: הלחמת ריסים.',
             'זהו תחום שמשלב עבודה מדויקת, סבלנות, הבנה של מבנה העין וחוש אסתטי. כל שינוי קטן באורך, בעובי או בצורת הריסים יכול להשפיע על המראה כולו.',
             'אצל לירי אפשר לבחור בין מראה טבעי ועדין לבין מראה מלא ומודגש יותר, בהתאמה למבנה העיניים, לתווי הפנים ולסגנון האישי שלך.'],
  kwline=['הדגשת העיניים', 'התאמה למבנה העין', 'מראה טבעי או מלא', 'דיוק ועדינות', 'יופי שנשאר גם בשגרת היומיום'],
  facts=[('המטפלת', 'לירי'), ('הסגנונות', 'הלחמה קלאסית והלחמת נפח'), ('התחזוקה', 'מילוי ריסים מדי שלושה שבועות')],
  about=('הלחמת ריסים', 'האמנות שבפרטים הקטנים',
    ['הריסים הם חלק קטן מתווי הפנים, אבל יש להם השפעה גדולה על המבט ועל האופן שבו העיניים נראות.',
     'הלחמת ריסים היא טכניקה שבה מצמידים תוספות ריסים לריסים הטבעיים באמצעות דבק ייעודי. העבודה מתבצעת באופן פרטני ומאפשרת לשלוט באורך, בעובי, בקימור ובמידת הנפח של הריסים.',
     'הבחירה בין הסגנונות השונים מתחילה בהסתכלות על מבנה העין, על כיוון הצמיחה הטבעי של הריסים ועל המראה שאת אוהבת.',
     'יש נשים שאוהבות את המראה העדין של מסקרה טובה, ויש מי שמעדיפות עיניים מודגשות וריסים בעלי נוכחות.',
     'הלחמת ריסים מאפשרת ליהנות מהמראה הזה גם בשגרת היומיום, מהרגע שקמים בבוקר.'],
    ['הלחמת ריסים', 'הלחמת ריסים טבעית', 'הלחמת ריסים עפולה', 'הלחמת ריסים נוף הגליל']),
  about_split=3,
  who_e='סגנונות ההלחמה', who_h='לכל זוג עיניים יש אופי משלו',
  who=[('הלחמת ריסים קלאסית', 'בשיטה הקלאסית מצמידים ריס אחד לכל ריס טבעי.<br>המראה המתקבל עדין, נקי ואלגנטי, עם הדגשה של האורך והקימור הטבעיים של הריסים.<br>מתאים במיוחד למי שאוהבת הלחמת ריסים במראה טבעי.', ''),
       ('הלחמת ריסים בשיטת נפח', 'בשיטה זו מצמידים מספר ריסים דקים לריס טבעי אחד, תוך התאמת המשקל והעובי למצב הריסים הטבעיים.<br>הטכניקה מאפשרת ליצור מראה עשיר, מלא ומודגש יותר, ולהתאים את מידת הנפח לסגנון האישי שלך.', ''),
       ('מילוי ריסים', 'הריסים הטבעיים שלנו מתחדשים ונושרים כחלק ממחזור הצמיחה שלהם, ואיתם נושרות גם תוספות הריסים.<br>במפגש המילוי משלימים את הריסים שנשרו, כדי לשמור על מראה מלא ואחיד לאורך זמן.', '')],
  how_h='ריס אחר ריס',
  how_intro='הלחמת ריסים היא עבודה עדינה הדורשת ריכוז, סבלנות ותשומת לב לפרטים הקטנים.',
  flow=[('היכרות ובחירת הסגנון', 'לירי תכיר את מבנה העיניים שלך, את הריסים הטבעיים ואת המראה שאת מעוניינת ליצור. יחד תבחרו את האורך, הקימור, העובי ומידת הנפח.'),
        ('ניקוי והכנה', 'ניקוי יסודי של הריסים והפרדה עדינה של הריסים התחתונים, כהכנה לעבודה.'),
        ('הלחמת הריסים', 'העבודה מתבצעת כשהעיניים עצומות, תוך הצמדה מדויקת של תוספות הריסים והתאמתן לריסים הטבעיים. זה הזמן שלך לעצום עיניים, לנוח ואפילו להירדם קצת.'),
        ('סיום והדרכה', 'בסיום לירי תסרק את הריסים, תבחן את המראה הסופי ותסביר לך כיצד לטפל בהם בבית ולשמור עליהם עד למפגש המילוי הבא.')],
  many_h='גם לריסים יש מחזור חיים משלהם', many_big='כל 3 שבועות',
  many_p='<b>מילוי ריסים מדי 3 שבועות</b><br>הריסים הטבעיים נמצאים בתהליך מתמשך של צמיחה, נשירה והתחדשות.<br>כדי לשמור על מראה מלא ומטופח, אנחנו ממליצות להגיע למילוי אחת לשלושה שבועות.<br><b>הלחמת ריסים ראשונה:</b> בין שעה וחצי לשעתיים וחצי.<br><b>מילוי ריסים:</b> בין שעה לשעה וחצי.<br>משך העבודה תלוי בכמות הריסים הטבעיים, בסגנון ההלחמה ובמצב הריסים במועד ההגעה.<br>לאחר שלושה שבועות, בהתאם למדיניות המילוי שלנו, נדרש סט חדש.',
  after_h='לשמור על הריסים גם בבית',
  after_p='תחזוקה נכונה של הריסים מסייעת לשמור על מראה ההלחמה ועל ניקיון אזור העיניים.<br>לירי תדריך אותך באופן אישי לגבי ניקוי הריסים, סירוק עדין, שימוש במוצרי איפור והסרת איפור באזור העיניים.<br>חשוב להימנע ממשיכה של הריסים ומשפשוף אגרסיבי של העיניים.',
  after=[],
  special=dict(eyebrow='הכירי את לירי', h2='דור שלישי של אהבה לאסתטיקה',
    p='בשנת 1994 התחיל הסיפור של דיאנה רום. מאז המשפחה גדלה, הקליניקה התפתחה ותחומי העשייה שלה התרחבו.</p><p>היום אנחנו חמש נשים משלושה דורות, כשכל אחת מביאה אל הבית הזה את העולם המקצועי שלה, את הידע שלה ואת נקודת המבט האישית שלה.</p><p>לירי ממשיכה את הסיפור המשפחתי דרך עולם הלחמת הריסים, תחום שבו דיוק, אסתטיקה ותשומת לב לפרטים נפגשים.</p><p>יש משהו מרגש בלראות דור נוסף מוצא את המקום שלו בתוך הבית המקצועי שיצרנו לאורך השנים.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה הלחמת ריסים?', 'טכניקה אסתטית שבה מצמידים תוספות ריסים לריסים הטבעיים באמצעות דבק ייעודי, במטרה להעניק להם אורך, נפח וקימור בהתאם למראה הרצוי.'),
       ('מה ההבדל בין הלחמת ריסים קלאסית להלחמת נפח?', 'בהלחמה קלאסית מצמידים תוספת אחת לכל ריס טבעי, ליצירת מראה עדין וטבעי. בהלחמת נפח משתמשים במספר ריסים דקים על ריס טבעי אחד, ליצירת מראה מלא ומודגש יותר.'),
       ('כמה זמן הלחמת ריסים מחזיקה?', 'ההלחמה מחזיקה מספר שבועות, בהתאם למחזור הצמיחה הטבעי של הריסים ולאופן התחזוקה שלהם. לשמירה על מראה מלא אנחנו ממליצות על מילוי מדי שלושה שבועות.'),
       ('האם הלחמת ריסים פוגעת בריסים הטבעיים?', 'התאמה נכונה של אורך ומשקל התוספות, עבודה מקצועית ותחזוקה נכונה מסייעות להפחית את העומס על הריסים הטבעיים. עם זאת, הלחמה עלולה במקרים מסוימים לגרום להיחלשות הריסים, לנשירה או לרגישות לדבק.'),
       ('כמה זמן לוקחת הלחמת ריסים?', 'הלחמה ראשונה אורכת בין שעה וחצי לשעתיים וחצי. מפגש מילוי אורך בדרך כלל בין שעה לשעה וחצי.'),
       ('האם אפשר להגיע עם עדשות מגע?', 'מומלץ להסיר את עדשות המגע לפני תחילת ההלחמה ולהביא משקפיים למפגש.'),
       ('אפשר להתאפר אחרי הלחמת ריסים?', 'אפשר לשלב איפור עיניים בהתאם להנחיות שתקבלי בסיום הטיפול. חשוב לבחור מוצרים המתאימים לתוספות הריסים ולהסיר את האיפור בעדינות.'),
       ('האם הלחמת ריסים מתאימה לעיניים רגישות?', 'רגישות בעיניים, אלרגיה לדבקים או דלקת באזור העין מחייבות בירור מקדים. במקרה של רגישות קיימת חשוב לעדכן את לירי לפני קביעת הטיפול.')],
  rel_h='עוד טיפולים בקליניקה',
  end_h='הפרטים הקטנים שעושים את ההבדל',
  end_p='מראה טבעי ועדין או ריסים מלאים ומודגשים, הבחירה היא שלך. לירי תעזור לך למצוא את הסגנון שמתאים לעיניים שלך ולאופן שבו את אוהבת להיראות.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. הלחמת ריסים בעמק יזרעאל, בקרבת עפולה, נוף הגליל, טבעון ורמת ישי. מגיעות אלינו גם מחיפה, מהקריות, מנשר ומאזור משגב.',
  short='יש משהו יפה בעסק משפחתי שגדל יחד עם הדורות שלו.')

P['bride'].update(
  h1='טיפול יופי וזוהר לפנים', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px"><bdi dir="ltr">CASMARA</bdi> | מסכת זהב 24 קראט</span>',
  sub='<span style="display:inline-block">קוסמטיקה ספרדית מקצועית</span> <span aria-hidden="true">|</span> <span style="display:inline-block">טיפול פנים מפנק</span> <span aria-hidden="true">|</span> <span style="display:inline-block">טיפול פנים לכלות</span> <span aria-hidden="true">|</span> <span style="display:inline-block">הכנה לאירועים</span>',
  lead='יש משהו שאנחנו אוהבות במיוחד ברגע שבו אישה פוקחת את העיניים בסיום טיפול, מסתכלת במראה ומבחינה בשינוי.',
  lead_more=['לפעמים כל מה שהעור צריך הוא שעה אחת של טיפול מדויק, רכיבים פעילים שנבחרו בקפידה והרבה תשומת לב.',
             'טיפול היופי והזוהר של מעבדת ' + L('CASMARA') + ' הספרדית משלב אמפולה מרוכזת של רכיבים פעילים עם אחת ממסכות הפנים המזוהות עם החברה: מסכת אצות המכילה אבקת זהב 24 קראט.',
             'השילוב נועד להעניק לעור לחות, חיוניות, מראה מוצק יותר וזוהר שניתן להבחין בו כבר בסיום הטיפול.'],
  kwline=['הענקת לחות והזנה', 'שיפור מראה המוצקות של העור', 'שיפור מראה מרקם העור', 'גוון אחיד', 'חיוניות וזוהר'],
  facts=[('המעבדה', L('CASMARA') + ', ספרד'), ('המסכה', 'אצות ים וזהב 24 קראט'), ('מטרת הטיפול', 'הזנה, לחות, מיצוק וזוהר'), ('מתי', 'לאורך כל השנה, גם לפני חתונות ואירועים')],
  about=('טיפול יופי לפנים', 'בין אצות הים לזהב 24 קראט',
    ['עולם הקוסמטיקה המקצועית שואב השראה כבר שנים מעולם הים. אצות ימיות משתלבות בפורמולות קוסמטיות בזכות הרכיבים המצויים בהן והיכולת שלהן לתרום ללחות העור.',
     'מעבדת ' + L('CASMARA') + ' הספרדית פיתחה טכנולוגיה של מסכות אצות מסוג ' + L('Peel-Off') + ', המשלבות רכיבים פעילים עם מרקם ייחודי וחוויית טיפול שונה.',
     'מסכת הזהב משלבת אבקת זהב 24 קראט, מינרלים ותמצית אצות ים, בפורמולה המיועדת להענקת לחות, רעננות ושיפור מראה המוצקות והחיוניות של העור.',
     'לפני הנחת המסכה אנחנו עובדות עם אמפולה מרוכזת, כחלק מתהליך ההזנה והטיפוח של העור.',
     'במגע עם הפנים, המסכה מקבלת בהדרגה את צורתן המדויקת, מתקשה ועוטפת את העור בתחושה נעימה של קרירות.',
     'בסיום היא מוסרת בשלמותה, בתנועה אחת.',
     'זה אחד הרגעים היפים בטיפול. העור מרגיש רענן, רך ונעים יותר, והמראה שלו עשוי להיות חלק, אחיד וקורן.'],
    ['טיפול יופי לפנים', 'טיפול פנים מפנק', 'מסכת זהב לפנים', 'טיפול פנים לכלה', 'טיפול פנים לפני אירוע', 'CASMARA']),
  about_split=3,
  who_e='למי הטיפול מתאים?', who_h='יש הרבה סיבות טובות לשעה כזאת',
  who=[('טיפול פנים מפנק בשגרת החיים', 'בין העבודה, הבית וכל מה שממלא את היומיום, שעה של טיפול פנים מקצועי יכולה להיות זמן נעים במיוחד.<br>טיפול הזוהר של ' + L('CASMARA') + ' מתאים למי שמעוניינת להעניק לעור לחות, לשפר את מראהו וליהנות מחוויית טיפוח שמשלבת מקצועיות ופינוק.', ''),
       ('טיפול פנים לכלות', 'ההכנות לחתונה כוללות אינספור פרטים, ולמראה העור יש חלק משמעותי בתמונה הגדולה.<br>טיפול הזוהר מעניק לעור מראה רענן ומלא לחות, ויכול ליצור בסיס נעים וחלק יותר לאיפור הכלה.', ''),
       ('טיפול פנים לפני אירוע', 'חתונה, בת מצווה, יום הולדת, אירוע משפחתי או ערב מיוחד.<br>מסכת הזהב של ' + L('CASMARA') + ' היא אחת האפשרויות שאנחנו אוהבות להציע כשאת רוצה להגיע לאירוע עם עור מטופח, חיוני וקורן.', ''),
       ('עור עייף ודהוי', 'תקופות של עומס, שינה לא מספקת, שינויים במזג האוויר ויובש יכולים להשפיע על מראה העור.<br>הטיפול מתמקד בהענקת לחות והזנה, בשיפור המרקם ובהחזרת מראה רענן וחיוני.', '')],
  how_h='שעה שמוקדשת כולה לעור שלך',
  flow=[('היכרות עם העור', 'נתחיל בהסתכלות על מצב העור, רמת הלחות שלו, רגישותו והמטרה שלשמה הגעת.'),
        ('ניקוי והזנה מרוכזת', 'נכין את העור באמצעות ניקוי מקצועי ונשלב אמפולה מרוכזת של רכיבים פעילים מבית ' + L('CASMARA') + ', המיועדת להעניק לעור הזנה ולשפר את מראה החיוניות והמוצקות שלו.'),
        ('מסכת זהב 24 קראט', 'מסכת האצות נמרחת על הפנים ומתקשה בהדרגה, תוך התאמה לקווי המתאר שלהן. בזמן שהמסכה מונחת על העור, אפשר לעצום עיניים, לנוח וליהנות מתחושת הקרירות הנעימה שלה. בסיום אנחנו מסירות אותה בשלמותה.'),
        ('לחות והשלמת הטיפול', 'את הטיפול אנחנו מסיימות עם תכשירים המותאמים לעור, להשלמת ההזנה, להענקת לחות ולשמירה על מראה רענן וקורן.')],
  many_h='לפעמים שעה אחת מספיקה', many_big='שעה אחת',
  many_p='טיפול היופי והזוהר של ' + L('CASMARA') + ' מתאים גם כטיפול בודד, כחלק משגרת הטיפוח או לקראת אירוע מיוחד.<br>אפשר לשלב אותו בין טיפולים מקצועיים נוספים בקליניקה, בהתאם למצב העור ולמטרות הטיפוח שלך.<br>לקראת חתונה או אירוע, נתאים יחד את מועד הטיפול לרגישות העור ולתאריך האירוע.',
  after_h='לשמור על הזוהר גם בבית',
  after_p='טיפול הזוהר הוא טיפול קוסמטי בלתי פולשני, שבדרך כלל מאפשר לחזור לשגרה מיד לאחריו.<br>בסיום הטיפול תקבלי מאיתנו הנחיות אישיות לשמירה על הלחות, לטיפוח העור ולהגנה מהשמש.<br>לקראת אירועים נתייחס גם להכנת העור לאיפור, בהתאם למועד האירוע ולתגובת העור.',
  after=[],
  special=dict(eyebrow='טיפולי פנים לכלות', h2='עור יפה ביום החתונה מתחיל הרבה לפני',
    p='אחרי יותר משלושה עשורים של עבודה עם נשים, אנחנו יודעות כמה משמעות יש לתכנון נכון של טיפוח העור לקראת אירוע גדול.</p><p>לכל כלה יש עור אחר. לפעמים המטרה היא לטפל בפיגמנטציה, לפעמים לשפר את המרקם, להתמודד עם פצעונים או להעניק לעור לחות וגמישות.</p><p>לכלות שמעוניינות בתהליך מקיף יותר, אנחנו ממליצות להתחיל את ההכנות כמה חודשים לפני החתונה.</p><p>כך ניתן לבנות סדרת טיפולים אישית, להכיר את תגובת העור ולבחור את התזמון הנכון לכל טיפול.</p><p>את טיפול היופי והזוהר של ' + L('CASMARA') + ' אנחנו אוהבות לשלב לקראת החתונה עצמה, כשלב האחרון בהכנת העור לקראת האיפור והאירוע.</p><p>בקליניקה ניתן לשלב גם הלחמת ריסים אצל לירי, ולתכנן יחד את מועדי הטיפולים לקראת היום הגדול.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה טיפול הזוהר של ' + L('CASMARA') + '?', 'טיפול פנים מקצועי המשלב אמפולה מרוכזת של רכיבים פעילים ומסכת אצות המכילה אבקת זהב 24 קראט, מינרלים ותמצית אצות ים. הטיפול מיועד להענקת לחות, הזנה, שיפור מראה המוצקות וזוהר.'),
       ('מה היתרון של מסכת זהב לפנים?', 'מסכת הזהב של ' + L('CASMARA') + ' משלבת מספר רכיבים קוסמטיים בפורמולה המיועדת לשיפור מראה החיוניות, הלחות והמוצקות של העור. השפעת הטיפול מבוססת על הפורמולה השלמה ועל שילוב הרכיבים שבה.'),
       ('האם הטיפול מתאים לפני חתונה?', 'בהחלט. טיפול הזוהר מתאים כחלק מהכנת העור לאיפור הכלה וליום החתונה. לכלות המעוניינות בשיפור משמעותי יותר של איכות העור, ניתן לבנות תהליך טיפולי המתחיל מספר חודשים מראש.'),
       ('כמה זמן לפני אירוע כדאי לעשות טיפול פנים?', 'התזמון תלוי במצב העור, ברגישותו ובהיכרות הקודמת שלו עם הטיפול. מומלץ לתאם מראש, במיוחד לקראת חתונה או אירוע חשוב.'),
       ('האם יש אדמומיות אחרי הטיפול?', 'הטיפול נחשב עדין ובדרך כלל אינו מצריך זמן החלמה. בעור רגיש עשויה להופיע תגובה זמנית לרכיבים הפעילים, ולכן חשוב להתאים את הטיפול באופן אישי.'),
       ('האם אפשר להתאפר אחרי הטיפול?', 'בדרך כלל ניתן להתאפר לאחר הטיפול, בהתאם לתגובת העור ולהנחיות שתקבלי בקליניקה.'),
       ('האם אפשר לשלב טיפול פנים והלחמת ריסים?', 'כן. לירי מציעה טיפולי הלחמת ריסים באותה קליניקה. נתאם יחד את סדר הטיפולים ואת המרווחים המתאימים ביניהם.'),
       ('האם צריך אירוע מיוחד כדי להגיע לטיפול?', 'טיפול היופי והזוהר מתאים לאורך כל השנה, גם כחלק משגרת טיפוח קבועה וגם כשמתחשק לך להקדיש לעצמך שעה נעימה של טיפול מקצועי.')],
  rel_h='עוד טיפולים בקליניקה',
  end_h='גם יום רגיל הוא סיבה טובה',
  end_p='מאז 1994 אנחנו עוסקות ביופי, באסתטיקה ובטיפוח מקצועי של העור.<br><br>אחד הדברים שאנחנו אוהבות בעבודה שלנו הוא המפגש בין ידע מקצועי לבין ההנאה הפשוטה שבטיפוח. שעה טובה בקליניקה, עור שמרגיש נעים ומבט במראה שעושה לך טוב.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='יש משהו שאנחנו אוהבות במיוחד ברגע שבו אישה פוקחת את העיניים בסיום טיפול.')

P['acne'].update(
  h1='טיפול באקנה', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">לנוער ולחיילים</span>',
  sub='<span style="display:inline-block">עור שמשתנה, ידע שנשאר לכל החיים</span><br><span style="display:inline-block">טיפולי פנים לנוער</span> <span aria-hidden="true">|</span> <span style="display:inline-block">אקנה הורמונלי</span> <span aria-hidden="true">|</span> <span style="display:inline-block">ניקוי עמוק</span> <span aria-hidden="true">|</span> <span style="display:inline-block">קומדונים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">פיגמנטציה</span> <span aria-hidden="true">|</span> <span style="display:inline-block">צלקות אקנה</span>',
  lead='גיל ההתבגרות מביא איתו הרבה שינויים, והעור הוא לעיתים הראשון לספר עליהם.',
  lead_more=['פצעון קטן הופך לפעמים לתקופה שלמה שבה המראה במראה מעסיק אותנו יותר ממה שהיינו רוצות. פתאום יש אינספור המלצות ברשת, תכשירים שמבטיחים תוצאות מהירות והרבה שאלות לגבי הדרך הנכונה לטפל בעור.',
             'במשך יותר משלושה עשורים אנחנו מלוות נערות ונערים בתהליכים האלה.',
             'המטרה שלנו היא לטפל בעור, ובאותה הזדמנות ללמד את מי שנמצא מולנו להכיר אותו, להבין את השינויים שהוא עובר ולרכוש הרגלי טיפוח נכונים שילוו אותו גם בבגרות.'],
  kwline=['איזון הפרשת השומן', 'ניקוי נקבוביות', 'טיפול בעור הנוטה לאקנה', 'חיזוק מחסום העור', 'הבהרת כתמים', 'שיפור מרקם העור'],
  facts=[('למי', 'נערות, נערים, חיילים וחיילות'), ('מטרות הטיפול', 'ניקוי עמוק, איזון העור, טיפול באקנה ובכתמים'), ('בהמשך', 'טיפול בצלקות אקנה שקועות'), ('תדירות', 'טיפולי שגרה ומעקב בהתאמה אישית')],
  about=('טיפולי פנים לנוער', 'להבין את העור בגיל ההתבגרות',
    ['במהלך גיל ההתבגרות הגוף עובר שינויים הורמונליים המשפיעים, בין היתר, על פעילות בלוטות החלב בעור.',
     'ייצור מוגבר של שומן, הצטברות תאי עור וסתימת זקיקי השיער, לצד פעילות חיידקים ותהליכים דלקתיים, יכולים להוביל להופעת קומדונים, שחורים, פצעונים ואקנה.',
     'אקנה הוא מצב עור מורכב, שמושפע גם מגנטיקה, מפעילות הורמונלית ומגורמים נוספים.',
     'אחד הדברים הראשונים שחשוב לנו להסביר לנערות ולנערים שמגיעים אלינו הוא שעור עם אקנה זקוק ליחס עדין ומדויק. ניקוי אגרסיבי, שפשוף ושימוש מוגזם בחומרים מייבשים עלולים דווקא להגביר את הגירוי.',
     'בטיפולי האקנה שלנו אנחנו משלבות ניקוי מקצועי ועמוק של העור, רכיבים פעילים המותאמים למצבו, עבודה על איזון הפרשת השומן ותמיכה במחסום ההגנה הטבעי של העור.',
     'בהמשך, בהתאם להתקדמות, אנחנו מתייחסות גם לכתמים ולסימנים שנותרו בעקבות הפצעונים.'],
    ['טיפולי פנים לנוער', 'טיפול פנים לנערות', 'טיפול אקנה בפנים', 'טיפול אקנה מבוגרים', 'טיפול אקנה בגב', 'צלקות אקנה', 'חטטים']),
  about_split=3,
  who_e='למי הטיפול מתאים?', who_h='לכל גיל יש את האתגרים שלו',
  who=[('טיפולי פנים לנערות ולנערים', 'אקנה, עור שמן, נקבוביות חסומות, קומדונים, שחורים, פצעונים וכתמים שנותרו בעקבותיהם.<br>בגיל הזה אנחנו מקדישות חלק מהטיפול גם להסברים פשוטים על העור, על החומרים שבהם משתמשים ועל הדרך הנכונה לטפל בו בבית.', ''),
       ('טיפולי אקנה לחיילים ולחיילות', 'השירות הצבאי מביא איתו שינויים בשגרת החיים: שעות שינה משתנות, זיעה, חשיפה לשמש, מתח ולעיתים מעט מאוד זמן לטיפוח אישי.<br>אנחנו מתאימות את טיפולי הפנים ואת שגרת הטיפוח למציאות הזאת, גם עבור מי שמגיעים הביתה רק בסופי שבוע.', ''),
       ('אקנה בגיל מבוגר ואקנה הורמונלי', 'אקנה יכול להופיע גם שנים לאחר גיל ההתבגרות.<br>שינויים הורמונליים וגורמים נוספים עשויים להשפיע על הופעת פצעונים גם בגיל מבוגר. בהתאם למצב העור, אנחנו מתאימות את הטיפול ואת החומרים הפעילים לצרכיו.', ''),
       ('טיפול באקנה בגב', 'גם עור הגב עשוי להתמודד עם עודפי שומן, נקבוביות חסומות, פצעונים וכתמים. אנחנו מציעות טיפולים המותאמים גם לאזור הזה.', '')],
  how_h='קודם מכירות את מי שנמצא מולנו',
  how_intro='כל טיפול מתחיל בתשאול מעמיק ובהיכרות עם העור ועם האדם שמולנו.<br>אנחנו מתייחסות לשינויים הורמונליים, למצב הבריאותי והרגשי, לתרופות, לטיפולים קודמים ולשגרת הטיפוח הקיימת.<br>מתוך מגוון מעבדות הקוסמטיקה המקצועית שאיתן אנחנו עובדות, הטכנולוגיות הקיימות בקליניקה והניסיון שצברנו לאורך השנים, אנחנו בונות את הטיפול בהתאם למצב העור ביום ההגעה.',
  flow=[('היכרות ואבחון העור', 'בחינת סוג העור, רמת השומניות, הרגישות, סוג הפצעונים ומצב מחסום העור.'),
        ('ניקוי עמוק של העור', 'ניקוי מקצועי וטיפול בנקבוביות חסומות ובקומדונים, בהתאם למצב העור ולרמת הדלקתיות שלו.'),
        ('התאמת חומרים פעילים', 'שילוב תכשירים מקצועיים המיועדים לאיזון העור, להפחתת עודפי שומן, להרגעה ולתמיכה בתהליכי ההתחדשות שלו.'),
        ('שגרת טיפוח ביתית', 'התאמת שגרה פשוטה הכוללת ניקוי, טיפול והגנה על העור, עם הסבר על אופן השימוש בכל תכשיר.<br>במקרים של אקנה עמוק, כואב, דלקתי במיוחד או כזה שמותיר צלקות, נמליץ גם על ייעוץ אצל רופא עור.')],
  many_h='לומדים להכיר את העור לאורך הדרך', many_big='אישי',
  many_p='טיפול באקנה הוא תהליך אישי, וקצב ההתקדמות משתנה מאדם לאדם.<br>טיפולי הפנים לנוער ולחיילים אצלנו מתקיימים כחלק משגרת טיפוח ומעקב מקצועי.<br>את תדירות המפגשים אנחנו קובעות בהתאם למצב העור, לפעילות האקנה, לתגובה לחומרים הפעילים ולהתמדה בשגרת הטיפוח הביתית.<br>ככל שאנחנו מכירות טוב יותר את העור ואת האופן שבו הוא מגיב, אנחנו יכולות לדייק את הטיפולים ואת שגרת הבית.',
  after_h='העבודה בבית חשובה בדיוק כמו העבודה בקליניקה',
  after_p='להרגלים היומיומיים יש משמעות רבה בטיפול בעור הנוטה לאקנה.<br>אנחנו מעניקות הדרכה אישית לגבי ניקוי נכון של העור, שימוש בחומרים פעילים, לחות, הגנה מהשמש והרגלים שעשויים לסייע בהפחתת גירויים.<br>גם בין המפגשים אנחנו כאן לשאלות, להתייעצות ולהתאמת שגרת הטיפוח בהתאם לשינויים בעור.',
  after=[],
  special=dict(eyebrow='הורים ובני נוער', h2='לפעמים צריך גם מישהי שתעשה סדר',
    p='עולם הטיפוח של בני הנוער השתנה מאוד בשנים האחרונות. הרשתות החברתיות מלאות בהמלצות על חומצות, סרומים, רטינול ומוצרים שמיועדים לעיתים לעור בוגר הרבה יותר.</p><p>כחלק מהטיפול אנחנו עוזרות להבין אילו מוצרים באמת מתאימים לעור בגיל הזה, מה כדאי לשלב בשגרת הטיפוח ואילו חומרים עלולים להיות מיותרים או לגרום לגירוי.</p><p>הטיפולים בנוער מתקיימים בליווי הורה. אנחנו מסבירות את התהליך, עונות על שאלות ומתאמות ציפיות לפני שמתחילים.</p><p>חשוב לנו ששגרת הטיפוח תהיה פשוטה, הגיונית וכזאת שאפשר באמת להתמיד בה.</p><p><b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:22px">כשהפצעונים חולפים, לפעמים נשאר הסיפור שלהם</b></p><p>גם לאחר שהאקנה נרגע, העור עשוי לשאת סימנים מאותה תקופה.</p><p>כתמים חומים, אדמומיות, שינויים בגוון העור וצלקות אקנה שקועות הם מצבים שונים, וכל אחד מהם מצריך התייחסות טיפולית אחרת.</p><p>בשלב הראשון אנחנו מתמקדות באקנה הפעיל ובאיזון העור. לאחר שהמצב מתייצב, ניתן לבחון את האפשרויות לטיפול בסימנים ובצלקות שנותרו.</p><p><b style="display:block;font-weight:600;font-size:19px;margin-top:10px">הבהרת כתמים לאחר אקנה</b>טיפולים המשלבים רכיבים פעילים ופרוטוקולים מקצועיים, במטרה להפחית את נראות הפיגמנטציה ולשפר את אחידות הגוון.</p><p><b style="display:block;font-weight:600;font-size:19px;margin-top:10px">טיפול בצלקות אקנה שקועות</b>בקליניקה אנחנו מציעות סדרת טיפולים ייעודית המשלבת ' + L('RF') + ' גלי רדיו במכשיר ' + L('Divine PRO') + ' ופילינג מקצועי, בהתאם לסוג הצלקת ולמצב העור.</p><p>הטיפולים נועדו לעודד תהליכי התחדשות וארגון מחדש של הקולגן, לשפר את מרקם העור ולהפחית את נראות הצלקות בהדרגה.</p><p><a href="rf-radio-frequency.html" style="text-decoration:underline">לקריאה נוספת על טיפול בצלקות אקנה באמצעות ' + L('RF') + '</a>'),
  ba=dict(eyebrow='תוצאות של מטופלות שלנו', h2='שנה וקצת. הרבה התמדה. תהליך אחד משמעותי.', p='מאחורי התמונות האלה יש יותר משנה של עבודה משותפת, טיפולים מקצועיים בקליניקה, התמדה בשגרת הטיפוח הביתית ומעקב לאורך הדרך. תמונות לפני ואחרי מתעדות שני רגעים בתוך תהליך ארוך יותר. הן מאפשרות לראות את השינויים במרקם העור, בגוון ובמראה הכללי שלו. מבחינתנו, יש ערך גדול גם לדרך שנעשית בין שתי התמונות.<br><em>התמונות מציגות תוצאות של טיפול אישי. משך התהליך ומידת השיפור משתנים בהתאם למצב העור ולתגובתו לטיפול.</em>', pairs=[('מיושר/acne1-before','מיושר/acne1-after','מהצד'), ('מיושר/acne2-before','מיושר/acne2-after','מהצד השני')]),
  faq_h='קצת יותר לעומק',
  faq=[('מאיזה גיל אפשר להתחיל טיפולי פנים לנוער?', 'אפשר להגיע כשהעור מתחיל לעבור שינויים שמצריכים התייחסות מקצועית, כמו הופעת קומדונים, פצעונים או אקנה. ההתאמה נעשית בהתאם לגיל, למצב העור ולשלב ההתפתחות.'),
       ('מה גורם לאקנה בגיל ההתבגרות?', 'אקנה מושפע משילוב של שינויים הורמונליים, פעילות מוגברת של בלוטות החלב, חסימת זקיקי השיער, פעילות חיידקים ותגובה דלקתית. גם לגנטיקה יש השפעה.'),
       ('כל כמה זמן צריך להגיע לטיפול פנים לאקנה?', 'תדירות הטיפולים משתנה בהתאם למצב העור, לסוג האקנה ולתגובה לטיפול. אנחנו קובעות אותה באופן אישי ומעדכנות בהתאם להתקדמות.'),
       ('האם צריך לקנות הרבה מוצרי טיפוח?', 'אנחנו מאמינות בשגרת טיפוח ממוקדת, הכוללת את התכשירים שהעור באמת צריך. המטרה היא ליצור שגרה פשוטה שאפשר להתמיד בה לאורך זמן.'),
       ('האם הורה צריך להגיע לטיפול?', 'כן. טיפולי פנים לבני נוער מתקיימים בליווי הורה, תוך הסבר על התהליך, על מטרות הטיפול ועל שגרת הטיפוח הביתית.'),
       ('האם אתן מטפלות גם באקנה של מבוגרות?', 'בהחלט. אנחנו מציעות טיפולים קוסמטיים מותאמים גם לעור בוגר הנוטה לאקנה ולאקנה הורמונלי, בהתאם למצב העור ובשילוב ייעוץ רפואי בעת הצורך.'),
       ('האם אפשר לטפל באקנה בגב?', 'כן. ניתן להתאים טיפולים מקצועיים גם לעור הגב, בהתאם לסוג הפצעונים, לרמת הרגישות ולמצב העור.'),
       ('מה ההבדל בין כתמי אקנה לצלקות אקנה?', 'כתמים לאחר אקנה הם שינויים בגוון העור, בעוד שצלקות שקועות נוצרות בעקבות שינויים במבנה הרקמה. לכל אחד מהמצבים נדרשת גישה טיפולית שונה.'),
       ('האם אפשר לטפל בצלקות כשהאקנה עדיין פעיל?', 'בדרך כלל השלב הראשון הוא טיפול באקנה הפעיל. לאחר שהעור מתייצב, ניתן לבחון התאמה לטיפולים ממוקדים בצלקות ובשינויי המרקם.'),
       ('האם טיפול פנים מחליף טיפול אצל רופא עור?', 'טיפולי פנים מקצועיים יכולים להשתלב לצד טיפול דרמטולוגי ולסייע בטיפוח עור הנוטה לאקנה. אקנה משמעותי, כואב, מתמשך או כזה שמותיר צלקות מצריך הערכה של רופא עור.')],
  rel_h='עוד טיפולים בקליניקה',
  end_h='הרגלים טובים מתחילים בגיל צעיר',
  end_p='מאז 1994 אנחנו פוגשות נשים, נערות ונערים בשלבים שונים בחיים. אחד הדברים שאנחנו אוהבות במיוחד הוא לראות בני נוער לומדים להכיר את העור שלהם ומפתחים עצמאות וביטחון בטיפול בו.<br><br>הידע הזה נשאר איתם הרבה אחרי גיל ההתבגרות.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעים אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='גיל ההתבגרות מביא איתו הרבה שינויים, והעור הוא לעיתים הראשון לספר עליהם.')

P['before'].update(
  h1='BEFORE AGING', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">טיפולי פנים לגיל <bdi dir="ltr">25–30</bdi></span>',
  sub='<span style="display:inline-block">הבסיס לעור בריא לאורך שנים</span><br><span style="display:inline-block">טיפוח מקצועי</span> <span aria-hidden="true">|</span> <span style="display:inline-block">קמטוטים ראשונים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">הבהרת כתמים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">לחות</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='בסביבות גיל 25 מתחיל פרק חדש במערכת היחסים שלנו עם העור.',
  lead_more=['פתאום אנחנו מבחינות בקו דק ליד העין, בכתם קטן על הלחי שלא היה שם קודם, או בתחושה שהעור זקוק לקצת יותר לחות מבעבר.',
             'אלה שינויים טבעיים, שמתרחשים בקצב שונה אצל כל אחת מאיתנו.',
             'מתוך ההיכרות שלנו עם נשים ועם העור שלהן לאורך יותר משלושה עשורים, יצרנו את ' + L('BEFORE AGING') + ', טיפול שמתמקד בצרכים של העור בשלב הזה של החיים, תוך מחשבה על הבריאות והאיכות שלו גם בעוד עשר ועשרים שנה.'],
  kwline=['חיזוק מחסום העור', 'תמיכה בהתחדשות התאים', 'שיפור מרקם העור', 'שמירה על הלחות והגמישות', 'הבהרת כהויות', 'מניעת הזדקנות מוקדמת של העור'],
  facts=[('למי', 'בעיקר לנשים בגילאי ' + L('25–30')), ('מטרות הטיפול', 'לחות, חידוש ושיפור מרקם העור'), ('התייחסות ממוקדת', 'כהויות, פיגמנטציה וקמטוטים ראשונים'), ('תדירות', 'טיפולי שגרה בהתאמה אישית')],
  about=('טיפול פנים בגיל 25', 'השנים שבהן נבנים הרגלי הטיפוח שלנו',
    ['שנות העשרים הן תקופה מעניינת מבחינת העור. אצל חלק מהנשים הוא עדיין מתמודד עם פצעונים ושומניות, ואצל אחרות מתחילים להופיע יובש, כתמים ראשונים ושינויים עדינים במרקם.',
     'החשיפה המצטברת לשמש, שינויים הורמונליים, שעות השינה ואורח החיים מתחילים לתת את אותותיהם.',
     'בשלב הזה יש משמעות גדולה לבחירה נכונה של חומרי טיפוח, לשמירה על מחסום העור, להגנה מהשמש ולתמיכה ביכולת הטבעית של העור לשמור על הלחות שלו.',
     'זו גם נקודת התחלה מצוינת להכיר את גישת ה-' + L('Skin Longevity') + ', שמתמקדת בטיפוח בריאות העור לאורך שנים.',
     'הטיפול בקליניקה משלב ניקוי עמוק, חומרים פעילים ממעבדות קוסמטיקה מקצועיות וטכנולוגיות שנבחרות בהתאם לצורכי העור.',
     'לצד העבודה עם הידיים, אנחנו משלבות מספר טכנולוגיות:',
     '<b style="display:block;font-weight:600;font-size:19px;margin-top:10px">אולטרסאונד קוסמטי</b>טכנולוגיה המשמשת לשילוב תכשירים ורכיבים פעילים במסגרת הטיפול המקצועי.',
     '<b style="display:block;font-weight:600;font-size:19px;margin-top:10px">טיפול חמצן לפנים</b>טיפול המתמקד ברענון העור, בהענקת לחות ובשיפור מראה החיוניות והזוהר.',
     '<b style="display:block;font-weight:600;font-size:19px;margin-top:10px">מסכת ' + L('LED') + ' לפנים</b>טכנולוגיית אור המשתלבת בטיפולי עור מקצועיים, בהתאם למצב העור ולמטרות הטיפול.',
     'בכל מפגש אנחנו בוחרות את השילוב המתאים לעור שלך באותו יום.'],
    ['טיפול פנים', 'טיפול פנים לגיל 25', 'טיפול חמצן לפנים', 'מסכת LED', 'קוסמטיקאית בעמק יזרעאל', 'Skin Longevity']),
  about_split=3,
  who_e='למי הטיפול מתאים?', who_h='השינויים הקטנים שמתחילים להופיע',
  who=[('כהויות ראשונות ופיגמנטציה', 'כתמים קטנים, שינויים בגוון העור וסימנים שנותרו בעקבות חשיפה לשמש או פצעונים.<br>הטיפול מתמקד בהבהרה הדרגתית, בשיפור אחידות הגוון ובהקניית הרגלים המסייעים לצמצום הופעת כתמים נוספים.', ''),
       ('קמטוטים ראשונים', 'הקווים העדינים שמתחילים להופיע סביב העיניים, במצח ובאזור החיוך.<br>בשלב הזה אנחנו מתמקדות בשמירה על הלחות, הגמישות ואיכות העור, תוך התייחסות לגורמים המשפיעים על הזדקנותו המוקדמת.', ''),
       ('לחות ומרקם העור', 'עור שמרגיש פחות רווי, נוטה ליובש, בעל מרקם לא אחיד או מראה עייף.<br>באמצעות חומרים פעילים וטכנולוגיות מותאמות אנחנו עובדות על שיפור הלחות, תמיכה במחסום העור והענקת מראה רענן, חלק וחיוני יותר.', '')],
  how_h='ההיכרות שלנו איתך היא חלק מהטיפול',
  how_intro='לכל אישה שמגיעה אלינו יש שגרת חיים אחרת, הרגלי טיפוח שונים ועור שמגיב בדרכו.<br>לפני שאנחנו מתחילות לעבוד, חשוב לנו להבין את התמונה הרחבה: שינויים הורמונליים, אורח חיים, מצב רגשי, שימוש בתרופות, רגישויות וטיפולים קודמים.<br>כל אלה עוזרים לנו לבחור את החומרים ואת הטכנולוגיות המתאימים לעור.',
  flow=[('שיחה ואבחון העור', 'נבחן את רמת הלחות, המרקם, הרגישות, אחידות הגוון ומצב מחסום העור.'),
        ('ניקוי עמוק והכנת העור', 'ניקוי מקצועי המותאם לסוג העור ולצרכיו, כהכנה להמשך הטיפול.'),
        ('חומרים פעילים וטכנולוגיות', 'שילוב של תכשירים ממעבדות הקוסמטיקה המקצועית שאיתן אנחנו עובדות, לצד אולטרסאונד, טיפול חמצן או מסכת ' + L('LED') + ', בהתאם למטרות הטיפול.'),
        ('הזנה, לחות והגנה', 'השלמת הטיפול באמצעות תכשירים המותאמים לעור, והדרכה אישית להמשך הטיפוח בבית.')],
  many_h='טיפוח כחלק משגרת החיים', many_big='אישי',
  many_p=L('BEFORE AGING') + ' הוא טיפול שגרה, המאפשר לנו להכיר את העור לאורך זמן וללוות את השינויים שמתרחשים בו.<br>תדירות המפגשים נקבעת בהתאם למצב העור, לעונות השנה, לשגרת הטיפוח הביתית ולמטרות שהגדרנו יחד.<br>עם הזמן, ככל שאנחנו מכירות טוב יותר את העור שלך ואת האופן שבו הוא מגיב, אנחנו מתאימות גם את הטיפולים ואת החומרים הפעילים שבהם נשתמש.',
  after_h='כמה מוצרים העור שלך באמת צריך?',
  after_p='עולם הטיפוח מציע היום כמעט אינסוף אפשרויות. חומצות, סרומים, רטינול, ויטמינים ומוצרים חדשים שנכנסים לשוק מדי שבוע.<br>אחד הדברים שאנחנו אוהבות לעשות בקליניקה הוא לעזור לך להבין מה מכל אלה באמת מתאים לעור שלך.<br>בגיל הזה אפשר לבנות שגרת טיפוח מצוינת סביב כמה עקרונות פשוטים: ניקוי מתאים, לחות, הגנה מהשמש ושילוב מדויק של חומרים פעילים בהתאם לצורך.<br>אנחנו מאמינות בשגרה שאפשר להתמיד בה, שמתאימה לחיים שלך ושמשתנה יחד עם העור לאורך השנים.',
  after=[],
  special=dict(eyebrow='טיפולי פנים לפי שלב בחיים', h2='העור משתנה, ואנחנו גדלות יחד איתו',
    p='במהלך השנים בנינו בקליניקה ארבעה טיפולי פנים מקצועיים, המתייחסים לצרכים המשתנים של העור בתקופות שונות בחיים.</p><p><b style="display:block;font-weight:600;font-size:19px;margin-top:10px">נוער וחיילים</b>טיפולי אקנה, ניקוי עמוק, איזון העור והקניית הרגלי טיפוח נכונים.</p><p><b style="display:block;font-weight:600;font-size:19px;margin-top:10px">' + L('BEFORE AGING') + '</b>התייחסות לשינויים הראשונים בעור, לחות, טקסטורה, כהויות וקמטוטים ראשונים.</p><p><b style="display:block;font-weight:600;font-size:19px;margin-top:10px">' + L('AGING TIME') + '</b>טיפולים המתמקדים בשינויים הורמונליים, פיגמנטציה, יובש, גמישות וקמטי עומק ראשונים.</p><p><b style="display:block;font-weight:600;font-size:19px;margin-top:10px">' + L("LET'S GLOW") + '</b>טיפוח מקצועי המותאם לצרכים המשתנים של העור בשלבים הבוגרים יותר של החיים.</p><p>הגיל משמש אותנו כנקודת התייחסות ראשונית. את הטיפול עצמו אנחנו בוחרות בהתאם למצב העור ולצרכים האישיים שלך.'),
  faq_h='קצת יותר לעומק',
  faq=[('מאיזה גיל כדאי להתחיל טיפולי פנים?', 'אפשר להתחיל לטפח את העור כבר בגיל ההתבגרות, בהתאם לצרכיו. טיפול ' + L('BEFORE AGING') + ' מיועד בעיקר לגילאי ' + L('25–30') + ', תקופה שבה עשויים להופיע שינויים ראשונים במרקם, בלחות ובאחידות הגוון.'),
       ('האם כדאי להתחיל טיפולי אנטי אייג\'ינג בגיל 25?', 'בגיל הזה אנחנו מתמקדות בעיקר בשמירה על בריאות העור, בהגנה מפני נזקי שמש, בלחות ובטיפוח המותאם לצרכים האישיים שלו. במידת הצורך ניתן לשלב חומרים פעילים וטכנולוגיות המתאימות לשינויים הראשונים בעור.'),
       ('מה זה ' + L('Skin Longevity') + '?', 'גישה מקצועית לטיפוח העור המתמקדת בשמירה על איכותו, בריאותו ותפקודו לאורך השנים, באמצעות הרגלי טיפוח נכונים, הגנה מהשמש וטיפולים המותאמים לצרכים המשתנים שלו.'),
       ('מה הכי חשוב בשגרת הטיפוח בגיל 25?', 'הגנה יומיומית מהשמש באמצעות קרם הגנה רחב טווח עם ' + L('SPF 30') + ' לפחות, לצד ניקוי עדין, לחות ושימוש בחומרים פעילים המותאמים לסוג העור.'),
       ('האם אפשר לטפל בפיגמנטציה בגיל צעיר?', 'בהחלט. פיגמנטציה יכולה להופיע בכל גיל ולהיות מושפעת מחשיפה לשמש, משינויים הורמונליים ומתהליכים דלקתיים בעור. בחירת הטיפול תלויה בסוג הכתמים ובגורמים להיווצרותם.'),
       ('האם הטיפול מתאים גם לעור שמן או לעור הנוטה לפצעונים?', 'הטיפול מותאם באופן אישי למצב העור. במקרים שבהם יש אקנה פעיל, נבחן אם נכון יותר לשלב טיפול ייעודי לעור הנוטה לאקנה.'),
       ('כל כמה זמן כדאי להגיע לטיפול פנים?', 'תדירות טיפולי ' + L('BEFORE AGING') + ' משתנה בהתאם למצב העור, לצרכיו ולשגרת הטיפוח שלך. בטיפול הראשון נבנה שגרת טיפולים המתאימה לך.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='העור שלך ילווה אותך כל החיים',
  end_p='מאז 1994 אנחנו מלוות נשים בגילאים שונים, מכירות את השינויים שעוברים על העור שלהן ורואות את המשמעות שיש להרגלי טיפוח שנבנים לאורך השנים.<br><br>' + L('BEFORE AGING') + ' הוא הזדמנות להתחיל את הדרך הזאת מתוך ידע, הבנה והיכרות עם העור שלך.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='בסביבות גיל 25 מתחיל פרק חדש במערכת היחסים שלנו עם העור.')

_bt2 = lambda x: '<b style="display:block;font-weight:600;font-size:19px;margin-top:10px">' + x + '</b>'
P['aging'].update(
  h1='AGING TIME', h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">טיפול בפיגמנטציה ובשינויים הורמונליים</span>',
  sub='<span style="display:inline-block">טיפוח מקצועי של העור בגילאי <bdi dir="ltr">30–40</bdi></span><br><span style="display:inline-block">הבהרת כתמים בפנים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">פיגמנטציה הורמונלית</span> <span aria-hidden="true">|</span> <span style="display:inline-block">כהויות מתחת לעיניים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">קמטים ראשונים</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='בשנות השלושים לחיים אנחנו מתחילות להכיר את העור שלנו קצת אחרת.',
  lead_more=['כתם קטן מופיע על הלחי אחרי היריון, העור מרגיש יבש יותר מבעבר, קמטים ראשונים מקבלים נוכחות והאזור שמתחת לעיניים נראה לפעמים עייף גם אחרי לילה של שינה טובה.',
             'השינויים האלה מספרים חלק מהסיפור של הגוף שלנו בתקופה הזאת.',
             'מתוך ההיכרות שלנו עם נשים ועם העור שלהן לאורך יותר משלושה עשורים, יצרנו את ' + L('AGING TIME') + ', טיפול המותאם לצרכים המשתנים של העור בשנות השלושים והארבעים המוקדמות.'],
  kwline=['שיפור אחידות גוון העור', 'הבהרת פיגמנטציה וכתמי שמש', 'תמיכה בהתחדשות התאים', 'חיזוק מחסום העור', 'שיפור הגמישות והמוצקות', 'לחות וחיוניות'],
  facts=[('למי', 'בעיקר לנשים בגילאי ' + L('30–40')), ('מטרות הטיפול', 'פיגמנטציה, יובש וחידוש העור'), ('התייחסות ממוקדת', 'כהויות מתחת לעיניים וקמטים ראשונים'), ('תדירות', 'טיפולי שגרה בהתאמה אישית')],
  about=('פיגמנטציה בפנים', 'העור זוכר יותר ממה שאנחנו חושבות',
    ['שנים של חשיפה לשמש, שינויים הורמונליים, הריונות, שינויים באורח החיים והנטייה הגנטית שלנו מקבלים בהדרגה ביטוי גם בעור.',
     'אחת התופעות שאנחנו פוגשות הרבה בתקופה הזאת היא פיגמנטציה.',
     'מלנין, הפיגמנט שמעניק לעור את צבעו, ממלא תפקיד חשוב בהגנה עליו מפני קרינת השמש. פעילות מוגברת או פיזור לא אחיד שלו יכולים להוביל להופעת כתמים ושינויים בגוון העור.',
     'כתמי שמש, כתמים בפנים אחרי לידה ומלזמה, המכונה לעיתים פיגמנטציה הורמונלית, נראים לפעמים דומים, אך עשויים להיווצר מסיבות שונות ולדרוש התייחסות טיפולית אחרת.',
     'ההבנה של מקור הכתמים היא חלק משמעותי בבחירת החומרים הפעילים והטכנולוגיות שבהם נשתמש.',
     'לצד הטיפול בפיגמנטציה, אנחנו מתמקדות בשיפור הלחות, באיכות העור, בגמישות שלו ובתהליכי ההתחדשות הטבעיים שלו.',
     'זו בדיוק התפיסה שעומדת בבסיס ' + L('Skin Longevity') + ': לטפח את העור מתוך הבנה של מה שמתרחש בו היום, ומתוך מחשבה על הבריאות שלו בשנים הבאות.',
     '<b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:10px">הידע שמאפשר לנו לבחור</b>',
     'אחד היתרונות של העבודה שלנו עם מגוון מעבדות קוסמטיקה מקצועיות הוא החופש לבחור מתוך עולמות שונים של ידע, פורמולות וטכנולוגיות.',
     'אנחנו עובדות עם מעבדות קוסמטיקה מפריז, מארצות הברית ומספרד, ומשלבות בטיפולי ' + L('AGING TIME') + ' מגוון אפשרויות:<br>• אולטרסאונד קוסמטי ומכשור אלקטרודי.<br>• טיפול חמצן לפנים.<br>• מסכת ' + L('LED') + '.<br>• מזותרפיה.<br>• ' + L('RF') + ' גלי רדיו.<br>• פילינג יהלום.<br>• הפעלת שרירי הפנים.<br>• הבזקי אור להבהרת כתמים, במקרים המתאימים.<br>• אלמנטים של חום וקור.',
     'לצד הטכנולוגיות, יש מקום משמעותי גם לעבודה עם הידיים, למגע ולהיכרות שלנו עם תגובת העור במהלך הטיפול.',
     'בכל מפגש אנחנו בוחרות את החומרים הפעילים ואת הטכנולוגיות בהתאם למצב העור באותו יום. לפעמים נרצה להתמקד בהבהרה, בפעם אחרת בהזנה, בלחות או בשיפור המרקם והמוצקות.'],
    ['פיגמנטציה בפנים', 'כתמים בפנים אחרי לידה', 'כתמים בפנים מהשמש', 'הבהרת כתמים בפנים', 'Skin Longevity']),
  about_split=3,
  who_e='למי הטיפול מתאים?', who_h='השינויים שאנחנו פוגשות בשנות השלושים',
  who=[('פיגמנטציה והבהרת כתמים בפנים', 'כתמי שמש, פיגמנטציה הורמונלית, מלזמה וכתמים שהופיעו במהלך ההיריון או לאחר הלידה.<br>הטיפול מתמקד בשיפור אחידות הגוון ובהבהרה הדרגתית של הכתמים, לצד התאמת שגרת טיפוח והגנה מהשמש.', ''),
       ('יובש וחוסר חיוניות', 'לפעמים העור זקוק ליותר לחות והזנה ממה שהספיק לו בעבר. הוא עשוי להרגיש מתוח, להיראות עייף או לאבד מהזוהר הטבעי שלו.<br>אנחנו מתמקדות בשיפור רמת הלחות, בתמיכה במחסום העור ובהתאמת רכיבים פעילים לצרכים המשתנים שלו.', ''),
       ('כהויות מתחת לעיניים', 'העור סביב העיניים עדין במיוחד. גנטיקה, פיגמנטציה, כלי דם הנראים דרך העור ושינויים במבנה האזור יכולים להשפיע על הופעת כהויות.<br>הטיפול באזור הזה דורש התייחסות מדויקת למקור הכהות, לרגישות העור ולמאפיינים האישיים שלו.', ''),
       ('קמטים ראשונים ושינויים בגמישות', 'הקווים העדינים סביב העיניים, במצח ובאזור הפה מקבלים עם הזמן נוכחות אחרת.<br>באמצעות חומרים פעילים וטכנולוגיות מתאימות אנחנו מתמקדות בשיפור איכות העור, הלחות, הגמישות והמראה הכללי שלו.', '')],
  how_h='הרבה לפני שאנחנו נוגעות בעור, אנחנו מקשיבות',
  how_intro='כל טיפול ' + L('AGING TIME') + ' מתחיל בשיחה.<br>חשוב לנו להבין מה השתנה בתקופה האחרונה: הריונות ולידות, שינויים הורמונליים, מצב בריאותי ורגשי, תרופות, שעות שינה, שגרת הטיפוח והטיפולים שעברת בעבר.<br>כל אחד מהפרטים האלה יכול להשפיע על הבחירות המקצועיות שלנו.',
  flow=[('היכרות ואבחון העור', 'נבחן את מצב העור, סוג הפיגמנטציה, רמת הלחות, הרגישות, המרקם והגמישות שלו.'),
        ('ניקוי והכנת העור', 'ניקוי מקצועי והכנת העור להמשך הטיפול, בהתאם לסוג העור ולמצבו.'),
        ('התאמת חומרים פעילים וטכנולוגיות', 'מתוך מגוון מעבדות הקוסמטיקה והמכשור המקצועי שלנו, נבחר את השילוב המתאים למטרות הטיפול, לצד עבודה ידנית המותאמת לעור.'),
        ('הזנה, לחות והמשך טיפוח', 'נשלים את הטיפול באמצעות תכשירים המותאמים לעור ונבנה יחד שגרת טיפוח ביתית שתתמוך בתהליך.')],
  many_h='להכיר את העור לאורך זמן', many_big='אישי',
  many_p=L('AGING TIME') + ' הוא טיפול שגרה מקצועי, שמאפשר לנו ללוות את העור בתקופה שבה הוא עשוי לעבור שינויים רבים.<br>תדירות המפגשים נקבעת בהתאם למצב העור, לעונות השנה, לשינויים ההורמונליים ולמטרות הטיפוח שלך.<br>כאשר יש צורך בהתייחסות ממוקדת לפיגמנטציה, למיצוק או לשינויים במרקם העור, ניתן לשלב גם סדרות טיפול ייעודיות מתוך מגוון הטכנולוגיות הקיימות בקליניקה.',
  after_h='העור פוגש אותנו בקליניקה, ואותך בכל בוקר',
  after_p='לטיפוח היומיומי יש משמעות גדולה במיוחד כשמתמודדים עם פיגמנטציה ושינויים הורמונליים.<br>הגנה מהשמש, שימוש בחומרים פעילים המותאמים לעור ושמירה על רמת הלחות שלו יכולים להשפיע על איכות העור ועל שימור תוצאות הטיפולים.<br>אנחנו בונות שגרת טיפוח שמתאימה לחיים שלך, לזמן שיש לך ולצרכים של העור.<br>ככל שהעור משתנה, אנחנו מעדכנות גם את התכשירים ואת ההמלצות שלנו.',
  after=[],
  special=dict(eyebrow='היריון, לידה והנקה', h2='גם לעור יש תקופה של הסתגלות',
    p='במהלך ההיריון ולאחר הלידה הגוף עובר שינויים משמעותיים, שחלקם באים לידי ביטוי גם בעור.</p><p>פיגמנטציה הורמונלית, יובש, פצעונים ורגישות מוגברת הם חלק מהתופעות שאנחנו פוגשות אצל נשים בתקופות האלה.</p><p>גם הצרכים של העור וגם האפשרויות הטיפוליות משתנים במהלך ההיריון וההנקה.</p><p>בתקופות האלה אנחנו מקפידות במיוחד על בחירת החומרים הפעילים, התאמת הטכנולוגיות והתייחסות לרגישות העור, בהתאם להנחיות הבטיחות ובמידת הצורך בהתייעצות עם הרופא המטפל.</p><p>לעיתים נכון להתמקד בשמירה על מחסום העור, בלחות ובהגנה מהשמש, ולתכנן טיפולים אינטנסיביים יותר לשלב מאוחר יותר.</p><p><b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:22px">ארבעה טיפולים, חיים שלמים של שינויים</b></p><p>במהלך השנים יצרנו ארבעה טיפולי פנים מקצועיים, המותאמים לצרכים המשתנים של העור לאורך החיים.</p><p>' + _bt2('נוער וחיילים') + 'טיפולי אקנה, ניקוי עמוק, איזון העור והקניית הרגלי טיפוח נכונים.</p><p>' + _bt2(L('BEFORE AGING')) + 'שמירה על איכות העור, לחות, טיפול בכהויות ובקמטוטים ראשונים.</p><p>' + _bt2(L('AGING TIME')) + 'פיגמנטציה הורמונלית, כתמי שמש, יובש, כהויות ושינויים במרקם ובגמישות העור.</p><p>' + _bt2(L("LET'S GLOW")) + 'טיפוח מקצועי המותאם לצרכים המשתנים של העור הבוגר.</p><p>הגיל הוא נקודת ההתייחסות הראשונית שלנו. מצב העור והצרכים האישיים שלך הם שקובעים את אופי הטיפול.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה זה פיגמנטציה הורמונלית?', 'שינויים בגוון העור הקשורים לפעילות הורמונלית ולייצור מלנין. מלזמה היא אחת התופעות המזוהות עם שינויים הורמונליים, והיא עשויה להופיע בעקבות היריון, שימוש באמצעי מניעה הורמונליים וחשיפה לשמש.'),
       ('מה ההבדל בין כתמי שמש לפיגמנטציה הורמונלית?', 'כתמי שמש קשורים בעיקר לחשיפה מצטברת לקרינת ' + L('UV') + '. פיגמנטציה הורמונלית עשויה להיות מושפעת גם מפעילות הורמונלית, מנטייה גנטית ומחשיפה לאור. זיהוי סוג הכתם משמעותי לבחירת הטיפול המתאים.'),
       ('האם אפשר לטפל בפיגמנטציה בפנים אחרי לידה?', 'בהחלט. חלק מהכתמים עשויים להתבהר באופן טבעי לאחר הלידה, ואחרים דורשים התייחסות ממוקדת. נתאים את הטיפול למצב העור, לשינויים ההורמונליים ולתקופת ההנקה, במידת הצורך.'),
       ('האם פיגמנטציה יכולה להיעלם לחלוטין?', 'מידת ההבהרה משתנה בהתאם לסוג הפיגמנטציה ולגורמים להיווצרותה. מלזמה בפרט נוטה לחזור, ולכן להגנה מהשמש ולשגרת הטיפוח הביתית יש תפקיד משמעותי בשימור התוצאות.'),
       ('אפשר לעשות טיפולי פנים בהיריון ובהנקה?', 'קיימים טיפולי פנים ותכשירים שניתן להתאים גם לתקופות האלה. בחירת החומרים והטכנולוגיות מחייבת התייחסות להנחיות הבטיחות הספציפיות ולמצבך האישי.'),
       ('האם אפשר להבהיר כהויות מתחת לעיניים?', 'אפשרויות הטיפול תלויות במקור הכהות. כאשר מדובר בפיגמנטציה, ניתן להתמקד ברכיבים ובטיפולים המיועדים להבהרה. כהויות הנובעות ממבנה האזור או מכלי דם דורשות התייחסות אחרת.'),
       ('מה ההבדל בין ' + L('BEFORE AGING') + ' ל-' + L('AGING TIME') + '?', L('BEFORE AGING') + ' מתמקד בעיקר בשמירה על בריאות העור, בהרגלי טיפוח ובשינויים הראשונים שמופיעים בשנות העשרים.<br><br>' + L('AGING TIME') + ' מתייחס גם לשינויים הורמונליים, לפיגמנטציה, ליובש, לכהויות ולשינויים משמעותיים יותר במרקם ובגמישות העור.'),
       ('כל כמה זמן כדאי להגיע לטיפול פנים בגיל ' + L('30–40') + '?', 'תדירות הטיפולים משתנה בהתאם למצב העור, לשגרת הטיפוח ולמטרות שהגדרנו יחד. בטיפול הראשון נבנה את שגרת הטיפולים המתאימה לך.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='להכיר את העור מחדש',
  end_p='אחד הדברים היפים בעבודה שלנו לאורך יותר משלושה עשורים הוא האפשרות ללוות נשים בתקופות שונות בחייהן.<br><br>להכיר את העור שלהן לפני ההיריון, אחריו, בתקופות של שינויים ובשנים שבהן הוא מקבל צרכים חדשים.<br><br>הידע המצטבר וההיכרות האישית מאפשרים לנו להתאים את הטיפוח לכל אחת מהתקופות האלה.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='בשנות השלושים לחיים אנחנו מתחילות להכיר את העור שלנו קצת אחרת.')

P['glow'].update(
  h1="LET'S GLOW", h1b='<span style="font-size:.5em;letter-spacing:.04em;display:inline-block;margin-top:12px">אנטי אייג׳ינג מגיל 40</span>',
  sub='<span style="display:inline-block">עור בוגר, איכות עור ובריאות לאורך שנים</span><br><span style="display:inline-block">טיפולי פנים בגיל המעבר</span> <span aria-hidden="true">|</span> <span style="display:inline-block">מיצוק העור</span> <span aria-hidden="true">|</span> <span style="display:inline-block">חידוש קולגן ואלסטין</span> <span aria-hidden="true">|</span> <span style="display:inline-block">פיגמנטציה</span> <span aria-hidden="true">|</span> <span style="display:inline-block">' + L('Skin Longevity') + '</span>',
  lead='אחד הדברים המעניינים בעבודה שלנו כקליניקה משפחתית הוא האפשרות להכיר את העור הנשי לאורך תקופות שונות בחיים.',
  lead_more=['אנחנו חמש נשים משלושה דורות, וכל אחת מאיתנו פוגשת את עולם הטיפוח גם מתוך השלב שבו היא נמצאת בחייה.',
             'בסביבות גיל 40 מתחילים להתרחש שינויים שמשפיעים בהדרגה על מבנה העור, על הגמישות שלו, על רמת הלחות ועל קווי המתאר של הפנים.',
             'לקראת גיל המעבר ולאחריו, השינויים ההורמונליים מקבלים תפקיד משמעותי עוד יותר.',
             'מתוך הידע המקצועי וההיכרות שלנו עם התהליכים האלה יצרנו את ' + L("LET'S GLOW") + ', טיפול המותאם לצרכים המשתנים של העור הבוגר, עם דגש על איכותו, בריאותו ויכולתו להתחדש.'],
  kwline=['עידוד ייצור קולגן ואלסטין', 'שיפור המוצקות והגמישות', 'תמיכה בהתחדשות התאית', 'טשטוש קמטים וקמטוטים', 'הבהרת כתמי גיל ושמש', 'לחות והזנה', 'חיזוק מחסום העור'],
  facts=[('למי', 'נשים מגיל 40 ומעלה, בתקופת טרום גיל המעבר ולאחריו'), ('מטרות הטיפול', 'מיצוק, גמישות, חידוש והזנת העור'), ('אזורי הטיפול', 'פנים, צוואר ומחשוף'), ('תדירות', 'טיפולי שגרה בהתאמה אישית')],
  about=('טיפולי פנים מגיל 40', 'מה הקשר בין אסטרוגן, קולגן והעור שלנו?',
    ['אחד השינויים המשמעותיים שמתרחשים בגוף הנשי סביב גיל המעבר הוא הירידה ברמות האסטרוגן.',
     'לאסטרוגן יש תפקיד גם בבריאות העור. הוא משפיע על תהליכים הקשורים לייצור קולגן, לשמירה על עובי העור, לגמישות וליכולת שלו לשמור על לחות.',
     'ככל שרמות האסטרוגן משתנות, העור עשוי להפוך דק, יבש ורגיש יותר. קמטים מקבלים נוכחות, קווי המתאר של הפנים משתנים ולעיתים מופיע רפיון גם באזור הצוואר והמחשוף.',
     'לצד השינויים ההורמונליים, אנחנו פוגשות את ההשפעה המצטברת של החשיפה לשמש: כתמי גיל, פיגמנטציה, שינויים במרקם העור ונימים בולטים.',
     'ההבנה של התהליכים האלה מאפשרת לנו להתאים את הטיפול לצרכים של העור הבוגר ולעבוד על מספר מטרות במקביל.',
     'זו התפיסה שעומדת בבסיס ' + L('Skin Longevity') + ': טיפוח בריאות העור, תמיכה במנגנוני ההתחדשות שלו ושמירה על איכותו לאורך השנים.',
     '<b style="display:block;font-family:\'Frank Ruhl Libre\',serif;font-weight:300;font-size:26px;margin-top:10px">מאחורי כל טיפול יש עולם שלם של ידע</b>',
     'עור בוגר דורש היכרות מעמיקה עם חומרים פעילים, עם טכנולוגיות ועם האופן שבו העור מגיב לשילוב ביניהם.',
     'בקליניקה אנחנו עובדות עם מגוון מעבדות קוסמטיקה מקצועיות מהארץ ומהעולם, המאפשרות לנו לבחור את הפורמולות המתאימות לכל שלב בתהליך הטיפולי.',
     _bt2('פפטידים') + 'רכיבים פעילים המשתלבים בפורמולות מקצועיות המיועדות לתמיכה באיכות העור ולשיפור מראה הקמטים והמוצקות.',
     _bt2('חומצה היאלורונית') + 'רכיב בעל יכולת לקשור מים, המסייע בשמירה על הלחות ובהענקת מראה עור רווי וחלק יותר.',
     _bt2('חומצות פעילות ופילינגים מקצועיים') + 'נבחרים בהתאם למצב העור, במטרה לעודד חידוש של השכבות החיצוניות, לשפר את המרקם ולהפחית את נראות הפיגמנטציה.',
     _bt2('ויטמינים ונוגדי חמצון') + 'רכיבים המשתלבים בטיפוח המקצועי של העור ובהגנה עליו מפני השפעות סביבתיות.',
     _bt2('שמנים ארומתרפיים') + 'משתלבים בחוויית הטיפול, בהתאם לרגישות העור ולהתאמתם האישית.',
     'לצד החומרים הפעילים, אנחנו משלבות אולטרסאונד קוסמטי, טיפול חמצן לפנים ומסכת ' + L('LED') + ', בהתאם לצורכי העור ולמטרות הטיפול.',
     'גם לעבודה עם הידיים יש מקום משמעותי. למגע, להיכרות עם מרקם העור וליכולת להרגיש את השינויים שמתרחשים בו לאורך השנים.'],
    ["אנטי אייג'ינג", 'טיפול פנים גיל 40', 'טיפול פנים בגיל 50', 'מיצוק צוואר', 'Skin Longevity']),
  about_split=3,
  who_e='למי הטיפול מתאים?', who_h='השינויים שמביאים איתם גיל המעבר והעור הבוגר',
  who=[('קמטים, רפיון ואובדן גמישות', 'השינויים במבנה הקולגן והאלסטין משפיעים בהדרגה על המוצקות של העור ועל קווי המתאר של הפנים.<br>הטיפול מתמקד בשיפור איכות העור, בגמישותו ובמראה המיצוק של הפנים, הצוואר והמחשוף.', ''),
       ('כתמי גיל, כתמי שמש ופיגמנטציה', 'העור נושא איתו גם את ההיסטוריה של החשיפה לשמש לאורך השנים.<br>באמצעות התאמת חומרים פעילים וטכנולוגיות מקצועיות אנחנו עובדות על הפחתת נראות הכתמים, חידוש מרקם העור ושיפור אחידות הגוון.', ''),
       ('יובש ושינויים במחסום העור', 'אחת התופעות הנפוצות סביב גיל המעבר היא תחושת יובש מתמשכת, גם אצל נשים שבעבר התאפיינו בעור שמן או מעורב.<br>אנחנו מתמקדות בהענקת לחות, הזנה ותמיכה במחסום ההגנה הטבעי של העור.', ''),
       ('אדמומיות, נימים וכלי דם מורחבים', 'עם השנים, כלי דם עשויים להפוך בולטים יותר והעור יכול לפתח רגישות מוגברת.<br>ההתייחסות למצבים האלה מתחילה בהבנת מקור האדמומיות ובהתאמת הטיפול לרגישות העור. במידת הצורך נמליץ גם על בירור אצל רופא עור.', ''),
       ('התפרצויות הורמונליות ואקנה בגיל המעבר', 'יש נשים שפוגשות מחדש פצעונים ואקנה דווקא בתקופה שבה העור שלהן הופך יבש ורגיש יותר.<br>השילוב הזה דורש גישה טיפולית שונה מזו שמתאימה לעור צעיר, תוך שמירה על הלחות ועל מחסום העור.', '')],
  how_h='את מגיעה עם סיפור שלם, והעור הוא חלק ממנו',
  how_intro='בשלב הזה של החיים, ההיכרות עם האישה שמולנו משמעותית במיוחד.<br>שינויים הורמונליים, גיל המעבר, תרופות, מצב בריאותי ורגשי, שגרת הטיפוח והטיפולים שעברת לאורך השנים הם חלק מהתמונה שאנחנו מבקשות להבין.',
  flow=[('שיחה ואבחון העור', 'נבחן את מצב העור, את רמת הלחות והרגישות שלו, את הגמישות, המרקם והפיגמנטציה.'),
        ('ניקוי והכנת העור', 'ניקוי מקצועי והכנת העור באמצעות תכשירים שנבחרו בהתאם למצבו.'),
        ('חומרים פעילים וטכנולוגיות', 'שילוב של פורמולות מקצועיות, מכשור מתקדם ועבודה ידנית, בהתאם לצורכי העור ולמטרות הטיפול.'),
        ('הזנה והמשך טיפוח', 'השלמת הטיפול באמצעות רכיבים המותאמים לעור ובניית שגרת טיפוח ביתית שתתמוך בו גם בין המפגשים.<br>בכל טיפול אנחנו בוחנות מחדש את מצב העור ומתאימות את העבודה בהתאם. לפעמים נתמקד במיצוק, לפעמים בהבהרה ולפעמים העור יזדקק בעיקר להרגעה, ללחות ולהזנה.')],
  many_h='טיפוח מקצועי כחלק מאיכות החיים', many_big='אישי',
  many_p=L("LET'S GLOW") + ' הוא טיפול שגרה מקצועי, שנועד ללוות את העור לאורך השנים ובהתאם לשינויים שמתרחשים בו.<br>את תדירות המפגשים אנחנו קובעות באופן אישי, תוך התייחסות למצב העור, לשגרת הטיפוח הביתית ולמטרות שלך.<br>כאשר נרצה להתמקד בתהליכים מסוימים, כמו מיצוק, פיגמנטציה או חידוש מרקם העור, נוכל לשלב גם סדרות טיפולים מתקדמות:<br><br><b>' + L('RF') + ' | ' + L('Divine PRO') + '</b><br>גלי רדיו, הפעלת שרירי הפנים וחידוש מרקם העור.<br><b>' + L('PDRN') + ' | ' + L('Skin Longevity') + '</b><br>תמיכה בתהליכי תיקון תאי ובהתחדשות העור.<br><b>דרמה פן ואקסוזומים של ' + L('Dermalogica') + '</b><br>מיקרונידלינג, עידוד תהליכי ייצור קולגן ותמיכה בהתחדשות העור.<br><br>השילוב בין טיפולי השגרה לסדרות ממוקדות מאפשר לנו להתייחס לצרכים המשתנים של העור לאורך כל השנה.',
  after_h='שגרת טיפוח שגדלה יחד איתך',
  after_p='עם השנים משתנים גם הצרכים של העור וגם החומרים שנכון לשלב בשגרת הטיפוח.<br>אנחנו מתאימות לך שגרת בית המתייחסת לרמת הלחות, למצב מחסום העור, לפיגמנטציה, לרגישות ולמטרות הטיפול.<br>להגנה יומיומית מהשמש, להזנה ולבחירה נכונה של רכיבים פעילים יש משמעות גדולה בשמירה על איכות העור הבוגר.<br>הליווי שלנו ממשיך גם בין המפגשים, עם התאמות בהתאם לתגובת העור ולשינויים שמתרחשים בו.',
  after=[],
  special=dict(img='guinot-hydraderm.webp', eyebrow='GUINOT PARIS', h2="הידרה-דרמי סלולר אנרג'י | " + L('Hydradermie Cellular Energy'),
    p='אחת ממעבדות הקוסמטיקה המקצועיות שאיתן אנחנו עובדות היא ' + L('GUINOT') + ' הצרפתית, המשלבת בין מחקר קוסמטי, פורמולות מקצועיות וטכנולוגיות טיפול ייעודיות.</p><p>מערכת ' + L('Hydradermie Cellular Energy') + ' מאפשרת לשלב מספר שיטות טיפול, ובהן שימוש בזרמים חשמליים עדינים, עבודה עם ג׳לים וסרומים פעילים וטיפולים המיועדים להענקת לחות, חיוניות ושיפור מראה המוצקות.</p><p>במסגרת טיפולי ' + L('Hydradermie Lift') + ' ניתן לשלב גם גירוי של שרירי הפנים ועבודה המיועדת לעידוד הניקוז הלימפטי.</p><p>אנחנו אוהבות את החיבור שהטיפול הזה יוצר בין טכנולוגיה מקצועית לבין חוויית טיפוח נעימה, ואת האפשרות להתאים אותו לצרכים המשתנים של העור הבוגר.</p><p>מטרת הטיפול היא להעניק לעור מראה רענן, רווי, חיוני ומוצק יותר.'),
  faq_h='קצת יותר לעומק',
  faq=[('מה קורה לעור בגיל המעבר?', 'הירידה ברמות האסטרוגן משפיעה בין היתר על כמות הקולגן, עובי העור, גמישותו ויכולתו לשמור על לחות. כתוצאה מכך עשויים להופיע יובש, רגישות, קמטים ורפיון.'),
       ('מהו טיפול אנטי אייג׳ינג לעור בוגר?', 'טיפול מקצועי המתמקד בשיפור איכות העור, בלחות, בגמישות, במרקם, במראה המוצקות ובהפחתת נראות הקמטים והכתמים, באמצעות התאמת חומרים פעילים וטכנולוגיות.'),
       ('האם ' + L("LET'S GLOW") + ' מתאים גם בגיל 50, 60 ו-70?', 'בהחלט. הטיפול נבנה מתוך הבנה של הצרכים המשתנים של העור בתקופת טרום גיל המעבר, במהלכו ולאחריו. את החומרים ואת הטכנולוגיות אנחנו מתאימות למצב העור בכל גיל.'),
       ('האם אפשר לטפל גם ברפיון הצוואר והמחשוף?', 'כן. הצוואר והמחשוף הם חלק בלתי נפרד מהתפיסה הטיפולית שלנו. גם באזורים האלה מתרחשים שינויים במוצקות, בגמישות, בלחות ובגוון העור.'),
       ('האם אפשר לעודד ייצור קולגן אחרי גיל המעבר?', 'העור ממשיך לייצר קולגן גם בגיל מבוגר, אם כי קצב הייצור והתחדשותו משתנים. חומרים פעילים וטכנולוגיות מסוימות, כמו גלי רדיו ומיקרונידלינג, משמשים לעידוד תהליכים הקשורים להתחדשות הקולגן.'),
       ('מה זה טיפול הידרה-דרמי של ' + L('GUINOT') + '?', 'טיפול פנים מקצועי המבוסס על מערכת ' + L('Hydradermie Cellular Energy') + ' של המעבדה הצרפתית ' + L('GUINOT') + ', המשלבת טכנולוגיות חשמליות עדינות ותכשירים פעילים, בהתאם לפרוטוקול הטיפול שנבחר.'),
       ('האם אפשר לטפל בכתמי גיל?', 'קיימות אפשרויות מקצועיות להפחתת נראות כתמי גיל וכתמי שמש ולשיפור אחידות הגוון. בחירת הטיפול תלויה במקור הכתם, במצב העור וברגישותו. כתם חדש או משתנה מצריך בירור אצל רופא עור לפני טיפול קוסמטי.'),
       ('מה ההבדל בין ' + L('AGING TIME') + ' ל-' + L("LET'S GLOW") + '?', L('AGING TIME') + ' מתמקד בעיקר בשינויים הורמונליים, בפיגמנטציה, בכהויות ובקמטים הראשונים שמופיעים בשנות השלושים.<br><br>' + L("LET'S GLOW") + ' מתייחס גם לשינויים במבנה העור סביב גיל המעבר ולאחריו, לרפיון, לאובדן גמישות, ליובש ולצרכים המשתנים של העור הבוגר.'),
       ('כל כמה זמן כדאי להגיע לטיפול פנים בגיל המעבר?', 'תדירות הטיפולים נקבעת באופן אישי, בהתאם למצב העור, לשגרת הטיפוח ולמטרות שהגדרנו יחד. במידת הצורך נשלב גם סדרות טיפול ממוקדות.')],
  rel_h='עוד טיפולים לבריאות העור ולהתחדשותו',
  end_h='שלושה דורות של היכרות עם העור הנשי',
  end_p='במשך יותר משלושה עשורים אנחנו לומדות, חוקרות, מתמקצעות ומלוות נשים בתקופות שונות בחייהן.<br><br>גם אנחנו משתנות עם השנים, מכירות מקרוב את השינויים שהגוף והעור עוברים וממשיכות להתעניין בכל מה שעולם הקוסמטיקה המקצועית יכול להציע.<br><br>החיבור בין ידע, ניסיון והיכרות אישית הוא הבסיס לעבודה שלנו.<br><br>אנחנו מאמינות שעור מטופח, בריא וחיוני הוא חלק מאיכות החיים, בכל גיל.',
  from_line='דיאנה רום | הבית שלך לאיכות חיים, קוסמטיקה ואופנה<br>אודם 10, עדי. מגיעות אלינו מכל עמק יזרעאל, מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.',
  short='אחד הדברים המעניינים בעבודה שלנו כקליניקה משפחתית הוא האפשרות להכיר את העור הנשי לאורך תקופות שונות בחיים.')

ORDER = ['shr', 'acne', 'before', 'aging', 'glow', 'pdrn', 'dermapen', 'rf', 'geneo', 'peeling', 'bride', 'lashes']

# דפים עם "אישי" בחלק "כמה מפגשים": החלק יורד, והמידע עובר לשאלה "כל כמה זמן מגיעים?" (13.12.2026, שלומית)
_FQ = r'כל כמה זמן|כמה טיפולים'
for _k in ORDER:
    _p = P[_k]
    if _p['many_big'] == 'אישי':
        _p['personal'] = True
        _old = list(_p['faq'])
        _f = [(q, a) for q, a in _old if not re.search(_FQ, q)]
        _i = next((i for i, (q, a) in enumerate(_old) if re.search(_FQ, q)), len(_f))
        _f.insert(min(_i, len(_f)), ('כל כמה זמן מגיעים?', _p['many_p']))
        _p['faq'] = _f
SHORT = {k: v.get('short') or re.sub('<[^>]+>', '', v['lead']).split('.')[0] + '.' for k, v in P.items()}
FROM = 'מגיעות אלינו מכל עמק יזרעאל, וגם מחיפה, מהקריות, מנשר, מאזור משגב ואפילו מתל אביב.'

def strip(s): return html.unescape(re.sub('<[^>]+>', '', s)).strip()


DOMAIN = 'https://dianarom.co.il'
PROD = False   # True רק בבנייה לפרסום הסופי: מסיר noindex מהעמודים המשפטיים
def canon(file): return DOMAIN + '/' + ('' if file == 'index.html' else file[:-5])
def seo(file, title, desc):
    u = canon(file)
    t = html.escape(strip(title) if 'strip' in globals() else title, quote=True)
    d = html.escape(desc, quote=True)
    return (f'<link rel="canonical" href="{u}">\n'
            f'<meta property="og:type" content="website"><meta property="og:locale" content="he_IL"><meta property="og:site_name" content="דיאנה רום, בית של יופי">\n'
            f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{u}">\n'
            f'<meta property="og:image" content="{DOMAIN}/og-share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.svg" type="image/svg+xml">')

R1_KEYS = ('acne', 'before', 'aging', 'glow')   # ארבעת דפי הטיפולים שעוצבו מחדש בסבב 1
RMJS = r'''<script>document.addEventListener('click',function(e){var b=e.target.closest('button.rm');if(!b)return;var t=document.getElementById(b.getAttribute('aria-controls'));if(!t)return;var o=b.getAttribute('aria-expanded')!=='true';b.setAttribute('aria-expanded',o?'true':'false');t.classList.toggle('collapsed',!o);var s=b.querySelector('.rm-t');if(s)s.textContent=o?(b.dataset.less||'קראי פחות'):(b.dataset.more||'קראי עוד')});</script>'''
def RM(target, more='קראי עוד', less='קראי פחות'):
    return (f'<button type="button" class="rm" aria-expanded="false" aria-controls="{target}" data-more="{more}" data-less="{less}">'
            f'<span class="rm-t">{more}</span><span class="rm-i" aria-hidden="true"></span></button>')

def page(k):
    p = P[k]
    R1 = k in R1_KEYS
    facts = ''.join(f'<div><span>{a}</span><strong>{b}</strong></div>' for a, b in p['facts'])
    ae, ah, aps, kws = p['about']
    sents = re.split(r'(?<=[.!?])\s+', aps[0])
    take, n = [], 0
    for s in sents:
        take.append(s); n += len(re.sub(r'<[^>]+>', '', s))
        if n >= 120 or len(take) == 2: break
    intro = ' '.join(take)
    rest = [' '.join(sents[len(take):])] if len(take) < len(sents) else []
    rest += aps[1:]
    if p.get('about_split'):
        _n = p['about_split']
        intro = '</p><p>'.join(aps[:_n])
        rest = list(aps[_n:])
    kwh = '<div class="kw">' + ''.join(f'<span>{w}</span>' for w in kws) + '</div>' if kws else ''
    more = ('<details class="more"><summary><span class="o">קראי עוד</span><span class="c">קראי פחות</span></summary><div>' + ''.join(f'<p>{x}</p>' for x in rest) + kwh + '</div></details>') if (rest or kws) else ''
    about = f'''<section class="about" aria-labelledby="ab-h">
  <div><p class="eyebrow">{ae}</p><h2 id="ab-h" class="serif">{ah}</h2></div>
  <div class="txt"><p>{intro}</p>{more}</div>
</section>'''
    def _who_p(t):
        # דפים מעוצבים מחדש: משפט פתיחה גלוי, ההמשך מתקפל. משפטי בטיחות (הפניה לרופא) נשארים גלויים תמיד.
        if not R1: return f'<p>{t}</p>'
        segs = t.split('<br>')
        vis = [segs[0]] + [s for s in segs[1:] if 'רופא' in s]
        rest = [s for s in segs[1:] if 'רופא' not in s]
        return f'<p>{"<br>".join(vis)}</p>' + (f'<p class="sqm">{"<br>".join(rest)}</p>' if rest else '')
    who = ''.join(f'<div class="sq g-l"><span class="n">0{i+1}</span><h3>{h}</h3>{_who_p(t)}' + (f'<span class="areas">{g}</span>' if g else '') + '</div>' for i, (h, t, g) in enumerate(p['who']))
    who_rm = RM('who-grid') if R1 else ''
    flow = ''.join(f'<div><b>0{i+1}</b><h3>{h}</h3><p>{t}</p></div>' for i, (h, t) in enumerate(p['flow']))
    how_h = p.get('how_h', 'ארבעה שלבים, בלי הפתעות')
    how_body = (f'<p class="how-p">{p["how_intro"]}</p>' if p.get('how_intro') else '') + f'<div class="flow">{flow}</div>'
    if p.get('personal') and k != 'bride':
        # טיפולי שגרה: בלי פירוט שלבים וטכנולוגיות (שלומית, 13.12.2026)
        how_h = 'מתחילות בתשאול'
        how_body = ('<p class="how-p">כל טיפול מתחיל בתשאול מעמיק: שינויים הורמונליים, מצב רגשי, תרופות, וכל מה שחשוב להבין על האישה שמולנו עוד לפני שמתחילות לטפל.</p>'
                    '<p class="how-p">רק אחרי שהתמונה ברורה, אנחנו מתאימות את הטיפול למצב העור ולצרכים שלו ביום שהגעת: תכשירים מקצועיים מכמה מעבדות קוסמטיקה, כמה טכנולוגיות, וכמובן עבודה עם הידיים.</p>')
    after = ''.join(f'<li>{x}</li>' for x in p['after'])
    aft_h = (f'<h2 class="serif" style="font-size:30px;margin:8px 0 12px;font-weight:300">{p["after_h"]}</h2><p style="margin-bottom:14px">{p["after_p"]}</p>' if p.get('after_h') else '')
    _lm = list(p.get('lead_more', []))
    _kw = ('<p class="kwline">' + ' <span aria-hidden="true">•</span> '.join(p['kwline']) + '</p>') if p.get('kwline') else ''
    if R1:
        # תיאור תמציתי גלוי (הפתיחה והמשפט שמסביר מה הטיפול), היתר מתקפל
        _vis = [p['lead']] + (_lm[-1:] if _lm else [])
        _hid = ''.join(f'<p class="lead">{x}</p>' for x in _lm[:-1]) + _kw
        lead_block = ''.join(f'<p class="lead">{x}</p>' for x in _vis) + (f'<div class="lm collapsed" id="lm">{_hid}</div>' + RM('lm') if _hid else '')
        lead_more = ''
    else:
        lead_more = ''.join(f'<p class="lead">{x}</p>' for x in _lm) + _kw
        lead_block = f'<p class="lead">{p["lead"]}</p>' + lead_more
    who_p = ''.join(f'<p class="whop">{x}</p>' for x in p.get('who_p', []))
    if p.get('personal') and not p['after']:
        plan = ''          # אין תוכן ב"אחרי הטיפול": לא מציגים מקטע ריק
        jump_many = ''
    elif p.get('personal'):
        plan = f'''<section class="plan g-d" id="after" aria-labelledby="after-h" style="grid-template-columns:1fr">
  <div class="aft"><p class="eyebrow" id="after-h">אחרי הטיפול</p><ul>{after}</ul></div>
</section>'''
        jump_many = '<a href="#after">אחרי הטיפול</a>'
    else:
        plan = f'''<section class="plan g-d" aria-labelledby="many-h">
  <div><p class="eyebrow">כמה מפגשים</p><p class="big{' long' if len(p['many_big'])>4 else ''}" dir="{'rtl' if re.search('[א-ת]', p['many_big']) else 'ltr'}" style="text-align:right">{p['many_big']}</p></div>
  <div><h2 id="many-h" class="serif">{p['many_h']}</h2><p>{p['many_p']}</p></div>
  <div class="aft"><p class="eyebrow">אחרי הטיפול</p>{aft_h}<ul>{after}</ul></div>
</section>'''
        jump_many = '<a href="#many-h">מפגשים</a>'
    sp = p['special']
    if sp and R1 and 'reel' not in sp:
        # פסקה ראשונה גלויה, היתר מתקפל (נשאר ב-HTML)
        _ps = sp['p'].split('</p><p>')
        if len(_ps) > 1:
            sp = dict(sp, p=_ps[0] + '</p><div class="spm collapsed" id="spm"><p>' + '</p><p>'.join(_ps[1:]) + '</p></div>' + RM('spm') + '<p hidden>')
    if sp and 'reel' in sp:
        u = sp['reel']
        lab = 'רילס'
        fr = f'<a class="play" href="{u}" target="_blank" rel="noopener" data-embed="{emb(u)}" aria-label="{lab}: רילס באינסטגרם"><img src="נכסים/רילס/{rid(u)}.webp" alt="" loading="lazy"><i aria-hidden="true"></i><b>לצפייה ברילס</b></a>' if u else '<span>כאן ייכנס הרילס</span>'
        special = f'''<section class="laser dark g-l" aria-labelledby="sp-h"><div class="reel"><div>
  <p class="eyebrow">{sp['eyebrow']}</p>
  <h2 id="sp-h" class="serif">{sp['h2']}</h2>
  <p>{sp['p']}</p>
  <a class="ig" href="{u or 'https://www.instagram.com/'}" target="_blank" rel="noopener">לצפייה באינסטגרם ←<span class="sr"> (נפתח בחלון חדש)</span></a>
</div><div class="frame">{fr}</div></div></section>'''
    elif sp and 'img' in sp:
        special = f'''<section class="laser dark g-l" aria-labelledby="sp-h"><div class="reel"><div>
  <p class="eyebrow">{sp['eyebrow']}</p>
  <h2 id="sp-h" class="serif">{sp['h2']}</h2>
  <p>{sp['p']}</p>
</div><div class="frame" style="aspect-ratio:3/4"><img src="נכסים/{sp['img']}" alt="מכשיר ההידרה-דרמי של GUINOT" loading="lazy" style="width:100%;height:100%;object-fit:cover"></div></div></section>'''
    else:
     special = f'''<section class="laser dark g-l" aria-labelledby="sp-h">
  <p class="eyebrow">{sp['eyebrow']}</p>
  <h2 id="sp-h" class="serif">{sp['h2']}</h2>
  <p>{sp['p']}</p>
</section>''' if sp else ''
    bb = p.get('ba')
    if bb:
        prs = ''.join(f'''<figure class="pair"><div class="two"><div><img src="נכסים/לפני-אחרי/{b}.webp" alt="{lab}, לפני הטיפול" loading="lazy"><span>לפני</span></div><div><img src="נכסים/לפני-אחרי/{a}.webp" alt="{lab}, אחרי הטיפול" loading="lazy"><span>אחרי</span></div></div><figcaption>{lab}</figcaption></figure>''' for b, a, lab in bb['pairs'])
        ba = f'''<section class="ba g-l" aria-labelledby="ba-h">
  <p class="eyebrow">{bb['eyebrow']}</p>
  <h2 id="ba-h" class="serif">{bb['h2']}</h2>
  <p class="bap">{bb['p']}</p>
  <div class="pairs">{prs}</div>
  <p class="note">התוצאה משתנה מאחת לאחת.</p>
</section>'''
    else:
        ba = ''
    rr = p.get('reels')
    if rr:
        cards = ''.join(f'''<figure class="rc"><div class="frame"><a class="play" href="{u}" target="_blank" rel="noopener" data-embed="{emb(u)}" aria-label="{lab}: רילס באינסטגרם"><img src="נכסים/רילס/{rid(u)}.webp" alt="" loading="lazy"><i aria-hidden="true"></i><b>לצפייה ברילס</b></a></div>
<figcaption>{lab}</figcaption><a class="ig" href="{u}" target="_blank" rel="noopener">לצפייה באינסטגרם ←<span class="sr"> (נפתח בחלון חדש)</span></a></figure>''' for lab, u in rr['items'])
        reels = f'''<section class="laser dark g-l reels" aria-labelledby="rl-h">
  <p class="eyebrow">{rr['eyebrow']}</p>
  <h2 id="rl-h" class="serif">{rr['h2']}</h2>
  <p>{rr['p']}</p>
  <div class="rgrid">{cards}</div>
</section>'''
    else:
        reels = ''
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(p['faq']))   # כל השאלות סגורות כברירת מחדל (סבב 1)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': strip(q), 'acceptedAnswer': {'@type': 'Answer', 'text': strip(a)}} for q, a in p['faq'] if 'tbd' not in a]},
        {'@type': 'Service', 'name': strip(p['name']), 'url': canon(p['file']), 'description': p['desc'], 'inLanguage': 'he-IL', 'areaServed': [{'@type': 'AdministrativeArea', 'name': 'עמק יזרעאל'}, {'@type': 'City', 'name': 'חיפה'}, {'@type': 'AdministrativeArea', 'name': 'הקריות'}, {'@type': 'City', 'name': 'נשר'}, {'@type': 'AdministrativeArea', 'name': 'משגב'}], 'provider': {'@type': 'BeautySalon', '@id': DOMAIN + '/#business', 'name': 'דיאנה רום – בית של יופי', 'url': DOMAIN + '/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'בית', 'item': 'https://dianarom.co.il/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'טיפולים', 'item': 'https://dianarom.co.il/treatments'},
            {'@type': 'ListItem', 'position': 3, 'name': strip(p['name']), 'item': canon(p['file'])}]}]}
    rel = ''.join(f'<details><summary><h3>{P[r]["name"] if not re.match("[A-Za-z]", P[r]["name"]) else L(P[r]["name"])}</h3><i aria-hidden="true"></i></summary><div><p>{SHORT[r]}</p><a href="{P[r]["file"]}">לדף הטיפול ←</a></div></details>' for r in p['rel'])
    crumb = p['name'] if re.search('[א-ת]', p['name']) else L(p['name'])
    WA = 'https://wa.me/972524339725?text=' + urllib.parse.quote('היי, ראיתי באתר את העמוד על ' + strip(p['name']) + ' ואשמח לשמוע עוד.')
    return f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<link rel="preload" href="נכסים/גופנים/frankruhl-he.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="נכסים/גופנים/assistant-he.woff2" as="font" type="font/woff2" crossorigin>
<style id="fonts">@media (max-width:600px){{html{{zoom:1.1}}}}@font-face{{font-family:'Assistant';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/assistant-he.woff2") format('woff2');unicode-range:U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F}}@font-face{{font-family:'Assistant';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/assistant-latin.woff2") format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}@font-face{{font-family:'Frank Ruhl Libre';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/frankruhl-he.woff2") format('woff2');unicode-range:U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F}}@font-face{{font-family:'Frank Ruhl Libre';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/frankruhl-latin.woff2") format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}</style>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}</title>
<meta name="description" content="{p['desc']}">
{seo(p['file'], p['title'], p['desc'])}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}{EXTRA}</style>
</head>
<body class="g-d">
<a class="skip" href="#main">דילוג לתוכן</a>
<main>
<section class="hero dark g-l{' r1' if R1 else ''}">
  <header class="top">
    <a href="index.html"><img src="נכסים/logo-crop.webp" alt="דיאנה רום, בית של יופי" width="473" height="129" style="width:auto"></a>
    <nav><a href="treatments.html">טיפולים</a><a href="index.html#why">הצוות</a><a href="index.html#process">לפני ואחרי</a><a href="#faq">שאלות נפוצות</a><a href="blog.html">בלוג</a><a href="index.html#contact">איך מגיעים</a></nav>
    <span class="hb"><a class="ig-btn" href="https://www.instagram.com/diana_rom_beauty/" target="_blank" rel="noopener" aria-label="אינסטגרם: diana_rom_beauty (נפתח בחלון חדש)"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg><span>אינסטגרם</span></a><a class="wa-btn" href="{WA}" target="_blank" rel="noopener" aria-label="וואטסאפ: 052-433-9725"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.5h-.01a9.4 9.4 0 0 1-4.8-1.31l-.34-.2-3.57.94.95-3.48-.22-.36a9.42 9.42 0 0 1-1.44-5.02c0-5.2 4.23-9.43 9.44-9.43 2.52 0 4.89.98 6.67 2.77a9.37 9.37 0 0 1 2.76 6.67c0 5.2-4.23 9.42-9.44 9.42zm8.03-17.45A11.27 11.27 0 0 0 12.05.72C5.8.72.7 5.8.7 12.06c0 2 .52 3.95 1.52 5.67L.6 23.3l5.7-1.5a11.3 11.3 0 0 0 5.74 1.47h.01c6.25 0 11.34-5.09 11.34-11.34 0-3.03-1.18-5.88-3.32-8.02z"/></svg>וואטסאפ</a></span>
  </header>
  <div id="main" tabindex="-1" style="padding-bottom:80px">
    <a class="back" href="index.html">→ חזרה לדף הבית</a>
    <nav class="crumbs" aria-label="פירורי לחם"><a href="index.html">בית</a><span aria-hidden="true">›</span><a href="treatments.html">טיפולים</a><span aria-hidden="true">›</span>{crumb}</nav>
    <h1 class="serif">{p['h1']}<br><i>{p['h1b']}</i></h1>
    <p class="sub">{p['sub']}</p>
    {lead_block}
    <div class="ctas"><a class="btn" href="{WA}">{'לתיאום טיפול והתאמה אישית' if R1 else p['cta']}</a><a class="link" href="#faq">שאלות נפוצות ←</a></div>
  </div>
  <div class="arch"><img src="נכסים/{p['img']}" alt="" style="object-position:{p.get('pos','50% 30%')}"></div>
</section>

<div class="facts g-d">{facts}</div>
<nav class="jump" aria-label="בדף הזה"><a href="#ab-h">מה זה</a><a href="#who-h">למי מתאים</a><a href="#how-h">הטיפול</a>{jump_many}<a href="#faq">שאלות</a></nav>

{reels}

{about}

<section class="wrap center" aria-labelledby="who-h">
  <p class="eyebrow">{p['who_e']}</p>
  <h2 id="who-h" class="serif">{p['who_h']}</h2>{who_p}
  <div class="who-grid{' collapsed' if R1 and who_rm else ''}" id="who-grid">{who}</div>{who_rm}{SHR_FIT if p['file']=='hair-removal-shr.html' else ''}
</section>

<section class="wrap dark center g-l" aria-labelledby="how-h">
  <p class="eyebrow">מה קורה בטיפול</p>
  <h2 id="how-h" class="serif">{how_h}</h2>
  {how_body}
</section>

{plan}

{special}
{ba}

<section class="wrap center" id="faq" aria-labelledby="f-h">
  <p class="eyebrow">שאלות נפוצות</p>
  <h2 id="f-h" class="serif">{p.get('faq_h', 'מה שואלות אותנו')}</h2>
  <div class="faq">{faq}</div>
</section>

<section class="wrap dark g-l" aria-labelledby="rel-h">
  <p class="eyebrow">אולי יעניין אותך גם</p>
  <h2 id="rel-h" class="serif">{p.get('rel_h', 'עוד טיפולים')}</h2>
  <div class="rel">{rel}</div>
  <div class="end">
    <div><h2 class="serif">{p.get('end_h', 'רוצה לשאול לפני שמחליטה?')}</h2>{('<p class="from">' + p['end_p'] + '</p>') if p.get('end_p') else ''}<p class="from">{p.get('from_line', 'אודם 10, עדי. ' + FROM)}</p></div>
    <a class="btn" href="{WA}">{'לתיאום טיפול בוואטסאפ · ' if R1 else 'וואטסאפ · '}<span dir="ltr">052-433-9725</span></a>
  </div>
</section>
</main>

<footer class="foot">
  <span>© 2026 דיאנה רום, בית של יופי · אודם 10, עדי</span>
  <nav><a href="accessibility.html">הצהרת נגישות</a><a href="privacy.html">מדיניות פרטיות</a><a href="terms.html">תנאי שימוש</a></nav>
  <a class="ig-ft" href="https://www.instagram.com/diana_rom_beauty/" target="_blank" rel="noopener" aria-label="אינסטגרם: diana_rom_beauty (נפתח בחלון חדש)"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg><span>@diana_rom_beauty</span></a>
  <a class="cr" href="https://shlomit-home.com" target="_blank" rel="noopener">שלומית. בונה את הבית שלך באינטרנט.<span class="sr"> (נפתח בחלון חדש)</span></a>
</footer>
{REELFIX}
{FLOWJS}
{RMJS}
</body>
</html>
'''

def fixnum(h):
    a, b = h.split('<main>', 1)
    return a + '<main>' + re.sub(r'(?<![\w>])(\d+)–(\d+)(?![^<]*</bdi>)', lambda m: L(m.group(0)), b)

for k in ORDER:
    (D / P[k]['file']).write_text(add_breaks(fixnum(page(k))), encoding='utf-8')

LIST_DS = {'hair-removal-shr.html': 'הסרת שיער במכשיר IPL בשיטת SHR, לנשים, לגברים ולנוער', 'teen-acne-treatment.html': 'ניקוי עמוק, אקנה הורמונלי, קומדונים וצלקות אקנה', 'before-aging.html': 'גיל <bdi dir="ltr">25–30</bdi>: קמטוטים ראשונים, לחות, טקסטורה והבהרה', 'aging-time.html': 'גיל <bdi dir="ltr">30–40</bdi>: פיגמנטציה הורמונלית, כתמים וכהויות מתחת לעיניים', 'lets-glow.html': 'מגיל 40: מיצוק, קמטים ורפיון, לפני גיל המעבר ואחריו', 'pdrn-skin-longevity.html': 'התחדשות העור עם PDRN צמחי, בלי מחטים והזרקות', 'dermapen-exosomes.html': 'מיקרונידלינג בשילוב אקסוזומים, בפנים, בצוואר ובמחשוף', 'rf-radio-frequency.html': 'גלי רדיו למיצוק פנים, צוואר ומחשוף ולחידוש פני העור', 'geneo-oxygen-facial.html': 'קילוף, חמצון והזנה בטיפול אחד, לזוהר טבעי', 'chemical-peel.html': 'סדרות פילינג חורף להבהרת כתמים ולחידוש העור', 'bridal-glow-casmara.html': 'מסכת הזהב של CASMARA, לזוהר לפני אירוע', 'eyelash-extensions.html': 'הלחמה קלאסית או בשיטת נפח, אצל לירי'}
LIST_WA = 'https://wa.me/972524339725?text=%D7%94%D7%99%D7%99%2C%20%D7%A8%D7%90%D7%99%D7%AA%D7%99%20%D7%91%D7%90%D7%AA%D7%A8%20%D7%90%D7%AA%20%D7%A8%D7%A9%D7%99%D7%9E%D7%AA%20%D7%94%D7%98%D7%99%D7%A4%D7%95%D7%9C%D7%99%D7%9D%20%D7%95%D7%90%D7%A9%D7%9E%D7%97%20%D7%9C%D7%A2%D7%96%D7%A8%D7%94%20%D7%91%D7%91%D7%97%D7%99%D7%A8%D7%AA%20%D7%98%D7%99%D7%A4%D7%95%D7%9C%20%D7%A9%D7%9E%D7%AA%D7%90%D7%99%D7%9D%20%D7%9C%D7%99.'
LINK = {P[k]['file']: f'<a href="{P[k]["file"]}"><b>{{n}}</b><span class="tt"><span class="nm">{P[k]["name"] if not re.match("[A-Za-z]", P[k]["name"]) else L(P[k]["name"])}</span><span class="ds">{LIST_DS[P[k]["file"]]}</span></span></a>' for k in ORDER}
LIST_GROUPS = [('חלק א׳ · שגרה', 'טיפולי תחזוקה שוטפת', 'מעין ביטוח רך ומקצועי לעור: טיפול קבוע, מותאם לגיל ולשלב שבו העור שלך נמצא.', ['teen-acne-treatment.html', 'before-aging.html', 'aging-time.html', 'lets-glow.html']),
               ('חלק ב׳ · סדרות', 'סדרות טיפולים וטכנולוגיות', 'תהליך ממוקד של כמה מפגשים, לבעיה מסוימת בעור. בכל סדרה הטכנולוגיה והידיים שלנו עובדות יחד.', ['pdrn-skin-longevity.html', 'dermapen-exosomes.html', 'rf-radio-frequency.html', 'geneo-oxygen-facial.html', 'chemical-peel.html']),
               ('טיפולים נוספים', 'מעבר לטיפולי הפנים', 'באותו בית: הסרת שיער, ריסים וטיפול זוהר לפני אירוע.', ['hair-removal-shr.html', 'eyelash-extensions.html', 'bridal-glow-casmara.html'])]
LIST_INTRO = '<p class="intro">שני חלקים באותו בית: טיפולי שגרה שמחזיקים את העור לאורך זמן, וסדרות ממוקדות שעובדות עמוק יותר. ובסוף, כמה טיפולים משלימים. בכל טיפול מתחילות בהיכרות עם העור שלך, ובוחרות יחד את מה שמתאים לו.</p>'
_n = iter(range(1, 13))
links = LIST_INTRO + ''.join(f'<div class="grp"><p class="g-eb">{eb}</p><h2 class="serif">{h}</h2><p class="g-p">{p}</p><div class="list">' + ''.join(LINK[fn].replace('{n}', f'{next(_n):02d}') for fn in files) + '</div></div>' for eb, h, p, files in LIST_GROUPS)
(D / 'treatments.html').write_text(f'''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preload" href="נכסים/גופנים/frankruhl-he.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="נכסים/גופנים/assistant-he.woff2" as="font" type="font/woff2" crossorigin>
<style id="fonts">@media (max-width:600px){{html{{zoom:1.1}}}}@font-face{{font-family:'Assistant';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/assistant-he.woff2") format('woff2');unicode-range:U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F}}@font-face{{font-family:'Assistant';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/assistant-latin.woff2") format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}@font-face{{font-family:'Frank Ruhl Libre';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/frankruhl-he.woff2") format('woff2');unicode-range:U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F}}@font-face{{font-family:'Frank Ruhl Libre';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/frankruhl-latin.woff2") format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}</style><title>כל הטיפולים | דיאנה רום, עדי</title><meta name="description" content="כל הטיפולים בבית של יופי בעדי: טיפולי פנים לפי שלב בחיים, אקנה, RF, PDRN, אקסוזומים, הסרת שיער SHR והלחמת ריסים.">{seo("treatments.html", "כל הטיפולים | דיאנה רום, עדי", "כל הטיפולים בבית של יופי בעדי: טיפולי פנים לפי שלב בחיים, אקנה, RF, PDRN, אקסוזומים, הסרת שיער SHR והלחמת ריסים.")}
<style>{CSS}{EXTRA} .list{{display:grid;grid-template-columns:repeat(2,1fr);gap:0 60px;max-width:1100px;margin:50px auto 0;text-align:right}} .list a{{display:flex;gap:18px;padding:20px 4px;border-bottom:1px solid var(--line);font-family:'Frank Ruhl Libre','Frank Ruehl CLM',serif;font-size:26px;font-weight:300}} .list b{{font-weight:300;color:var(--rose);font-size:18px;padding-top:6px}} .list a{{align-items:flex-start}} .list .tt{{display:flex;flex-direction:column;gap:6px}} .list .ds{{font-family:Assistant,AsFb-Noto,AsFb-Arial,AsFb-DejaVu,sans-serif;font-size:16px;font-weight:400;line-height:1.5;color:var(--c-ink)}} .intro{{max-width:62ch;margin:26px 0 0 auto;text-align:right;font-size:19px;line-height:1.75;color:var(--c-ink)}} .grp{{max-width:1100px;margin:70px auto 0;text-align:right}} .grp .list{{margin-top:18px}} .wrap .top{{padding-top:0}} .wrap .top .ig-btn{{color:var(--c-accent)!important;border-color:rgba(var(--c-accent-rgb),.45)}} .wrap .top nav a{{color:var(--c-ink)}} .wrap .crumbs{{color:var(--c-ink);margin-top:18px}} .wrap .crumbs a{{color:var(--c-accent)}} .g-eb{{font-size:15px;letter-spacing:.06em;color:var(--c-accent)}} .grp h2{{font-size:36px;font-weight:300;margin-top:8px}} .g-p{{font-size:17px;line-height:1.7;margin-top:8px;max-width:60ch;color:var(--c-ink)}} @media (max-width:980px){{.list{{grid-template-columns:1fr!important}} .grp h2{{font-size:30px}} .grp{{margin-top:54px}} .intro{{font-size:17.5px;text-align:right}}}} .list-cta{{margin-top:50px}} .list-cta p{{font-size:18px;margin-bottom:18px}}</style></head>
<body class="g-d"><main id="main"><section class="wrap center"><header class="top"><a href="index.html"><img src="נכסים/logo-crop.webp" alt="דיאנה רום, בית של יופי" width="473" height="129" style="width:auto"></a><nav><a href="treatments.html">טיפולים</a><a href="index.html#why">הצוות</a><a href="index.html#process">לפני ואחרי</a><a href="index.html#faq">שאלות נפוצות</a><a href="index.html#contact">איך מגיעים</a></nav><span class="hb"><a class="ig-btn" href="https://www.instagram.com/diana_rom_beauty/" target="_blank" rel="noopener" aria-label="אינסטגרם: diana_rom_beauty (נפתח בחלון חדש)"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg><span>אינסטגרם</span></a><a class="wa-btn" href="https://wa.me/972524339725?text=%D7%94%D7%99%D7%99%2C%20%D7%A8%D7%90%D7%99%D7%AA%D7%99%20%D7%91%D7%90%D7%AA%D7%A8%20%D7%90%D7%AA%20%D7%A8%D7%A9%D7%99%D7%9E%D7%AA%20%D7%94%D7%98%D7%99%D7%A4%D7%95%D7%9C%D7%99%D7%9D%20%D7%95%D7%90%D7%A9%D7%9E%D7%97%20%D7%9C%D7%A2%D7%96%D7%A8%D7%94%20%D7%91%D7%91%D7%97%D7%99%D7%A8%D7%AA%20%D7%98%D7%99%D7%A4%D7%95%D7%9C%20%D7%A9%D7%9E%D7%AA%D7%90%D7%99%D7%9D%20%D7%9C%D7%99." target="_blank" rel="noopener" aria-label="וואטסאפ: 052-433-9725"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35zM12.05 21.5h-.01a9.4 9.4 0 0 1-4.8-1.31l-.34-.2-3.57.94.95-3.48-.22-.36a9.42 9.42 0 0 1-1.44-5.02c0-5.2 4.23-9.43 9.44-9.43 2.52 0 4.89.98 6.67 2.77a9.37 9.37 0 0 1 2.76 6.67c0 5.2-4.23 9.42-9.44 9.42zm8.03-17.45A11.27 11.27 0 0 0 12.05.72C5.8.72.7 5.8.7 12.06c0 2 .52 3.95 1.52 5.67L.6 23.3l5.7-1.5a11.3 11.3 0 0 0 5.74 1.47h.01c6.25 0 11.34-5.09 11.34-11.34 0-3.03-1.18-5.88-3.32-8.02z"/></svg>וואטסאפ</a></span></header><a class="back" href="index.html">→ חזרה לדף הבית</a><nav class="crumbs" aria-label="פירורי לחם"><a href="index.html">בית</a><span aria-hidden="true">›</span>טיפולים</nav><p class="eyebrow" style="margin-top:40px">טיפולים</p><h1 class="serif" style="font-size:52px;font-weight:300">כל הטיפולים</h1>{links}<div class="list-cta"><p>לא בטוחה מה מתאים לך? נשמח לעזור לבחור.</p><a class="btn" href="{LIST_WA}" target="_blank" rel="noopener">לשאול אותנו בוואטסאפ</a></div><p style="margin-top:56px"><a class="ig-ft" href="https://www.instagram.com/diana_rom_beauty/" target="_blank" rel="noopener" aria-label="אינסטגרם: diana_rom_beauty (נפתח בחלון חדש)"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1" fill="currentColor" stroke="none"/></svg><span>@diana_rom_beauty</span></a></p></section></main></body></html>''', encoding='utf-8')

# ---------------------------------------------------------------- עמודים משפטיים (טיוטה, 12.12.2026)
UPD = 'עודכן לאחרונה: דצמבר 2026'
LEGAL = {
 'accessibility.html': ('הצהרת נגישות', [
   ('', ['חשוב לנו שכל אחת ואחד יוכלו להשתמש באתר בקלות, כולל אנשים עם מוגבלות. אנחנו פועלות כדי שהאתר יעמוד בתקנות שוויון זכויות לאנשים עם מוגבלות (התאמות נגישות לשירות), התשע"ג-2013, ובתקן הישראלי 5568, ברמה AA (על בסיס הנחיות WCAG).']),
   ('מה עשינו באתר', ['אפשר לנווט באתר במקלדת, ויש קישור "דילוג לתוכן" בתחילת הדף.', 'לתמונות בעלות משמעות יש טקסט חלופי, ותמונות קישוטיות מסומנות כך שקוראי מסך ידלגו עליהן.', 'הכותרות מסודרות לפי היררכיה, והשפה והכיוון של הדף מוגדרים (עברית, מימין לשמאל).', 'האתר מותאם לטלפון, לטאבלט ולמחשב.', 'מי שהגדירה במכשיר "הפחתת תנועה" תקבל אתר בלי אנימציות.']),
   ('מה עוד לא נגיש במלואו', ['רילס מאינסטגרם ומפת גוגל מוטמעים באתר משירותים חיצוניים, ולכן ייתכן שאינם נגישים במלואם. את התוכן שלהם אפשר לקבל גם בפנייה אלינו.', 'האתר נבדק בבדיקות פנימיות, אוטומטיות וידניות. עדיין לא בוצעה בדיקת נגישות מקצועית מלאה, ולכן איננו מצהירות על עמידה מלאה בתקן.', 'אם נתקלת בבעיה שלא מופיעה כאן, נשמח לדעת ולתקן.']),
   ('נגישות בקליניקה', ['הקליניקה נמצאת באודם 10 בעדי. בכניסה יש שתי מדרגות, ומי שמתקשה בהן מקבלת מאיתנו עזרה בכניסה וביציאה. כדאי לספר לנו מראש, ונהיה מוכנות.']),
   ('רכזת הנגישות', ['נתקלת בבעיה, או שיש לך הצעה? אפשר לפנות לרכזת הנגישות שלנו, ונחזור אלייך.', 'שם: שלומית רום', 'טלפון ווואטסאפ: <span dir="ltr">052-433-9725</span>', 'מייל: <a href="mailto:shlomitrom1@gmail.com" dir="ltr">shlomitrom1@gmail.com</a>', 'כתובת: אודם 10, עדי, עמק יזרעאל']),
 ]),
 'privacy.html': ('מדיניות פרטיות', [
   ('', ['האתר שייך לדיאנה רום, בית של יופי (אודם 10, עדי). כאן מוסבר איזה מידע נאסף כשנכנסים לאתר או פונים אלינו, ומה אנחנו עושות איתו.']),
   ('איזה מידע נאסף', ['באתר אין טפסים להשארת פרטים. כשפונים אלינו בוואטסאפ או בטלפון, המידע ששלחת (שם, טלפון ומה שבחרת לספר) משמש רק כדי לענות לך ולקבוע תור.', 'בשאלון "איזה טיפול מתאים לי" הבחירות שלך נשארות בדפדפן שלך בלבד. הן לא נשמרות אצלנו ולא נשלחות לשום כלי מדידה. אם את בוחרת לשאול אותנו בוואטסאפ, נפתחת הודעה מוכנה מראש שמציינת את הבחירות שלך, ואת שולחת אותה בעצמך.', 'מסירת פרטים אלינו (שם, טלפון ומה שתבחרי לספר) נעשית מרצונך ואינה חובה על פי חוק. בלעדיהם לא נוכל לענות לך או לקבוע תור. אנחנו לא מעבירות את המידע הזה לצדדים שלישיים, מעבר לשירות ההודעות שבו בחרת להשתמש (וואטסאפ).', 'כמו בכל אתר, שרת האחסון שומר נתונים טכניים כמו כתובת IP, סוג דפדפן ומועד הגלישה, לצורכי תפעול ואבטחה.']),
   ('עוגיות (Cookies)', ['האתר משתמש באחסון מקומי בדפדפן רק לצרכים הכרחיים: שמירת הבחירה שלך בהודעת העוגיות, והחזרה לאותה נקודה בדף הבית אחרי ביקור בעמוד טיפול.', 'כרגע האתר אינו טוען כלי מדידה או פרסום. אם נפעיל כלי כזה בעתיד (למשל Google Analytics), הוא יופעל רק אחרי שאישרת, ונעדכן את המדיניות.', 'אפשר לשנות את הבחירה בכל רגע, בקישור "הגדרות עוגיות" שבתחתית דף הבית.']),
   ('שירותים חיצוניים', ['מפת Google בדף הבית נטענת רק אחרי שלחצת על "הצגת המפה", או אם אישרת תוכן חיצוני בהודעת העוגיות. רילס מאינסטגרם בעמודי הטיפולים נטענים רק אחרי שלחצת עליהם. ברגע הטעינה, החברה המפעילה (Google או Meta) עשויה לקבל מידע טכני כמו כתובת IP ולשמור עוגיות אצלה.', 'יש באתר גם קישורים לוואטסאפ, ל-Waze, לאינסטגרם, לפייסבוק ולאתר של מאיה חן. אלה שירותים של חברות אחרות, עם מדיניות פרטיות משלהן.']),
   ('תמונות של מטופלות', ['תמונות לפני ואחרי מתפרסמות רק באישור מפורש של המטופלות.']),
   ('הזכויות שלך', ['לפי חוק הגנת הפרטיות, התשמ"א-1981, אפשר לבקש לעיין במידע שלך שנמצא אצלנו ולתקן אותו. בקשה למחיקת מידע תיבדק בהתאם להוראות הדין, ובמקרים שבהם הדין מאפשר זאת נמחק את המידע.', 'אפשר גם לבקש מאיתנו לדעת איזה מידע שמור עליך. אנחנו נענות לבקשות כאלה בתוך זמן סביר.', 'מייל לפניות בנושא פרטיות: <a href="mailto:shlomitrom1@gmail.com" dir="ltr">shlomitrom1@gmail.com</a>. טלפון ווואטסאפ: <span dir="ltr">052-433-9725</span>.']),
   ('שינויים', ['אם נשנה את המדיניות, הגרסה המעודכנת תופיע כאן.']),
 ]),
 'terms.html': ('תנאי שימוש', [
   ('', ['השימוש באתר של דיאנה רום, בית של יופי, כפוף לתנאים האלה. התנאים כתובים בלשון נקבה, והם מתייחסים לכל המשתמשים.']),
   ('המידע באתר', ['המידע באתר, כולל ההסברים, ההמלצות והטיפים בשאלון "איזה טיפול מתאים לי", הוא מידע כללי. הוא לא ייעוץ רפואי ולא תחליף לבדיקה אישית. איזה טיפול מתאים לך נקבע רק אחרי שיחה ובדיקה של העור.', 'מי שיש לה מצב רפואי, הריון, הנקה או רגישות ידועה, צריכה לספר לנו לפני הטיפול.']),
   ('תוצאות', ['כל עור מגיב אחרת, והתוצאה משתנה מאחת לאחת. תמונות לפני ואחרי מוצגות להמחשה בלבד, באישור המטופלות.']),
   ('טיפולים, מחירים ושינויים', ['הטיפולים, הסדרות, המכשירים והחומרים שמופיעים באתר יכולים להשתנות. פרטים מעודכנים מקבלים אצלנו, בוואטסאפ או בטלפון.']),
   ('תכנים ותמונות', ['הטקסטים, התמונות והעיצוב באתר שייכים לדיאנה רום, בית של יופי, או מוצגים ברשות. אין להעתיק אותם בלי אישור. הביקורות מגוגל מצוטטות במילים המקוריות של הכותבות.']),
   ('קישורים לאתרים אחרים', ['באתר יש קישורים לאינסטגרם, לפייסבוק, לגוגל, ל-Waze ולאתר של מאיה חן. אין לנו אחריות על התוכן או על השימוש באתרים האלה.']),
   ('דין', ['על השימוש באתר חל הדין הישראלי.']),
 ]),
}
LNAV = '<nav class="lnav"><a href="accessibility.html">הצהרת נגישות</a><a href="privacy.html">מדיניות פרטיות</a><a href="terms.html">תנאי שימוש</a><a href="https://www.instagram.com/diana_rom_beauty/" target="_blank" rel="noopener">אינסטגרם<span class="sr"> (נפתח בחלון חדש)</span></a></nav>'
for fn, (title, secs) in LEGAL.items():
    body = ''.join((f'<h2 class="serif">{h}</h2>' if h else '') + ''.join(f'<p>{x}</p>' for x in ps) for h, ps in secs)
    (D / fn).write_text(f'''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="preload" href="נכסים/גופנים/frankruhl-he.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="נכסים/גופנים/assistant-he.woff2" as="font" type="font/woff2" crossorigin>
<style id="fonts">@media (max-width:600px){{html{{zoom:1.1}}}}@font-face{{font-family:'Assistant';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/assistant-he.woff2") format('woff2');unicode-range:U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F}}@font-face{{font-family:'Assistant';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/assistant-latin.woff2") format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}@font-face{{font-family:'Frank Ruhl Libre';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/frankruhl-he.woff2") format('woff2');unicode-range:U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F}}@font-face{{font-family:'Frank Ruhl Libre';font-style:normal;font-weight:300 700;font-display:swap;src:url("נכסים/גופנים/frankruhl-latin.woff2") format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}</style><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} | דיאנה רום, עדי</title>{"" if PROD else '<meta name="robots" content="noindex">'}<meta name="description" content="{title} של דיאנה רום, בית של יופי, עדי.">{seo(fn, title + " | דיאנה רום, עדי", title + " של דיאנה רום, בית של יופי, עדי.")}
<style>{CSS}{EXTRA} .legal{{max-width:760px;margin:0 auto;text-align:right}} .legal h2{{font-size:26px;font-weight:400;margin:44px 0 12px;color:var(--plum)}} .legal p{{font-size:17.5px;line-height:1.85;color:var(--ink);margin-bottom:12px}} .legal .upd{{font-size:14px;color:var(--rose);margin-top:40px}} .lnav{{display:flex;gap:26px;justify-content:center;margin-top:60px;font-size:14px;letter-spacing:.08em}} .lnav a{{border-bottom:1px solid var(--line);padding-bottom:3px}}</style></head>
<body class="g-d"><a class="skip" href="#main">דילוג לתוכן</a><main id="main" tabindex="-1"><section class="wrap"><div class="legal"><a class="back" href="index.html">→ חזרה לדף הבית</a><p class="eyebrow" style="margin-top:40px">דיאנה רום, בית של יופי</p><h1 class="serif" style="font-size:52px;font-weight:300;margin-top:12px">{title}</h1>{body}<p class="upd">{UPD}</p>{LNAV}</div></section></main></body></html>''', encoding='utf-8')

words = {k: len(strip(page(k).split('<main>')[1]).split()) for k in ORDER}
print('ok', len(ORDER), words)

