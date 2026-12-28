import json,sys,pathlib,re
from playwright.sync_api import sync_playwright
page=pathlib.Path(sys.argv[1]).resolve(); out=pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
B=json.load(open(page.parent/'meta.json'))['beats']
only=sys.argv[3].split(',') if len(sys.argv)>3 else None
JS='''()=>{const fx=document.getElementById('fx');const top=[...fx.children];const boxes=[],pts=[];
top.forEach((g,i)=>{if(g.tagName.toLowerCase()==='svg'){const c=g.querySelector('circle');if(c&&+c.getAttribute('r')>0)pts.push([i,+c.getAttribute('cx'),+c.getAttribute('cy')]);return}
 let r=null;[g,...g.querySelectorAll('*')].forEach(e=>{const cs=getComputedStyle(e);if(cs.backgroundColor!=='rgba(0, 0, 0, 0)'){const b=e.getBoundingClientRect();if(b.width>2&&b.height>2){r=r?[Math.min(r[0],b.left),Math.min(r[1],b.top),Math.max(r[2],b.right),Math.max(r[3],b.bottom)]:[b.left,b.top,b.right,b.bottom]}}});
 const spill=[...g.querySelectorAll('[data-fit]')].some(e=>e.scrollWidth>e.clientWidth+2);
 if(r)boxes.push({i,r,txt:g.textContent.slice(0,40),spill})});
const bad=[];for(let a=0;a<boxes.length;a++){const A=boxes[a];if(A.spill)bad.push('spills: '+A.txt);if(A.r[0]<0||A.r[1]<0||A.r[2]>1920||A.r[3]>1080)bad.push('off screen: '+A.txt+' '+A.r.map(Math.round));
 for(let b=a+1;b<boxes.length;b++){const C=boxes[b],w=Math.min(A.r[2],C.r[2])-Math.max(A.r[0],C.r[0]),h=Math.min(A.r[3],C.r[3])-Math.max(A.r[1],C.r[1]);if(w>4&&h>4)bad.push('overlap: ['+A.txt+'] x ['+C.txt+'] '+Math.round(w)+'x'+Math.round(h))}}
const tx=[];const w=document.createTreeWalker(document.getElementById('fx'),NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.textContent.trim())continue;const r=document.createRange();r.selectNodeContents(n);const el=n.parentElement;const fs=parseFloat(getComputedStyle(el).fontSize);for(const b of r.getClientRects()){const trim=b.height*0.18;tx.push({el,t:n.textContent.slice(0,24),r:[b.left,b.top+trim,b.right,b.bottom-trim]})}}
for(let a=0;a<tx.length;a++)for(let b=a+1;b<tx.length;b++){const A=tx[a],C=tx[b];if(A.el===C.el)continue;const w_=Math.min(A.r[2],C.r[2])-Math.max(A.r[0],C.r[0]),h=Math.min(A.r[3],C.r[3])-Math.max(A.r[1],C.r[1]);if(w_>3&&h>3)bad.push('text over text: ['+A.t+'] x ['+C.t+']')}
for(const [i,x,y] of pts)for(const B of boxes)if(x>B.r[0]&&x<B.r[2]&&y>B.r[1]&&y<B.r[3])bad.push('pointer end under: '+B.txt);
return bad}'''
res={}
with sync_playwright() as p:
    br=p.chromium.launch(args=['--allow-file-access-from-files']); pg=br.new_page(viewport={'width':1920,'height':1080}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(page.as_uri()); pg.evaluate('document.fonts.ready.then(()=>1)')
    pg.evaluate('preloadFor(0,1e9).then(()=>1)')
    for b in B:
        if only and b['id'] not in only: continue
        pg.evaluate('t=>render(t)',b['t0']+b['dur']-0.45); bad=pg.evaluate(JS)
        if bad: res[b['id']]=bad
        pg.screenshot(path=str(out/f"{b['id']}.jpg"),quality=70,type='jpeg')
    br.close()
for k,v in res.items(): print(k,' | '.join(v))
print(len(res),'pictures with layout findings;',errs[:5])
