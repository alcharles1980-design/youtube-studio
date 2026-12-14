"""The hook (first 45.2 s) of this video: 9 hand-made scenes, one per hook line.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (film it with pipeline/render/engine/shoot.py)
Timings come from VIDEO_DIR/voice/hook_durs.json; pictures from WORK_DIR/bg/ (made by the engine's prep_backgrounds)."""
import json, sys, pathlib
VIDEO, WORK = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
REPO = VIDEO.parents[1]
sys.path.insert(0, str(REPO / 'pipeline/render/engine'))
from paths import prep_backgrounds
prep_backgrounds(VIDEO, WORK)
from analyst import analyst, LOCKED
F={k:analyst(k,s=420,**LOCKED) for k in ['money','skeptical','shocked']}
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
const big=v=>v>=1e9?'$'+(v/1e9).toFixed(0)+' BILLION':v>=1e6?'$'+(v/1e6).toFixed(0)+' MILLION':'$'+Math.round(v).toLocaleString();
const S=[
 // 1: $176 BILLION
 (p,t)=>{const v=176e9*Math.pow(C(p*2.6),3);const sl=B((p-0.6)*3);return bg('bg/coins_klein4.jpg',p,1.18,1.08,-0.3,0.25)+rain(t,p,22,1150,650,700)+`<div class="card" style="left:110px;top:${L(-320,150,E(p*3))}px;transform:rotate(-2deg) scale(${p>0.38?L(1.3,1,E((p-.38)*6)):1})"><div class="k">END OF 2025</div><div class="a" style="font-size:170px;margin-top:6px;color:${p>0.38?RED:INK}">${p>0.38?'$176 BILLION':big(v)}</div></div><div class="src">Source: Berkshire Hathaway 2025 Annual Report</div>`},
 // 2: other people's money, not ours
 (p,t)=>{const sw=Math.sin(t*3)*4;const stamp=E((p-0.45)*4);return bg('bg/coins_klein4.jpg',p,1.08,1.0,-0.3,0.25)+`<div class="card" style="left:110px;top:150px;transform:rotate(-2deg)"><div class="k">END OF 2025</div><div class="a" style="font-size:120px;margin-top:6px">$176 BILLION</div><div style="font:700 40px Inter;margin-top:14px">of <span style="background:${YEL};padding:0 8px">other people's money</span></div></div>
 <div class="a" style="position:absolute;left:1250px;top:${L(-200,520,B(p*2.2))}px;font-size:96px;color:#fff;background:${RED};padding:10px 34px;border:6px solid ${INK};transform:rotate(${-8+sw}deg)">NOT THEIRS</div>
 <div class="a" style="position:absolute;left:180px;top:620px;font-size:110px;color:${RED};border:10px solid ${RED};padding:6px 30px;opacity:${stamp};transform:rotate(-10deg) scale(${L(2.2,1,stamp)})">“FLOAT”</div><div class="src">Source: Berkshire Hathaway 2025 Annual Report</div>`},
 // 3: Berkshire got to invest it (not 'free': N14)
 (p,t)=>bg('bg/pipes.jpg',p,1.25,1.12,0.55,0.15)+`<div class="a" style="position:absolute;left:${L(-900,120,E(p*3))}px;top:160px;font-size:150px;color:${INK};background:${YEL};padding:10px 40px;border:6px solid ${INK}">BERKSHIRE INVESTS IT</div>`,
 // 4: paid $7.3B to hold it
 (p,t)=>{const flip=E((p-0.35)*3.5);const v=L(1.0,7.3,E((p-0.49)*2.5));return bg('bg/pipes.jpg',p,1.0,1.08,-0.4,0,0.35)+rain(t,p,16,200,800,750)+`<div class="card" style="left:150px;top:150px;transform:rotate(-2deg) perspective(900px) rotateX(${(1-flip)*0}deg)"><div class="k">COST OF HOLDING IT · 2025</div><div class="a" style="font-size:150px;margin-top:8px;color:${flip>0.5?RED:INK}">${flip<0.5?'?':'PAID +$'+v.toFixed(1)+'B'}</div><div style="font:600 30px Inter;margin-top:10px;color:#55524B">${flip<0.5?'what did holding it cost?':'2025 insurance underwriting profit'}</div></div><div style="position:absolute;left:1400px;top:${L(1150,560,B((p-0.5)*3))}px">${FACE.money}</div><div class="src">Source: Berkshire Hathaway 2025 results ($7.26B)</div>`},
 // 5: 1967, $8.6M deal in Omaha -> scale
 (p,t)=>{if(p<0.55){const q=p/0.55;return bg('bg/omaha_street.jpg',q,1.0,1.1,-0.35,0.05)+`<div class="card" style="left:${L(2000,1150,E(q*2.5))}px;top:230px;transform:rotate(-2deg)"><div class="k">OMAHA · 1967</div><div class="a" style="font-size:140px;margin-top:8px">$${L(0,8.6,E((q-.15)*2)).toFixed(1)}M</div><div style="font:600 30px Inter;margin-top:6px;color:#55524B">National Indemnity</div></div><div class="src">Source: Buffett, 2014 shareholder letter</div>`}
  const q=(p-0.55)/0.45;const R=L(4,430,E(q*1.6));const r=R/143;return `<div style="position:absolute;inset:0;background:${PAPER};opacity:${E(q*6)}"><svg width="1920" height="1080"><line x1="80" y1="930" x2="1840" y2="930" stroke="${INK}" stroke-width="6"/><circle cx="560" cy="${930-Math.max(r,3)}" r="${Math.max(r,3)}" fill="${INK}"/><path d="M430 800 L548 912" stroke="${RED}" stroke-width="6" marker-end="url(#ah)"/><defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="${RED}"/></marker></defs><circle cx="1250" cy="${930-R}" r="${R}" fill="${YEL}" stroke="${INK}" stroke-width="9"/><circle cx="1250" cy="${930-R}" r="${R*0.78}" fill="none" stroke="${INK}" stroke-width="5"/></svg><div class="a" style="position:absolute;left:230px;top:690px;font-size:60px">$8.6M<div style="font:700 30px Inter;color:${RED}">1967 DEAL</div></div><div class="a" style="position:absolute;left:1120px;top:${930-R-20}px;font-size:80px;opacity:${E((q-.4)*4)}">$176B<div style="font:700 30px Inter;color:${RED}">FLOAT · 2025</div></div><div style="position:absolute;left:120px;bottom:40px;font:600 24px Inter;color:#55524B">Circle areas to scale. Different measures: purchase price vs float.</div></div>`},
 // 6: Buffett died
 (p,t)=>`<div style="position:absolute;inset:0;background:${INK};"></div><div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:${E(p*2.5)};transform:scale(${L(1.04,1,p)})"><div class="a" style="font-size:130px;color:#fff;letter-spacing:4px">WARREN BUFFETT</div><div style="width:${L(0,700,E((p-.2)*2))}px;height:8px;background:${RED};margin:28px 0"></div><div style="font:600 48px Inter;color:#d8d4cb;letter-spacing:8px">1930 – 2026</div></div><div class="src" style="background:none;color:#8d897f">Source: Berkshire Hathaway statement, 1 Dec 2026</div>`,
 // 7: researchers
 (p,t)=>{const a=E((p-0.4)*2.5);return bg('bg/study.jpg',p,1.05,1.25,-0.35,-0.35)+`<div class="card" style="left:${L(-800,120,E(p*3))}px;top:110px;width:780px;transform:rotate(-1.5deg)"><div style="font:600 26px Inter;color:#55524B">Financial Analysts Journal · 2018</div><div style="font:800 54px Inter;margin-top:8px;line-height:1.15"><span style="background:linear-gradient(transparent 55%,${YEL} 55%)">Buffett's Alpha</span></div><div style="font:600 26px Inter;margin-top:8px;color:#55524B">Frazzini, Kabiller &amp; Pedersen</div></div>
  <div class="a" style="position:absolute;left:120px;top:560px;font-size:96px;color:#fff;background:${RED};padding:10px 34px;border:6px solid ${INK};opacity:${E((p-.55)*4)};transform:rotate(-3deg) scale(${L(1.6,1,E((p-.35)*4))})">NO MAGIC</div><div class="src">Source: Frazzini, Kabiller &amp; Pedersen, FAJ 2018</div>`},
 // 8: that pile of money was
 (p,t)=>bg('bg/engine.jpg',p,1.45,1.6,-0.55,0.05)+rain(t,p,14,900,700,900)+`<div class="a" style="position:absolute;left:120px;top:${L(-200,140,B(p*2.5))}px;font-size:110px;color:#fff;background:${INK};padding:12px 40px">A SIMPLE STYLE</div><div class="a" style="position:absolute;left:120px;top:${L(1200,330,B((p-.3)*2.5))}px;font-size:80px;background:${YEL};padding:8px 30px;border:6px solid ${INK}">+ THE PILE OF MONEY</div>`,
 // 9: question
 (p,t)=>`<div style="position:absolute;inset:0;background:${PAPER}"></div><div class="a" style="position:absolute;left:140px;top:${L(-200,230,B(p*3))}px;font-size:150px">WHAT IS IT?</div><div class="a" style="position:absolute;left:140px;top:450px;font-size:150px;opacity:${E((p-.35)*4)};transform:translateX(${L(-60,0,E((p-.35)*4))}px)"><span style="background:linear-gradient(transparent 50%,${YEL} 50%);padding:0 10px">WHY CAN'T YOU</span><br>COPY HIM?</div><div style="position:absolute;left:1420px;top:${L(1150,560,B((p-.2)*3))}px">${FACE.skeptical}</div>`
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
