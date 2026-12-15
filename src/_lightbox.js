/* Photo lightbox: content photos open full size in a popup. Vanilla JS, no library.
   Which photos: any <img> inside <main> except the hero, logos, linked/clickable images
   (treatment cards, Instagram reels) and anything marked data-nolb. Photos in the same
   <section> form one group, browsed with arrows, swipe and the keyboard (RTL aware).
   Injected into every page at build time by _lightbox.py. */
(()=>{
  const SKIP='a,button,header,footer,.hero,.arch,.logos,.stage,[data-nolb]';
  const ok=i=>!i.closest(SKIP);
  const big=i=>{ /* largest srcset candidate, else src */
    let best=i.currentSrc||i.src,w=0;
    (i.getAttribute('srcset')||'').split(',').forEach(c=>{const p=c.trim().split(/\s+/),n=parseInt(p[1])||0;if(p[0]&&n>w){w=n;best=new URL(p[0],location.href).href}});
    return best;
  };
  const cap=i=>{const f=i.closest('figure'),c=f&&f.querySelector('figcaption');return i.alt||(c?c.textContent.trim():'')};
  const mark=()=>document.querySelectorAll('main img').forEach(i=>{
    if(i.dataset.lb||!ok(i))return;
    i.dataset.lb=1;i.tabIndex=0;i.setAttribute('role','button');
    i.setAttribute('aria-haspopup','dialog');
  });
  const label=i=>i.setAttribute('aria-label','הגדלת התמונה'+(i.alt?': '+i.alt:''));

  let box,img,txt,cnt,prevB,nextB,list=[],k=0,opener,css=0;
  function build(){
    const s=document.createElement('style');
    s.textContent=`
.lb{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;background:rgba(35,49,54,.95);opacity:0;transition:opacity .22s;touch-action:none;-webkit-tap-highlight-color:transparent}
.lb[hidden]{display:none}
.lb.on{opacity:1}
.lb figure{margin:0;display:flex;flex-direction:column;align-items:center;gap:12px;max-width:94vw}
.lb img{display:block;max-width:94vw;max-height:calc(100vh - 150px);max-height:calc(100dvh - 150px);width:auto;height:auto;object-fit:contain;box-shadow:0 10px 40px rgba(0,0,0,.35);transition:transform .22s,opacity .22s;user-select:none;-webkit-user-drag:none}
.lb figcaption{color:#fff;font:400 17px/1.5 Assistant,sans-serif;text-align:center;max-width:760px;padding:0 16px}
.lb .n{position:absolute;top:22px;right:24px;color:rgba(255,255,255,.85);font:600 15px Assistant,sans-serif;direction:ltr}
.lb button{position:absolute;display:grid;place-items:center;width:52px;height:52px;border:0;border-radius:50%;background:rgba(255,255,255,.14);color:#fff;cursor:pointer;padding:0;transition:background .2s}
.lb button:hover{background:rgba(255,255,255,.28)}
.lb button:focus-visible{outline:3px solid #D2C3C8;outline-offset:3px}
.lb svg{width:26px;height:26px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.lb .x{top:12px;left:14px}
.lb .pv{right:18px;top:50%;margin-top:-26px}
.lb .nx{left:18px;top:50%;margin-top:-26px}
.lb[data-one] .pv,.lb[data-one] .nx,.lb[data-one] .n{display:none}
@media (max-width:700px){.lb .pv,.lb .nx{top:auto;bottom:16px;margin:0}.lb img{max-height:calc(100dvh - 170px)}.lb figure{margin-bottom:40px}}
@media (prefers-reduced-motion:reduce){.lb,.lb img{transition:none}}
img[data-lb]{cursor:zoom-in}
img[data-lb]:focus-visible{outline:3px solid #5F4258;outline-offset:3px}`;
    document.head.appendChild(s);
    const ic=d=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`;
    box=document.createElement('div');box.className='lb';box.hidden=true;
    box.setAttribute('role','dialog');box.setAttribute('aria-modal','true');box.setAttribute('aria-label','תצוגת תמונה');
    box.innerHTML=`<span class="n" aria-live="polite"></span><figure><img alt=""><figcaption></figcaption></figure>`+
      `<button type="button" class="pv" aria-label="התמונה הקודמת">${ic('M9 5l7 7-7 7')}</button>`+
      `<button type="button" class="nx" aria-label="התמונה הבאה">${ic('M15 5 8 12l7 7')}</button>`+
      `<button type="button" class="x" aria-label="סגירה">${ic('M6 6l12 12M18 6 6 18')}</button>`;
    document.body.appendChild(box);
    img=box.querySelector('img');txt=box.querySelector('figcaption');cnt=box.querySelector('.n');
    prevB=box.querySelector('.pv');nextB=box.querySelector('.nx');
    prevB.onclick=()=>go(-1);nextB.onclick=()=>go(1);
    box.querySelector('.x').onclick=close;
    box.addEventListener('click',e=>{if(e.target===box||e.target.tagName==='FIGURE')close()});
    box.addEventListener('keydown',e=>{
      if(e.key==='Escape'){e.preventDefault();close()}
      else if(e.key==='ArrowLeft'){e.preventDefault();go(1)}   /* RTL: left = next */
      else if(e.key==='ArrowRight'){e.preventDefault();go(-1)}
      else if(e.key==='Tab'){ /* keep focus inside the dialog */
        const f=[...box.querySelectorAll('button')].filter(b=>b.offsetParent);
        const a=f[0],z=f[f.length-1];
        if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}
        else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}
      }
    });
    /* swipe: right = next (RTL), down = close */
    let x0=null,y0=0,dx=0,dy=0;
    box.addEventListener('touchstart',e=>{if(e.touches.length>1){x0=null;return}x0=e.touches[0].clientX;y0=e.touches[0].clientY;dx=dy=0},{passive:true});
    box.addEventListener('touchmove',e=>{if(x0===null)return;dx=e.touches[0].clientX-x0;dy=e.touches[0].clientY-y0;
      img.style.transition='none';img.style.transform=Math.abs(dx)>Math.abs(dy)?(list.length>1?`translateX(${dx}px)`:''):(dy>0?`translateY(${dy}px)`:'');
      if(dy>0&&Math.abs(dy)>Math.abs(dx))img.style.opacity=Math.max(.3,1-dy/400)},{passive:true});
    box.addEventListener('touchend',()=>{if(x0===null)return;x0=null;img.style.transition='';img.style.opacity='';
      if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)&&list.length>1){go(dx>0?1:-1);return}
      if(dy>90&&dy>Math.abs(dx)){close();return}
      img.style.transform=''});
  }
  function show(){
    const i=list[k];
    img.style.transform='';img.src=big(i);img.alt=i.alt||'';
    txt.textContent=cap(i);txt.hidden=!txt.textContent;
    cnt.textContent=(k+1)+' / '+list.length;
    box.toggleAttribute('data-one',list.length<2);
    [list[k+1],list[k-1]].forEach(n=>{if(n){const p=new Image();p.src=big(n)}}); /* preload neighbours */
  }
  function go(d){if(list.length<2)return;k=(k+d+list.length)%list.length;show()}
  function open(i){
    if(!box)build();
    const sec=i.closest('section')||document.querySelector('main');
    list=[...sec.querySelectorAll('img[data-lb]')].filter(x=>x.offsetParent||x===i);
    k=Math.max(0,list.indexOf(i));opener=i;
    show();box.hidden=false;
    document.documentElement.style.overflow='hidden';
    requestAnimationFrame(()=>box.classList.add('on'));
    box.querySelector('.x').focus();
  }
  function close(){
    if(!box||box.hidden)return;
    box.classList.remove('on');document.documentElement.style.overflow='';
    setTimeout(()=>{box.hidden=true;img.removeAttribute('src')},200);
    if(opener)opener.focus({preventScroll:true});
  }
  document.addEventListener('click',e=>{const i=e.target.closest&&e.target.closest('img[data-lb]');if(i){e.preventDefault();open(i)}});
  document.addEventListener('keydown',e=>{const i=e.target;if(i.dataset&&i.dataset.lb&&i.tagName==='IMG'&&(e.key==='Enter'||e.key===' ')){e.preventDefault();open(i)}});
  document.addEventListener('focusin',e=>{const i=e.target;if(i.dataset&&i.dataset.lb&&i.tagName==='IMG')label(i)});
  const start=()=>{mark();document.querySelectorAll('img[data-lb]').forEach(label)};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
