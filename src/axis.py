"""South Field to Low. Local coordinates in metres, relative to NAVD88 40.50 m.
The fitted profile is deliberately restricted to the central public space. Rigid
building thresholds and retaining structures outside it stay on the prior datum.
"""
from math import pi, sin, cos, tau, sqrt, hypot
from random import Random
import numpy as np
from geom import box, cone, ball, rod, quad, emit, group
from landscape import lathe
from planting import chain
from stonework import _capture
from landmarks import Frame, _text
from field import remove

# A seam at each break permits independent changes in plan and elevation.
PROFILE=[(-94.,0.),(-87.,.19),(-62.,.225),(-29.,.30),(-22.,.36),(-19.2,1.23),
         (-13.,1.205),(-2.,1.125),(10.,1.19),(20.,.54),(30.8,.717),(40.,.86),
         (44.,.77),(48.,.352),(50.5,.352),(54.,0.)]
X,Y=zip(*PROFILE)
TERRACE='Ground • Terraces'
PLAZA='Ground • Low Plaza'
MATS={'Stony rose':'bea999','Jura':'e0d0b5','Jura edge':'ccbb9f','Fleck':'b1a392','Drain iron':'454a48',
      'Axial granite':'a09587','Plaque Bronze':'52472e','Brass':'b6995d','Warm patina':'486053','Relief gold':'96744b',
      'Pink urn':'d3bcaa','Urn shadow':'a28a7c','Yew dark':'1d3020','Yew green':'354c23','Yew light':'53622e',
      'Prairie':'536133'}
def lift(x,y):
    cross=.00825*x*np.clip((y+19.2)/6.2,0,1)*np.clip((17.49-y)/7.49,0,1)
    return (np.interp(y,X,Y)+cross)*np.clip((47.5-np.abs(x))/8,0,1)

def split(poly,d,v):
    lower=[];upper=[]
    for i,p in enumerate(poly):
        q=poly[i-1]
        a=p[d]-v;b=q[d]-v
        if a*b < -1.e-12:
            t=a/(a-b)
            r=[u+t*(k-u) for u,k in zip(p,q)];r[d]=v
            lower.append(r);upper.append(r)
        if a<=1.e-8:lower.append(p)
        if a>=-1.e-8:upper.append(p)
    return [lower,upper]

# Refine the long, thin slabs at grade knots rather than bending just their four
# original corners. Include y=-19.2 and -22 so the southern flight has no lip.
def subdivide(a,i):
    tris=a[i]
    lo,hi=tris.min(1),tris.max(1)
    use=((hi[:,0]>-47.5)&(lo[:,0]<47.5)&(hi[:,1]>-94)&(lo[:,1]<54)&
         ((hi[:,1]-lo[:,1]>1.6)|(hi[:,0]-lo[:,0]>3.9)))
    if not use.any():return a,i
    steps=[-47.5,-45.5,-43.5,-41.5,-39.5,39.5,41.5,43.5,45.5,47.5]
    points=[];indices=[]
    for j in np.where(use)[0]:
        p=[tris[j].tolist()]
        for dim,knots in [(0,steps+list(range(-36,37,3)) if lo[j,1]<-13 and hi[j,1]>-19.2 else steps),(1,X)]:
            for t in knots:
                if lo[j,dim]+.0001<t<hi[j,dim]-.0001:
                    p=[piece for poly in p for piece in
                        (split(poly,dim,t) if min(u[dim] for u in poly)<t-1e-7 and max(u[dim] for u in poly)>t+1e-7 else [poly])]
        for poly in p:
            k=len(points)
            for t in range(2,len(poly)):indices.append((k,k+t-1,k+t))
            points.extend(poly)
    return np.concatenate([a,points]),np.concatenate([i[~use],np.array(indices)+len(a)])

def shift(m):
    v=np.asarray(m['vertices'],dtype=float).reshape(-1,3)
    t=np.array(m['indices']).reshape(-1,3)
    if not len(t):return
    if m['name'] in (TERRACE,PLAZA,'Garden • Front lawns','Ground • Lawns and walks'):
        v,t=subdivide(v,t)
    delta=lift(v[:,0],v[:,1])
    if m['name']==TERRACE:
        # A fountain is a rigid object, not part of the paving gradient.
        basin=((abs(v[:,0])-23)**2+(v[:,1]-30.8)**2<3.43**2)&(v[:,2]>2.)
        delta[basin]=.717
    v[:,2]+=delta
    # Remove any sub-millimetre slivers introduced by a cut near an existing vertex.
    v=np.round(v,3)
    if m['name'] in (TERRACE,PLAZA,'Garden • Front lawns','Ground • Lawns and walks'):
        d,e,f=v[t].transpose(1,0,2)
        t=t[(np.cross(e-d,f-d)**2).sum(1)>1.e-16]
    ids,idx=np.unique(t.ravel(),return_inverse=True)
    m.update(vertices=v[ids].ravel().tolist(),indices=idx.tolist())

def steps(y0,y1,lo,hi,count,half,lower):
    # Lower nine treads / southern six. Individual granite slabs, arris shadow,
    # joint, contrasting nose, and one continuous collision top per lateral bay.
    rng=Random(940)
    group('Ground • Granite flights')
    def pos(x,h):return h*max(0,min(1,(47.5-abs(x))/8)) if not lower else h+(2.-hi)*min(1,max(0,(abs(x)-39.5)/8))
    def surf(x,h):
        if lower:
            f=max(0,min(1,(47.5-abs(x))/8))
            return (h+.00825*x*(hi-h)/(hi-lo))*f+(1.-f)*2*(h-lo)/(hi-lo)
        return pos(x,h)
    def slab(m,x1,x2,y1,y2,h,k,collide=False):
        quad(m,(x1,y1,surf(x1,h)),(x2,y1,surf(x2,h)),(x2,y2,surf(x2,k)),(x1,y2,surf(x1,k)),collide)
    step=(y1-y0)/count
    for i in range(count):
        l=lo+(hi-lo)*i/count;h=l+(hi-lo)/count
        y=y0+step*i
        cuts=sorted(set([-half,-47.5,-39.5,39.5,47.5,half]))
        cuts=[u for u in cuts if abs(u)<=half]
        for a,b in zip(cuts,cuts[1:]):
            slab('Axial granite',a,b,y,y+step,h,h,True)
            slab('Axial granite',a,b,y,y,l,h,True)
            x=a
            while x<b-.001:
                u=min(b,x+rng.uniform(1.7,2.65)*(.48 if x==a and i%2 else 1))
                if b-u<.18:u=b
                m=rng.choice(['Stony rose','Sand','CutStone','CutStone','Mortar'])
                slab(m,x+.004,u-.004,y-.011,y+step,h+.011,h+.013)
                slab('Jura edge',x+.004,u-.004,y-.013,y-.011,h-.008,h+.011)
                slab(m,x+.004,u-.004,y-.006,y-.008,l+.01,h-.008)
                if i:slab('Shade',x,u,y-.022,y-.008,l+.014,l+.014)
                x=u
    # Upper and lower extensions with downturned rounded terminals.
    rods=[-32.6,-18.6,18.6,32.6] if lower else [-32,-12,12,32]
    for x in rods:
        base=lambda y:lo+(hi-lo)*max(0,min(1,(y-y0+.5*step)/(y1-y0)))
        pts=[(x,y,surf(x,base(y))+.90) for y in (y0-.53,y0-step*.5,y1-step*.5,y1+.27)]
        for p,q in zip(pts,pts[1:]):rod('Brass',p,q,.032,10)
        for p in [pts[0],pts[-1]]:ball('Brass',*p,.047,.045,.047,8)
        for j in range(5 if lower else 3):
            y=y0-.32+(y1-y0+.46)*j/(4 if lower else 2)
            h=surf(x,base(y))
            rod('Brass',(x,y,h-.16),(x,y,h+.89),.026,8,True)
            cone('Plaque Bronze',x,y,h-.034,.083,.059,.058,10)
            cone('Brass',x,y,h+.78,.048,.046,.058,10)
    if lower:
        for y,h in [(y0-.48,lo),(y1+.23,hi)]:
            for x1,x2 in [(-53,-47.5),(-47.5,-39.5),(-39.5,39.5),(39.5,47.5),(47.5,53)]:
                slab('Drain iron',x1,x2,y-.076,y+.076,h+.014,h+.02)
        for a,b in zip(cuts,cuts[1:]):
            # North/south landing extensions connect to the graded walk and plaza.
            slab('Stony rose',a,b,10,y0,lo,lo,True)
            slab('Stony rose',a,b,y1,20,hi,hi,True)

def pedestal():
    # Sundial centered on its highest 2017 returns. The original sphere is gone.
    group('Ground • Sundial')
    x,y,z=-.31,-19.16,1.23
    cone('Axial granite',x,y,z-.89,2.04,2.04,.94,64,True)
    cone('Stony rose',x,y,z+.05,1.98,1.98,.14,64,True)
    cone('Axial granite',x,y,z+.19,1.56,1.56,.215,64,True)
    cone('Stony rose',x,y,z+.405,1.54,1.54,.254,64,True)
    lathe(x,y,z,[(2.05,.03,'Shade'),(2.055,.08,'Stony rose'),(2.045,.18,'Jura edge'),
        (2.02,.196,'Stony rose'),(1.63,.199,'Shade'),(1.61,.216,'Axial granite'),
        (1.582,.26,'Stony rose'),(1.58,.577,'Stony rose'),(1.585,.628,'Jura edge'),(1.56,.667,'Axial granite'),(1.31,.667,'Stony rose')],72)
    cone('Stony rose',x,y,z+.651,1.33,1.33,.015,72)
    for i in range(12):
        a=i*tau/12
        f=Frame(x,y,z,a)
        f.b('Plaque Bronze',0,-1.587,.422,.628,.039,.249)
        f.b('Warm patina',0,-1.609,.422,.587,.014,.217)
        # Twelve small modeled bas-reliefs. The emblems are illustrative.
        for j in range(12):
            b=tau*j/12+i*.33
            p=f.p(.047*cos(b),-1.627,.42+.042*sin(b))
            q=f.p(.131*cos(b),-1.622,.42+.09*sin(b))
            rod('Relief gold',p,q,.009,5)
        ball('Relief gold',*f.p(0,-1.626,.422),.061,.016,.059,8)
        for d in [-1,1]:
            for b in [-1,1]:ball('Brass',*f.p(d*.262,-1.621,.421+b*.078),.012,.008,.012,6)
        for k in range(5):
            g=Frame(x,y,z,a+k*tau/60)
            g.b('Plaque Bronze',0,-1.31,.672,.014,.42 if not k else .17,.006)
    for side in (-1,1):
        a=0 if side>0 else pi
        f=Frame(x,y,z,a)
        f.b('Plaque Bronze',0,-.813,.673,1.53,.239,.012)
        # Horizontal bronze inlaid inscription, an approximation of the inscription plate.
        class Table:
            def t(self,ink,*points):
                emit(ink,[f.p(u,-.813+h,.681) for u,v,h in points],(0,1,2))
        _text(Table(),'HORAM EXPECTA VENIET' if side>0 else 'CLASS OF 1885',0,0,0,1.332,.098,'Relief gold')
        if side<0: continue
        for i in range(48):
            u=i/48*tau
            v=(i+1)/48*tau
            rod('Brass',f.p(.532*cos(u),.532*sin(u),.674),f.p(.532*cos(v),.532*sin(v),.674),.009,5)
        for k in (-1,1):f.b('Brass',k*.32,0,.674,.022,.742,.007)
    cone('Warm patina',x,y,z+.669,.135,.137,.012,24)


def stonework():
    group('Garden • Plaza seating')
    for s in (-1,1):
        for xx,y in [(30.32,19.97),(37.62,19.97),(30.07,38.39),(38.19,38.39)]:
            x=xx*s
            z=.54+2 if y<21 else 2+float(lift(x,y))
            box('Jura edge',x,y,z+.036,3.17,.844,.065)
            for t in (-1.04,0,1.04):
                box('Jura edge',x+t,y,z+.11,.26,.552,.09)
                for j in range(6):
                    box('Jura',x+t,y,z+.169+.045*j,.198+.006*j,.43+.032*j,.046)
            box('Jura edge',x,y,z+.452,2.99,.638,.075,collision=True)
            box('Jura',x,y,z+.538,3.10,.715,.124)
            box('Jura edge',x,y,z+.603,3.05,.673,.018)
        # Finials on the two piers facing Alma.
        group('Low • Pink urns')
        x,y,z=s*21.75,39.83,6.89+float(lift(21.75,39.83))
        box('Pink urn',x,y,z+.126,1.09,1.09,.19)
        lathe(x,y,z,[(.58,.22,'Urn shadow'),(.59,.29,'Pink urn'),(.49,.35,'Pink urn'),(.36,.42,'Urn shadow'),(.332,.53,'Pink urn'),
                     (.313,.65,'Pink urn'),(.384,.77,'Urn shadow'),(.473,.836,'Pink urn'),(.561,.892,'Pink urn'),
                     (.694,1.052,'Urn shadow'),(.725,1.198,'Pink urn'),(.761,1.451,'Pink urn'),(.845,1.49,'Urn shadow'),
                     (.88,1.551,'Pink urn'),(.85,1.68,'Pink urn'),(.71,1.714,'Urn shadow'),(.615,1.638,'Urn shadow'),(.34,1.18,'Urn shadow')],44)
        for j in range(26):
            a=tau*j/26
            rod('Jura edge',(x+.485*cos(a),y+.485*sin(a),z+.87),(x+.707*cos(a),y+.707*sin(a),z+1.14),.032,5)
        cone('Urn shadow',x,y,z+1.177,.35,.35,.01,36)
    group('Ground • Bronze railings')
    for side in (-1,1):
        x=19.74*side
        Y=[39.44,40,44,48,50.5,54,54.48]
        Z=[2,2.064,3.27,4.50,4.56,6,6]
        for i,(a,b) in enumerate(zip(Y,Y[1:])):
            p=(x,a,Z[i]+.864+float(lift(x,a)))
            q=(x,b,Z[i+1]+.864+float(lift(x,b)))
            rod('Warm patina',p,q,.038,10)
            for j in range(1 if b-a<1 else 3):
                r=j/(1 if b-a<1 else 3)
                t=tuple(v+r*(w-v) for v,w in zip(p,q))
                rod('Warm patina',(x,t[1],t[2]-1.015),t,.031,8,True)
                cone('Relief gold',x,t[1],t[2]-.135,.043,.038,.069,9)
    # Small border chains shown on the red-brick crossing south of the Sundial.
    group('Garden • Boundary')
    for s in (-1,1):
        for xx in (11,24):
            chain((xx*s,-24.54,.426),((xx+12.81)*s,-24.54))

def green():
    # Fine radial whorls and forked tapered branchlets, from a visible trunk.
    group('Garden • Low evergreens')
    rng=Random(418)
    for side in (-1,1):
        for x,y,h,r in ((17.45,63.08,3.05,1.21),(18.53,68.35,7.57,1.32),(21.32,71.92,5.07,1.71),
                        (19.92,64.45,2.92,1.29),(17.64,72.,3.29,1.49)):
            x*=side; z=6.106
            cone('Bark',x,y,z,.112,.031,h*.92,7)
            for i in range(23):
                t=(i+.28)/24
                radius=(.45+.85*min(1,t*5))*(1.-t**1.82)**.677*r
                for j in range(13):
                    a=tau*(j+.36*i+rng.random()*.48)/13
                    length=radius*rng.uniform(.67,1.05)
                    base=z+.04*h+.893*t*h
                    k=rng.random()
                    dx,dy=cos(a),sin(a)
                    def point(f,b,v):
                        return (x+length*f*dx-b*dy,y+length*f*dy+b*dx,base+v*h)
                    p=point(.05,0,-.022)
                    q=point(1,0,.01+k*.054)
                    rod('Yew dark',p,q,.032,4)
                    verts=[];faces=[]
                    for f in [.41,.58,.71,.83,.93,1]:
                        w=.185*r*(1.29-f*.64)
                        b=rng.uniform(-.087,.087)
                        up=rng.uniform(.025,.118)
                        s=(k*.05+.021)*f
                        n=len(verts)
                        verts.extend([point(f-.37,b*.3,s-.052),point(f,b-w,s-.01),point(f+.06,b,s+up),
                                      point(f,b+w,s+.019),point(f+.08,b,s-.022)])
                        faces.extend(n+j for j in [0,1,2,0,2,3,0,4,1,0,3,4,1,4,2,2,4,3])
                    emit(rng.choices(['Yew green','Yew dark','Yew light'],weights=[.6,.38-.25*t,.24*t])[0],verts,faces)
def refine(scene):
    keep=[]
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in MATS.items()})
    for m in scene['meshes']:
        n=m['name'];mat=m['material']
        if n=='Garden • Low plantings':continue
        if n==TERRACE:
            if mat=='Grey':
                remove(m,lambda x,y,z:(abs(abs(x)-23)<3.55)&(abs(y-30.8)<3.55)&(z<2.5))
                if not m['indices']:continue
            if mat=='Water':
                # Only the basin and bowl are solid surfaces in the water pass.
                remove(m,lambda x,y,z:(abs(abs(x)-23)<3.55)&(abs(y-30.8)<3.55)&
                       (abs(z-2.387)>.013)&(abs(z-4.148)>.016))
                if not m['indices']:continue
            if mat in ('Granite','Band','Shade','Mortar','CopperDark','Metal'):
                remove(m,lambda x,y,z:((x+.437)**2+(y+18.304)**2<1.79**2)&(z>=.02)&(z<.44))
            if not m['indices']:continue
            if mat not in ('Pavers','Sidewalk','Bark'):
                remove(m,lambda x,y,z:(abs(x)<52.999)&(y>9.96)&(y<20.001)&(z<2.025))
            if mat in ('Glow','Black','Metal'):
                remove(m,lambda x,y,z:(abs(abs(x)-21.75)<.55)&(abs(y-39.83)<.61)&(z>6.88))
        if not m['indices']:continue
        if (n.startswith(('Ground •','Garden •')) and n not in ('Garden • Trunks','Garden • Crowns')) or n=='Low • Alma Mater':
            shift(m)
        if m['indices']:keep.append(m)
    for s in scene['spawns']:
        if not s.get('building'):
            s['z']=round(float(s['z']+lift(s['x'],s['y'])),3)
    # The old paver cap has a level edge at y=10. Keep levels continuous there.
    with _capture() as parts:
        steps(11.14,17.49,1.19,2.54,9,53,True)
        steps(-22.,-19.2,.36,1.23,6,41.29,False)
        pedestal()
        stonework()
        green()
    scene['meshes']=keep+list(parts.values())
    print('Axial grade',len(parts),'groups',sum(len(m['indices'])//3 for m in parts.values()),'new triangles')
    return scene
