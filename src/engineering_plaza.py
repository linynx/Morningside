"""North science courts. Z in NAVD88 minus 40.50 m, XY in campus axes.

2017 9306 all returns, NYS orthophoto, OSM footways and elevation breaks.
The old intervening slab between the halls is removed, including its
collision surface. The sunken courts, sidewalk and plaza are distinct skins.
"""
from math import pi, tau, cos, sin, hypot, atan2, ceil
from pathlib import Path
import json
from random import Random
import numpy as np
from shapely import box as rect, Polygon, Point, union_all
import geom
from geom import group, box, rod, cone, ball, poly, quad, tri
from stonework import _capture
from landmarks import Frame, _text
from field import post, sprigs, hedge
from axis import split

GROUND='Ground • Terraces'
DODGE='Dodge Physical Fitness Center'
CC='Computer Center'
GYM='University Hall'
ET='Engineering Terrace'
X=[-118,-98,-92,-78,-62,-48,-41,-36,-31,-28,-23,0,23,27.75,30.25,32,37,43,51,70,82,99,118]
Y=[184,193,200,209,218,221,225,227,233,240,245,250,255,259,263,267,272,276,282,291,300.88]
def row(y):
    if y==184:return [6.]*len(X)
    def lerp(*data):return round(float(np.interp(y,*zip(*data))),3)
    west=lerp((184,6),(193,5.78),(200,5.76),(209,6.01),(218,6.31),(221,6.4),(227,6.42),(233,6.61),(240,6.51),(250,6.49),(259,6.55),(267,6.53),(276,6.44),(282,6.48))
    w=lerp((190,6),(220,6.4),(240,6.56),(259,6.61),(276,6.49))
    mid=lerp((190,6),(220,6.32),(233,6.57),(245,6.43),(263,6.4),(282,6.46))
    high=lerp((184,6),(193,7.26),(218,7.30),(225,7.28),(227,6.89),(245,6.59),(255,6.68),(263,6.70))
    east=lerp((184,6),(193,5.73),(209,5.68),(218,5.72),(225,5.78),(240,5.75),(255,5.77),(267,5.78))
    spine=lerp((184,6),(193,7.22),(218,7.26),(225,7.28),(227,5.86),(233,5.8),(245,5.83),(263,5.85),(276,5.86))
    mx=lerp((184,6),(193,7.23),(221,7.29),(225,7.25),(227,6.32),(240,6.29),(250,6.46),(263,6.7))
    wing=lerp((184,6),(193,7.24),(218,7.29),(225,7.29),(227,5.82),(240,5.79),(250,5.83),(263,5.8))
    return [w,w,w,w,west,west,west,mid if y>=227 else spine,mid,mid,high,high,high,mx,wing,spine,spine,east,east,5.78 if y>=240 else 6,5.74 if y>=248 else 6,5.74 if y>=248 else 6,6]
H=[row(y) for y in Y]
def z(x,y):
    i=min(len(X)-2,max(0,np.searchsorted(X,x)-1))
    j=min(len(Y)-2,max(0,np.searchsorted(Y,y)-1))
    a=max(0,min(1,(x-X[i])/(X[i+1]-X[i])))
    b=max(0,min(1,(y-Y[j])/(Y[j+1]-Y[j])))
    # Match the south-west to north-east diagonal on the walking surface.
    return float((1-max(a,b))*H[j][i]+min(a,b)*H[j+1][i+1]+max(0,a-b)*H[j][i+1]+max(0,b-a)*H[j+1][i])
def grove(x,y):
    west=-3.48-.048*(x-77)-.032*(y-225)
    deep=min(1,max(0,(y-240.65)/6.12))*min(1,max(.17,(98.9-x)/6))
    return west+(-8.05-west)*deep

# The west entrance ramp is beside, not on, the raised walk. The parallel
# lightwell and the arc's east retaining wall are visible in the laser strip.
PITS=[(-53.82,200.7,-48.34,220.20),(-42.48,200.22,-38.82,225.55),(77.09,204.25,98.74,248.36)]
def tiles(a,b,c,d,mat='Pavers',get=z,raise_by=0,solid=False,holes=(),step=3):
    def ticks(l,r,q,n):
        return sorted(set([l,r]+[x for x in q if l<x<r]+[x for x in n if l<x<r]+
                          [round(l+i*(r-l)/ceil((r-l)/step),4) for i in range(1,ceil((r-l)/step))]))
    xs=ticks(a,c,X,[x for h in holes for x in h[::2]])
    ys=ticks(b,d,Y,[y for h in holes for y in h[1::2]])
    def pt(u,v):return u,v,get(u,v)+raise_by
    for i,k in zip(xs,xs[1:]):
        for j,l in zip(ys,ys[1:]):
            if any(A<=(i+k)/2<=C and B<=(j+l)/2<=D for A,B,C,D in holes):continue
            quad(mat,pt(i,j),pt(k,j),pt(k,l),pt(i,l),solid)
def curtain(a,b,c,d,base,top=z,m='Brick',solid=True):
    n=ceil(hypot(c-a,d-b)/1.5)
    def pos(t,f):
        x=a+(c-a)*t/n;y=b+(d-b)*t/n
        return x,y,f(x,y) if callable(f) else f
    for i in range(n):
        quad(m,pos(i,base),pos(i+1,base),pos(i+1,top),pos(i,top),solid)

def trim(scene):
    keep=[]
    for m in scene['meshes']:
        name=m['name']
        if name.startswith(GYM+' • ') and ' • Level ' not in name:continue
        if name not in (GROUND,'Ground • Lawns and walks','City • Foundations','Garden • Tree wells'):
            keep.append(m);continue
        v=np.asarray(m['vertices']).reshape(-1,3)
        f=np.asarray(m['indices']).reshape(-1,3)
        t=v[f];lo=t.min(1);hi=t.max(1)
        # Keep all work in the rest of Manhattan. Cut the long sidewalls
        # cleanly, as some of those triangles run from College Walk to 120th.
        take=(hi[:,1]>184.001)&(hi[:,0]>-122)&(lo[:,0]<122)
        if not take.any():keep.append(m);continue
        extras=[]
        for p in t[take&(lo[:,1]<183.999)]:
            lower,_=split(p.tolist(),1,184.)
            for j in range(2,len(lower)):extras.extend((lower[0],lower[j-1],lower[j]))
        f=f[~take]
        if extras:
            f=np.vstack([f,len(v)+np.arange(len(extras)).reshape(-1,3)])
            v=np.vstack([v,extras])
        if not len(f):continue
        ids,ind=np.unique(f.ravel(),return_inverse=True)
        m.update(vertices=v[ids].ravel().tolist(),indices=ind.ravel().tolist())
        keep.append(m)
    scene['meshes']=keep

def paving():
    # The sections over Dodge and the Computer Center are structural roofs.
    # Give the actual walkable surface its proper owner in the roof audit.
    west=(-88.01,236.96,-38.99,277.01)
    central=(-38.01,255.98,-28.98,279.01)
    # The paired skywalks are narrower than the registered NWC parcel.
    # The exposed paving at grade is part of this building's passage too.
    passage=(-116.28,235.827,-96.,240.87)
    group(GROUND)
    tiles(-116.28,184,116.28,299.56,solid=True,holes=PITS+[west,central,passage])
    for name,area in [(DODGE,west),(CC,central),('Northwest Corner Building',passage)]:
        group(name+' • Plaza');tiles(*area,solid=True)
    group('Science • Pavement')
    # Light concrete panels separated by brick soldier bands. The sunburst
    # and orthogonal seam change are legible in the NYS orthophoto.
    for k in range(7):
        for j in range(7):
            x=-37.25+3.55*k;y=241.35+3.58*j
            if x>-27.1 and y<250 or x>-26 and y>262 or k in (0,1) and j in (3,4):continue
            tiles(x,y,x+2.72,y+2.8,'Sand',raise_by=.012)
    for x in [-37.29,-33.74,-30.19]:
        for j in range(5):tiles(x,266.45+j*3.57,x+2.76,269.17+j*3.57,'Band',raise_by=.013)
    for i in range(19):
        x=-26.58+2.9*i
        for j in range(4):
            y=250.46+3.19*j
            if x< -16 and y<266:continue
            tiles(x,y,x+2.36,y+2.62,'Sand',raise_by=.011)
    for i in range(3):
        outer=3.27-i*1.15
        for j in range(48):
            def pt(f,r):
                x=-33.99+r*cos(f*tau/48);y=255.01+r*sin(f*tau/48)
                return x,y,z(x,y)+.018
            quad('CutStone',pt(j,outer),pt(j+1,outer),pt(j+1,outer-.68),pt(j,outer-.68))
    for j in range(14):
        y=185.88+j*2.98
        tiles(35,y,39.52,y+.365,'Sand',raise_by=.016)
    for i in range(9):
        for j in range(14):
            x=29.13+i*3.15;y=230.17+j*3.21
            if (x<31 and y>246 and y<265) or (x>43 and y<244) or x>47:continue
            tiles(x,y,x+2.6,y+2.67,'Band' if (i+j)%4 else 'Sand',raise_by=.013)
    # Soldier bands frame concrete rectangles on the true Mudd axis.
    for j in range(11):
        y=241.19+3.19*j
        tiles(49.54,y,53.43,y+2.473,'Sand',raise_by=.016)
    # Near the engineering building, the central east-west walk descends
    # five risers. The wide adjacent section is a continuous approach.
    for i in range(5):
        h=6.69-.167*i
        box('CutStone',28+i*.50,255.44,h-.52,.50,6.62,1.04,collision=True)
        box('Ivory',28.212+i*.50,255.44,h-.027,.078,6.62,.051)
    for y in (252.29,258.59):
        rod('Dark steel',(27.35,y,7.65),(30.62,y,6.68),.04,10,True)
        for u in (27.35,28.88,30.62):rod('Dark steel',(u,y,z(u,y)),(u,y,7.65-.296*(u-27.35)),.034,9,True)
    for x,y in [(-40.2,227.33),(-40.2,238.41),(-28.05,249.96),(-28.03,265.31),
                (21.27,253.83),(31.88,247.82),(33.2,260.15),(31.3,269.31),(38.25,242.16),(39.24,223.46)]:
        post(x,y,z(x,y),4.47)

def rail(a,b,c,d,fn=z,h=1.07):
    n=max(1,ceil(hypot(c-a,d-b)/1.96))
    def p(t,z0):
        x=a+(c-a)*t;y=b+(d-b)*t
        return x,y,fn(x,y)+z0
    for i in range(n):
        for high in (.14,h):
            rod('Dark steel',p(i/n,high),p((i+1)/n,high),.038 if high==h else .023,7,high==h)
        for j in range(11):
            f=(i+j/11)/n
            rod('Dark steel',p(f,.03 if not j else .13),p(f,h),.042 if not j else .013,5)
    rod('Dark steel',p(1,0),p(1,h),.042,6)

def street():
    from landform import sample
    grade=np.load('output/relief/grade.npy')
    north=lambda u,v:float(sample(grade,u,306))+.207*min(1,max(0,(306-v)/5.25))
    group('City • 120th sidewalk')
    tiles(-120,299.43,120,306,'Sidewalk',north,solid=True,step=2)
    # Narrow peripheral transition between the retaining walls and the road.
    for s in [-1,1]:
        side=lambda u,v:float(sample(grade,s*120,v))+.11*min(1,(120-abs(u))/1.9)
        tiles(min(116.15*s,120*s),184,max(116.15*s,120*s),299.43,'Sidewalk',side,solid=True,step=1.5)
        curtain(s*116.2,184,s*116.2,300.89,-10,lambda u,v:z(u,v)-.17,'Granite')
        for j in range(24):
            y=186.4+4.8*j
            box('Granite',118*s,y,side(118*s,y)+.197,.26,.224,.405)
        # Close the joint with the remaining upper terrace.
        curtain(s*118,184,s*121,184,-10,6,'Granite')
    curtain(-118,299.5,118,299.5,-10,lambda u,v:z(u,v)-.1,'Granite')
    for x in range(-118,119,2):
        h=north(x,303.6)
        rod('Shade',(x,301,north(x,301)),(x,305.95,north(x,305.95)),.013,5)
    for x in (-92.85,-30.61,0,32.57):
        b=4.35 if x!=0 else 8.1
        for u in (-1,1):
            box('BrickBrown',x+u*b,300.99,north(x,301)+2.1,.66,.64,4.3,collision=True)
            box('Band',x+u*b,300.99,north(x,301)+4.21,.78,.8,.23)
        for v in range(2):
            frame=Frame(x,301.24,north(x,301),pi)
            frame.b('Dark steel',0,0,1+v*2.36,b*2,.087,.12)
        for u in np.arange(-b,b,.186):frame.b('Dark steel',u,0,2.04,.038,.056,3.47)


def lower_courts():
    group(ET+' • Grove')
    tiles(*PITS[2],'Sidewalk',grove,solid=True,step=1.35)
    a,b,c,d=PITS[2]
    for edge in [(a,b,a,d),(c,b,a,b),(c,235.23,c,b)]:curtain(*edge,-9.3,5.99,'Granite')
    for edge in [(a,211,a,220),(a,204,c,204),(c,205,c,236)]:rail(*edge,fn=lambda x,y:6)
    for k in range(6):
        y=216.5+4.35*k
        tiles(77.2,y,98.43,y+.085,'Shade',grove,.016,step=1)
    # End wall of the externally visible ramp.
    for k in (-1,1):
        x=89.71+k*4.23
        for j in range(5):
            v=240.67+j*1.51
            h=grove(x,v)
            box('Band',x,v,h+.14,.29,1.51,.62)
            box('Ivory',x,v,h+.454,.33,1.52,.06)
    group(DODGE+' • Recess')
    for i,(a,b,c,d) in enumerate(PITS[:2]):
        base=-3.17 if i else 2.69
        box('Sidewalk',(a+c)/2,(b+d)/2,base-.08,c-a,d-b,.16,collision=True)
        for edge in [(a,b,a,d),(c,d,c,b),(a,d,c,d)]:
            curtain(*edge,base,lambda x,y:z(x,y)+.11,'CutStone')
            rail(*edge)
        if i:
            curtain(c,b,a,b,base,z,'Granite');rail(a,b,c,b)
            continue
        # Down to the entrance alongside Havemeyer: 2 flights, 1 landing.
        x=(a+c)/2
        for j in range(18):
            h=5.76-(5.76-base)*(j+1)/18
            y=b+.174+j*.348+(1.31 if j>=9 else 0)
            box('CutStone',x,y,(base+h)/2-.13,c-a,.35,h-base+.26,collision=True)
            box('Band',x,y+.147,h-.016,c-a,.061,.04)
            if j==8:box('Granite',x,y+.83,(base+h)/2,c-a,1.32,h-base,collision=True)
            if j%4==0:
                for side in [-1,1]:rod('Metal',(x+2.51*side,y,h),(x+2.51*side,y,h+.96),.034)
        for side in [-1,1]:
            u=x+2.51*side
            for j in range(2):
                y0=b+j*4.44
                rod('Metal',(u,y0,6.72-1.535*j),(u,y0+3.13,5.185-1.535*j),.038)
            rod('Metal',(u,b+3.13,5.185),(u,b+4.44,5.185),.038)
        f=Frame(x,d-.065,base)
        f.b('Shade',0,0,1.59,4.16,.114,3.18,True)
        for j in range(4):
            u=(j-1.5)*.98
            f.b('Glass1',u,-.089,1.59,.913,.082,3.02)
            f.b('Metal',u,-.167,2.28,.979,.103,.075)
            if j in (1,2):f.b('Steel',u*.32,-.241,1.12,.058,.069,.76)
        f.b('CutStone',0,.027,4.274,c-a,.44,2.21,True)
        f.b('Black',0,-.22,3.65,3.96,.095,.72)
        _text(f,'MARCELLUS HARTLEY DODGE',0,-.20,4.88,4.13,.204,'Dark steel')
        _text(f,'PHYSICAL FITNESS CENTER',0,-.20,4.49,3.79,.20,'Dark steel')
        g=Frame(c-.053,d-5.55,base,-pi/2)
        g.b('Engineering blue',0,0,2.02,7.67,.113,1.24)
        _text(g,'DODGE FITNESS CENTER',0,-.071,1.91,6.29,.314,'Ivory')
        for u in (-3.6,-1.21,1.21,3.6):g.b('Metal',u,-.11,2.93,.184,.185,.226)

def library(scene):
    # The old University Hall parcel wraps the D-shaped library volume.
    # Keep the IDs and original sectional floor records for auditability.
    group(GYM+' • Facade')
    mid=.128;cy=228.36;radius=25.18;count=23
    outline=[(mid+radius*cos(a),cy+radius*sin(a)) for a in np.linspace(0,pi,count+1)]
    ring=outline+[(mid-radius,219.12),(mid+radius,219.12)]
    b=next(q for q in scene['buildings'] if q['name']==GYM)
    b['level_polygons']=[ring for _ in b['levels']]
    b['door']=None
    edge=Polygon(ring)
    poly('Granite',edge.difference(edge.buffer(-.53,join_style=2)),.1,6.49,True)
    for k,((x,y),(u,v)) in enumerate(zip(outline,outline[1:])):
        w=hypot(u-x,v-y)
        f=Frame((x+u)/2,(y+v)/2,0,atan2(v-y,u-x))
        f.b('Columbia_AgedLimestone',0,-.312,10.33,w+.078,.32,7.86,True)
        for s in [-1,1]:
            f.b('Shade',s*1.072,-.537,10.39,.13,.139,7.28)
        # A 32 cm backing wall, an ink gasket and inset sheets. The dynamic
        # pane cutter uses the same primitive convention as the brick halls.
        for j,(lo,hi) in enumerate([(6.81,8.83),(9.,11.12),(11.3,13.4)]):
            f.panel('Ink',0,-.487,(lo+hi)/2,2.153,hi-lo+.135)
            f.panel(['Glass1','Glass3','Glass2','Glass1','GlassGold'][(k//3+j%2)%5],0,-.497,(lo+hi)/2,2.018,hi-lo)
        f.b('Glass2',0,-.526,13.716,2.004,.052,.386)
        for h in [6.71,8.91,11.21,13.5,13.93]:
            f.b('Steel',0,-.602,h,2.27,.148,.092)
        f.b('Metal',0,-.597,10.34,.089,.136,7.28)
        f.b('CutStone',0,-.49,6.61,w+.07,.27,.20)
        f.b('Shade',0,-.44,14.03,w+.18,.96,.153)
        f.b('Band',0,-.53,14.304,w+.21,1.24,.39)
        f.b('Ivory',0,-1.16,14.367,w+.191,.13,.173)
        f.b('Metal',0,-.686,15.365,w+.108,.061,.057)
        for j in range(18):f.b('Metal',(j-8.5)*w*1.03/18,-.677,14.91,.02,.025,.887)
    for side in (-1,1):
        x=mid+side*radius
        box('Band',x,223.64,10.08,.71,9.75,8.87,collision=True)
        for y in [220.28,223.64,227.01]:
            box('Glass1',x+.39*side,y,10.31,.105,2.35,6.58)
            for h in [7,9.1,11.31,13.62]:box('Steel',x+.42*side,y,h,.21,2.38,.08)
    group(GYM+' • Roof')
    poly('Roof',ring,14.21,.337,True)
    box('BrickBrown',mid,222.36,15.85,49.22,6.94,2.48,collision=True)
    box('Roof',mid,222.36,17.067,49.38,7.08,.143)
    for k in range(18):
        u=(k-8.5)*2.64
        box('Steel',u,225.89,15.8,2.34,.092,1.83)
        for j in range(7):box('Shade',u,225.96,15.1+j*.24,2.21,.14,.06)
    for r in np.linspace(4,23,7):
        for j in range(48):
            def pt(q):return mid+r*cos(q*pi/48),cy+r*sin(q*pi/48),14.553
            rod('Shade',pt(j),pt(j+1),.018,4)

def furniture(x,y,h,parasol=True,colors=('Bottle green',),phase=0):
    cone('Dark steel',x,y,h,.33,.24,.067,10)
    cone('Metal',x,y,h,.093,.058,.734,8)
    cone('Dark steel',x,y,h+.72,.586,.588,.041,20,True)
    for j in range(4):
        a=phase+j*pi/2
        f=Frame(x+.896*sin(a),y-.896*cos(a),h,a)
        m=colors[j%len(colors)]
        for s in (-1,1):
            f.b(m,s*.196,0,.23,.032,.39,.038)
            for k in [-1,1]:
                rod(m,f.p(.189*s,.204*k,0),f.p(.181*s,-.139*k,.47),.019,6)
            rod(m,f.p(s*.198,-.177,.448),f.p(s*.198,-.236,.884),.016,6)
        for k in range(5):f.b(m,0,.081*(k-2),.452,.45,.069,.025)
        for k in range(3):f.b(m,0,-.221,.726+.063*k,.446,.027,.054)
    if not parasol:return
    rod('Steel',(x,y,h+.71),(x,y,h+2.78),.032,8)
    for k in range(8):
        def edge(q):
            a=q*tau/8+phase
            return x+1.491*cos(a),y+1.491*sin(a),h+2.127
        u,v=edge(k),edge(k+1)
        mid=tuple((a+b)/2 for a,b in zip(u,v))
        low=(*mid[:2],mid[2]-.065)
        for a,b in [(u,low),(low,v)]:
            tri('Fir canvas' if k%2 else 'Green canvas',(x,y,h+2.73),a,b)
            quad('Bottle green',a,b,(*b[:2],b[2]-.062),(*a[:2],a[2]-.062))
        rod('Fir canvas',(x,y,h+2.64),u,.021,6)
    cone('Dark steel',x,y,h+2.714,.089,.041,.11,10)

def planter(a,b,c,d,top,border=.24,kind=0):
    shape=rect(a,b,c,d)
    inner=shape.buffer(-border,join_style=2)
    poly('BrickClaret',shape.difference(inner),top-1.21,1.152,True)
    poly('Ivory',shape.buffer(.033,join_style=2).difference(inner),top-.063,.063,True)
    poly('Grass2' if not kind else 'Plant soil',inner,top-.19,.143,True)
    rng=Random(round(a*34))
    group('Science • Perennials')
    for side in [-1,1]:
        for j in np.arange(a+.46,c-.45,.45):
            y=(b+d)/2+side*((d-b)*.5-.53)
            sprigs(j,y,top-.04,.27,.22,rng,flowers=rng.random()<.23,n=9)
    if kind or c-a>10:
        for i in range(int((d-b)*(c-a)*.84)):
            u,v=rng.uniform(a+.69,c-.69),rng.uniform(b+.69,d-.69)
            if not kind and min(u-a,c-u,v-b,d-v)>2.12:continue
            h=rng.uniform(.13,.37)
            ball(rng.choice(['Box-shade','Box-leaf','Yew green']),u,v,top+h*.36,.44,.431,h*.82,5)
            sprigs(u,v,top,.38,h,rng,n=6)
    group(DODGE+' • Beds')


def edging(x,y):
    # Low strappy planting round the plinth and three edges of the lawn.
    rng=Random(297)
    box('Plant soil',x,y,6.1,2.42,2.18,.015)
    def tuft(u,v):
        for i in range(14):
            a=rng.uniform(0,tau)
            l=rng.uniform(.11,.29);h=rng.uniform(.109,.247)
            m=rng.choice(('Box-shade','Box-leaf','Box-leaf','Box-light','Autumn sedge'))
            def q(d,w,z):return u+cos(a)*d-sin(a)*w,v+sin(a)*d+cos(a)*w,6.106+z
            r,t=q(l*.47,.016,h),q(l*.47,-.016,h)
            tri(m,q(.034,0,0),r,t)
            tri(m,t,r,q(l,0,h*.52))
    for i in range(64):
        a=i*tau/64;c=cos(a);s=sin(a)
        tuft(x+1.11*c/max(abs(c),abs(s)),y+1.02*s/max(abs(c),abs(s)))
    for i in range(74):
        tuft(47.044+rng.uniform(-.125,.125),248.81+i*.152)
    for i in range(55):
        tuft(38.79+.15*i,260.048+rng.uniform(-.08,.08))
    for x in [41.67,42.46,43.25]:
        y=261.27;h=z(x,y)
        cone('Dark steel',x,y,h,.291,.352,.81,16,True)
        cone('Graphite Steel',x,y,h+.81,.361,.37,.064,16)
        cone('Ink',x,y,h+.875,.272,.275,.016,16)
        for k in range(12):
            a=tau*k/12
            rod('Metal',(x+.286*cos(a),y+.286*sin(a),h+.04),
                (x+.35*cos(a),y+.35*sin(a),h+.801),.011,5)


def smith():
    # A silhouette study after the public Columbia News view of Meunier's
    # Le Marteleur. The casting and face are an interpretation.
    f=Frame(45.45,254.55,6.075,.174)
    for m,w,h,z0 in [('CutStone',1.57,.20,.10),('Band',1.43,.19,.29),('Monument ochre',1.29,1.14,.946),
                     ('CutStone',1.31,.08,1.55),('Bronze',1.11,.091,1.63)]:
        f.b(m,0,0,z0,w,w*.85,h,True)
    f.b('Shade',0,-.555,.959,.712,.027,.48)
    _text(f,'LE MARTELEUR',0,-.573,.99,.581,.046,'Columbia_Bronze')
    br='Marteleur patina'
    gl='Marteleur worn'
    g=f.wall(0,0,1.67)
    # Asymmetric hip and shoulder axes, cap, heavy apron with folded hem.
    def ell(x,y,h,a,b,c,m=br):ball(m,*g.p(x,y,h),a,b,c,10)
    def limb(u,v,r,s,m=br):
        p=np.asarray(g.p(*u));q=np.asarray(g.p(*v))
        axis=(q-p)/np.linalg.norm(q-p)
        B=np.cross(axis,[0,1,0]);B/=np.linalg.norm(B)
        C=np.cross(axis,B)
        def row(a,rad):
            return [a+rad*(B*cos(i*tau/10)+C*sin(i*tau/10)) for i in range(11)]
        lo,hi=row(p,r),row(q,s)
        for i in range(10):quad(m,lo[i],lo[i+1],hi[i+1],hi[i])
    for s in (-1,1):
        k=.236*s;t=.031-.136*s
        ell(k,t-.091,.088,.226,.115,.094)
        limb((k,t,.12),(k-.052*s,t-.074,.684),.092,.15)
        limb((k-.052*s,t-.074,.65),(.144*s,.004,1.062),.143,.178)
        ell(k,t,.156,.135,.114,.117)
        if s<0:limb((-.284,-.057,1.649),(-.316,-.018,1.378),.128,.106)
        ell(.293*s,-.06,1.664,.137,.15,.134)
    limb((0,.071,.97),(0,0,1.412),.253,.245)
    limb((0,0,1.356),(0,-.088,1.694),.245,.326)
    ell(0,-.092,1.656,.234,.37,.182)
    limb((0,-.122,1.74),(.01,-.195,1.93),.128,.097)
    ell(.018,-.223,1.998,.146,.139,.187)
    ell(.014,-.293,1.911,.094,.106,.104)
    ell(.012,-.347,1.993,.052,.04,.039,gl)
    ell(0,-.219,2.102,.173,.163,.092)
    g.b('Bronze',0,-.366,2.063,.254,.17,.034)
    # Continuous folded apron, turned head and asymmetric weight.
    ell(.073,-.345,1.972,.092,.049,.112)
    ell(.076,-.391,2.015,.036,.036,.032,gl)
    for i in (-1,1):
        ell(i*.142,-.214,1.99,.027,.047,.059)
        ell(.06+i*.052,-.356,2.044,.049,.023,.023)
    limb((-.316,-.018,1.378),(-.399,-.092,1.004),.104,.069)
    limb((-.398,-.109,1.027),(-.37,-.162,.891),.08,.054)
    limb((.305,-.064,1.625),(.517,-.045,1.352),.114,.084)
    limb((.518,-.045,1.354),(.293,-.111,1.18),.085,.054)
    ell(.283,-.124,1.163,.061,.086,.094)
    g.r(br,(-.39,-.142,1.1),(-.537,-.217,.11),.027,10)
    g.b(br,-.537,-.214,.125,.343,.117,.113,turn=.113)
    for j in range(30):
        a=(j-14.5)*.101
        x=.29*sin(a)
        p=(x,-.262*cos(a),1.316)
        q=(x*1.26-.028,-.38*cos(a),.41+.061*sin(j*.66))
        limb(p,q,.071,.049,gl if j%8==1 else br)
    g.b('Bronze',0,0,1.325,.58,.49,.061)

PUPIN_BEDS=[(-82.26,253.39,-67.86,267.87,6.974),(-57.51,253.22,-42.27,267.96,6.992),
                 (-82.5,241.18,-67.96,247.99,6.94),(-49.82,241.09,-42.33,248.07,6.955),
                 (-82.43,273.53,-71.39,277.41,6.836),(-53.27,273.54,-42.06,277.33,6.873)]
MINES_BED=rect(38.16,248.14,47.61,260.65).difference(Point(38.025,255.06).buffer(2.66,quad_segs=14))
CS_BEDS=[(82.05,260.09,88.42,265.38),(91.89,269.4,98.13,275.41),(82.14,270.88,85.47,275.32),(95.26,259.99,98.05,264.39)]

def grounds():
    from landscape import bench
    group(DODGE+' • Beds')
    for area in PUPIN_BEDS:
        planter(*area)
    group('Science • Courtyards')
    rng=Random(4105)
    for x,y in [(-84.8,255.39),(-84.32,266.44),(-84.63,261.32),(-65.83,265.99),(-65.78,255.53),
                (-59.71,255.36),(-59.52,266.07),(-40.46,265.91),(-40.43,255.51),
                (-40.37,244.78),(-73.65,270.72),(-50.27,270.64)]:
        furniture(x,y,z(x,y),rng.random()>.17,phase=rng.random())
    for x,y in [(-87.42,249.22),(-67.36,249.27),(-57.15,249.22),(-40.28,249.29),(-84.19,269.42),(-40.43,269.45)]:
        h=z(x,y)
        cone('Dark steel',x,y,h,.14,.083,4.49,10,True)
        cone('Metal',x,y,h+4.48,.135,.365,.335,12)
        cone('Glow',x,y,h+4.81,.365,.365,.159,12)
        cone('Metal',x,y,h+4.96,.401,.297,.16,12)
    for x,y,t in [(-75.21,252.54,0),(-50.31,252.46,0),(-66.95,260.09,pi/2),(-58.44,260,-pi/2),
                  (-75.41,268.74,pi),(-49.13,268.73,pi),(-82.34,272.29,0)]:
        bench(x,y,z(x,y),t)
    # Mudd Plaza. The stone seat wall curves away from the straight path.
    group('Science • Mines')
    yard=MINES_BED
    inner=yard.buffer(-.323,join_style=2)
    poly('BrickClaret',yard,5.62,.446,True)
    poly('Ivory',yard.buffer(.024).difference(inner),6.064,.073,True)
    poly('Grass',inner,6.065,.031,True)
    edging(45.45,254.55)
    for i in range(21):sprigs(38.94+i*.38,248.78,6.09,.27,.26,rng,True)
    smith()
    x,y=36.54,259.69
    cone('Band',x,y,5.72,.313,.26,.48,14,True)
    cone('Ivory',x,y,6.12,.083,.045,8.94,14)
    ball('Gilt',x,y,15.072,.097,.097,.117,9)
    def waving(t,f):
        return x-.42*t+.16*sin(t*8.11+f*.87),y-2.27*t,14.867-1.42*f-.20*t+.111*sin(8*t+f)*t
    for k in range(28):
        for j in range(13):
            l=k/28;r=(k+1)/28
            mat='Flag silk'
            if (j in (8,9) and 8<=k<=19 or j in range(4,8) and (abs(k-14)<1 or k==6+j//2 or k==22-j//2) or
                j==4 and k in (7,9,13,14,15,19,21) or j==3 and k==14):mat='Engineering blue'
            quad(mat,waving(l,j/13),waving(r,j/13),waving(r,(j+1)/13),waving(l,(j+1)/13))
    for x,y in [(35.5,250.43),(35.61,258.53),(38.42,263.03)]:post(x,y,z(x,y),4.55)
    for y in (249.89,252.65,257.34):
        bench(36.51,y,5.795,pi/2)
    group('Science • CS garden')
    for area in CS_BEDS:
        planter(*area,5.985,.15,1)
        group('Science • CS garden')
    for x,y in [(86.11,268.19),(90.93,262.81),(88.65,272.86),(94.87,265.09)]:
        furniture(x,y,5.751,False,('Lime enamel','Mango enamel','Citrus enamel'),rng.uniform(-.9,.9))
    for x,y in [(53.57,217.176),(53.638,211.189),(63.382,210.799),(63.244,217.367),(-63.6,228.9),(-55.1,229.2),(-59.8,235)]:
        h=z(x,y)
        cone('Granite',x,y,h+.01,1.31,1.26,.072,16)
        cone('Plant soil',x,y,h+.079,1.104,1.104,.02,16)
        for i in range(18):sprigs(x+.87*cos(i),y+.87*sin(i),h+.09,.18,.27,rng)

def root_delta(x,y):
    if not (184<=y<301 and abs(x)<116):return 0
    if -58<x< -41 and 240<y<269:return .887
    return z(x,y)-5.92

def trees(scene):
    from canopy_field import _sample,TRUNKS
    # Keep the web branch offsets in order, even when adding smaller trees.
    with _capture() as branches:
        for x,y,h,r,base in [(-78.93,275.2,6.44,2.57,6.78),(-44.48,275.44,7.35,3.05,6.82),
            (-78.83,255.54,4.78,2.29,6.92),(-79.32,265.77,5.14,2.26,6.92),(-70.47,259.28,4.67,2.38,6.92),
            (85.44,262.02,4.77,2.07,5.932),(94.16,273.1,4.55,1.77,5.932),(83.72,273.51,4.07,1.48,5.932)]:
            _sample(dict(x=x,y=y,z=base,h=h,r=r,source='Uris landscape' if x< -68 and y<270 else 'Walk'),rect(-160,350,161,356))
    old={(m['name'],m['material'],m['collision']):m for m in scene['meshes']}
    t=old[TRUNKS,'Bark',True]
    for k,m in branches.items():
        if k not in old:
            scene['meshes'].append(m)
            continue
        dst=old[k]
        offset=len(dst['vertices'])//3
        dst['vertices'].extend(m['vertices'])
        dst['indices'].extend(offset+i for i in m['indices'])
        if 'trees' in m:
            first=len(t['anchors'])
            for item in m['trees']:item['first']+=first
            t['trees'].extend(m['trees']);t['anchors'].extend(m['anchors'])
    assert sum(r['count'] for r in t['trees'])==len(t['anchors'])

def clip_deck(scene,parts):
    """Keep the paving below the outside edge of each wall only.

    The interior study plates remain at the corresponding story datum.
    Split intersections in XY and use the parent triangle plane to recover
    each generated vertex's precise Z, including along the side ramps.
    """
    import shapely as sh
    polys=[]
    for b in scene['buildings']:
        if b['style'] in ('below','terrace'):continue
        ring=b.get('level_polygons')
        outline=ring[b['levels'].index(b['entry'])] if ring else b['polygon']
        p=Polygon(outline).buffer(0)
        if p.bounds[3]<184 or p.bounds[0]>120 or p.bounds[2]<-120:continue
        polys.append(p.buffer(-.17,join_style=2))
    solid=union_all(polys)
    sh.prepare(solid)
    for key,m in list(parts.items()):
        tag,mat,collide=key
        if not (tag==GROUND or tag.endswith(' • Plaza') or tag=='Science • Pavement'):continue
        if mat not in ('Pavers','CutStone','Sand','Band'):continue
        v=np.reshape(m['vertices'],(-1,3))
        idx=np.reshape(m['indices'],(-1,3))
        t=v[idx]
        flat=sh.polygons(t[:,:,:2])
        inside=sh.contains(solid,flat)
        edge=sh.intersects(solid,flat)&~inside
        out=idx[~inside & ~edge]
        vs=[];fs=[]
        for face,clipped in zip(t[edge],sh.difference(flat[edge],solid)):
            if clipped.area<1.e-5:continue
            q=face[0];n=np.cross(face[1]-q,face[2]-q)
            if abs(n[2])<1.e-6:continue
            with _capture() as buf:
                group(tag);poly(mat,clipped,0,0,collide)
            if not buf:continue
            patch=buf[key]
            xy=np.reshape(patch['vertices'],(-1,3))
            xy[:,2]=q[2]-(xy[:,:2]-q[:2])@n[:2]/n[2]
            fs.extend(len(v)+len(vs)+np.array(patch['indices']))
            vs.extend(xy.tolist())
        if vs:
            v=np.vstack((v,vs)).round(3)
            out=np.vstack((out,np.reshape(fs,(-1,3))))
        if not len(out):del parts[key];continue
        x,y,w=v[out].transpose(1,0,2)
        out=out[np.linalg.norm(np.cross(y-x,w-x),axis=1)>1.e-9]
        ids,ind=np.unique(out,return_inverse=True)
        m.update(vertices=v[ids].ravel().tolist(),indices=ind.ravel().tolist())

def refine(scene):
    scene['materials'].update({m:list(bytes.fromhex(t)) for m,t in [
        ('Marteleur patina','41433d'),('Monument ochre','ad9769'),('Marteleur worn','56574b'),('Bronze','474944'),('Gilt','c79958'),('Engineering blue','24648a'),('Flag silk','a0dafa'),('Bottle green','1d493b'),
        ('Fir canvas','126553'),('Green canvas','157962'),('Lime enamel','a5c044'),
        ('Mango enamel','eb753b'),('Citrus enamel','e9b844')]})
    trim(scene)
    with _capture() as parts:
        paving()
        street()
        lower_courts()
        library(scene)
        grounds()
    clip_deck(scene,parts)
    scene['meshes'].extend(parts.values())
    trees(scene)
    for r in scene['spawns']:
        if r['name']==ET and not r['building']:
            r.update(x=49.8,y=272.2,z=5.78,yaw=17.9)

def publish(dist):
    file=Path(dist)/'terrace-height.js'
    file.write_text('// Survey-frame elevations in metres from engineering_plaza.py.\nconst [X,Y,H]='+json.dumps([X,Y,H],separators=(',',':'))+""";
export function terraceGrade(x,y){
 if(y<184||y>299.56||Math.abs(x)>116.28)return 0;
 let i=0,j=0;
 while(x>X[i+1]&&i+2<X.length)i++;
 while(y>Y[j+1]&&j+2<Y.length)j++;
 const a=(x-X[i])/(X[i+1]-X[i]),b=(y-Y[j])/(Y[j+1]-Y[j]);
 return (1-Math.max(a,b))*H[j][i]+Math.min(a,b)*H[j+1][i+1]+Math.max(0,a-b)*H[j][i+1]+Math.max(0,b-a)*H[j+1][i]-6;
}
""")

if __name__=='__main__':
    import sys
    publish(sys.argv[1])
