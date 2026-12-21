"""The hook of "Jensen Huang's Three Bets": a fast documentary montage, 18 shots over the 5 hook paragraphs (v3, 14 Dec 2026).
usage: python hook_page.py VIDEO_DIR WORK_DIR  ->  WORK_DIR/hook.html (film it with pipeline/render/engine/shoot.py)
Timings: VIDEO_DIR/voice/hook_durs.json (paragraph lengths) and the spoken-word times below (faster-whisper on voice/hook.wav, 14 Dec 2026);
key-word punches from voice/hook_punch.json. Pictures from WORK_DIR/bg/ (the engine's prep_backgrounds) plus refs/huang_63.jpg (approved drawing).
Albert, opening test v2: "too less, too slow, not interesting, not captivating" -> a new picture or big graphic every 1-2 s, everything moving
(push-ins on every picture, bars and counters animating, cards slamming on the spoken word). Checked with pipeline/qa/pace_check.py --opening.
Facts on screen: 215.9 billion (year to Jan 2026), 6.9 billion (year to Jan 2017), 31 times, nine years, NV1 1995, 'Many nearly doomed us' (NVIDIA blog,
26 May 2023), co-founder Jensen Huang, three bets. The official NVIDIA wordmark file only on the first picture (Albert's yes); no other logos, no photos of people (R6), nothing within 3 vh of an edge."""
import json, sys, pathlib, shutil
# Stretches that show a number or a comparison, in hook seconds (flaw P27: such a picture must hold 2.5 s+ with no full scene change inside;
# pipeline/qa/opening_check.py --video-dir reads this list). From the shot starts T below, checked on opening v4 with pace_check.py --scenes.
NUMBER_HOLDS = [(3.8, 7.02, '215.9 billion: the counter, then the same number huge (cut at 6.0 s)', {'same_figure': 'the cut at 6.0 s goes from the 215.9 counter to the same 215.9 full screen; this stretch was the same in v3, which Albert said was good (14 Dec 2026)'}),
                (7.02, 10.345, '31 blocks beside the red 215.9 bar (31 times)')]
VIDEO, WORK = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
REPO = VIDEO.parents[1]
sys.path.insert(0, str(REPO / 'pipeline/render/engine'))
from paths import prep_backgrounds
prep_backgrounds(VIDEO, WORK)
from PIL import Image
(WORK / 'bg').mkdir(exist_ok=True)
_ref = Image.open(VIDEO / 'visuals/refs/huang_63.jpg').convert('RGB'); _ref.save(WORK / 'bg/huang_63.jpg', quality=92)   # the approved 2023 drawing, used as is
shutil.copy(VIDEO / 'visuals/logos/nvidia_wordmark.svg', WORK / 'bg/nvidia_wordmark.svg')   # the official file, unaltered (Albert's yes 14 Dec 2026, visuals/logos/SOURCES.md); shown white on a dark band
from analyst import analyst, LOCKED
F = {k: analyst(k, s=420, **LOCKED) for k in ['skeptical', 'shocked']}
D = json.load(open(VIDEO / 'voice/hook_durs.json'))['durs']
_pp = VIDEO / 'voice/hook_punch.json'
PUNCH = json.load(open(_pp)) if _pp.exists() else []   # [{t, txt?, hit?}]: key-word slams and zoom punches (R13)
html = r'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>*{box-sizing:border-box}html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#F7F5F0;font-family:Inter}
.a{font-family:Anton,sans-serif;text-transform:uppercase;line-height:1}
.card{position:absolute;background:#fff;border:6px solid #121212;box-shadow:14px 14px 0 rgba(18,18,18,.18);padding:26px 40px}
.k{font:800 30px Inter;letter-spacing:5px;color:#C8322A}
.src{position:absolute;right:40px;bottom:32px;font:500 24px Inter;color:#3c3a35;background:rgba(247,245,240,.92);padding:6px 12px}
#grain{position:absolute;inset:0;background:url(noise.png);background-size:960px 540px;mix-blend-mode:multiply;opacity:.09}
</style></head><body><div id="s"></div><div id="grain"></div>
<script>
const INK='#121212',RED='#C8322A',YEL='#FFD23F',PAPER='#F7F5F0';
const FACE=FACES, D=DURS, PUNCH=PUNCHES;
const C=p=>Math.min(1,Math.max(0,p)), E=p=>1-Math.pow(1-C(p),3), Q=p=>1-Math.pow(1-C(p),4), B=p=>{p=C(p);const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}, L=(a,b,p)=>a+(b-a)*p;
const GRID=`<div style="position:absolute;inset:0;background:${PAPER};background-image:linear-gradient(rgba(18,18,18,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(18,18,18,.05) 2px,transparent 2px);background-size:96px 96px"></div>`;
// a drawn picture with a slow push-in / pan (every picture moves from its first frame)
function bg(img,p,z0,z1,fx,fy,dim){const z=L(z0,z1,p);return `<div style="position:absolute;inset:0;overflow:hidden"><img src="${img}" style="position:absolute;width:2112px;left:-96px;top:-63px;transform:translate(${fx*(z-1)*-900}px,${fy*(z-1)*-900}px) scale(${z});transform-origin:50% 50%">${dim?`<div style="position:absolute;inset:0;background:rgba(18,18,18,${dim})"></div>`:''}</div>`}
// a word or phrase slammed on screen at the moment it is spoken: d = seconds since it should appear
function slam(txt,d,o){if(d<0)return '';const q=B(d*6),st=o.st||'ink';
 const sty=st==='ink'?`background:${INK};color:#fff;border-bottom:12px solid ${RED}`:st==='red'?`background:${RED};color:#fff;border:6px solid ${INK}`:st==='hl'?`background:${YEL};color:${INK};border:6px solid ${INK}`:`background:${PAPER};color:${INK};border:6px solid ${INK}`;
 return `<div class="a" style="position:absolute;left:${o.x}px;top:${o.y}px;font-size:${o.size||96}px;padding:8px 30px;white-space:nowrap;${sty};opacity:${C(d*14)};transform:${o.c?'translateX(-50%) ':''}rotate(${o.rot||0}deg) scale(${L(1.9,1,q)});transform-origin:30% 60%;z-index:5">${txt}</div>`}
function src(t){return `<div class="src">${t}</div>`}
function rain(t,p,n,x0,w,y1){let s='';for(let i=0;i<n;i++){const st=(i*0.071)%1*0.6;const q=C((p-st)*2.4);if(q<=0)continue;const y=L(-90,y1+((i*61)%160),q*q);const x=x0+((i*137)%w);s+=`<g transform="translate(${x} ${y}) rotate(${(t*200+i*40)%360})"><ellipse rx="30" ry="${9+9*Math.abs(Math.sin(t*7+i))}" fill="${YEL}" stroke="${INK}" stroke-width="5"/></g>`}return `<svg style="position:absolute;inset:0" width="1920" height="1080">${s}</svg>`}
// the chart geometry, shared by the bar shots: to scale (215.9 : 6.9), everything inside the frame
const BASE=900,PXB=3.6,TX=1180,TW=360,SX=700,SW=170,BH=6.9*PXB;
function axis(){return `<line x1="80" y1="${BASE}" x2="1840" y2="${BASE}" stroke="${INK}" stroke-width="6"/>`}
function tall(f){const h=215.9*PXB*f;return `<rect x="${TX}" y="${BASE-h}" width="${TW}" height="${h}" fill="${RED}" stroke="${INK}" stroke-width="8"/>`}
function blocks(n){let s='';for(let i=0;i<31;i++){const q=C(n-i);if(q<=0)continue;const y=BASE-(i+1)*BH-L(260,0,E(q)*1)+0;s+=`<rect x="${SX}" y="${y}" width="${SW}" height="${BH}" fill="${YEL}" stroke="${INK}" stroke-width="3" opacity="${C(q*3)}"/>`}
 const qq=C(n-31);if(qq>0){const h=0.25*BH*qq;s+=`<rect x="${SX}" y="${BASE-31*BH-h}" width="${SW}" height="${h}" fill="${YEL}" stroke="${INK}" stroke-width="3"/>`}return s}
const portrait=(left,z)=>`<img src="bg/huang_63.jpg" style="position:absolute;left:${left}px;top:${-30}px;width:${1344*z}px;mix-blend-mode:multiply;transform-origin:50% 40%;-webkit-mask-image:radial-gradient(ellipse 36% 62% at 50% 50%,#000 62%,transparent 100%);mask-image:radial-gradient(ellipse 36% 62% at 50% 50%,#000 62%,transparent 100%)">`;
// word times in the voice (seconds from the hook's start)
const W={year:0.32,jan:0.74,y2026:1.14,nv:2.52,sales:3.0,n215:3.8,bil:5.84,thirty:7.48,times:7.84,sold:8.62,nine:8.84,years:9.12,yet:10.28,under:11.18,very:12.02,chip:12.72,its:13.44,jensen:14.58,later:15.5,fail:16.34,many:17.24,nearly:17.6,doomed:18.08,us:18.44,so:19.18,three:19.68,take:20.26,failed:21.52,tosales:22.56,and:23.76};
const T=[0,1.25,2.5,3.8,6.0,7.02,10.345,11.1,12.0,13.395,14.55,15.5,17.2,19.17,20.3,21.4,22.45,23.7];
const TOT=D.reduce((a,b)=>a+b,0);if(T[T.length-1]>=TOT)throw new Error('shot starts T run past the hook ('+TOT+' s): the voice was re-timed, re-time T and W');T.push(TOT);
const SH=[
 // 1 data-centre hall, push-in, the year slammed as it is said
 (tt,d,t)=>{const p=tt/d;return bg('bg/packed_datacentre.jpg',p,1.0,1.34,0,0.12,0)+`<div style="position:absolute;left:90px;top:90px;width:660px;background:${INK};border-bottom:12px solid ${RED};padding:26px 32px 22px;opacity:${C(tt*8)};transform:translateY(${L(-40,0,E(tt*5))}px)"><img src="bg/nvidia_wordmark.svg" style="display:block;width:596px;height:auto;filter:invert(1)"></div>`+slam('YEAR TO JAN 2026',tt-0.3,{x:90,y:790,size:100,st:'ink',rot:-2})+src('Source: NVIDIA 10-K, fiscal 2026')},
 // 2 down the bright corridor, 2026 slammed huge
 (tt,d,t)=>{const p=tt/d;return bg('bg/racks_empty_v2.jpg',p,1.0,1.5,0.1,0,0)+slam('2026',tt-0.0,{x:760,y:330,size:330,st:'hl',rot:-3})},
 // 3 the money: coins fall over the ledger desk, NVIDIA'S SALES slammed word by word
 (tt,d,t)=>{const p=tt/d;return bg('bg/coin_stacks_v4.jpg',p,1.04,1.3,-0.3,0.1,0)+rain(t,p,26,60,1800,900)+slam("NVIDIA'S",tt-0.02,{x:120,y:110,size:170,st:'ink',rot:-2})+slam('SALES',tt-0.5,{x:420,y:330,size:170,st:'red',rot:2})},
 // 4 the counter lands on $215.9 within ~0.4 s (an ease, no long run of partial numbers) and holds; the red bar rises to scale; the empty slot waits
 (tt,d,t)=>{const u=C(tt/(d-0.1)),g=Q(u),v=215.9*Q(tt/0.4);
  return GRID+`<svg style="position:absolute;inset:0" width="1920" height="1080">${axis()}<rect x="${SX}" y="${BASE-BH}" width="${SW}" height="${BH}" fill="none" stroke="#85827B" stroke-width="5" stroke-dasharray="16 12"/>${tall(g)}</svg>
  <div class="k" style="position:absolute;left:90px;top:150px">NVIDIA · SALES</div>
  <div class="a" style="position:absolute;left:80px;top:215px;font-size:230px;color:${RED};white-space:nowrap">$${v.toFixed(1)}</div>
  <div class="a" style="position:absolute;left:96px;top:470px;font-size:120px;color:${INK};opacity:${C((t-W.bil)*12)};transform:scale(${L(1.5,1,B((t-W.bil)*5))});transform-origin:0 50%">BILLION</div>
  <div class="a" style="position:absolute;left:${TX+TW/2}px;top:922px;transform:translateX(-50%) rotate(-1deg);font-size:46px;white-space:nowrap;background:${INK};color:#fff;padding:6px 22px">YEAR TO JAN 2026</div>`+src('Source: NVIDIA 10-K, fiscal 2026')},
 // 5 the number, huge, with a hit
 (tt,d,t)=>{const p=tt/d,s=L(1.0,1.12,p);
  return GRID+`<div style="position:absolute;left:0;right:0;top:130px;text-align:center;transform:scale(${s})"><div class="a" style="font-size:400px;color:${RED}">$215.9</div><div class="a" style="font-size:190px;color:${INK};margin-top:6px">BILLION</div></div>
  <div style="position:absolute;left:0;right:0;bottom:0;height:${L(40,120,E(tt*2))}px;background:${RED};border-top:8px solid ${INK}"></div>`+src('Source: NVIDIA 10-K, fiscal 2026')},
 // 6 ONE held picture, 7.0 to 10.3 s (Albert, opening v3: 7-11 s too fast): the 31 blocks stack slowly beside the red bar, 31x slams and STAYS;
 // "one of those blocks" ($6.9 billion) and the nine-year line sit in the left column of the same chart; no cut until "Yet it nearly went under"
 (tt,d,t)=>{const n=tt/0.04;const st=E((tt-0.82)/0.3);const nine=C((tt-1.82)/1.1);
  const one=tt-(W.sold-T[5]); const ring=C(one*4);
  let tk='';for(let i=0;i<=9;i++){const on=nine>=i/9&&nine>0;tk+=`<div style="opacity:${C((tt-1.82)*6)};position:absolute;left:${110+i*56}px;top:${on?690:710}px;width:10px;height:${on?60:30}px;background:${on?RED:'#B9B5AC'};border:3px solid ${INK}"></div>`}
  return GRID+`<svg style="position:absolute;inset:0" width="1920" height="1080">${axis()}${tall(1)}${blocks(n)}<rect x="${SX-6}" y="${BASE-31*BH-6}" width="${SW+12}" height="${BH+12}" fill="none" stroke="${RED}" stroke-width="6" opacity="${ring}"/></svg>
  <div class="a" style="position:absolute;left:${SX+SW/2}px;top:922px;transform:translateX(-50%) rotate(-1deg);font-size:42px;white-space:nowrap;background:${INK};color:#fff;padding:6px 22px">YEAR TO JAN 2017</div>
  <div class="a" style="position:absolute;left:${TX+TW/2}px;top:922px;transform:translateX(-50%) rotate(-1deg);font-size:42px;white-space:nowrap;background:${INK};color:#fff;padding:6px 22px">YEAR TO JAN 2026</div>
  <div class="a" style="position:absolute;left:1025px;top:330px;font-size:120px;color:${RED};background:${PAPER};border:12px solid ${RED};padding:0 24px;white-space:nowrap;opacity:${C(st*3)};transform:translateX(-50%) rotate(-7deg) scale(${L(2.4,1,st)});z-index:5">31x</div>
  <div class="k" style="position:absolute;left:90px;top:150px;opacity:${C(one*6)}">ONE OF THOSE BLOCKS</div>`
  +slam('$6.9 BILLION',one-0.1,{x:90,y:205,size:104,st:'ink',rot:-1})
  +`<div style="position:absolute;left:90px;top:500px;opacity:${C((tt-1.82)*6)}"><div class="a" style="font-size:96px;color:${RED}">NINE YEARS</div></div>
  <div style="position:absolute;left:118px;top:742px;width:${nine*504}px;height:10px;background:${INK}"></div>${tk}
  <div class="a" style="position:absolute;left:90px;top:790px;font-size:40px;opacity:${C((tt-1.82)*6)}">JAN 2017</div><div class="a" style="position:absolute;left:470px;top:790px;font-size:40px;color:${RED};opacity:${C((tt-1.82)*6)}">JAN 2026</div>`+src('Source: NVIDIA 10-Ks, fiscal 2017 and 2026; our sum')},
 // 9 NV1 1995 hits: shake in, card slides
 (tt,d,t)=>{const p=tt/d;return bg('bg/nv1_box_1995_v4.jpg',p,1.05,1.32,-0.2,0.1,0)+`<div class="card" style="left:${L(2000,1080,E(tt*5))}px;top:110px;transform:rotate(-2deg)"><div class="k">ITS VERY FIRST CHIP · 1995</div><div class="a" style="font-size:170px;margin-top:6px">NV1</div></div>`},
 // 10 close on the box: the crack runs, NEARLY WENT UNDER slams, the Analyst gasps
 (tt,d,t)=>{const p=tt/d,cr=C(tt*2.2);return bg('bg/nv1_box_1995_v4.jpg',p,1.7,2.0,-0.3,0.2,0)+`<svg style="position:absolute;inset:0" width="1920" height="1080"><path d="M560 120 L650 300 L600 440 L720 600 L660 760 L780 980" fill="none" stroke="${RED}" stroke-width="20" stroke-linecap="round" stroke-dasharray="1200" stroke-dashoffset="${1200*(1-cr)}"/></svg>`+slam('NEARLY WENT UNDER',tt-(W.under-11.1),{x:900,y:140,size:92,st:'red',rot:-3})+`<div style="position:absolute;left:1420px;top:${L(1150,590,B(tt*3))}px">${FACE.shocked}</div>`},
 // 11 the very first chip: the other drawing, tilting, the crack widens
 (tt,d,t)=>{const p=tt/d,cr=C(0.4+tt*0.6);return bg('bg/nv1_box_1995_v3.jpg',p,1.0,1.28,0.3,-0.1,0)+`<svg style="position:absolute;inset:0" width="1920" height="1080"><path d="M300 80 L420 300 L360 480 L520 700 L450 880 L600 1040" fill="none" stroke="${RED}" stroke-width="${L(14,34,p)}" stroke-linecap="round" stroke-dasharray="1400" stroke-dashoffset="${1400*(1-cr)}"/></svg>`+slam('VERY FIRST CHIP',tt-(W.very-12.0),{x:980,y:120,size:120,st:'ink',rot:-2})},
 // 12 Huang's portrait slides in: its co-founder
 (tt,d,t)=>{const left=L(900,300,Q(tt*2.2)),z=L(1.3,1.4,tt/d);return GRID+portrait(left,z)+slam('CO-FOUNDER',tt-0.1,{x:90,y:170,size:150,st:'hl',rot:-3})+slam('OF NVIDIA',tt-0.45,{x:90,y:400,size:110,st:'ink',rot:-1})+src('Source: NVIDIA blog, 26 May 2023')},
 // 13 close on the face, the name card
 (tt,d,t)=>{const z=L(2.2,2.5,tt/d);return GRID+`<div style="position:absolute;inset:0;overflow:hidden">${portrait(-1344*z/2+960+30,z).replace('top:-30px','top:'+(-220)+'px')}</div>`+
  `<div style="position:absolute;left:${L(-900,90,E(tt*3.5))}px;top:760px;background:${INK};color:#fff;padding:16px 30px;border-left:16px solid ${RED};z-index:5"><div class="a" style="font-size:86px">Jensen Huang</div><div style="font:600 32px Inter;color:#d8d4cb;margin-top:4px">Co-founder, NVIDIA</div></div>`+src('Source: NVIDIA blog, 26 May 2023')},
 // 14 later said of his failures: unsold stock, drawn; the words slam
 (tt,d,t)=>{const p=tt/d;return bg('bg/shelves_unsold.jpg',p,1.0,1.3,0.2,0,0.12)+slam('LATER, ON HIS',tt-0.05,{x:90,y:120,size:100,st:'ink',rot:-2})+slam('FAILURES',tt-(W.fail-15.5),{x:90,y:300,size:210,st:'red',rot:-2})+src('Source: NVIDIA blog, 26 May 2023')},
 // 15 the quote, typed on the spoken words; the portrait slides in beside it
 (tt,d,t)=>{const w=[['MANY',W.many],['NEARLY',W.nearly],['DOOMED',W.doomed],['US',W.us]];let q='';for(const [x,at] of w){if(t>=at)q+=(q?' ':'')+x}
  const sh=(t>=W.doomed&&t<W.doomed+0.3)?Math.sin(t*90)*10:0;
  return GRID+portrait(L(1300,1020,Q(tt*2.5)),1.0)+`<div class="card" style="left:${L(-900,70,E(tt*3))}px;top:260px;width:1150px;transform:translateX(${sh}px) rotate(-1.5deg)"><div class="k">HIS FAILURES, IN HIS WORDS</div><div style="font:800 110px Inter;line-height:1.08;margin-top:12px;min-height:240px"><span style="background:linear-gradient(transparent 58%,${YEL} 58%)">“${q}${q.split(' ').length<4?'<span style="opacity:.25">|</span>':''}”</span></div></div>
  <div style="position:absolute;left:${L(-900,70,E((tt-0.35)*3))}px;top:800px;background:${INK};color:#fff;padding:14px 28px;border-left:16px solid ${RED};z-index:5"><div class="a" style="font-size:64px">Jensen Huang</div><div style="font:600 28px Inter;color:#d8d4cb;margin-top:4px">Co-founder, NVIDIA</div></div>`+src('Source: NVIDIA blog, 26 May 2023 (speech at National Taiwan University)')},
 // 16-19 the question: three bets face down, flipped in turn to tease a game, code, a server rack; flipped back to "?"
 (tt,d,t)=>question(tt,d,t,0),(tt,d,t)=>question(tt,d,t,1),(tt,d,t)=>question(tt,d,t,2),(tt,d,t)=>question(tt,d,t,3),(tt,d,t)=>question(tt,d,t,4)
];
// 16-20: one composition, five camera moves
const TEASE=['bg/geforce_1999_v2.jpg','bg/code_screen_v3.jpg','bg/racks_cables.jpg'];
function question(tt,d,t,k){
 const flips=[20.35,21.45,22.5], back=23.72, cx=[560,960,1360], CY=715;
 const zoom=[1.0,1.25,1.25,1.25,1.0][k], org=k>=1&&k<=3?cx[k-1]:960;
 const zz=L(zoom,zoom*1.05,tt/d);
 let cards='';
 for(let i=0;i<3;i++){const up=B((t-19.2-i*0.16)*3.2);let f=C((t-flips[i])*4.2);if(t>=back)f=1-C((t-back-i*0.08)*5);const rot=f*180;
  cards+=`<div style="position:absolute;left:${cx[i]-180}px;top:${L(1200,CY-240,up)}px;width:360px;height:480px;perspective:1400px;transform:rotate(${(i-1)*4*(1-f)}deg)"><div style="position:absolute;inset:0;transform-style:preserve-3d;transform:rotateY(${rot}deg)">
   <div style="position:absolute;inset:0;backface-visibility:hidden;background:${INK};border:8px solid #fff;outline:6px solid ${INK};border-radius:18px;display:flex;align-items:center;justify-content:center"><div class="a" style="font-size:210px;color:${i==2?YEL:RED}">?</div></div>
   <div style="position:absolute;inset:0;backface-visibility:hidden;transform:rotateY(180deg);border:8px solid ${INK};border-radius:18px;overflow:hidden;background:#fff url(${TEASE[i]}) ${[62,50,38][i]}% 50%/auto 125%"></div></div></div>`}
 const line=(s,at,y,col)=>`<div class="a" style="position:absolute;left:130px;top:${y}px;font-size:86px;color:${col||INK};opacity:${C((t-at)*9)};transform:translateX(${L(-70,0,E((t-at)*5))}px);white-space:nowrap">${s}</div>`;
 const hdr=line('SO HOW DID <span style="background:linear-gradient(transparent 50%,'+YEL+' 50%);padding:0 10px">THREE BETS</span>',W.so,60)+line('TAKE THAT COMPANY FROM A FAILED FIRST CHIP',W.take,160)+line('TO SALES THAT BIG?',W.tosales,260);
 const cost=slam('AND WHAT DID EACH ONE COST?',t-W.and,{x:130,y:890,size:92,st:'red',rot:-2});
 const pulse=t>=back?`<div class="a" style="position:absolute;left:1640px;top:${340+Math.sin(t*9)*10}px;font-size:${210+Math.sin(t*9)*14}px;color:${RED};transform:rotate(8deg)">?</div>`:'';
 return GRID+hdr+`<div style="position:absolute;inset:0;transform:scale(${zz});transform-origin:${org}px ${CY}px">${cards}</div>${cost}${pulse}${k==4?`<div style="position:absolute;left:1620px;top:620px;transform:scale(.8)">${FACE.skeptical}</div>`:''}`}
window.TOTAL=TOT;
window.render=function(t){let i=0;while(i<SH.length-1&&t>=T[i+1])i++;const tt=t-T[i],d=T[i+1]-T[i];
 let h=SH[i](tt,d,t);
 // punch layer: every cut lands with a small push and a shake; key words zoom-punch; hits shake
 let z=1,sx=0,sy=0;if(i>0&&tt<0.22){const q=1-tt/0.22;z+=0.05*q*q;sx=Math.sin(t*120)*9*q;sy=Math.cos(t*97)*6*q}
 for(let k=0;k<PUNCH.length;k++){const e=PUNCH[k];const dt=t-e.t;if(dt<0)break;if(dt<0.35){z+=0.06*Math.pow(1-dt/0.35,2);if(e.hit){sx+=Math.sin(t*90)*14*(1-dt/0.35);sy+=Math.cos(t*77)*10*(1-dt/0.35)}}}
 h=`<div style="position:absolute;inset:0;transform:translate(${sx}px,${sy}px) scale(${z});transform-origin:50% 45%">${h}</div>`;
 document.getElementById('s').innerHTML=h;document.getElementById('grain').style.backgroundPosition=`${(t*977)%960}px ${(t*631)%540}px`;}
</script></body></html>'''
open(WORK/'hook.html','w').write(html.replace('FACES',json.dumps(F)).replace('PUNCHES',json.dumps(PUNCH)).replace('DURS',json.dumps(D)))
