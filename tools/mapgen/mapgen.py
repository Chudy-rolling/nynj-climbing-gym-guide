"""Draws a city's map: outlines, gym markers that don't overlap, and place names. Writes source/cities/<city>/map.json.

  pip install shapely numpy
  python3 tools/mapgen/mapgen.py nynj && python3 source/citydata.py push

Run it after adding, moving or removing a gym. Markers and names are placed three times: D desktop, L tablet, M phone.
<city>.py holds the city's own values; <city>-outlines.json.gz the coastlines and borough limits (lat/lng, already merged).
For NYNJ they come from NYC City Planning (borough boundaries) and the US Census Bureau (land area of NJ, NY and CT).
Then check it with tools/mapgen/check.py.
"""
import gzip,importlib,json,math,os,random,re,sys
import numpy as np, shapely
from shapely.geometry import Polygon,MultiPolygon,Point
from shapely.ops import unary_union,linemerge
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path.insert(0,HERE);sys.path.insert(0,os.path.join(ROOT,'source'))
import citydata
CITY=sys.argv[1] if len(sys.argv)>1 else 'nynj'
SP=importlib.import_module(CITY)
G=citydata.load('gyms.json',CITY)['gyms']
K=100.0
VB={k:[(v[0]-SP.OX)*K,(v[1]-SP.OY)*K,v[2]*K,v[3]*K] for k,v in SP.VIEWS.items()}
def size(view,g):
    """Marker width in px: full size in its own view; in "all", every region but the clustered one."""
    return 36 if (g['region']!=SP.CLUSTER if view=='all' else g['region']==view) else 16

# ---- outlines
def tr(g):
    def f(c):
        lng=c[:,0];lat=c[:,1]
        x=SP.A+SP.S*np.radians(lng); y=SP.B-SP.S*np.log(np.tan(np.pi/4+np.radians(lat)/2))
        return np.column_stack(((x-SP.OX)*K,(y-SP.OY)*K))
    return shapely.transform(g,f)
def xy(lat,lng):
    x,y=tr(shapely.Point(lng,lat)).coords[0];return x,y
raw=json.load(gzip.open(os.path.join(HERE,CITY+'-outlines.json.gz'),'rt'))
shp={k:MultiPolygon([(p[0],p[1:]) for p in v]).buffer(0) for k,v in raw.items()}
bor={k[len('borough:'):]:v for k,v in shp.items() if k.startswith('borough:')}
land=unary_union([unary_union(list(bor.values())),shp['land']])
land=tr(land)                       # units: 1 = 0.01 svg unit ~ 6.3 m
r=5.0
land=land.buffer(r).buffer(-2*r).buffer(r)   # close gaps, drop piers
land=land.simplify(1.6)
polys=[p for p in (land.geoms if hasattr(land,'geoms') else [land]) if p.area>8.0]
land=MultiPolygon(polys)
def num(v): return str(int(round(v)))
def ring(c):
    c=[(int(round(x)),int(round(y))) for x,y in c]
    out=['M%d %d'%c[0]];prev=c[0];seg=[]
    for p in c[1:-1]:
        dx,dy=p[0]-prev[0],p[1]-prev[1]
        if dx==0 and dy==0: continue
        seg.append((dx,dy));prev=p
    if not seg: return ''
    t='l';last=None
    parts=[]
    for dx,dy in seg:
        parts.append(str(dx));parts.append(str(dy))
    s_=''
    for v in parts:
        s_+= (v if (not s_ or v.startswith('-')) else ' '+v)
    return out[0]+'l'+s_+'z'
def path(g):
    out=''
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type!='Polygon':continue
        out+=ring(p.exterior.coords)
        for i in p.interiors:
            if Polygon(i).area>8.0: out+=ring(i.coords)
    return out
def lines(g,tol=1.6):
    g=g.simplify(tol);out=''
    for l in (g.geoms if hasattr(g,'geoms') else [g]):
        if l.geom_type!='LineString':continue
        c=[(int(round(x)),int(round(y))) for x,y in l.coords]
        if len(c)<2:continue
        prev=c[0];s_=''
        for p in c[1:]:
            dx,dy=p[0]-prev[0],p[1]-prev[1];prev=p
            if dx==0 and dy==0:continue
            for v in (dx,dy):
                v=str(v);s_+= (v if (not s_ or v.startswith('-')) else ' '+v)
        out+='M%d %dl%s'%(c[0][0],c[0][1],s_)
    return out
landd=path(land)
print('land path',len(landd),'bytes; polys',len(polys))
# borough lines
bn=list(bor.keys());B={k:tr(v.buffer(0)) for k,v in bor.items()}
segs=[]
for i in range(len(bn)):
    for j in range(i+1,len(bn)):
        x=B[bn[j]].boundary.intersection(B[bn[i]].buffer(3.0))
        if not x.is_empty: segs.append(x)
parts=[]
for g in segs:
    for l in (g.geoms if hasattr(g,'geoms') else [g]):
        if l.geom_type=='LineString' and l.length>40: parts.append(l)
bl=unary_union(parts)
bl=linemerge(bl) if bl.geom_type=='MultiLineString' else bl
bl=bl.intersection(land.buffer(-1.5))
bld=lines(bl,2.0)
print('borough lines',len(bld))
# parks (lat,lng polygons)
pk=[]
for n,pts in SP.PARKS.items():
    pk.append(Polygon([xy(la,ln) for la,ln in pts]).buffer(14).buffer(-14))
pkd=path(unary_union(pk).intersection(land))
print('parks',len(pkd))

# ---- markers
PROF_={'D':dict(W=700.0,H=580.2,sc=1.0,gap=2.5),'L':dict(W=440.0,H=364.7,sc=0.85,gap=3.0),'M':dict(W=288.0,H=238.7,sc=0.75,gap=3.0)}
def to_px(view,x,y,W,H):
    vb=VB[view];return ((x-vb[0])/vb[2]*W,(y-vb[1])/vb[3]*H)
random.seed(3)
POS={v:[[size(v,g)] for g in G] for v in VB}
CL={}
NYC=[i for i,g in enumerate(G) if g['region']==SP.CLUSTER]
for pk_,pf in PROF_.items():
    W,H,sc,gap=pf['W'],pf['H'],pf['sc'],pf['gap']
    for view in VB:
        pts=[];R=[]
        for i,g in enumerate(G):
            x,y=xy(g['lat'],g['lng']);pts.append(list(to_px(view,x,y,W,H)));R.append(size(view,g)/2.0*sc)
        active=list(range(len(G)))
        clust=None
        if view!=SP.CLUSTER:
            active=[i for i in range(len(G)) if i not in NYC]
            cx=sum(pts[i][0] for i in NYC)/len(NYC);cy=sum(pts[i][1] for i in NYC)/len(NYC)
            clust=[cx,cy];CL.setdefault(view,{})[pk_]=clust
        true=[p[:] for p in pts];cur=[p[:] for p in pts]
        obst=[(clust[0],clust[1],22*sc)] if clust else []
        rects=[(0,0,128,50)] if pk_=='D' else [(W-128,0,W,50)]
        if pk_=='M' and view=='all': rects.append((W/2-100,H-50,W/2+100,H))
        for it in range(600):
            moved=False
            for ai,i in enumerate(active):
                for j in active[ai+1:]:
                    dx=cur[j][0]-cur[i][0];dy=cur[j][1]-cur[i][1];d=math.hypot(dx,dy)
                    need=R[i]+R[j]+gap
                    if d<need:
                        if d<0.01: dx,dy,d=random.uniform(-1,1),random.uniform(-1,1),1.0
                        push=(need-d)/2.0;ux,uy=dx/d,dy/d
                        cur[i][0]-=ux*push;cur[i][1]-=uy*push;cur[j][0]+=ux*push;cur[j][1]+=uy*push;moved=True
                for ox,oy,orad in obst:
                    dx=cur[i][0]-ox;dy=cur[i][1]-oy;d=math.hypot(dx,dy);need=R[i]+orad+gap
                    if d<need:
                        if d<0.01: dx,dy,d=1.0,0.0,1.0
                        cur[i][0]+=dx/d*(need-d);cur[i][1]+=dy/d*(need-d);moved=True
            for i in active:
                for rx0,ry0,rx1,ry1 in rects:
                    nx=min(max(cur[i][0],rx0),rx1);ny=min(max(cur[i][1],ry0),ry1);dx=cur[i][0]-nx;dy=cur[i][1]-ny;d=math.hypot(dx,dy);need=R[i]+gap
                    if d<need:
                        if d<0.01:
                            mx_,my_=(rx0+rx1)/2,(ry0+ry1)/2;dx,dy=cur[i][0]-mx_,cur[i][1]-my_;d=math.hypot(dx,dy) or 1.0
                        cur[i][0]+=dx/d*(need-d);cur[i][1]+=dy/d*(need-d);moved=True
            for i in active:
                cur[i][0]+=0.02*(true[i][0]-cur[i][0]);cur[i][1]+=0.02*(true[i][1]-cur[i][1])
            if not moved and it>80:break
        for it in range(120):   # polish without the spring: rectangles win, then pairs
            for i in active:
                for rx0,ry0,rx1,ry1 in rects:
                    nx=min(max(cur[i][0],rx0),rx1);ny=min(max(cur[i][1],ry0),ry1);dx=cur[i][0]-nx;dy=cur[i][1]-ny;d=math.hypot(dx,dy);need=R[i]+gap
                    if d<need:
                        if d<0.01:
                            mx_,my_=(rx0+rx1)/2,(ry0+ry1)/2;dx,dy=cur[i][0]-mx_,cur[i][1]-my_;d=math.hypot(dx,dy) or 1.0
                        cur[i][0]+=dx/d*(need-d);cur[i][1]+=dy/d*(need-d)
            for ai,i in enumerate(active):
                for j in active[ai+1:]:
                    dx=cur[j][0]-cur[i][0];dy=cur[j][1]-cur[i][1];d=math.hypot(dx,dy);need=R[i]+R[j]+gap
                    if d<need:
                        if d<0.01: dx,dy,d=1.0,0.0,1.0
                        push=(need-d)/2.0;ux,uy=dx/d,dy/d
                        cur[i][0]-=ux*push;cur[i][1]-=uy*push;cur[j][0]+=ux*push;cur[j][1]+=uy*push
        for i in range(len(G)):
            off=math.hypot(cur[i][0]-true[i][0],cur[i][1]-true[i][1])
            POS[view][i]+= [round(cur[i][0]/W*100,2),round(cur[i][1]/H*100,2),round(true[i][0]/W*100,2),round(true[i][1]/H*100,2),round(off,1)]
CLS={v:{pk_:[round(c[0]/PROF_[pk_]['W']*100,2),round(c[1]/PROF_[pk_]['H']*100,2)] for pk_,c in d.items()} for v,d in CL.items()}
POSJ=POS;parkU=unary_union(pk)

# ---- names
PRI={'b':0,'r':1,'p':2,'h':3,'w':4}
SHORT={g['name']:g['map_label'] for g in G if g.get('map_label')}
ZH=dict(re.findall(r'"([A-Za-z .&\']+)": "([^"]+)"',open(os.path.join(ROOT,'source','i18n.js'),encoding='utf-8').read()))
PROF={'D':dict(W=700.0,H=580.2,sc=1.0,FS={'b':13,'h':11,'r':13,'w':11,'p':10.5},rng=(90,60),tagfs=11,card=True),
      'L':dict(W=440.0,H=364.7,sc=0.85,FS={'b':11,'h':10,'r':11,'w':10,'p':9.5},rng=(60,40),tagfs=10,card=True),
      'M':dict(W=288.0,H=238.7,sc=0.75,FS={'b':11,'h':10,'r':11,'w':10,'p':9.5},rng=(46,34),tagfs=10,card=False)}
IDX={'D':0,'L':1,'M':2}
def rect(cx,cy,w,h): return (cx-w/2,cy-h/2,cx+w/2,cy+h/2)
def ov(a,b,pad=0): return not (a[2]+pad<=b[0] or b[2]+pad<=a[0] or a[3]+pad<=b[1] or b[3]+pad<=a[1])
def circ_ov(r,c,rad):
    nx=min(max(c[0],r[0]),r[2]);ny=min(max(c[1],r[1]),r[3]);return math.hypot(nx-c[0],ny-c[1])<rad
def run(pk,pf):
    W,H,sc,FS=pf['W'],pf['H'],pf['sc'],pf['FS']
    off=5*IDX[pk]
    res_all={}
    for v,lst in SP.LABELS.items():
        vb=VB[v];items=[]
        for n,la,ln,k in lst:
            x,y=xy(la,ln);px=(x-vb[0])/vb[2]*W;py=(y-vb[1])/vb[3]*H
            items.append((PRI[k],n,k,px,py))
        items.sort()
        holds=[];placed=[];tags={}
        hard=[(0,0,150,50),(0,H-34,40,H)] if pk=='D' else [(W-128,0,W,52),(0,H-30,30,H)]
        soft=[]
        if pf['card']: soft+= [(W*0.63,0,W,H*0.70),(W*0.62,H*0.90,W,H)]
        if v=='all': hard.append((W*0.524-112,H*0.801-3,W*0.524+112,H*0.801+38) if pk!='M' else (W/2-112,H-48,W/2+112,H-4))
        forb=hard+soft
        hl=[]
        for i,g in enumerate(G):
            p=POSJ[v][i];hx,hy=p[1+off]/100*W,p[2+off]/100*H;size=p[0]
            if v!=SP.CLUSTER and i in NYC: continue
            hl.append((hx,hy,size*sc/2+3,i))
            if -40<hx<W+40 and -40<hy<H+40: holds.append((hx,hy,size*sc/2+3))
        if v in CLS:
            cx_,cy_=CLS[v][pk][0]/100*W,CLS[v][pk][1]/100*H;holds.append((cx_,cy_,22*sc+3));hl.append((cx_,cy_,22*sc+3,-1))
        for hx,hy,rad,i in hl:
            g=G[i]
            if g['name'] not in SHORT or G[i] is None or POSJ[v][i][0]<=20 or not (0<hx<W and 0<hy<H): continue
            tw=len(SHORT[g['name']])*pf['tagfs']*0.58+4;th=pf['tagfs']+4
            for side in ('below','above','right','left'):
                if side=='below': cx,cy=hx,hy+rad+2+th/2
                elif side=='above': cx,cy=hx,hy-rad-2-th/2
                elif side=='right': cx,cy=hx+rad+1+tw/2,hy
                else: cx,cy=hx-rad-1-tw/2,hy
                r=rect(cx,cy,tw,th)
                if r[0]<4 or r[2]>W-4 or r[1]<4 or r[3]>H-4: continue
                if any(circ_ov(r,(x2,y2),r2) for x2,y2,r2,j in hl if j!=i and -40<x2<W+40 and -40<y2<H+40): continue
                if any(ov(r,q,1) for q in placed): continue
                if any(ov(r,f) for f in forb): continue
                placed.append(r);tags[i]=(round(cx/W*100,2),round(cy/H*100,2));break
            else: print('tag dropped',pk,v,g['name'])
        res=[]
        for pri,n,k,px,py in items:
            fs=FS[k];w=max(len(n)*fs*0.58,len(ZH.get(n,''))*fs*1.05)+6;h=fs+5
            best=None;rx,ry=pf['rng']
            for dx in range(-rx,rx+1,4):
                for dy in range(-ry,ry+1,4):
                    cx,cy=px+dx,py+dy;r=rect(cx,cy,w,h)
                    if r[0]<6 or r[2]>W-6 or r[1]<6 or r[3]>H-6: continue
                    cost=math.hypot(dx,dy)*0.25
                    if any(circ_ov(r,(hx,hy),rad) for hx,hy,rad in holds): cost+=1000
                    if any(ov(r,q,2) for q in placed): cost+=1000
                    if any(ov(r,f) for f in hard): cost+=1000
                    elif any(ov(r,f) for f in soft): cost+=(1000 if k not in('b','r') else 60)
                    pt=Point(vb[0]+cx/W*vb[2],vb[1]+cy/H*vb[3]);onland=land.contains(pt)
                    if k=='w' and onland: cost+=60
                    elif k in('h','b','r') and not onland: cost+=50
                    if pk!='D' and k=='h': cost+=25   # fewer town labels on phones
                    if best is None or cost<best[0]: best=(cost,cx,cy,r)
            if best and best[0]<(900 if pk=='D' else 70):
                placed.append(best[3]);res.append((n,k,round(best[1]/W*100,2),round(best[2]/H*100,2)))
        res_all[v]=(res,tags)
    return res_all
R={pk:run(pk,pf) for pk,pf in PROF.items()}
RL={pk:{v:R[pk][v][0] for v in SP.LABELS} for pk in R}
TG={}
for v in SP.LABELS:
    TG[v]={}
    for i in range(len(G)):
        if any(i in R[pk][v][1] for pk in R):
            row=[]
            for pk in ('D','L','M'): row+=list(R[pk][v][1].get(i,(None,None)))
            TG[v][i]=row
out={}
for v in SP.LABELS:
    maps={pk:{(n,k):(x,y) for n,k,x,y in RL[pk][v]} for pk in RL}
    keys=list(dict.fromkeys([(n,k) for pk in ('D','L','M') for n,k,_,_ in RL[pk][v]]))
    out[v]=[[n,k]+sum([list(maps[pk].get((n,k),(None,None))) for pk in ('D','L','M')],[]) for n,k in keys]

MILE=lambda lat:SP.S*K/3958.8/math.cos(math.radians(lat))   # map units per mile
for v,rows in out.items():
    where={(n,k):(la,ln) for n,la,ln,k in SP.LABELS[v]};vb=VB[v]
    for r in rows:
        lim=SP.MAX_OFF[v].get(r[1]);la,ln=where[(r[0],r[1])];tx,ty=xy(la,ln)
        for i in (2,4,6):
            if lim is None or r[i] is None: continue
            d=math.hypot(vb[0]+r[i]/100*vb[2]-tx,vb[1]+r[i+1]/100*vb[3]-ty)/MILE(la)
            if d>lim: print('name left out, %.1f mi off:'%d,v,'DLM'[i//2-1],r[0]);r[i]=r[i+1]=None
    out[v]=[r for r in rows if any(x is not None for x in r[2:])]
new={'POS':POS,'VB':{k:' '.join(str(round(x)) for x in v) for k,v in VB.items()},'PLACES':out,'TAGS':TG,'CLUS':CLS,'land':landd,'parks':pkd,'borders':bld}
new=json.loads(json.dumps(new))
if '--dry' in sys.argv:
    old=citydata.load('map.json',CITY);print({k:new[k]==old[k] for k in new})
else: citydata.save('map.json',new,CITY)
