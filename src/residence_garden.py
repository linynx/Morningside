"""Wallach and Hartley. Campus-facing masonry and entrances.

All openings are taken from the existing external glass rectangles. The
limestone surround is discontinuous over them, including at the returns.
No change to roof, building schedule, floor diagrams or collisions.
"""
from math import pi, sin, cos, tau
import numpy as np
import geom
from landmarks import Frame, _text, _lathe, ASH, LIGHT, STONE, SHADE, DARK, GILT, BRONZE, VERDIGRIS
from stonework import _capture, _weld

HART='Hartley Hall'
WALL='Wallach Hall'
PEARL='Court pearl'
IRON='Court Iron'
HONEY='Court crown'
GLAZE='Court sky'
COVER='Court bronze oxide'
SHELL='Court trim'
MATS={PEARL:'dfd5c4',IRON:'282930',HONEY:'dcb98d',GLAZE:'475464',
      COVER:'467562',SHELL:'aea293','Court joint':'80786c','Court umber':'694039'}
ANGLE=-pi/2-.002986

def _lantern(g,x,height=2.80):
    # Tapered black iron lantern with gallery spikes, mounted on a bracket.
    f=g.wall(x,0,height)
    f.b(IRON,0,-.215,-.245,.153,.28,.427)
    f.r(IRON,(0,-.25,-.319),(0,-.653,-.173),.037,6)
    f.r(IRON,(0,-.29,-.051),(0,-.606,-.165),.022,5)
    p=f.wall(0,-.623,-.221)
    _lathe(p,[(.022,-.095),(.092,.042),(.064,.185),(.148,.241),(.136,.277),
              (.201,.817),(.262,.838),(.242,.898),(.193,.93),(.025,1.008)],
           (IRON,IRON,BRONZE,IRON,'Lamp',IRON,IRON,BRONZE,IRON),8)
    for j in range(8):
        c=p.wall(0,0,0,tau*j/8)
        c.r(IRON,(.137,0,.269),(.214,0,.847),.022,4)
        c.r(IRON,(.219,0,.842),(.278,0,1.12 if j%2==0 else 1.015),.016,4)
    p.cylinder(IRON,0,0,1.003,.054,.006,.162,6)

def _mould(g,x,z,r,t,v,m,n=20,semicircle=True,segment=False):
    for i in range(n):
        def point(a,b,d=0):
            theta=(pi if semicircle else tau)*a/n
            return (x+b*cos(theta),v+d,z+b*sin(theta))
        a,b=(i+.021,i+.979) if segment else (i,i+1)
        g.q(m,point(a,r+t),point(b,r+t),point(b,r),point(a,r))
        if not segment:g.q(SHADE,point(a,r),point(b,r),point(b,r,.141),point(a,r,.141))

def _arch(g,x,h,r,base=0.04,dark=False):
    for rad,t,v,m in [(r,.098,-.628,IRON if dark else PEARL),
                      (r+.101,.089,-.574,SHADE),(r+.196,.083,-.61,LIGHT),
                      (r+.282,.133,-.555,STONE),(r+.419,.047,-.569,SHELL)]:
        _mould(g,x,h,rad,t,v,m,18,segment=m==STONE)
        for s in (-1,1):
            g.b(m,x+s*(rad+t*.50),v+.146,(h+base)*.50,t,.292,h-base)
    for s in (-1,1):
        g.b(SHADE,x+s*(r+.241),-.533,h-.044,.431,.282,.119)
        g.b(PEARL,x+s*(r+.241),-.557,h+.028,.499,.288,.052)
        g.b(SHADE,x+s*(r+.241),-.503,base+.111,.467,.31,.222)
    g.b(STONE,x,-.586,h+r+.284,.213,.178,.398)
    g.b(PEARL,x,-.624,h+r+.434,.254,.163,.067)

def _pavilion(f,hartley):
    """Three sheltered arched bays, cast plaque and alternating bracket lamps."""
    h=4.31 if hartley else 3.896
    w=3.36 if hartley else 2.995
    corn=6.20 if hartley else 5.614
    label='HARTLEY' if hartley else 'WALLACH'
    for j in (-1,0,1):
        x=w*j
        _arch(f,x,h,1.047,0.027 if not j else .492,not j)
        # Fanlight cap and stone at the spandrel, above existing rectangular glass.
        for k in (-1,1):
            f.b(PEARL,x+k*1.237,-.421,h*.5,.404,.197,h-.051)
        if not j:
            for s in (-1,1):
                f.b(IRON,s*1.025,-.531,1.556,.11,.236,3.065)
                f.panel(IRON,s*.978,-.579,1.519,.066,3.037)
        if j and not hartley:
            # Ground floor has a blank bay beneath these two decorative
            # windows in the old packet. Fill only that solid surface.
            f.panel(GLAZE,x,-.472,2.255,1.965,3.249)
            for k in (-1,1):
                f.panel(PEARL,x+k*.456,-.496,2.241,.059,3.215)
            for z in (.796,2.849,3.17):
                f.b(PEARL,x,-.517,z,2.028,.104,.076)
        if not hartley:
            for k in range(14):
                def q(j):return x+1.035*cos(pi*j/14),-.503,h+1.035*sin(pi*j/14)
                f.t(GLAZE,(x,-.503,h),q(k),q(k+1))
        if j:
            f.b(STONE,x,-.413,.371,2.21,.296,.529)
            f.b(PEARL,x,-.511,.578,2.25,.279,.106)
        f.b(IRON if not j else PEARL,x,-.517,h-.031,2.089,.218,.089)
        for s in (-1,1):
            f.panel(IRON if not j else PEARL,x+s*.389,-.56,h+.456,.051,.917)
    # Dark transom over the old lintel. Keep both registered second-storey
    # panes unmasked, including where they straddle the arch at Wallach.
    top=3.845 if hartley else 3.461
    f.panel(GLAZE,0,-.438,(top+2.441)*.5,1.989,top-2.441)
    f.b(IRON,0,-.516,2.482,2.115,.173,.102)
    f.b(IRON,0,-.52,top-.063,2.081,.149,.117)
    for u in [-.939,-.467,0,.467,.939]:f.panel(IRON,u,-.544,(top+2.441)*.5,.051,top-2.441)
    for i in (-1.5,-.5,.5,1.5):
        x=w*i
        if not hartley and abs(i)>1:x=4.334*(1 if i>0 else -1)
        f.b(STONE,x,-.388,corn*.489,.231 if not hartley else .488,.371,corn*.977)
        t=f.wall(x,-.248,0)
        _lantern(t,0,h-1.098)
        _mould(t,0,h+1.115,.209,.048,-.295,PEARL,16,False)
        _mould(t,0,h+1.115,.137,.073,-.281,SHADE,16,False)
    for z,d,wid,ht,m in [(corn-.265,.645,11.67,.19,SHADE),(corn-.139,.746,11.85,.082,LIGHT),
                          (corn+.01,.807,12.04,.134,STONE),(corn+.108,.799,11.96,.062,SHELL),
                          (corn+.174,.866,12.25,.073,PEARL)]:
        f.b(m,0,-.4,z,wid,d,ht)
    z=corn+.447
    f.b(SHADE,0,-.676,z,3.428,.177,.523)
    f.b(STONE,0,-.708,z,3.24,.189,.43)
    _text(f,label,0,-.824,z,2.415,.239,BRONZE)
    for s in (-1,1):
        _mould(f,1.432*s,z,.079,.051,-.817,PEARL,12,False)
        f.sphere(SHADE,1.432*s,-.83,z,.045,.026,.048,6)
        f.b(STONE,s*1.838,-.673,z-.104,.486,.149,.21)
        f.b(SHADE,s*1.761,-.699,z+.005,.245,.193,.111)
        f.b(STONE,s*1.564,-.724,z+.286,.231,.22,.088)
    f.b(LIGHT,0,-.718,z+.263,3.304,.294,.064)
    f.b(SHADE,0,-.711,z+.315,3.044,.261,.063)
    # A shallow dressed plinth follows the changing garden grade at the entry.
    for s in (-1,1):
        f.b(STONE,s*1.57,-.686,-.026,.423,.777,.605)
        f.b(PEARL,s*1.57,-.703,.283,.49,.811,.084)
    for x in (-w*.5,w*.5):
        _text(f,label,x,-.52,1.69,.505,.068,BRONZE)

def _window(g,x,a,b,half,pale):
    z=(a+b)/2
    depth=.431 if pale else .272
    for s in (-1,1):
        g.panel(PEARL,x+s*(half-.016),-depth-.063,z,.066,b-a+.053)
        g.b(STONE if pale else SHADE,x+s*(half+.065),-depth+.083,z,.097,.216,b-a+.126)
    g.b(PEARL,x,-depth-.009,a-.074,half*2+.291,.228,.126)
    g.b(PEARL,x,-depth+.002,b+.049,half*2+.197,.179,.099)
    g.panel(PEARL,x,-depth-.059,z-.031,half*2,.053)

def _face(f,l,r,z0,z1,samples,pale,edge=False):
    # Build limestone around existing panes. A single coordinate frame is
    # shared by the two adjoining halls even where storey heights change.
    if pale:
        y=-.402
        prev=l
        for u,a,b,radius in sorted(samples):
            lo,hi=u-radius-.049,u+radius+.049
            if lo>prev:
                f.b('Ivory',(prev+lo)/2,y+.092,(z0+z1)/2,lo-prev,.184,z1-z0)
            if a-.043>z0:f.b('Ivory',u,y+.092,(a-.043+z0)/2,hi-lo,.184,a-.043-z0)
            if z1>b+.039:f.b('Ivory',u,y+.092,(b+.039+z1)/2,hi-lo,.184,z1-b-.039)
            prev=hi
        if r>prev:f.b('Ivory',(prev+r)/2,y+.092,(z0+z1)/2,r-prev,.184,z1-z0)
    for u,a,b,radius in samples:
        if a>=0:_window(f,u,a,b,radius,pale)
    if pale:
        for z in [z0,z0+.508,z1-.452]:
            f.panel(SHELL,(l+r)*.5,-.411,z,r-l,.012)
        for j in range(1,round((r-l)/1.22)):
            x=l+(r-l)*j/round((r-l)/1.22)
            f.panel(SHELL,x,-.412,z0+.248,.015,.482)
        f.b(SHADE,(l+r)*.5,-.318,z1-.054,r-l,.345,.067)
    for x in [l+.275,r-.275]:
        f.b(STONE,x,-.312,(z0+z1)/2,.519,.216,z1-z0)

def _rows(scene,name):
    # Source panels are rectangular, ordered by two triangles. Ignore tiny
    # painted elements and non-court elevations.
    rows={}
    for m in scene['meshes']:
        if m['name'].split(' • ')[0]!=name or not m['material'].startswith('Glass'):continue
        if 'Level' in m['name']:continue
        v=np.asarray(m['vertices']).reshape(-1,3)
        t=np.asarray(m['indices']).reshape(-1,6)
        for idx in t:
            x,y,z=v[idx].T
            if x.max()>106 or np.ptp(x)>.05 or np.ptp(y)<.74 or np.ptp(z)<.78:continue
            rows.setdefault(float(z.min()),[]).append((float((y.min()+y.max())*.5),
                float(z.min()),float(z.max()),float(np.ptp(y)*.5),float((x.min()+x.max())*.5)))
    return [rows[z] for z in sorted(rows)]

def _dress(scene,name):
    hart=name==HART
    b=next(b for b in scene['buildings'] if b['name']==name)
    x,y,z=b['door']
    f=Frame(x,y,0,ANGLE)
    spans=[(-25.192,25.192)] if hart else [(-21.15,21.15)]
    rows=_rows(scene,name)
    assert len(rows)==10,(name,len(rows))
    for k,windows in enumerate(rows):
        z0,z1=b['z'][k+1:k+3]
        parts=[(*spans[0],0)]
        if not hart and k>=2:parts=[(-21.15,-8.88,0),(-8.88,8.54,6.03),(8.54,21.15,0)]
        for l,r,shift in parts:
            face=f.wall(0,shift,0)
            holes=[(y-u,a,b_,q) for u,a,b_,q,g in windows if l<y-u<r and abs(x+shift-g)<.59]
            if k==0:holes.append((0,-.1,3.15,1.53))
            pale=k in ([0,1,2,9] if hart else [0,1,9])
            _face(face,l,r,z0,z1,holes,pale)
            if k in (1,2,4,6,8):
                face.b(SHADE,(l+r)/2,-.324,z1-.123,r-l,.268,.127)
                face.b(STONE,(l+r)/2,-.32,z1+.021,r-l,.365,.104)
            if k==9:
                if not shift:face.b(COVER,(l+r)/2,-.358,z1-.16,r-l,.512,.164)
                for i in range(round((r-l)/.81)):
                    face.b(SHADE,l+.318+i*.81,-.478,z1-.493,.211,.244,.222)
    _pavilion(f,hart)
    # Pale corner quoins punctuate the long court facades.
    if hart:
        for x0 in (-11.76,11.76):
            f.b(STONE,x0,-.364,19.815,.773,.297,21.09)
            f.b(PEARL,x0,-.53,19.84,.58,.061,21.12)
            for k in (3,5,7,9):
                f.b(SHADE,x0,-.411,b['z'][k+1],.99,.399,.201)
    for i in (-1,1):
        half=spans[0][1]
        f.b(STONE,i*(half+1.571)/2,-.299,-.38,half-1.571,.285,1.371)
        f.b(PEARL,i*(half+1.571)/2,-.411,.306,half-1.571,.242,.083)

def _link():
    # Visible garden-side loggia at the joint between the two residence halls.
    f=Frame(98.433,-92.726,0,ANGLE)
    for s in (-1,1):
        f.b(STONE,s*3.33,-.526,2.911,.469,.449,6.143)
        f.b(SHADE,s*3.33,-.646,.251,.639,.362,.839)
        f.b(PEARL,s*3.33,-.605,.729,.741,.423,.148)
        f.b(SHADE,s*3.33,-.56,5.305,.555,.51,.371)
        _lantern(f.wall(s*3.33,-.434,0),0,2.828)
    f.b(STONE,0,-.398,5.88,7.489,.68,.411)
    f.b(PEARL,0,-.434,6.128,7.729,.752,.091)
    f.b(SHELL,0,-.426,6.222,7.672,.687,.066)
    for j in [-1,1]:
        a=f.wall(j*1.68,-.324,0)
        _arch(a,0,3.89,1.063,.264,True)
        for x in (-.633,.633):
            a.b(IRON,x,-.411,1.623,.042,.055,2.279)
        a.b(IRON,0,-.413,.738,2.118,.066,.059)
        _mould(a,0,5.485,.126,.062,-.498,PEARL,12,False)
    f.b(SHADE,0,-.632,2.587,.548,.377,5.427)
    f.b(STONE,0,-.744,2.551,.413,.227,5.331)
    f.b(PEARL,0,-.738,.501,.603,.332,.801)
    f.b(IRON,0,-.866,1.649,.422,.088,.737)
    for z,w in ((1.782,.243),(1.632,.299),(1.554,.268),(1.483,.234)):
        f.panel(HONEY,0,-.923,z,w,.024)

def refine(scene):
    if PEARL in scene['materials']:raise ValueError('Duplicate garden residence pass')
    scene['materials'].update({m:list(bytes.fromhex(c)) for m,c in MATS.items()})
    # Remove generic canopy trim over the two doors. Never touch solids,
    # window panes, floors, the old portal openings or the upper cornice.
    for name in (HART,WALL):
        x,y,_=next(b['door'] for b in scene['buildings'] if b['name']==name)
        for m in scene['meshes']:
            if m['collision'] or m['name'].split(' • ')[0]!=name or 'Level' in m['name']:continue
            if m['material'] not in ('Limestone','Metal','Flag'):continue
            v=np.array(m['vertices']).reshape(-1,3)
            ix=np.array(m['indices']).reshape(-1,3)
            u,t,h=v[ix].transpose(2,0,1)
            mask=(np.abs(t-y).max(1)<2.52)&(np.abs(u-x).max(1)<1.371)&(h.min(1)>2.415)&(h.max(1)<3.46)
            if mask.any():m['indices']=ix[~mask].reshape(-1).tolist()
    scene['meshes']=[m for m in scene['meshes'] if len(m['indices'])]
    with _capture() as parts:
        for name in (HART,WALL):
            geom.group(name+' • Garden face')
            _dress(scene,name)
        geom.group('Hartley Hall • Garden face')
        _link()
    for m in parts.values():
        assert not m['collision'] and m['material'] in scene['materials'],m['material']
        _weld(m)
        if m['indices']:scene['meshes'].append(m)
    return scene
