# Google Analytics 4 with consent (applied at build time by _build_package.py, like _lightbox.py).
#
# - Every page gets a small <head> script: Consent Mode defaults to "denied", and GA4 is loaded
#   only after the visitor picks "לאשר הכל" in the cookie notice (stored in localStorage 'dr-consent').
# - The home page already has its own cookie notice; its script calls window.drAnalytics(choice).
#   Every other page (treatments, legal) gets the same notice injected before </body>, so a visitor
#   who lands straight on a treatment page from Google is asked too.
#
# GA4 measurement ID: GA4_ID below (override at build time: GA4_ID=G-... py _build_package.py; empty = off).
# GA4 runs only on the hosts in GA4_HOSTS, so preview/test traffic (*.pages.dev, localhost) never reaches
# the property. To test on a preview, open the page with ?ga=debug (sticks for that browser tab session).
# Events: whatsapp_click, phone_click, quiz_complete (home quiz result shown).
import os, re, json

GA4_ID = os.environ.get('GA4_ID', 'G-JV5YJNLC6Q')
GA4_HOSTS = os.environ.get('GA4_HOSTS', 'dianarom.co.il,www.dianarom.co.il').split(',')

_HEAD = r'''<script id="analytics">window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}
gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});
(function(){var ID='%s',H=%s,on=false,dbg=false;try{if(/[?&]ga=debug/.test(location.search))sessionStorage.setItem('dr-ga-debug','1');dbg=sessionStorage.getItem('dr-ga-debug')==='1'}catch(e){}
var ok=/^G-[A-Z0-9]+$/.test(ID)&&(H.indexOf(location.hostname)>=0||dbg);
window.drAnalytics=function(v){if(v!=='all'||!ok)return;
gtag('consent','update',{analytics_storage:'granted'});if(on)return;on=true;
var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
gtag('js',new Date());gtag('config',ID,dbg?{debug_mode:true}:{})};
var ev=function(n,p){if(on)gtag('event',n,p||{})};
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a)return;var h=a.getAttribute('href');
if(/wa\.me|api\.whatsapp\.com/.test(h))ev('whatsapp_click',{link_url:h,page_path:location.pathname});
else if(/^tel:/.test(h))ev('phone_click',{link_url:h,page_path:location.pathname})},true);
document.addEventListener('DOMContentLoaded',function(){var r=document.querySelector('#p2 .result'),sent=false;if(!r||!window.MutationObserver)return;
new MutationObserver(function(){if(!r.hidden&&!sent){sent=true;ev('quiz_complete',{page_path:location.pathname})}}).observe(r,{attributes:true,attributeFilter:['hidden']})});
var v=null;try{v=localStorage.getItem('dr-consent')}catch(e){}if(v)window.drAnalytics(v)})();</script>'''

_BANNER = '''<div class="cookies" id="ck-auto" role="region" aria-label="הודעה על עוגיות" hidden>
האתר משתמש בעוגיות הכרחיות. ברשותך נשתמש גם ב-Google Analytics כדי להבין כמה מבקרות מגיעות לאתר, ונטען תוכן חיצוני כמו מפת Google. פרטים ב<a href="privacy.html">מדיניות הפרטיות</a>.
<div class="row"><button class="ok" type="button" data-c="necessary">רק הכרחיות</button><button type="button" data-c="all">לאשר הכל</button></div>
</div>
<style id="ck-auto-css">#ck-auto{position:fixed;right:24px;bottom:24px;z-index:60;max-width:380px;background:var(--c-cream,#fff);color:var(--c-plum,#5F4258);padding:20px 22px;font-family:Assistant,sans-serif;font-size:14.5px;line-height:1.6;box-shadow:0 10px 30px rgba(0,0,0,.25)}
#ck-auto .row{display:flex;gap:10px;margin-top:14px}#ck-auto button{font:inherit;font-size:14.5px;letter-spacing:.1em;padding:10px 16px;min-height:44px;border:1px solid currentColor;background:transparent;color:inherit;cursor:pointer}
#ck-auto button.ok{background:var(--c-plum,#5F4258);color:var(--c-cream,#fff)}#ck-auto a{color:inherit}#ck-auto button:focus-visible{outline:2px solid var(--c-mauve,#D2C3C8);outline-offset:2px}
@media (max-width:600px){#ck-auto{right:12px;left:12px;bottom:12px;max-width:none;padding:12px 16px;font-size:14px;line-height:1.5}}</style>
<script id="ck-auto-js">(function(){var c=document.getElementById('ck-auto'),K='dr-consent',v=null;try{v=localStorage.getItem(K)}catch(e){}
if(!v)c.hidden=false;c.querySelectorAll('button').forEach(function(b){b.addEventListener('click',function(){try{localStorage.setItem(K,b.dataset.c)}catch(e){}
c.hidden=true;if(window.drAnalytics)window.drAnalytics(b.dataset.c)})})})();</script>'''


def sync(html):
    html = re.sub(r'<script id="analytics">.*?</script>', '', html, flags=re.S)
    html = re.sub(r'<div class="cookies" id="ck-auto".*?<script id="ck-auto-js">.*?</script>', '', html, flags=re.S)
    if '</head>' not in html:
        return html
    i = html.find('</head>')
    html = html[:i] + (_HEAD % (GA4_ID, json.dumps(GA4_HOSTS))) + html[i:]
    if 'class="cookies"' not in html and '</body>' in html:
        i = html.rfind('</body>')
        html = html[:i] + _BANNER + html[i:]
    return html
