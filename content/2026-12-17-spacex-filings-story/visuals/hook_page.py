"""The hook of the SpaceX video: a fast documentary montage, 13 shots over the 4 hook paragraphs (v1, 18 Dec 2026).
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (film it with pipeline/render/engine/shoot.py; render_video.py does)
Pattern: content/2026-12-14-nvidia-jensen-huang/visuals/hook_page.py (Albert's notes on the NVIDIA opening: not too slow, not too fast at 7-11 s,
bars to scale and inside the frame, the company's name in the opening image). Here:
- the SpaceX name is OUR lettering (Anton on an ink band), no logo file; no photos of real people, no real person on screen at all;
- every bar is to scale (19.6 : 14.6) and sits inside the frame (nothing within 3 vh = 32 px of an edge);
- TIMINGS: shot starts are FRACTIONS of each paragraph, so they follow voice/hook_durs.json ('pdurs', one per hook paragraph); first fitted 18 Dec 2026 to the real voice.
  If it does not exist, paragraph lengths are ESTIMATED from word counts (2.65 words/s + 0.3 s), and
  NUMBER_HOLDS below are from those estimates: RE-FIT THEM and the SH fractions to the real timings once hook_durs.json exists (the page prints
  the holds it computes, and a WARNING when they differ from the declared list).
Facts on screen (all from script.md hook + claims.yaml): $19.6 billion spent on building things and $14.6 billion taken in, three months to
September 2026 (SpaceX Q3 2026 results release, 20 Oct 2026); first rocket failed about 30 seconds after lift-off, Kwajalein Atoll, March 2006
(FAA, 2Q 2006 launch report); filings, NASA, FAA records."""
import json, sys, pathlib
# Stretches that show a number or a comparison, in hook seconds (P27: each holds 2.5 s+ with no full scene change inside). ESTIMATED timings (see above).
NUMBER_HOLDS = [(2.84, 5.68, '$19.6 billion counter and red bar, to scale'),
                (5.68, 8.30, '$14.6 billion yellow bar beside it, same scale'),
                (8.30, 10.91, 'the same two bars larger: spent more than taken in'),
                (10.91, 13.47, 'KWAJALEIN ATOLL, MARCH 2006: the rocket over the atoll'),
                (13.47, 16.16, '30 SECONDS: the stopwatch ring fills to 30'),
                (26.68, 29.36, 'the small $19.6 billion and $14.6 billion cards beside the question')]
# Fitted 18 Dec 2026 to voice/hook_durs.json pdurs [10.915, 6.908, 5.145, 6.396]; re-fit if the voice is re-timed (the page prints the holds it computes).
VIDEO, WORK = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
REPO = VIDEO.parents[1]
sys.path.insert(0, str(REPO / 'pipeline/render/engine'))
from paths import prep_backgrounds
prep_backgrounds(VIDEO, WORK)
from analyst import analyst, LOCKED
F = {k: analyst(k, s=420, **LOCKED) for k in ['skeptical']}
WORDS = [29, 19, 13, 35]   # spoken words per hook paragraph (voice/lines.json 'say'), for the estimate only
_hd = VIDEO / 'voice/hook_durs.json'
if _hd.exists():
    _j = json.load(open(_hd)); D = _j.get('pdurs', _j.get('durs')); EST = False
else:
    D = [round(w / 2.65 + 0.3, 2) for w in WORDS]; EST = True
    print('WARNING: voice/hook_durs.json does not exist yet: paragraph lengths ESTIMATED from word counts', D)
assert len(D) == 4, f'4 hook paragraphs expected, got {len(D)}'
_pp = VIDEO / 'voice/hook_punch.json'
PUNCH = json.load(open(_pp)) if _pp.exists() else []
# shots: (paragraph, start fraction, end fraction, function name)
SHOTS = [(0, 0.00, 0.11, 'open'), (0, 0.11, 0.26, 'quarter'), (0, 0.26, 0.52, 'spent'), (0, 0.52, 0.76, 'taken'), (0, 0.76, 1.00, 'gap'),
         (1, 0.00, 0.37, 'atoll'), (1, 0.37, 0.76, 'thirty'), (1, 0.76, 1.00, 'failed'),
         (2, 0.00, 0.52, 'docs'), (2, 0.52, 1.00, 'records'),
         (3, 0.00, 0.30, 'paid'), (3, 0.30, 0.58, 'building'), (3, 0.58, 1.00, 'question')]
PS = [sum(D[:i]) for i in range(4)]
T = [PS[p] + a * D[p] for p, a, b, f in SHOTS] + [sum(D)]
_c = []   # computed holds, for the printed comparison
html = r'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box}html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#F7F5F0;font-family:Inter}
.a{font-family:Anton,sans-serif;text-transform:uppercase;line-height:1}
.card{position:absolute;background:#fff;border:6px solid #121212;box-shadow:14px 14px 0 rgba(18,18,18,.18);padding:26px 40px}
.k{font:800 30px Inter;letter-spacing:5px;color:#C8322A}
.src{position:absolute;right:40px;bottom:36px;font:500 24px Inter;color:#3c3a35;background:rgba(247,245,240,.92);padding:6px 12px}
.srcd{position:absolute;right:40px;bottom:36px;font:500 24px Inter;color:#e8e4da;background:rgba(18,18,18,.75);padding:6px 12px}
#grain{position:absolute;inset:0;background:url(noise.png);background-size:960px 540px;mix-blend-mode:multiply;opacity:.09}
</style></head><body><div id="s"></div><div id="grain"></div>
<script>
const INK='#121212',RED='#C8322A',YEL='#FFD23F',PAPER='#F7F5F0';
const FACE=FACES, D=DURS, PUNCH=PUNCHES, T=STARTS, SHOTN=SHOTNAMES;
const C=p=>Math.min(1,Math.max(0,p)), E=p=>1-Math.pow(1-C(p),3), Q=p=>1-Math.pow(1-C(p),4), B=p=>{p=C(p);const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}, L=(a,b,p)=>a+(b-a)*p;
const GRID=`<div style="position:absolute;inset:0;background:${PAPER};background-image:linear-gradient(rgba(18,18,18,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(18,18,18,.05) 2px,transparent 2px);background-size:96px 96px"></div>`;
function bg(img,p,z0,z1,fx,fy,dim){const z=L(z0,z1,p);return `<div style="position:absolute;inset:0;overflow:hidden"><img src="bg/${img}.jpg" style="position:absolute;width:2112px;left:-96px;top:-63px;transform:translate(${fx*(z-1)*-900}px,${fy*(z-1)*-900}px) scale(${z})"><div style="position:absolute;inset:0;background:rgba(10,12,24,${dim||0})"></div></div>`}
function slam(txt,d,o){if(d<0)return '';const q=B(d*6),st=o.st||'ink';
 const sty=st==='ink'?`background:${INK};color:#fff;border-bottom:12px solid ${RED}`:st==='red'?`background:${RED};color:#fff;border:6px solid ${INK}`:st==='hl'?`background:${YEL};color:${INK};border:6px solid ${INK}`:`background:${PAPER};color:${INK};border:6px solid ${INK}`;
 return `<div class="a" style="position:absolute;left:${o.x}px;top:${o.y}px;font-size:${o.size||96}px;padding:8px 30px;white-space:nowrap;${sty};opacity:${C(d*14)};transform:rotate(${o.rot||0}deg) scale(${L(1.9,1,q)});transform-origin:0 50%">${txt}</div>`}
const src=t=>`<div class="src">${t}</div>`, srcd=t=>`<div class="srcd">${t}</div>`;
const wordmark=(tt)=>`<div style="position:absolute;left:90px;top:90px;background:${INK};border-bottom:12px solid ${RED};padding:16px 40px 8px;opacity:${C(tt*8)};transform:translateY(${L(-40,0,E(tt*5))}px)"><div class="a" style="font-size:150px;letter-spacing:14px;color:#fff">SpaceX</div></div>`;
// chart geometry, shared by the bar shots (to scale: 19.6 : 14.6; PX px per $1 billion; every bar inside the frame, 3 vh from the edges)
const BASE=880,PX=26,XA=880,XB=1300,BW=320;
const axis=()=>`<line x1="90" y1="${BASE}" x2="1830" y2="${BASE}" stroke="${INK}" stroke-width="6"/>`;
const bar=(x,v,f,col)=>{const h=v*PX*f;return `<rect x="${x}" y="${BASE-h}" width="${BW}" height="${h}" fill="${col}" stroke="${INK}" stroke-width="8"/>`};
const lab=(x,t)=>`<div class="a" style="position:absolute;left:${x+BW/2}px;top:${BASE+28}px;transform:translateX(-50%);font-size:44px;white-space:nowrap;background:${INK};color:#fff;padding:6px 20px">${t}</div>`;
const SH={
 // P0 shot 1: the opening image: the pad at dawn, the name in our lettering
 open:(tt,d,t)=>bg('spacex_pad_dawn',tt/d,1.0,1.18,0,0.1,0)+wordmark(tt),
 // P0 shot 2: the period
 quarter:(tt,d,t)=>bg('spacex_pad_dawn',0.4+tt/d*0.6,1.18,1.45,0.2,0.2,0)+wordmark(1)+slam('THREE MONTHS TO',tt-0.05,{x:90,y:420,size:104,st:'paper',rot:-1})+slam('SEPTEMBER 2026',tt-0.45,{x:90,y:560,size:130,st:'hl',rot:1}),
 // P0 shot 3: HELD: the counter lands on $19.6 within ~0.5 s, the red bar rises to scale
 spent:(tt,d,t)=>{const v=19.6*Q(tt/0.55),g=Q(tt/(d*0.8));
  return GRID+`<svg style="position:absolute;inset:0" width="1920" height="1080">${axis()}${bar(XA,19.6,g,RED)}</svg>
  <div class="k" style="position:absolute;left:90px;top:130px">SPACEX · JULY TO SEPTEMBER 2026</div>
  <div class="a" style="position:absolute;left:80px;top:195px;font-size:230px;color:${RED};white-space:nowrap">$${v.toFixed(1)}</div>
  <div class="a" style="position:absolute;left:96px;top:450px;font-size:110px;color:${INK}">BILLION</div>
  ${slam('SPENT ON BUILDING',tt-0.5,{x:90,y:610,size:84,st:'ink',rot:-1})}${lab(XA,'SPENT')}`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026')},
 // P0 shot 4: HELD: the same scale, the yellow bar beside it (14.6), clearly shorter
 taken:(tt,d,t)=>{const v=14.6*Q(tt/0.6),g=Q(tt/0.9);
  return GRID+`<svg style="position:absolute;inset:0" width="1920" height="1080">${axis()}${bar(XA,19.6,1,RED)}${bar(XB,14.6,g,YEL)}<line x1="${XB-20}" y1="${BASE-19.6*PX}" x2="${XB+BW+20}" y2="${BASE-19.6*PX}" stroke="${RED}" stroke-width="5" stroke-dasharray="14 10" opacity="${C((tt-0.8)*4)}"/></svg>
  <div class="k" style="position:absolute;left:90px;top:130px">TAKEN IN FROM CUSTOMERS</div>
  <div class="a" style="position:absolute;left:80px;top:195px;font-size:230px;color:${INK};white-space:nowrap">$${v.toFixed(1)}</div>
  <div class="a" style="position:absolute;left:96px;top:450px;font-size:110px;color:${INK}">BILLION</div>
  <div class="a" style="position:absolute;left:96px;top:610px;font-size:84px;background:${RED};color:#fff;padding:8px 30px;border:6px solid ${INK};opacity:${C((tt-1.0)*5)};transform:rotate(-2deg)">LESS THAN SPENT</div>${lab(XA,'SPENT')}${lab(XB,'TAKEN IN')}`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026')},
 // P0 shot 5: HELD: the same two bars, bigger (same 19.6 : 14.6 ratio, 32 px per $1 billion), the sentence's point in words
 gap:(tt,d,t)=>{const P=32,g=Q(tt/0.5),b=(x,v,col)=>`<rect x="${x}" y="${BASE-v*P}" width="${BW}" height="${v*P}" fill="${col}" stroke="${INK}" stroke-width="8"/>`;
  return GRID+`<svg style="position:absolute;inset:0" width="1920" height="1080">${axis()}${b(1000,19.6,RED)}${b(1440,14.6,YEL)}<line x1="980" y1="${BASE-19.6*P}" x2="1790" y2="${BASE-19.6*P}" stroke="${RED}" stroke-width="5" stroke-dasharray="14 10"/></svg>
  <div class="a" style="position:absolute;left:1000px;top:${BASE-19.6*P-70}px;font-size:60px;color:${RED};width:320px;text-align:center">$19.6B</div><div class="a" style="position:absolute;left:1440px;top:${BASE-14.6*P-70}px;font-size:60px;color:${INK};width:320px;text-align:center">$14.6B</div>
  ${slam('SPENT MORE',tt-0.05,{x:90,y:150,size:150,st:'red',rot:-2})}${slam('THAN IT TOOK IN',tt-0.45,{x:90,y:350,size:110,st:'ink',rot:1})}${lab(1000,'SPENT')}${lab(1440,'TAKEN IN')}`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026')},
 // P1 shot 1: dark: the small rocket over the atoll; tag; HELD
 atoll:(tt,d,t)=>bg('atoll_rocket_dusk',tt/d,1.0,1.35,0,0.15,0.08)+slam('KWAJALEIN ATOLL',tt-0.15,{x:90,y:110,size:104,st:'ink',rot:-1})+slam('MARCH 2006',tt-0.6,{x:90,y:250,size:130,st:'hl',rot:1})+srcd('Source: FAA, 2Q 2006 launch report'),
 // P1 shot 2: HELD: a stopwatch ring fills to 30 seconds over the sea and debris
 thirty:(tt,d,t)=>{const u=Q(tt/(d*0.85)),n=Math.round(30*u),r=190,cc=2*Math.PI*r;
  return bg('sea_debris_dark',tt/d,1.0,1.25,0.2,0,0.35)+`<svg style="position:absolute;left:1240px;top:150px" width="560" height="560" viewBox="0 0 560 560"><circle cx="280" cy="280" r="${r}" fill="rgba(18,18,18,.85)" stroke="#fff" stroke-width="10"/><circle cx="280" cy="280" r="${r}" fill="none" stroke="${RED}" stroke-width="26" stroke-dasharray="${cc*u/1} ${cc}" transform="rotate(-90 280 280)"/><rect x="250" y="40" width="60" height="30" fill="#fff"/></svg>
  <div class="a" style="position:absolute;left:1240px;top:320px;width:560px;text-align:center;font-size:190px;color:#fff">${n}</div>
  <div class="a" style="position:absolute;left:1240px;top:520px;width:560px;text-align:center;font-size:52px;color:#fff">SECONDS</div>`+slam('ABOUT 30 SECONDS',tt-0.1,{x:90,y:130,size:104,st:'ink',rot:-1})+slam('AFTER LIFT-OFF',tt-0.55,{x:90,y:270,size:104,st:'paper',rot:1})+srcd('Source: FAA, 2Q 2006 launch report')},
 // P1 shot 3: the failure, stamped (no number)
 failed:(tt,d,t)=>{const st=E(tt*4);return bg('sea_debris_dark',0.5+tt/d*0.5,1.25,1.6,-0.1,0.15,0.1)+`<div class="a" style="position:absolute;left:260px;top:340px;font-size:240px;color:${RED};background:${PAPER};border:14px solid ${RED};padding:6px 50px;opacity:${C(st*3)};transform:rotate(-6deg) scale(${L(2.4,1,st)})">FAILED</div>`},
 // P2 shot 1: the filing desk; three document covers slam in one by one
 docs:(tt,d,t)=>{const cv=(i,x,y,t1,col,rot)=>{const q=B((tt-i*0.55)*2.6);return tt<i*0.55?'':`<div class="card" style="left:${x}px;top:${L(y+700,y,q)}px;width:480px;padding:30px;opacity:${C((tt-i*0.55)*10)};transform:rotate(${rot}deg)"><div class="k">DOCUMENT</div><div class="a" style="font-size:84px;margin-top:8px;color:${col}">${t1}</div></div>`};
  return bg('filings_desk',tt/d,1.0,1.3,-0.2,0.1,0.05)+cv(0,90,160,'SEC FILINGS',INK,-3)+cv(1,700,330,'NASA',RED,2)+cv(2,1280,160,'FAA',INK,-2)},
 // P2 shot 2: the stamp
 records:(tt,d,t)=>{const st=E(tt*3.5);return bg('filings_desk',0.5+tt/d*0.5,1.3,1.7,0.3,0.1,0.25)+`<div class="a" style="position:absolute;left:150px;top:230px;font-size:150px;color:#fff;background:${INK};border-bottom:14px solid ${RED};padding:10px 50px;opacity:${C(st*3)};transform:rotate(-3deg) scale(${L(1.8,1,st)})">FROM THEIR OWN</div><div class="a" style="position:absolute;left:260px;top:450px;font-size:190px;color:${RED};background:${PAPER};border:14px solid ${RED};padding:6px 50px;opacity:${C((tt-0.4)*6)};transform:rotate(-5deg) scale(${L(1.8,1,C((tt-0.4)*4))})">RECORDS</div>`},
 // P3 shots: the question in four beats
 paid:(tt,d,t)=>bg('dish_rooftops_v2',tt/d,1.0,1.3,0.3,0,0.05)+slam('WHO HAS PAID',tt-0.05,{x:90,y:110,size:150,st:'hl',rot:-1})+slam('FOR SPACEX?',tt-0.5,{x:90,y:300,size:150,st:'ink',rot:1}),
 steps:(tt,d,t)=>{let s='';for(let i=0;i<5;i++){const q=B((tt-0.1-i*0.25)*3);if(tt<0.1+i*0.25)continue;s+=`<div style="position:absolute;left:${130+i*300}px;top:${L(1100,740-i*95,C(q))}px;width:270px;height:${200+i*95}px;background:${i%2?'#fff':YEL};border:6px solid ${INK};box-shadow:10px 10px 0 rgba(18,18,18,.18)"></div>`}
  return GRID+s+slam('AT EACH STEP',tt-0.05,{x:90,y:110,size:150,st:'ink',rot:-1})+slam('SINCE ITS FIRST DAYS',tt-0.55,{x:90,y:290,size:100,st:'paper',rot:1})},
 building:(tt,d,t)=>bg('factory_cranes',tt/d,1.0,1.3,-0.2,0.1,0)+slam('AND WHAT IS IT',tt-0.05,{x:90,y:110,size:110,st:'paper',rot:-1})+slam('BUILDING?',tt-0.5,{x:90,y:270,size:190,st:'red',rot:1}),
 // P3 last shot: HELD: the main question card, the Analyst, the two figures small in the corners
 question:(tt,d,t)=>GRID+`<div class="a" style="position:absolute;left:110px;top:${L(-300,330,B(tt*2.6))}px;font-size:160px;max-width:1150px">WHAT IS IT BUILDING WITH ALL THAT MONEY?</div>
  <div style="position:absolute;right:150px;top:${L(1300,330,B((tt-0.2)*2.6))}px;transform:scale(1.5);transform-origin:top right">${FACE.skeptical}</div>
  <div class="card" style="left:90px;top:${L(-200,90,E(tt*3))}px;padding:14px 26px;transform:rotate(-2deg)"><div class="k" style="font-size:22px">SPENT ON BUILDING</div><div class="a" style="font-size:64px">$19.6 BILLION</div></div>
  <div class="card" style="right:90px;top:${L(-200,90,E((tt-0.2)*3))}px;padding:14px 26px;transform:rotate(2deg)"><div class="k" style="font-size:22px">TAKEN IN</div><div class="a" style="font-size:64px">$14.6 BILLION</div></div>`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026'),
};
window.TOTAL=D.reduce((a,b)=>a+b,0);
window.render=function(t){let i=0;while(i<SHOTN.length-1&&t>=T[i+1])i++;const tt=t-T[i],d=T[i+1]-T[i];
 let h=SH[SHOTN[i]](tt,d,t);
 let z=1,sx=0,sy=0;if(i>0&&tt<0.22){const q=1-tt/0.22;z+=0.05*q*q;sx=Math.sin(t*120)*9*q;sy=Math.cos(t*97)*6*q}
 for(let k=0;k<PUNCH.length;k++){const e=PUNCH[k];const dt=t-e.t;if(dt<0)break;if(dt<0.35){z+=0.06*Math.pow(1-dt/0.35,2);if(e.hit){sx+=Math.sin(t*90)*14*(1-dt/0.35);sy+=Math.cos(t*77)*10*(1-dt/0.35)}}}
 h=`<div style="position:absolute;inset:0;transform:translate(${sx}px,${sy}px) scale(${z});transform-origin:50% 45%">${h}</div>`;
 document.getElementById('s').innerHTML=h;document.getElementById('grain').style.backgroundPosition=`${(t*977)%960}px ${(t*631)%540}px`;}
</script></body></html>'''
open(WORK / 'hook.html', 'w').write(html.replace('FACES', json.dumps(F)).replace('PUNCHES', json.dumps(PUNCH)).replace('DURS', json.dumps(D))
    .replace('STARTS', json.dumps(T)).replace('SHOTNAMES', json.dumps([s[3] for s in SHOTS])))
_seg = {s[3]: (T[i], T[i + 1]) for i, s in enumerate(SHOTS)}
print('hook page:', len(SHOTS), 'shots,', round(sum(D), 1), 's', '(ESTIMATED timings)' if EST else '(from hook_durs.json)')
print('shot starts:', {k: round(v[0], 2) for k, v in _seg.items()})
for k in ('spent', 'taken', 'gap', 'atoll', 'thirty', 'question'):
    print(f'  hold {k}: {_seg[k][0]:.2f}-{_seg[k][1]:.2f} ({_seg[k][1]-_seg[k][0]:.2f} s)' + ('  <-- under 2.5 s' if _seg[k][1] - _seg[k][0] < 2.5 else ''))
print('declared NUMBER_HOLDS:', [(a, b) for a, b, *_ in NUMBER_HOLDS])
