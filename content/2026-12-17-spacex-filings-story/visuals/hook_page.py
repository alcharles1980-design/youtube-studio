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
NUMBER_HOLDS = [(2.9, 6.44, '$19.6 billion counter lands on "nineteen point six" (3.7-5.1 s), red bar to scale, BILLION (5.3 s)'),
                (6.44, 9.8, 'the page turns ink on "building" (6.44 s): $19.6 BILLION and the red bar stay; SPENT ON BUILDING slams on (6.64 s)'),
                (9.8, 13.3, '$14.6 billion yellow bar lands on "fourteen point six" (8.2-9.1 s) beside the red bar, same scale'),
                (13.3, 16.92, 'the page turns ink at 13.3 s, both bars and figures kept; SPENT MORE / THAN IT TOOK IN after "billion" (9.2 s)'),
                (16.92, 21.2, 'MARCH 2006 (on "March 2006" 11.4 s), KWAJALEIN ATOLL (on "Pacific atoll" 12.9 s), ITS FIRST ROCKET (14.4 s): the rocket over the atoll'),
                (21.2, 24.16, 'FAILED stamp on "failed" (15.3 s), then the stopwatch ring fills to 30 on "about 30 seconds" (15.6-16.7 s)'),
                (33.7, 36.25, 'the small $19.6 billion and $14.6 billion cards beside the question')]
# 19 Dec 2026: shot starts are ABSOLUTE seconds fitted to word times (faster-whisper medium.en on voice/hook_mix.wav): 19.6 3.68-5.14, billion 5.14, building 6.44,
# 14.6 8.24-9.06, billion 9.06, March 2006 11.4-12.7, atoll 13.1-13.9, failed 15.28, 30 15.88, filings 18.26, NASA 19.24, FAA 20.0, records 20.74, follow 21.82, money 22.28,
# paid 23.64, each step 25.14, and what 27.0, building 27.44. Re-fit if the voice is re-timed.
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
SHOTS = [(0, 0.0, 0, 'open'), (0, 0.8, 0, 'quarter'), (0, 2.9, 0, 'spent'), (0, 9.8, 0, 'taken'),
         (1, 16.92, 0, 'atoll'), (1, 21.2, 0, 'thirty'),
         (2, 24.16, 0, 'docs'), (2, 28.0, 0, 'records'),
         (3, 30.65, 0, 'paid'), (3, 32.0, 0, 'steps'), (3, 33.7, 0, 'question')]   # (paragraph, ABSOLUTE start s, unused, name)
PS = [sum(D[:i]) for i in range(4)]
T = [a for p, a, b, f in SHOTS] + [sum(D)]
_c = []   # computed holds, for the printed comparison
html = r'''<!doctype html><html><head><meta charset="utf-8">
<link href="fonts/fonts.css" rel="stylesheet">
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
const WASH=(img)=>`<div style="position:absolute;inset:0;overflow:hidden;background:${PAPER}"><img src="bg/${img}.jpg" style="position:absolute;width:2112px;left:-96px;top:-63px;filter:blur(3px)"><div style="position:absolute;inset:0;background:rgba(247,245,240,.5)"></div></div>`;
const GRID=`<div style="position:absolute;inset:0;background:${PAPER};background-image:linear-gradient(rgba(18,18,18,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(18,18,18,.05) 2px,transparent 2px);background-size:96px 96px"></div>`;
function bg(img,p,z0,z1,fx,fy,dim){const z=L(z0,z1,p);return `<div style="position:absolute;inset:0;overflow:hidden"><img src="bg/${img}.jpg" style="position:absolute;width:2112px;left:-96px;top:-63px;transform:translate(${fx*(z-1)*-900}px,${fy*(z-1)*-900}px) scale(${z})"><div style="position:absolute;inset:0;background:rgba(10,12,24,${dim||0})"></div></div>`}
function slam(txt,d,o){if(d<0)return '';const q=B(d*6),st=o.st||'ink';
 const sty=st==='ink'?`background:${INK};color:#fff;border-bottom:12px solid ${RED}`:st==='red'?`background:${RED};color:#fff;border:6px solid ${INK}`:st==='hl'?`background:${YEL};color:${INK};border:6px solid ${INK}`:`background:${PAPER};color:${INK};border:6px solid ${INK}`;
 return `<div class="a" style="position:absolute;left:${o.x}px;top:${o.y}px;font-size:${o.size||96}px;padding:8px 30px;white-space:nowrap;${sty};opacity:${C(d*14)};transform:rotate(${o.rot||0}deg) scale(${L(1.25,1,q)});transform-origin:0 50%">${txt}</div>`}
const src=t=>`<div class="src">${t}</div>`, srcd=t=>`<div class="srcd">${t}</div>`;
const wordmark=(tt)=>`<div style="position:absolute;left:90px;top:90px;background:${INK};border-bottom:12px solid ${RED};padding:16px 40px 8px;opacity:${C(tt*8)};transform:translateY(${L(-20,0,E(tt*5))}px)"><div class="a" style="font-size:150px;letter-spacing:14px;color:#fff">SpaceX</div></div>`;
// chart geometry, shared by the bar shots (to scale: 19.6 : 14.6; PX px per $1 billion; every bar inside the frame, 3 vh from the edges)
const BASE=880,PX=32,XA=880,XB=1300,BW=320;
const axis=()=>`<line x1="90" y1="${BASE}" x2="1830" y2="${BASE}" stroke="${INK}" stroke-width="6"/>`;
const bar=(x,v,f,col)=>{const h=v*PX*f;return `<defs><pattern id="h${x}" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="22" height="22" fill="${col}"/><rect width="6" height="22" fill="rgba(0,0,0,.2)"/></pattern></defs><rect x="${x}" y="${BASE-h}" width="${BW}" height="${h}" fill="url(#h${x})" stroke="${INK}" stroke-width="8"/>`};
const lab=(x,t)=>`<div class="a" style="position:absolute;left:${x+BW/2}px;top:${BASE+28}px;transform:translateX(-50%);font-size:44px;white-space:nowrap;background:${INK};color:#fff;padding:6px 20px">${t}</div>`;
const SH={
 // P0 shot 1: the opening image: the pad at dawn, the name in our lettering
 open:(tt,d,t)=>bg('hkopen',tt/d,1.0,1.18,0,0.1,0)+wordmark(tt),
 // P0 shot 2: the period
 quarter:(tt,d,t)=>bg('hkquarter',0.4+tt/d*0.6,1.18,1.45,0.2,0.2,0)+wordmark(1)+slam('THREE MONTHS TO',tt-0.05,{x:90,y:420,size:104,st:'paper',rot:-1})+slam('SEPTEMBER 2026',tt-0.45,{x:90,y:560,size:130,st:'hl',rot:1}),
 // P0 shot 3: HELD: the counter lands on $19.6 within ~0.5 s, the red bar rises to scale
 spent:(tt,d,t)=>{const a=t-3.88,v=a<0?0:19.6*Q(a/0.3),g=a<0?0.12*C((t-3.20)/0.68):0.12+0.88*Q(a/0.3);
  // 21 Dec 2026 (pace mismatch, v4): from "building" (6.44 s) the page turns INK (a real change of over a quarter of the frame, number and bar kept), so no stretch is over 5 s
  const dk=t>=6.44, ax=dk?'#fff':INK;
  return (dk?`<div style="position:absolute;inset:0;background:${INK}"></div>`:WASH('hkspent'))+`<svg style="position:absolute;inset:0" width="1920" height="1080"><line x1="90" y1="${BASE}" x2="1830" y2="${BASE}" stroke="${ax}" stroke-width="6"/>${bar(XA,19.6,g,RED)}</svg>
  <div class="k" style="position:absolute;left:90px;top:130px;${dk?`color:${YEL}`:''}">SPACEX · JULY TO SEPTEMBER 2026</div>
  ${a<0?'':`<div class="a" style="position:absolute;left:80px;top:195px;font-size:230px;color:${dk?YEL:RED};white-space:nowrap">$${v.toFixed(1)}</div>`}
  ${t<5.34?'':`<div class="a" style="position:absolute;left:96px;top:450px;font-size:110px;color:${dk?'#fff':INK}">BILLION</div>`}
  ${slam('SPENT ON BUILDING',t-6.64,{x:90,y:610,size:84,st:'red',rot:-1})}${slam('DATA CENTRES, ROCKETS,',t-7.50,{x:90,y:740,size:44,st:'paper',rot:0})}${slam('SATELLITES',t-7.70,{x:90,y:810,size:44,st:'paper',rot:0})}${lab(XA,'SPENT')}`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026')},
 // P0 shot 4: HELD: the same scale, the yellow bar beside it (14.6), clearly shorter
 taken:(tt,d,t)=>{const a=t-10.84,v=a<0?0:14.6*Q(a/0.3),g=a<0?0:Q(a/0.3);
  // 21 Dec 2026 (pace mismatch, v4): the page turns ink at 13.3 s, numbers and bars kept: no stretch over 5 s
  const dk=t>=13.3;
  return (dk?`<div style="position:absolute;inset:0;background:${INK}"></div>`:WASH('hktaken'))+`<svg style="position:absolute;inset:0" width="1920" height="1080">${dk?`<line x1="90" y1="${BASE}" x2="1830" y2="${BASE}" stroke="#fff" stroke-width="6"/>`:axis()}${bar(XA,19.6,1,RED)}${bar(XB,14.6,g,YEL)}<line x1="${XB-20}" y1="${BASE-19.6*PX}" x2="${XB+BW+20}" y2="${BASE-19.6*PX}" stroke="${RED}" stroke-width="5" stroke-dasharray="14 10" opacity="${C((t-9.3)*4)}"/></svg>
  <div class="k" style="position:absolute;left:90px;top:130px;${dk?`color:${YEL}`:''}">TAKEN IN FROM CUSTOMERS</div>
  <div class="a" style="position:absolute;left:${XA}px;width:${BW}px;text-align:center;top:${BASE-19.6*PX+40}px;font-size:100px;color:#fff">$19.6</div><div class="a" style="position:absolute;left:${XA}px;width:${BW}px;text-align:center;top:${BASE-19.6*PX+150}px;font-size:48px;color:#fff">BILLION</div>
  ${a<0?'':`<div class="a" style="position:absolute;left:${XB}px;width:${BW}px;text-align:center;top:${BASE-14.6*PX+40}px;font-size:100px;color:${INK};white-space:nowrap">$${v.toFixed(1)}</div>`}
  ${t<11.86?'':`<div class="a" style="position:absolute;left:${XB}px;width:${BW}px;text-align:center;top:${BASE-14.6*PX+150}px;font-size:48px;color:${INK}">BILLION</div>`}
  ${slam('SPENT MORE',t-12.0,{x:90,y:330,size:110,st:'red',rot:-2})}${slam('THAN IT TOOK IN',t-12.6,{x:90,y:480,size:84,st:dk?'paper':'ink',rot:1})}${t<15.2?slam('MEANS: SPENDING FASTER',t-13.4,{x:90,y:640,size:56,st:'hl',rot:0})+slam('THAN CUSTOMERS PAY',t-13.6,{x:90,y:730,size:56,st:'hl',rot:0}):slam('MEANS: THE GAP WAS PAID',t-15.2,{x:90,y:640,size:56,st:'hl',rot:0})+slam('FROM ELSEWHERE',t-15.4,{x:90,y:730,size:56,st:'hl',rot:0})}${lab(XA,'SPENT')}${a<0?'':lab(XB,'TAKEN IN')}`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026')},
 // P1 shot 1: dark: the small rocket over the atoll; tag; HELD
 atoll:(tt,d,t)=>bg('hkatoll',tt/d,1.0,1.35,0,0.15,0.08)+slam('MARCH 2006',t-17.40,{x:90,y:110,size:130,st:'hl',rot:1})+slam('KWAJALEIN ATOLL',t-18.90,{x:90,y:270,size:104,st:'ink',rot:-1})+slam('ITS FIRST ROCKET',t-20.40,{x:90,y:420,size:84,st:'paper',rot:1})+srcd('Source: FAA, 2Q 2006 launch report'),
 // P1 shot 2: HELD: a stopwatch ring fills to 30 seconds over the sea and debris
 thirty:(tt,d,t)=>{const u=C((t-21.60)/1.1),n=Math.round(30*Q(u)),r=190,cc=2*Math.PI*r,f=C((t-21.28)*4);
  return bg('hkthirty',tt/d,1.0,1.25,0.2,0,0.35)+`<svg style="position:absolute;left:1240px;top:150px" width="560" height="560" viewBox="0 0 560 560"><circle cx="280" cy="280" r="${r}" fill="rgba(18,18,18,.85)" stroke="#fff" stroke-width="10"/><circle cx="280" cy="280" r="${r}" fill="none" stroke="${RED}" stroke-width="26" stroke-dasharray="${cc*Q(u)} ${cc}" transform="rotate(-90 280 280)"/><rect x="250" y="40" width="60" height="30" fill="#fff"/></svg>
  <div class="a" style="position:absolute;left:1240px;top:320px;width:560px;text-align:center;font-size:190px;color:#fff">${n}</div>
  <div class="a" style="position:absolute;left:1240px;top:520px;width:560px;text-align:center;font-size:52px;color:#fff">SECONDS</div>`+slam('ABOUT 30 SECONDS',t-21.58,{x:90,y:130,size:104,st:'ink',rot:-1})+slam('AFTER LIFT-OFF',t-22.60,{x:90,y:270,size:104,st:'paper',rot:1})
  +`<div class="a" style="position:absolute;left:90px;top:560px;font-size:230px;color:${RED};background:${PAPER};border:14px solid ${RED};padding:6px 50px;opacity:${C(f*3)};transform:rotate(-5deg) scale(${L(1.5,1,E(f))});transform-origin:0 50%">FAILED</div>`+srcd('Source: FAA, 2Q 2006 launch report')},
 // P2 shot 1: the filing desk; three document covers slam in one by one
 docs:(tt,d,t)=>{const cv=(t0,x,y,t1,col,rot)=>{const u=t-t0;if(u<0)return '';const q=B(u*2.6);return `<div class="card" style="left:${x}px;top:${L(y+50,y,q)}px;width:480px;padding:30px;opacity:${C(u*10)};transform:rotate(${rot}deg)"><div class="k" style="font-size:36px">DOCUMENT</div><div class="a" style="font-size:84px;margin-top:8px;color:${col}">${t1}</div></div>`};
  return bg('hkdocs',tt/d,1.0,1.3,-0.2,0.1,0.05)+cv(24.6,90,160,'SEC FILINGS',INK,-3)+cv(25.8,700,330,'NASA',RED,2)+cv(26.9,1280,160,'FAA',INK,-2)},
 // P2 shot 2: THE PAPER TRAIL on "records", then FOLLOW THE MONEY stamped on "follow" (hook_punch.json 21.78 s), gone at the shot end (22.97 s)
 records:(tt,d,t)=>{const u=C((t-28.0)/0.3),w=C((t-29.5)/0.3);return bg('hkrecords',tt/d,1.3,1.7,0.3,0.1,0.25)+`<div class="a" style="position:absolute;left:150px;top:150px;font-size:130px;color:#fff;background:${INK};border-bottom:14px solid ${RED};padding:10px 50px;opacity:${C(u*3)};transform:rotate(-3deg) scale(${L(1.25,1,E(u))})">THE PAPER TRAIL</div>`
  +(t<29.5?'':`<div class="a" style="position:absolute;left:150px;top:420px;font-size:170px;color:${RED};background:${PAPER};border:14px solid ${RED};padding:6px 50px;white-space:nowrap;opacity:${C(w*3)};transform:rotate(-4deg) scale(${L(1.25,1,E(w))})">FOLLOW THE MONEY</div>`)},
 // P3 shots: the question in four beats
 paid:(tt,d,t)=>bg('hkpaid',tt/d,1.0,1.3,0.3,0,0.05)+slam('WHO HAS PAID',t-30.65,{x:90,y:110,size:150,st:'hl',rot:-1})+slam('FOR SPACEX?',t-31.51,{x:90,y:300,size:150,st:'ink',rot:1}),
 // Payers path (19 Dec 2026, opening review r3 finding 1): NO years (none is spoken). Who has paid, in order, each from claims.yaml:
 // PRIVATE MONEY = c129 (Reg D private share-sale notices from Aug 2002) / c123 (NASA history: Musk's own money and Silicon Valley-led rounds);
 // NASA = c09 (first funded COTS agreement) / c124 (NASA's 396 million); STARLINK CUSTOMERS = c21 / c86 (Starlink's paying customers);
 // SHARE BUYERS = c36 / c37 (the June 2026 IPO, shares sold at 135 dollars). Built fast from the question's "paid" to "each step" and held whole 1.5 s+ before the question card.
 steps:(tt,d,t)=>{const ST=[['PRIVATE MONEY',32.1,INK],['NASA',32.35,RED],['STARLINK CUSTOMERS',32.6,INK],['SHARE BUYERS',32.85,RED]];let s='',pts=[];
  ST.forEach((z,i)=>{const x=110+i*430,y=600-i*60,w=380,h=210;pts.push([x+w/2,y+h/2]);const u=C((t-z[1])/0.25);if(u<=0)return;
   s+=`<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;background:${i%2?'#fff':YEL};border:6px solid ${INK};box-shadow:10px 10px 0 rgba(18,18,18,.18);opacity:${C(u*3)};transform:scale(${L(0.6,1,B(u))});display:flex;align-items:center;justify-content:center;text-align:center"><div class="a" style="font-size:54px;line-height:1.05;color:${z[2]}">${z[0]}</div></div>`});
  let path='';for(let i=0;i<3;i++){const u=C((t-ST[i+1][1]+0.1)/0.15);if(u>0)path+=`<line x1="${pts[i][0]+190}" y1="${pts[i][1]}" x2="${L(pts[i][0]+190,pts[i+1][0]-190,u)}" y2="${L(pts[i][1],pts[i+1][1],u)}" stroke="${INK}" stroke-width="8" stroke-dasharray="16 12"/>`}
  return WASH('hksteps')+`<svg style="position:absolute;inset:0" width="1920" height="1080">${path}</svg>`+s+slam('AT EACH STEP',t-32.4,{x:90,y:110,size:150,st:'ink',rot:-1})+slam('SINCE ITS FIRST DAYS',t-33.1,{x:90,y:290,size:100,st:'paper',rot:1})+src('Sources: SEC filings; NASA; SpaceX Q3 2026 results; SpaceX 424B4')},
 // P3 last shot: HELD: the main question card, the Analyst, the two figures small in the corners
 question:(tt,d,t)=>WASH('hkquestion')+`<div class="a" style="position:absolute;left:110px;top:${L(290,330,E(tt*3))}px;opacity:${C(tt*6)};font-size:160px;max-width:1150px">WHAT IS IT BUILDING WITH ALL THAT MONEY?</div>
  <div style="position:absolute;right:150px;top:${L(380,330,E((tt-0.2)*3))}px;opacity:${C((tt-0.2)*6)};transform:scale(1.5);transform-origin:top right">${FACE.skeptical}</div>
  <div class="card" style="left:90px;top:${L(130,90,E(tt*3))}px;opacity:${C(tt*6)};padding:14px 26px;transform:rotate(-2deg)"><div class="k" style="font-size:38px;letter-spacing:3px">SPENT ON BUILDING</div><div class="a" style="font-size:64px">$19.6 BILLION</div></div>
  <div class="card" style="right:90px;top:${L(130,90,E((tt-0.2)*3))}px;opacity:${C((tt-0.2)*6)};padding:14px 26px;transform:rotate(2deg)"><div class="k" style="font-size:38px;letter-spacing:3px">TAKEN IN</div><div class="a" style="font-size:64px">$14.6 BILLION</div></div>`+src('Source: SpaceX Q3 2026 results release, 20 Oct 2026'),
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
for k in ('spent', 'taken', 'atoll', 'thirty', 'question'):
    print(f'  hold {k}: {_seg[k][0]:.2f}-{_seg[k][1]:.2f} ({_seg[k][1]-_seg[k][0]:.2f} s)' + ('  <-- under 2.5 s' if _seg[k][1] - _seg[k][0] < 2.5 else ''))
print('declared NUMBER_HOLDS:', [(a, b) for a, b, *_ in NUMBER_HOLDS])
