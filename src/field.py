"""Morningside outdoor reconstruction. See output/field/README.md for references.
Local East, up-campus, NAVD88 - 40.50. Traced ground control is independent of roof parallax.
"""
from math import sin,cos,tau,pi,hypot
from random import Random
from pathlib import Path
import json
import numpy as np
import shapely as sh
from shapely.geometry import Polygon,box as rect,Point,LineString
from geom import group,poly,quad,box,rod,cone,ball,emit
from gis import osm
from planting import chain
from landscape import bench
from stonework import _capture

OUT=Path('output/field')
GROUND='Ground • Terraces'
PARK='Garden • Front lawns'
MATS={'Campus slate':'76777a','Box-leaf':'536930','Box-shade':'35491b','Box-light':'758639',
      'Petal straw':'eabe60','Petal claret':'ad4435','Petal white':'fff1da','Plant soil':'534230',
      'Autumn sedge':'a0a84a','Dark steel':'252b2d','Field patina':'365b50'}
def remove(m,which):
    v=np.array(m['vertices']).reshape(-1,3)
    f=np.array(m['indices']).reshape(-1,3)
    f=f[~which(*v[f].mean(axis=1).T)]
    used,i=np.unique(f.flatten(),return_inverse=True)
    m['vertices']=v[used].reshape(-1).tolist()
    m['indices']=i.tolist()

def strip(scene):
    out=[]
    for m in scene['meshes']:
        name,mat=m['name'],m['material']
        if name in ('Ground • Low Plaza','Garden • Lanterns','Garden • Chains','Garden • Shrubs',PARK):continue
        if name=='Ground • Lawns and walks':
            # Keep east campus pedestrian routes and beds beyond Amsterdam.
            remove(m,lambda x,y,z:x<135)
        if name==GROUND:
            if mat in ('Bark','Oak','Flag'):continue
            if mat in ('Black','Metal','Ivory','Glow'):
                # Existing College Walk lanterns, flags and South Lawn furniture.
                remove(m,lambda x,y,z: ((abs(x)<115.8)&(y>-11.5)&(y<7.55)&(z<6))|
                  ((mat=='Metal')&(y<-23)&(y>-98)&(z<1.26)&(abs(x)<45.45))|
                  ((mat=='Metal')&(y<-17)&(y>-23)&(z<1.22)&(abs(abs(x)-44.65)<.65)))
            if not m['collision'] and mat in ('CutStone','Path','Sand','Mortar'):
                remove(m,lambda x,y,z:(y<9.9)&(y>-107)&(z<.055)&(abs(x)<123))
        if m['indices']:out.append(m)
    scene['meshes']=out

def paving():
    # Granite sills flank the dark carriageway. The south continuation
    # splits into two grey walks around Butler Lawn.
    group(GROUND)
    poly('Campus slate',rect(-122,-5.92,122,1.89),.042,0)
    for y in (-5.92,1.89):
        box('Granite',0,y,.043,244,.224,.042)
        for x in range(-117,118,3):
            box('Shade',x,y,.065,.014,.221,.005)
    for x in range(-114,115,12):
        for y in (-5.65,1.62):
            box('Dark steel',x,y,.047,.68,.245,.008)
            for i in range(13):box('Metal',x+(i-6)*.049,y,.054,.022,.235,.012)
    for y in (-14.54,9.2):box('Granite',0,y,.026,239,.224,.024)
    poly('Campus slate',rect(-4.71,-16.22,4.71,9.77),.048,0)
    for s in (-1,1):
        box('Sand',s*4.75,-10.95,.048,.18,10.48,.032)
        box('Sand',s*4.75,5.74,.048,.18,7.79,.032)
        box('Campus slate',s*6.22,-59.05,.036,4.05,74.2,.012)
        box('Granite',s*8.18,-59.33,.054,.18,74.73,.061)
        box('Granite',s*4.28,-57.7,.047,.14,61.74,.025)
        for y in (-102.8,-88.5,-23.2):
            box('Granite',s*24.87,y,.029,32,.196,.024)
        # Butler gate apron, and the two wide brick side alleys.
        for k in range(15):
            box('Band',s*6.22,-26.7-4.76*k,.043,3.76,.023,.008)
        for x in (45.1,50.29):
            box('Granite',s*x,-69.9,.026,.15,60,.028)
        for y in (-99,-81,-63,-45,-23,9):
            box('Band',s*47.67,y,.031,5.16,.16,.028)
    # Central ornamental pavement from the NYS ortho. The outer two
    # frames on either side turn in to skirt the fountain basins.
    group('Ground • Low Plaza')
    slab=rect(-53,20,53,40)
    poly('Sand',slab,2,0,True)
    for i in range(-2,3):
        for j in (-1,1):
            x,y=i*9.10,30+j*4.95
            for r in (4.24,2.28):
                band=rect(x-r,y-r-.21,x+r,y+r+.21)
                if abs(i)==2:
                    # Diagonal closures at both outside corners.
                    side=np.sign(i)
                    outside=Polygon([(x+side*(r-3.5),y-j*(r+.21)),
                                  (x+side*r,y-j*(r+.21)),(x+side*r,y-j*(r-3.29))])
                    band=band.difference(outside)
                poly('Path',band.difference(band.buffer(-.86,join_style=2)),2.012,0)
    for s in (-1,1):
        disc=Point(s*23,30.8).buffer(3.96,quad_segs=24)
        poly('Granite',disc.difference(disc.buffer(-.28)),2.023,0)
        for t in (-1,1):
            for x in (31.83,40.51):
                box('Pavers',s*x,30+5.1*t,2.012,.465,9.62,.015)
        box('Path',s*36.5,30.72,2.01,18.7,.54,.014)
    group(GROUND)
    # Square red brick bands visible between the curved gym and Schapiro.
    rings=Point(-32.74,254.64)
    for i in range(3):
        radius=2.8-i*.86
        poly('Sand',rings.buffer(radius).difference(rings.buffer(radius-.46)),6.036,0)
    for x in (-35.75,-29.6):
        box('Band',x,262.6,6.032,.43,33.6,.014)
    for y in (258.2,261.2,264.2,267.2,270.2,273.2,276.2):
        box('Sand',-32.52,y,6.03,10.08,.38,.013)
    for y in (257.4,259.85):
        box('Sand',-.1,y,6.033,58.6,.42,.014)
    for i in range(-9,10):
        box('Sand',3*i,258.64,6.031,.36,6.56,.014)
    for y in (174,177,180,183,186,189,192,195,198,201,204,207,210,213,216,219):
        box('Sand',36.93,y,6.029,4.4,.36,.014)

def seat(x,y,z,s):
    # Reverse-tapered cast stone pedestal, narrow base and projecting cap.
    for dx in (-1.03,1.03):
        xx=x+dx
        box('Band',xx,y,z+.065,.38,.615,.13)
        box('Shade',xx,y,z+.143,.33,.56,.037)
        box('CutStone',xx,y,z+.267,.305,.487,.217)
        box('Sand',xx,y,z+.363,.414,.589,.081)
    box('Band',x,y,z+.409,2.92,.672,.069)
    box('Columbia_IndianaLimestone',x,y,z+.469,3.04,.714,.101,collision=True)
    box('Sand',x,y,z+.526,3.054,.724,.025)
    box('Shade',x,y,z+.547,3.023,.709,.02)
    box('CutStone',x,y,z+.561,3.016,.699,.023)

def post(x,y,z,h=4.78):
    for z0,a,b,l in ((0,.237,.226,.095),(.095,.192,.164,.32),(.415,.166,.122,.12),
           (.535,.121,.103,.44),(.975,.151,.15,.047),(1.022,.114,.08,.081),
           (1.103,.081,.052,h-1.564),(h-.461,.083,.11,.155),(h-.306,.103,.178,.12),
           (h-.186,.15,.225,.159),(h-.027,.228,.227,.047)):
        cone('Dark steel',x,y,z+z0,a,b,l,10)
    ball('Glow',x,y,z+h+.203,.204,.204,.303,10)
    for off,r in ((.036,.163),(.33,.217),(.375,.195)):
        cone('Black',x,y,z+h+off,r,r,.022,12)
    cone('Metal',x,y,z+h+.474,.078,.009,.106,10)

def sprigs(x,y,z,r,ht,rng,flowers=False,n=8):
    # Open clusters, with individual folded sprays and scapes.
    for i in range(n):
        a=rng.random()*tau
        c,s=cos(a),sin(a)
        d=rng.random()**.6*r
        cx=x+d*c;cy=y+d*s
        w=rng.uniform(.055,.134)
        h=z+ht*rng.uniform(.53,1.12)
        m=rng.choice(('Box-leaf','Box-light','Autumn sedge','Box-shade'))
        emit(m,[(cx-w*s,cy+w*c,h-.053),(cx+.069*c,cy+.069*s,h+.041),
                (cx+w*s,cy-w*c,h-.061),(cx-.09*c,cy-.09*s,h-.143*d)],(0,1,3,1,2,3))
        if flowers and i%3==0:
            q=rng.choice(('Petal straw','Petal claret','Petal white','Petal claret'))
            emit(q,[(cx-.059,cy,h+.054),(cx,cy-.058,h+.066),(cx+.06,cy,h+.055),
                    (cx,cy+.058,h+.078),(cx,cy,h+.034)],(0,1,4,1,2,4,2,3,4,3,0,4))


def hedge(x,y,l,w,h,z,rng,sideways=False):
    # Dark basal mass, lighter irregular upper growth. Keep a narrow
    # clipping edge to distinguish the privet from the open turf.
    d=(l,w) if sideways else (w,l)
    box('Hedge',x,y,z+h*.39,d[0],d[1],h*.78)
    box('Box-leaf',x,y,z+h*.852,d[0]-.083,d[1]-.083,h*.18)
    for i in range(round(l/.34)):
        s=(i+.5)/round(l/.34)-.5
        u=s*l;v=rng.uniform(-.04,.04)
        a=x+(u if sideways else v);b=y+(v if sideways else u)
        sprigs(a,b,z+h*.79,.419*w,h*.251,rng,False,9)
        # Leaf groups along both faces, including the shadowed underside.
        for f in [-1,1]:
            o=f*w*.479
            sprigs(x+(u if sideways else o),y+(o if sideways else u),z+rng.uniform(.01,.3)*h,.138,.6*h,rng,False,5)

def gardens(scene):
    rng=Random(1978)
    holes=sh.union_all([Polygon(b['polygon']).buffer(.14) for b in scene['buildings'] if b['style']!='below'])
    beds=[]
    def lawn(key,geom,z=0.0,mat='Grass',edge=.143,top=.106):
        geom=geom.difference(holes).simplify(.045)
        if geom.is_empty or geom.area<.6:return
        group(PARK if z==0 else 'Ground • Lawns and walks')
        rim=geom.buffer(edge,join_style=2,mitre_limit=1.8)
        poly('Granite',rim,z+.016,top-.026)
        poly(mat,geom,z+.061,top-.061)
        beds.append((str(key),z,geom))
    # Keep surveyed irregular perimeters. Derive height from the actual
    # supporting deck, including the two raised wings either side of the stairs.
    for key,t,pts in osm():
        if len(pts)<3 or not(t.get('landuse') in ('grass','recreation_ground','flowerbed') or t.get('leisure')=='garden'):continue
        p=Polygon(pts).buffer(0)
        x,y=p.centroid.coords[0]
        if abs(x)>120 or not -160<y<301:continue
        if -23<y<10 or key in ('49432328','822922840'):continue
        if 10<y<54 and abs(x)<53:
            if y>40:
                p=p.intersection(rect(-51.5,40.87,51.5,53.7))
                p=p.difference(rect(-21.32,39,21.32,54))
                z=6
            else:
                p=p.intersection(rect(-51.4,20.4,51.4,39.36))
                p=p.difference(rect(-53,28.5,53,32.75))
                for s in [-1,1]:p=p.difference(Point(s*23,30.8).buffer(4.16))
                z=2
        else:z=6 if y>10 else 0
        lawn(key,p,z,'Grass' if p.area>330 else 'Grass2')
    from north import plantings
    plantings(lawn)
    from math_north import lawns
    lawns(lawn)
    # Van Amringe, the small quad between Hamilton Lawn and John Jay.
    # Step above the brick path is visible in both the ground-class
    # returns and the north side of the Hartley courtyard photograph.
    lawn('Hartley court',rect(80.74,-81.17,92.91,-51.17).buffer(.13),0,'Grass2',.143,.154)
    lawn('Van Amringe',rect(50.68,-105.76,74.54,-90.69).buffer(.39),0)
    lawn('East of Butler',rect(58.40,-122.60,72.70,-112.50).buffer(.10),0,'Grass2')
    lawn('Wallach',rect(82.32,-125.79,95.24,-109.86).buffer(.34),0,'Grass2')
    lawn('John Jay',rect(80.51,-106.75,94.69,-94.07),0,'Grass2')
    # South Field, static brass chains and the central lawn.
    lawn('Butler Lawn',rect(-4.1,-87.92,4.09,-27.33),0,'Grass3',.092,.091)
    for s in [-1,1]:
        for j,(x1,x2) in enumerate(((5.05,41.93),(48.35,115.3))):
            for sy,(lo,hi) in enumerate(((-12.54,-6.28),(2.23,7.97))):
                p=rect(s*x1,lo,s*x2,hi)
                if j:
                    # Setbacks in the perimeter for the new stone seats.
                    for dx in [57.8,69.8,81.8,93.8,105.85]:
                        cut=rect(s*dx-1.86,hi-1.3 if sy else lo-.4,s*dx+1.86,hi+.4 if sy else lo+1.3)
                        p=p.difference(cut)
                lawn(f'Walk {s} {j} {sy}',p,0,'Grass' if j else 'Grass3',.152,.171 if j else .111)
        # A line of trimmed shrubs runs alongside the grey walks. Keep
        # openings at each end by the Sundial and Butler entrance.
        group('Garden • Clipped hedges')
        for y0,y1 in ((-89.4,-64.0),(-61.6,-25.82)):
            hedge(s*8.91,(y0+y1)/2,y1-y0,1.01,.918,.096,rng)
        hedge(s*23.94,-25.61,29,.88,.696,.11,rng,True)
        hedge(s*27.5,-98.43,30.7,1.12,.85,.108,rng,True)
        for y in (-80.2,-54.78,-30.24):
            group(GROUND);post(s*9.58,y,.1,4.06)
        for j in range(6):
            group('Garden • South seating')
            bench(s*44.53,-93+12.32*j,.067,pi/2*s)
        for j in range(4):
            bench(s*(13.5+j*7.25),-24.81,.054,pi)
        group('Garden • Chains')
        for y in (-6.19,2.13):
            chain((s*5.23,y,.035),(s*41.78,y))
            chain((s*48.55,y,.052),(s*115.39,y))
        for x in (-4.97,4.97):
            if s<0:chain((x,-12.48,.045),(x,-6.32))
            else:chain((x,2.21,.044),(x,7.77))
        group('Garden • South beds')
        lawn('Sundial '+str(s),rect(s*22.57,-21.83,s*41.55,-19.26),0,'Grass2')
        for i in range(46):
            sprigs(s*(22.83+i*.405),-20.98,.123,.37,.41,rng,True,14)
        for sy,(lo,hi) in enumerate(((-12.54,-6.28),(2.23,7.97))):
            # The campus magazine photo looks toward Broadway. Shrubs,
            # stone bench bays and a planted strip line the outer sidewalk.
            ss=sy*2-1
            group(GROUND)
            for dx in (52,64,76,88,100,108):
                x,y=s*dx,(hi-.994 if sy else lo+.994)
                post(x,y,.088,4.22)
                group('Garden • College Walk')
                cone('Plant soil',x,y,.164,.94,.94,.03,16)
                for i in range(7):
                    a=i*tau/7
                    px=x+.524*cos(a);py=y+.524*sin(a)
                    ball('Box-shade',px,py,.381,.401,.367,.275,6)
                    sprigs(px,py,.44,.405,.285,rng,False,12)
                group(GROUND)
            for dx in [57.8,69.8,81.8,93.8,105.85]:
                x,y=s*dx,(hi-.574 if sy else lo+.574)
                seat(x,y,.034,ss)
                for k in (-1,1):
                    x1=x+2.25*k
                    box('Dark steel',x1,y,.354,.104,.123,.43)
                    box('Black',x1,y,.585,.123,.143,.05)
                    for yy in (.31,.44):box('Grey',x1,y+ss*.07,yy,.078,.02,.076)
            group('Garden • College Walk')
            for i in range(148):
                dx=49.69+i*.438;x=s*dx;y=(hi-.75 if sy else lo+.75)
                if min(abs(dx-j) for j in (57.8,69.8,81.8,93.8,105.85))<2.07:continue
                if min(abs(dx-j) for j in (52,64,76,88,100,108))<1.04:continue
                cone('Box-shade',x,y,.169,.299,.237,.241,7)
                sprigs(x,y,.34,.359,rng.uniform(.11,.28),rng,True,12)
        group('Garden • Terrace shrubs')
        for i in range(31):
            for x,y,z in ((s*(23.9+.482*i),41.61,6.1),(s*17.51,60.17+i*.428,6.1),
                    (s*(24.68+.456*i),22.78,2.11)):
                if abs(y-22.78)<.1 and abs(abs(x)-32)<.92:continue
                ball('Box-shade',x,y,z+.28,.514,.513,.385,6)
                sprigs(x,y,z+.32,.504,.392,rng,False,9)
    # Keep the path intersection clear around Alma and the sundial.
    union=sh.union_all([p for _,_,p in beds])
    # Paver cutouts for freestanding trunks, including the large plane
    # in Math's cross path and trees in the Van Amringe courtyard.
    group('Garden • Tree wells')
    for t in next(m['trees'] for m in scene['meshes'] if 'trees' in m):
        x,y,z=t['x'],t['y'],t['z']
        if abs(x)>118.9 or not -157<y<301:continue
        if union.contains(Point(x,y)) or hypot(x+79.309,y-142.825)<.5:continue
        r=min(.91,max(.54,t['radius']*.139))
        pit=Point(x,y).buffer(r,quad_segs=6)
        poly('Granite',pit.buffer(.086,quad_segs=2).difference(pit),z+.032,.029)
        poly('Plant soil',pit,z+.062,0)
        for i in range(13):
            a=i*tau/13
            sprigs(x+r*.74*cos(a),y+r*.74*sin(a),z+.07,.18,.144,rng,False,4)
    group('Garden • Low plantings')
    # Lower evergreen plantings flank the portico below the tall overstory.
    for s in (-1,1):
        for dx,dy,h,r in ((16.97,63.53,3.4,1.14),(18.15,68.45,5.21,1.86),(20.38,72,4.38,1.59),
                          (19.39,64.35,2.68,1.01),(17.64,72,2.65,.94)):
            x=s*dx;z=6.11
            cone('Bark',x,dy,z,.108,.079,1.63,7)
            for i in range(8):
                t=i/8
                rad=r*(1.-t**1.66)*(.91+.12*rng.random())
                u=x+.137*sin(i);v=dy+.112*cos(i)
                cone('Box-shade',u,v,z+h*(.058+.109*i),rad*.916,rad*.513,h*.215,10)
                for j in range(10):
                    a=(j+i*.56)*tau/10
                    xx=u+rad*.73*cos(a);yy=v+rad*.73*sin(a)
                    q=z+(.112*i+rng.uniform(.076,.177))*h
                    size=rad*rng.uniform(.27,.41)
                    cone('Hedge' if (i+j)%3 else 'Box-shade',xx,yy,q,size,size*.31,.22*h,6)
                    sprigs(xx,yy,q+.145*h,size,.098*h,rng,False,7)
    OUT.mkdir(exist_ok=True,parents=True)
    geo={'type':'FeatureCollection','coordinates':'Local metres, campus +Y','features':[
        {'type':'Feature','geometry':sh.geometry.mapping(p),'properties':{'name':key,'level':z}}
        for key,z,p in beds]}
    (OUT/'beds.json').write_text(json.dumps(geo))
    print('Turf patches',len(beds),'area',round(union.area,1),'overlap',round(sum(p.area for _,_,p in beds)-union.area,3))

def refine(scene):
    strip(scene)
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in MATS.items()})
    with _capture() as parts:
        paving()
        gardens(scene)
    scene['meshes'].extend(parts.values())
    return scene
