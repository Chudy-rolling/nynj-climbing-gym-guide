"""Checks the map for overlaps, wrapped names and clipped labels: 10 widths, both languages, every view.

  python3 -m http.server 8766          (in the repo's root, in another terminal)
  python3 tools/mapgen/check.py        should end with "TOTAL issues 0"
"""
from playwright.sync_api import sync_playwright
JS="""()=>{
 const box=document.querySelector('.mapbox').getBoundingClientRect();
 const vis=e=>{const s=getComputedStyle(e);return s.display!=='none'&&s.visibility!=='hidden'};
 const R=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
 const items=[];
 document.querySelectorAll('.mapbox .hold').forEach(e=>{if(vis(e))items.push(['hold',e.getAttribute('aria-label').split(',')[0],R(e),1])});
 document.querySelectorAll('.mapbox .tag').forEach(e=>{if(vis(e))items.push(['tag',e.textContent,R(e),1])});
 document.querySelectorAll('.mapbox .pl').forEach(e=>{if(vis(e)){const r=e.getBoundingClientRect();const lh=parseFloat(getComputedStyle(e).fontSize)*1.6;items.push(['label',e.textContent,R(e),r.height<=lh?1:0])}});
 document.querySelectorAll('.mapbox button').forEach(e=>{if(!e.classList.contains('hold')&&vis(e))items.push(['ui',e.textContent.trim().slice(0,12),R(e),1])});
 return {box:[box.left,box.top,box.right,box.bottom],items};
}"""
def ov(a,b,pad=0.5): return not (a[2]<=b[0]+pad or b[2]<=a[0]+pad or a[3]<=b[1]+pad or b[3]<=a[1]+pad)
def circ(h,r):
    cx=(h[0]+h[2])/2;cy=(h[1]+h[3])/2;rad=(h[2]-h[0])/2*0.92
    nx=min(max(cx,r[0]),r[2]);ny=min(max(cy,r[1]),r[3]);return ((nx-cx)**2+(ny-cy)**2)**.5<rad
tot=0
def chip(pg,label):
    b=pg.get_by_role('button',name=label,exact=True).first
    if not b.is_visible():
        f=pg.locator('button:has-text("Filters"), button:has-text("筛选")').first
        f.click();pg.wait_for_timeout(300)
    b.click();pg.wait_for_timeout(300)
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,vw,vh in [('desktop',1280,800),('d1440',1440,900),('d1100',1100,800),('d1000',1000,800),('tab768',768,1000),('w560',560,900),('p430',430,900),('p390',390,844),('p360',360,740),('p320',320,640)]:
        for lang in ['en','zh']:
            ctx=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=2 if vw<600 else 1,has_touch=vw<600)
            pg=ctx.new_page();pg.on('pageerror',lambda e:print('ERR',e))
            pg.goto('http://localhost:8766/'+('zh/' if lang=='zh' else '')+'index.html?notrack');pg.wait_for_timeout(700)
            for view,label in [('all',None),('NY','NYC' if lang=='en' else '纽约市'),('NJ','New Jersey' if lang=='en' else '新泽西')]:
                if label: chip(pg,label)
                d=pg.evaluate(JS);box=d['box'];items=d['items'];issues=[]
                for k,(t1,n1,r1,one) in enumerate(items):
                    if not one: issues.append('WRAP %s'%n1)
                    if t1 in('label','tag') and (r1[0]<box[0]-0.5 or r1[2]>box[2]+0.5 or r1[1]<box[1]-0.5 or r1[3]>box[3]+0.5): issues.append('CLIP %s %s'%(t1,n1))
                    for t2,n2,r2,_ in items[k+1:]:
                        if t1=='hold' and t2=='hold':
                            c1=((r1[0]+r1[2])/2,(r1[1]+r1[3])/2);c2=((r2[0]+r2[2])/2,(r2[1]+r2[3])/2)
                            if ((c1[0]-c2[0])**2+(c1[1]-c2[1])**2)**.5<((r1[2]-r1[0])+(r2[2]-r2[0]))/2*0.92: issues.append('HOLD~HOLD %s | %s'%(n1,n2))
                        elif t1=='hold' or t2=='hold':
                            h,o,on=(r1,r2,n2) if t1=='hold' else (r2,r1,n2 if False else n1)
                            hn=n1 if t1=='hold' else n2; ot=n2 if t1=='hold' else n1; ot_t=t2 if t1=='hold' else t1
                            if ot_t!='hold' and circ(h,o) and ot_t!='ui': issues.append('%s~HOLD %s | %s'%(ot_t,ot,hn))
                            if ot_t=='ui' and circ(h,o): issues.append('UI~HOLD %s | %s'%(ot,hn))
                        elif ov(r1,r2): issues.append('%s~%s %s | %s'%(t1,t2,n1,n2))
                tot+=len(issues)
                print(name,lang,view,'items',len(items),'issues',issues if issues else 'none')
            ctx.close()
    b.close()
print('TOTAL issues',tot)
