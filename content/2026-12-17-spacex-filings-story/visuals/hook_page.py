"""The hook (the first ~30-45 s): one scene per hook paragraph, made from a short list of scene types. A starter for any
new video (13 Dec 2026): edit SCENES below and nothing else; the pilot's hand-made hook
(content/2026-12-12-buffett-real-engine/visuals/hook_page.py) shows what a custom scene can add.
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (filmed by pipeline/render/engine/shoot.py; render_video.py
runs it, and `render_video.py VIDEO WORK --opening` makes the opening test from it)
Timings: VIDEO_DIR/voice/hook_durs.json ('pdurs' = one duration per hook PARAGRAPH, which a paragraph of two sentences needs; older files have only 'durs' = one per
sentence; HOOK_PARAGRAPHS in spec.py must match len(SCENES)).
Punches: VIDEO_DIR/voice/hook_punch.json ([{t, txt?, hit?, hold?}]: key-word slams and zoom punches; optional).
Pictures: background names from visuals/backgrounds/ (no .jpg). Every number on screen is sourced ('src') or says "example".

Scene types (all keys except 'type' optional unless marked *):
  number   *value, prefix ('$'), unit ('BILLION'), kick (small red line above), bg, src   - a counter that ticks up, then a stamp
           (stamp) lands; value is the full number, e.g. 176e9 with unit 'BILLION' shows $176 BILLION
  headline *text, bg, color ('yellow'|'ink'|'red'), sub, src                             - one big strip that slides in
  card     *big, kick, stamp, bg, src                                                    - a white card, then an optional red stamp
  name     *name, *role, bg, f (Analyst face shown small), src                           - who this is about (rule R6: drawn, named)
  quote    *q, *s (who and when), bg                                                      - a quote card with its source
  dark     *text, sub                                                                    - white words on black (a turn, a death)
  question *text, f (Analyst face, default 'skeptical')                                  - the main question, by 0:30 (rule R2)
Camera: every scene with a bg drifts from zoom z0 to z1 toward (fx, fy) (defaults 1.0 -> 1.12, centre); set 'cam': [z0, z1, fx, fy]."""
import json, sys, pathlib
# P27 (Albert, 14 Dec 2026: "the animation is too fast it doesnt let the view process it"): every stretch of the hook that shows a number or a
# comparison, in hook seconds, as (t0, t1, 'what'). Each must hold 2.5 s or more with no full scene change inside, or opening_check.py FAILS. A hook that
# shows digits and leaves this empty also FAILS. Fill it in from `python3 pipeline/qa/pace_check.py OPENING.mp4 --scenes` once the opening is filmed.
NUMBER_HOLDS = []   # e.g. [(4.0, 7.2, '$176 billion counter and stamp')]
VIDEO, WORK = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
REPO = VIDEO.parents[1]
sys.path.insert(0, str(REPO / 'pipeline/render/engine'))
from paths import prep_backgrounds
from analyst import analyst, LOCKED

# ---- edit this list: one entry per hook paragraph, in order --------------------------------------------------------------
SCENES = [
    {'type': 'number', 'value': 100e9, 'prefix': '$', 'unit': 'BILLION', 'kick': 'EXAMPLE: THE BIG NUMBER', 'stamp': 'EXAMPLE', 'bg': None},
    {'type': 'headline', 'text': 'WHAT THE NUMBER MEANS', 'color': 'yellow', 'sub': 'one short line', 'bg': None},
    {'type': 'name', 'name': 'Founder Name', 'role': 'Founder, Company', 'f': 'thinking', 'bg': None},
    {'type': 'question', 'text': 'HOW DID THEY DO IT?'},
]
# ------------------------------------------------------------------------------------------------------------------------------

prep_backgrounds(VIDEO, WORK)
FACES = {k: analyst(k, s=420, **LOCKED) for k in ['money', 'skeptical', 'shocked', 'thinking', 'calm', 'worried', 'smug', 'confused', 'sad', 'angry']}
_hd = json.load(open(VIDEO / 'voice/hook_durs.json')); D = _hd.get('pdurs', _hd['durs'])   # one per hook paragraph
assert len(D) == len(SCENES), f'{len(SCENES)} hook scenes but {len(D)} hook paragraphs in voice/hook_durs.json'
_pp = VIDEO / 'voice/hook_punch.json'
PUNCH = json.load(open(_pp)) if _pp.exists() else []

html = r'''<!doctype html><html><head><meta charset="utf-8">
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
const FACE=FACES, D=DURS, PUNCH=PUNCHES, SC=SCENELIST;
const E=p=>p<=0?0:p>=1?1:1-Math.pow(1-p,3), C=p=>Math.min(1,Math.max(0,p)), B=p=>{p=C(p);const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}, L=(a,b,p)=>a+(b-a)*p;
const esc=s=>String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
function bg(o,p){if(!o.bg)return `<div style="position:absolute;inset:0;background:${PAPER}"></div>`;const c=o.cam||[1.0,1.12,0,0];const z=L(c[0],c[1],p);
 return `<div style="position:absolute;inset:0;overflow:hidden"><img src="bg/${o.bg}.jpg" style="position:absolute;width:2112px;left:-96px;top:-63px;transform:translate(${c[2]*(z-1)*-600}px,${c[3]*(z-1)*-400}px) scale(${z})"></div>`}
const src=o=>o.src?`<div class="src">${esc(o.src)}</div>`:'';
function big(v,unit){if(unit==='TRILLION')return (v/1e12).toFixed(v<1e13?1:0);if(unit==='BILLION')return (v/1e9).toFixed(v<1e10?1:0);if(unit==='MILLION')return (v/1e6).toFixed(v<1e7?1:0);return Math.round(v).toLocaleString()}
const T={
 number:(o,p)=>{const v=o.value*Math.pow(C(p*2.6),3);const sl=B((p-0.6)*3);return bg(o,p)+`<div class="card" style="left:110px;top:${L(-320,180,E(p*3))}px;transform:rotate(-2deg)">${o.kick?`<div class="k">${esc(o.kick)}</div>`:''}<div class="a" style="font-size:190px;margin-top:10px">${esc(o.prefix||'')}${big(v,o.unit)}${o.unit?' '+esc(o.unit):''}</div></div>`+(o.stamp?`<div class="a" style="position:absolute;left:160px;top:620px;font-size:110px;color:${RED};border:10px solid ${RED};padding:6px 30px;opacity:${C(sl)};transform:rotate(-8deg) scale(${L(2.2,1,C(sl))})">${esc(o.stamp)}</div>`:'')+src(o)},
 headline:(o,p)=>{const col=o.color==='ink'?[INK,'#fff']:o.color==='red'?[RED,'#fff']:[YEL,INK];return bg(o,p)+`<div class="a" style="position:absolute;left:${L(-1200,120,E(p*3))}px;top:160px;font-size:140px;max-width:1650px;color:${col[1]};background:${col[0]};padding:10px 40px;border:6px solid ${INK}">${esc(o.text)}</div>`+(o.sub?`<div style="position:absolute;left:120px;top:${L(1100,420,E((p-0.2)*3))}px;font:800 54px Inter;background:#fff;border:6px solid ${INK};padding:16px 30px">${esc(o.sub)}</div>`:'')+src(o)},
 card:(o,p)=>{const st=E((p-0.45)*4);return bg(o,p)+`<div class="card" style="left:110px;top:150px;transform:rotate(-2deg) translateY(${L(-500,0,E(p*3))}px)">${o.kick?`<div class="k">${esc(o.kick)}</div>`:''}<div class="a" style="font-size:150px;margin-top:10px">${esc(o.big)}</div></div>`+(o.stamp?`<div class="a" style="position:absolute;left:180px;top:620px;font-size:110px;color:${RED};border:10px solid ${RED};padding:6px 30px;opacity:${st};transform:rotate(-10deg) scale(${L(2.2,1,st)})">${esc(o.stamp)}</div>`:'')+src(o)},
 name:(o,p)=>bg(o,p)+`<div class="card" style="left:${L(-900,110,E(p*3))}px;bottom:110px;padding:24px 40px"><div class="a" style="font-size:96px">${esc(o.name)}</div><div style="font:700 36px Inter;margin-top:8px;color:#55524B">${esc(o.role)}</div></div>`+(o.f?`<div style="position:absolute;right:60px;top:${L(1100,560,B((p-0.3)*3))}px;transform:scale(.7);transform-origin:top right">${FACE[o.f]}</div>`:'')+src(o),
 quote:(o,p)=>bg(o,p)+`<div class="card" style="left:160px;top:${L(1100,220,E(p*3))}px;width:1500px;transform:rotate(-1deg)"><div style="font:800 64px Inter;line-height:1.2">“${esc(o.q)}”</div><div style="font:700 34px Inter;margin-top:24px;color:#55524B">${esc(o.s)}</div></div>`,
 dark:(o,p)=>`<div style="position:absolute;inset:0;background:${INK}"></div><div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:${E(p*2.5)};transform:scale(${L(1.04,1,p)})"><div class="a" style="font-size:150px;color:#fff;text-align:center;max-width:1600px">${esc(o.text)}</div>${o.sub?`<div style="font:700 44px Inter;color:#bbb;margin-top:30px">${esc(o.sub)}</div>`:''}</div>`,
 question:(o,p)=>`<div style="position:absolute;inset:0;background:${PAPER}"></div><div class="a" style="position:absolute;left:140px;top:${L(-300,300,B(p*3))}px;font-size:150px;max-width:1150px">${esc(o.text)}</div><div style="position:absolute;right:120px;top:${L(1100,330,B((p-0.25)*3))}px">${FACE[o.f||'skeptical']}</div>`,
};
const starts=[];let acc=0;for(const d of D){starts.push(acc);acc+=d}window.TOTAL=acc;
const S=SC.map(o=>(p,t)=>T[o.type](o,p,t));
window.render=function(t){let i=0;while(i<D.length-1&&t>=starts[i+1])i++;const p=(t-starts[i])/D[i];
 let h=S[i](p,t);const into=t-starts[i];const X=0.25;if(i>0&&into<X){const q=into/X;h=`<div style="position:absolute;inset:0">${S[i-1](1,t)}</div><div style="position:absolute;inset:0;opacity:${q};transform:translateX(${(1-q)*70}px)">${h}</div>`}
 let z=1,sx=0,sy=0,word='',wq=0,wt=0;for(let k=0;k<PUNCH.length;k++){const e=PUNCH[k];const dt=t-e.t;if(dt<0)break;
  if(dt<0.35){z+=0.06*Math.pow(1-dt/0.35,2);if(e.hit){sx=Math.sin(t*90)*14*(1-dt/0.35);sy=Math.cos(t*77)*10*(1-dt/0.35)}}
  if(e.txt){const nx=PUNCH.slice(k+1).find(x=>x.txt);const end=Math.min(e.t+(e.hold||1.8),nx?nx.t:1e9);if(t<end){word=e.txt;wt=dt;wq=t>end-0.2?(end-t)/0.2:1}}}
 h=`<div style="position:absolute;inset:0;transform:translate(${sx}px,${sy}px) scale(${z});transform-origin:50% 45%">${h}</div>`;
 if(word){const q=B(wt/0.25);h+=`<div class="a" style="position:absolute;left:50%;bottom:90px;transform:translateX(-50%) scale(${L(1.6,1,q)}) rotate(-2deg);opacity:${wq*C(wt/0.08)};font-size:118px;color:#fff;background:${INK};padding:10px 40px;border-bottom:12px solid ${RED};white-space:nowrap">${esc(word)}</div>`}
 document.getElementById('s').innerHTML=h;document.getElementById('grain').style.backgroundPosition=`${(t*977)%960}px ${(t*631)%540}px`;}
</script></body></html>'''
missing = [o.get('type') for o in SCENES if o.get('type') not in ('number', 'headline', 'card', 'name', 'quote', 'dark', 'question')]
assert not missing, f'unknown hook scene type(s): {missing}'
open(WORK / 'hook.html', 'w').write(html.replace('FACES', json.dumps(FACES)).replace('PUNCHES', json.dumps(PUNCH))
                                   .replace('DURS', json.dumps(D)).replace('SCENELIST', json.dumps(SCENES)))
print('hook page:', len(SCENES), 'scenes,', round(sum(D), 1), 's')
