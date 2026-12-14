"""The hook of "Jensen Huang's Three Bets": 5 hand-made scenes, one per hook paragraph (bar, 31x, NV1, quote, question).
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (film it with pipeline/render/engine/shoot.py)
Timings come from VIDEO_DIR/voice/hook_durs.json; pictures from WORK_DIR/bg/ (made by the engine's prep_backgrounds)."""
import json, sys, pathlib
VIDEO, WORK = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
REPO = VIDEO.parents[1]
sys.path.insert(0, str(REPO / 'pipeline/render/engine'))
from paths import prep_backgrounds
prep_backgrounds(VIDEO, WORK)
from analyst import analyst, LOCKED
F={k:analyst(k,s=420,**LOCKED) for k in ['skeptical','shocked']}
D=json.load(open(VIDEO/'voice/hook_durs.json'))['durs']
_pp=VIDEO/'voice/hook_punch.json'
PUNCH=json.load(open(_pp)) if _pp.exists() else []   # [{t, txt?, hit?}]: key-word slams and zoom punches (punchy hook, 13 Dec 2026)
html=r'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box}html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#F7F5F0;font-family:Inter}
.a{font-family:Anton,sans-serif;text-transform:uppercase;line-height:1}
.card{position:absolute;background:#fff;border:6px solid #121212;box-shadow:14px 14px 0 rgba(18,18,18,.18);padding:30px 44px}
.k{font:800 30px Inter;letter-spacing:5px;color:#C8322A}
.src{position:absolute;right:40px;bottom:30px;font:500 24px Inter;color:#3c3a35;background:rgba(247,245,240,.9);padding:6px 12px}
#grain{position:absolute;inset:0;background:url(noise.png);background-size:960px 540px;mix-blend-mode:multiply;opacity:.09}
</style></head><body><div id="s"></div><div id="grain"></div>
<script>
const INK='#121212',RED='#C8322A',YEL='#FFD23F',PAPER='#F7F5F0';
const FACE=FACES, D=DURS, PUNCH=PUNCHES;
const E=p=>p<=0?0:p>=1?1:1-Math.pow(1-p,3), C=p=>Math.min(1,Math.max(0,p)), B=p=>{p=C(p);const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}, L=(a,b,p)=>a+(b-a)*p;
function bg(img,p,z0,z1,fx,fy,dim){const z=L(z0,z1,p);return `<div style="position:absolute;inset:0;overflow:hidden"><img src="${img}" style="position:absolute;width:2112px;left:-96px;top:-63px;transform:translate(${fx*(z-1)*-900}px,${fy*(z-1)*-900}px) scale(${z});transform-origin:50% 50%">${dim?`<div style="position:absolute;inset:0;background:rgba(247,245,240,${dim})"></div>`:''}</div>`}
function rain(t,p,n,x0,w,y1){let s='';for(let i=0;i<n;i++){const st=(i*0.071)%1*0.6;const q=C((p-st)*2.4);if(q<=0)continue;const y=L(-90,y1+((i*61)%160),q*q);const x=x0+((i*137)%w);s+=`<g transform="translate(${x} ${y}) rotate(${(t*200+i*40)%360})"><ellipse rx="30" ry="${9+9*Math.abs(Math.sin(t*7+i))}" fill="${YEL}" stroke="${INK}" stroke-width="5"/></g>`}return `<svg style="position:absolute;inset:0" width="1920" height="1080">${s}</svg>`}
function gear(cx,cy,r,teeth,ang,fill){let d='';for(let i=0;i<teeth*2;i++){const a=i*Math.PI/teeth+ang;const rr=i%2?r:r*1.18;d+=(i?'L':'M')+(cx+rr*Math.cos(a)).toFixed(1)+' '+(cy+rr*Math.sin(a)).toFixed(1)}return `<path d="${d}Z" fill="${fill}" stroke="${INK}" stroke-width="7"/><circle cx="${cx}" cy="${cy}" r="${r*.35}" fill="${PAPER}" stroke="${INK}" stroke-width="7"/>`}
const big=v=>v>=1e9?'$'+(n=>n>=29&&n<=34?35:n)(Math.round(v/1e9))+' BILLION':v>=1e6?'$'+(v/1e6).toFixed(0)+' MILLION':'$'+Math.round(v).toLocaleString();
const S=[
 // 0: $215.9 BILLION, one bar grows past the top of the frame
 (p,t)=>{const v=215.9e9*E(p*2.4);const gr=E(p*2.2);const sl=B((p-0.45)*3.2);const flip=p>0.42;
  return `<div style="position:absolute;inset:0;background:${PAPER};background-image:linear-gradient(rgba(18,18,18,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(18,18,18,.05) 2px,transparent 2px);background-size:96px 96px"></div>
  <svg style="position:absolute;inset:0" width="1920" height="1080"><line x1="80" y1="1000" x2="1840" y2="1000" stroke="${INK}" stroke-width="6"/><rect x="1480" y="${1000-gr*1300}" width="300" height="${gr*1300}" fill="${flip?RED:YEL}" stroke="${INK}" stroke-width="8"/></svg>
  <div class="card" style="left:90px;top:${L(-320,130,E(p*3))}px;transform:rotate(-2deg) scale(${flip?L(1.25,1,E((p-.42)*7)):1})"><div class="k">NVIDIA · SALES</div><div class="a" style="font-size:150px;margin-top:6px;color:${flip?RED:INK}">${flip?'$215.9 BILLION':big(v)}</div></div>
  <div class="a" style="position:absolute;left:150px;top:560px;font-size:64px;background:${INK};color:#fff;padding:10px 30px;opacity:${E((p-.62)*5)};transform:rotate(-2deg) translateX(${L(-80,0,E((p-.62)*5))}px)">FISCAL 2026</div>
  <div class="a" style="position:absolute;left:150px;top:690px;font-size:50px;background:${YEL};border:6px solid ${INK};padding:8px 26px;opacity:${E((p-.78)*5)};transform:rotate(-2deg)">= THE YEAR TO JANUARY 2026</div>
  <div class="src">Source: NVIDIA 10-K, fiscal 2026</div>`},
 // 1: 31 times: the tiny bar nine years earlier
 (p,t)=>{const tb=E((p-0.1)*4);const st=E((p-0.5)*5);
  return `<div style="position:absolute;inset:0;background:${PAPER};background-image:linear-gradient(rgba(18,18,18,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(18,18,18,.05) 2px,transparent 2px);background-size:96px 96px"></div>
  <svg style="position:absolute;inset:0" width="1920" height="1080"><line x1="80" y1="1000" x2="1840" y2="1000" stroke="${INK}" stroke-width="6"/><rect x="1480" y="-300" width="300" height="1300" fill="${RED}" stroke="${INK}" stroke-width="8"/><rect x="1060" y="${1000-42*tb}" width="150" height="${42*tb}" fill="${YEL}" stroke="${INK}" stroke-width="7"/></svg>
  <div class="a" style="position:absolute;left:760px;top:${L(860,780,E((p-.1)*4))}px;opacity:${E((p-.1)*6)};font-size:96px">$6.9 BILLION</div><div class="k" style="position:absolute;left:1010px;top:${L(960,900,E((p-.15)*4))}px;opacity:${E((p-.15)*6)};font-size:34px">FISCAL 2017</div>
  <div class="card" style="left:90px;top:130px;transform:rotate(-2deg)"><div class="k">FISCAL 2026</div><div class="a" style="font-size:120px;margin-top:6px;color:${RED}">$215.9 BILLION</div></div>
  <div class="a" style="position:absolute;left:150px;top:470px;font-size:300px;color:${RED};border:16px solid ${RED};padding:0 50px;opacity:${st};transform:rotate(-7deg) scale(${L(2.4,1,st)})">31x</div>
  <div class="src">Source: NVIDIA 10-Ks, fiscal 2017 and 2026; our sum</div>`},
 // 2: the NV1 box, a red crack
 (p,t)=>{const cr=C((p-0.3)*2.4);const f=B((p-0.5)*3);
  return bg('bg/nv1_box_1995_v4.jpg',p,1.05,1.2,-0.15,0.1)+`<svg style="position:absolute;inset:0" width="1920" height="1080"><path d="M560 300 L640 420 L600 500 L700 620 L660 700 L760 820" fill="none" stroke="${RED}" stroke-width="16" stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="${900*(1-cr)}"/></svg>
  <div class="card" style="left:${L(2000,1080,E(p*3))}px;top:110px;transform:rotate(-2deg)"><div class="k">THE FIRST CHIP · 1995</div><div class="a" style="font-size:150px;margin-top:6px">NV1</div></div>
  <div class="a" style="position:absolute;left:1080px;top:${L(1150,330,B((p-.25)*3))}px;font-size:70px;color:#fff;background:${RED};padding:8px 30px;border:6px solid ${INK};transform:rotate(-3deg)">NEARLY WENT UNDER</div>
  <div style="position:absolute;left:1470px;top:${L(1150,600,f)}px">${FACE.shocked}</div>`},
 // 3: Huang's words in ink, no likeness
 (p,t)=>{const w='Many nearly doomed us';const n=Math.floor(w.length*C((p-0.2)*1.6));
  return `<div style="position:absolute;inset:0;background:${PAPER}"></div>
  <div class="card" style="left:${L(-900,150,E(p*3))}px;top:230px;width:1620px;transform:rotate(-1.5deg)"><div class="k">HIS FAILURES, IN HIS WORDS</div><div style="font:800 104px Inter;line-height:1.1;margin-top:12px"><span style="background:linear-gradient(transparent 58%,${YEL} 58%)">“${w.slice(0,n)}${n<w.length?'<span style="opacity:.25">|</span>':''}”</span></div></div>
  <div style="position:absolute;left:${L(2000,180,E((p-.45)*3))}px;top:760px;background:${INK};color:#fff;padding:16px 30px;border-left:16px solid ${RED}"><div class="a" style="font-size:64px">Jensen Huang</div><div style="font:600 28px Inter;color:#d8d4cb;margin-top:4px">Co-founder, NVIDIA</div></div>
  <div class="src">Source: NVIDIA blog, 26 May 2023 (speech at National Taiwan University)</div>`},
 // 4: the question, three bets face down
 (p,t)=>{const cards=['GAMES','CUDA','DATA CENTRES'];let c='';for(let i=0;i<3;i++){const q=B((p-0.12-i*0.14)*3.4);c+=`<div style="position:absolute;left:${180+i*300}px;top:${L(1150,660,q)}px;width:240px;height:340px;background:${INK};border:8px solid #fff;outline:6px solid ${INK};border-radius:18px;transform:rotate(${(i-1)*5}deg);display:flex;align-items:center;justify-content:center"><div class="a" style="font-size:150px;color:${i==2?YEL:RED}">?</div></div>`}
  return `<div style="position:absolute;inset:0;background:${PAPER}"></div><div class="a" style="position:absolute;left:140px;top:${L(-200,70,B(p*3))}px;font-size:100px">HOW DID <span style="background:linear-gradient(transparent 50%,${YEL} 50%);padding:0 10px">THREE BETS</span> TAKE IT</div><div class="a" style="position:absolute;left:140px;top:195px;font-size:100px;opacity:${E((p-.25)*4)};transform:translateX(${L(-60,0,E((p-.25)*4))}px)">FROM A FAILED CHIP</div><div class="a" style="position:absolute;left:140px;top:320px;font-size:100px;opacity:${E((p-.4)*4)}">TO SALES THAT BIG?</div>
  <div class="a" style="position:absolute;left:140px;top:${L(1150,470,B((p-.65)*3))}px;font-size:84px;color:#fff;background:${RED};padding:8px 30px;border:6px solid ${INK};transform:rotate(-2deg)">AND WHAT DID EACH COST?</div>${c}<div style="position:absolute;left:1420px;top:${L(1150,560,B((p-.35)*3))}px">${FACE.skeptical}</div>`}
];
const starts=[];let acc=0;for(const d of D){starts.push(acc);acc+=d}window.TOTAL=acc;
window.render=function(t){let i=0;while(i<D.length-1&&t>=starts[i+1])i++;const p=(t-starts[i])/D[i];
 let h=S[i](p,t);const into=t-starts[i];const X=0.25;if(i>0&&into<X){const q=into/X;h=`<div style="position:absolute;inset:0">${S[i-1](1,t)}</div><div style="position:absolute;inset:0;opacity:${q};transform:translateX(${(1-q)*70}px)">${h}</div>`}
 // punch layer: a short zoom punch on every key word, a shake on hits, and the key word slammed on screen
 let z=1,sx=0,sy=0,word='',wq=0,wt=0;for(let k=0;k<PUNCH.length;k++){const e=PUNCH[k];const dt=t-e.t;if(dt<0)break;
  if(dt<0.35){z+=0.06*Math.pow(1-dt/0.35,2);if(e.hit){sx=Math.sin(t*90)*14*(1-dt/0.35);sy=Math.cos(t*77)*10*(1-dt/0.35)}}
  if(e.txt){const nx=PUNCH.slice(k+1).find(x=>x.txt);const end=Math.min(e.t+(e.hold||1.8),nx?nx.t:1e9);if(t<end){word=e.txt;wt=dt;wq=t>end-0.2?(end-t)/0.2:1}}}
 h=`<div style="position:absolute;inset:0;transform:translate(${sx}px,${sy}px) scale(${z});transform-origin:50% 45%">${h}</div>`;
 if(word){const q=B(wt/0.25);h+=`<div class="a" style="position:absolute;left:50%;bottom:90px;transform:translateX(-50%) scale(${L(1.6,1,q)}) rotate(-2deg);opacity:${wq*C(wt/0.08)};font-size:118px;color:#fff;background:${INK};padding:10px 40px;border-bottom:12px solid ${RED};white-space:nowrap">${word}</div>`}
 document.getElementById('s').innerHTML=h;document.getElementById('grain').style.backgroundPosition=`${(t*977)%960}px ${(t*631)%540}px`;}
</script></body></html>'''
open(WORK/'hook.html','w').write(html.replace('FACES',json.dumps(F)).replace('PUNCHES',json.dumps(PUNCH)).replace('DURS',json.dumps(D)))
