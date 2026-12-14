"""Earl Hall's Broadway stair garden, opposite the Barnard main gate.

OSM 2340960668 / 225299200 / 387468085. In the 2017 returns the stair
runs x=-115.5..-103.6 with a pause near -109.4 and 4.84 m at the top.
The street and header match the adjoining *game* surfaces, whose upper
terrace is higher than those returns. The 25 risers absorb the difference.
The scrolls, newels, bronze handrails, clipped hedges and upper doors
are close-view interpretations of NPR's Broadway photo, 30 April 2024.
"""
from itertools import pairwise
from math import pi, cos, sin, tau
from random import Random

import numpy as np
from axis import split
from broadway_gate import DARK, IRON, ROSE, PINK, scroll
from field import sprigs
from geom import group, box, ball, cone, rod, quad, tri
from landmarks import Frame, _text
from landform import sample
from north import z as upper
from stonework import _capture, _weld

CENTER=102.56
SOUTH,NORTH=85.35,120.07
GATE=-117.01
START,PAUSE,RESUME,END=-115.48,-110.02,-108.54,-103.50
LOW,HIGH=1.24,upper(END,CENTER)
RISE=(HIGH-LOW)/25
MAT='Gate • Earl Hall'
BRASS='Earl rail Bronze'


def _cut(mesh, left, right, south, north):
    """Remove a rectangular notch through both skins of the generic podium.

    Several faces span almost the full avenue, so centroid rejection would
    either miss the obstruction or destroy the next block. Preserve winding
    and interpolate the existing elevations on all four boundaries.
    """
    v=np.asarray(mesh['vertices'],float).reshape(-1,3)
    f=np.asarray(mesh['indices'],int).reshape(-1,3)
    p=v[f]
    lo=p.min(axis=1)
    hi=p.max(axis=1)
    use=(hi[:,0]>left)&(lo[:,0]<right)&(hi[:,1]>south)&(lo[:,1]<north)
    if not use.any():
        return
    add=[]
    for face in p[use]:
        part=face.tolist()
        for dim,limit,side in [(0,left,0),(0,right,1),(1,south,0),(1,north,1)]:
            pair=split(part,dim,limit)
            ring,part=pair[side],pair[1-side]
            add.extend((ring[0],ring[j-1],ring[j]) for j in range(2,len(ring)))
            if len(part)<3:
                break
    if add:
        more=np.asarray(add).round(3)
        a,b,c=more.transpose(1,0,2)
        more=more[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-8]
        f=np.vstack((f[~use],len(v)+np.arange(more.size//3).reshape(-1,3)))
        v=np.vstack((v,more.reshape(-1,3)))
    else:
        f=f[~use]
    ids,idx=np.unique(f.ravel(),return_inverse=True)
    mesh.update(vertices=v[ids].ravel().tolist(),indices=idx.ravel().tolist())


def _flights():
    group(MAT)
    # Straight double flight of warm, pecked granite with a single landing.
    for start,count,base in [(START,13,LOW),(RESUME,12,LOW+13*RISE)]:
        for j in range(count):
            x=start+j*.42
            h=base+(j+1)*RISE
            box('CutStone',x+.21,CENTER,h-.135,.42,2.96,.27,collision=True)
            box('Shade',x-.002,CENTER,h-.041,.012,2.95,.017)
            box('Ivory',x-.011,CENTER,h-.014,.03,2.97,.028)
            box('Band',x+.225,CENTER+(-1)**j*.383,h+.001,.365,.012,.002)
    box('CutStone',(PAUSE+RESUME)/2,CENTER,LOW+13*RISE-.125,RESUME-PAUSE,
        2.96,.25,collision=True)
    for side in (-1,1):
        y=CENTER+side*1.61
        for i,((a,h),(b,k)) in enumerate(pairwise([
                (GATE,LOW),(START,LOW),(PAUSE,LOW+RISE*13),
                (RESUME,LOW+RISE*13),(END,HIGH)])):
            for s in (-1,1):
                u=y+.151*s
                face=[(a,u,h-1.04),(b,u,k-1.04),(b,u,k+.248),(a,u,h+.248)]
                quad(ROSE,*(face if s<0 else face[::-1]),True)
            quad('CutStone',(a,y-.151,h+.248),(b,y-.151,k+.248),
                 (b,y+.151,k+.248),(a,y+.151,h+.248),True)
            if i==0:
                continue
            n=3 if i!=2 else 1
            for j in range(n+1):
                if j==n and i!=3:continue
                x=a+(b-a)*j/n
                z=h+(k-h)*j/n
                box(BRASS,x,y,z+.615,.05,.043,.76,collision=True)
                box(BRASS,x,y,z+.275,.101,.098,.066)
                box('Gate Gilt',x,y,z+.308,.067,.069,.03)
            rod(BRASS,(a,y,h+.99),(b,y,k+.99),.037,8,True)
            rod('Gate Gilt',(a,y,h+1.017),(b,y,k+1.017),.011,6)
        # Where the stair meets the sloping upper walk, cover the riser edge.
        top=upper(END,y)
        box(ROSE,END-.043,y,(top+HIGH)/2-.11,.087,.304,abs(top-HIGH)+.53)


def _leaf(side):
    # Open into the entrance court. Two levels of punched loops below
    # the long bars, wider iron straps, square boss and turned bronze knob.
    f=Frame(GATE,CENTER+side*1.354,1.224,side*.054)
    w=1.30
    for u in (.028,w-.034):
        f.b(DARK,u,0,1.414,.061,.076,2.71,True)
    for h in (.084,.207,.84,.966,2.47,2.61):
        f.b(IRON,w*.5,0,h,w,.058,.042,True)
    for j in range(8):
        u=(j+.5)*w/8
        f.b(DARK,u,0,1.49,.03,.04,2.59,True)
        x,y,z=f.p(u,0,2.73)
        cone(IRON,x,y,z,.047,.003,.147,5)
        for h in (.148,.906,2.54):
            ring=[f.p(u+.061*cos(a),0,h+.051*sin(a)) for a in np.linspace(0,tau,9)]
            for a,b in pairwise(ring):rod(IRON,a,b,.012,4)
        for s in (-1,1):
            rod(IRON,f.p(u,0,.595),f.p(u+s*.066,0,.51),.014,4)
            rod(IRON,f.p(u+s*.066,0,.51),f.p(u+s*.032,0,.48),.014,4)
            rod(IRON,f.p(u,0,1.094),f.p(u+s*.052,0,1.001),.017,4)
        if j<7:f.b(DARK,u+w/16,0,.416,.018,.022,.462)
    f.b(IRON,w-.098,0,1.6,.186,.09,.258)
    ball(BRASS,*f.p(w-.103,side*.076,1.60),.049,.055,.049,9)
    for z in (1.387,1.81):
        scroll(f,w-.114,side*.024,z,-1,.072)


def _rail(side,edge):
    y0=CENTER+1.379*side
    count=6
    bay=(edge-y0)/count
    for i in range(count+1):
        y=y0+i*bay
        z=1.214+.004*(y-CENTER)
        width=.163 if i==0 else .119
        box(DARK,GATE,y,z+1.358,width,width,2.744,collision=True)
        for h,d in ((.18,1.2),(.34,1.27),(2.454,1.14),(2.69,1.31)):
            box(IRON,GATE,y,z+h,width*d,width*d,.069)
        ball(IRON,GATE,y,z+2.801,.086,.086,.123,7)
        if i==count:break
        center=y+bay/2
        w=abs(bay)
        box('Granite',GATE,center,z+.07,.441,w,.397,collision=True)
        box('CutStone',GATE,center,z+.29,.493,w,.088)
        for h in (.374,.881,2.205,2.399):
            box(IRON,GATE,center,z+h,.067,w,.052,collision=True)
        n=round(w/.163)
        for j in range(n):
            u=y+bay*(j+.5)/n
            box(DARK,GATE,u,z+1.411,.042,.033,2.23)
            cone(IRON,GATE,u,z+2.45,.053,.005,.195,5)
        if i==0:
            frame=Frame(GATE,y+side*.327,z,-pi/2)
            for s in (-1,1):
                for h in (.711,2.118):
                    scroll(frame,s*.117,-.039,h,s,.136)
    _leaf(side)


def _letters():
    sign=Frame(GATE-.09,CENTER+1.723,1.224,-pi/2)
    sign.b(DARK,0,0,1.529,.583,.04,.298)
    _text(sign,'COLUMBIA UNIVERSITY',0,-.023,1.604,.496,.03,'Ivory',3)
    _text(sign,'EARL HALL GATE',0,-.023,1.475,.491,.055,'Ivory',5)
    # Glazed wood doors reached across the upper footpath. Exterior only.
    f=Frame(-100.057,CENTER,upper(-100.2,CENTER),-pi/2)
    f.b('Limestone',0,-.014,2.18,4.965,.494,4.66,True)
    for row in range(1,10):
        h=row*.446
        f.b('Band',0,-.266,h,4.962,.014,.013)
        for side in (-1,1):
            f.b('Band',side*(1.935+.222*(row%2)),-.266,h-.223,.013,.014,.442)
    for u in (-2.284,2.284):
        f.b('Ivory',u,-.268,.187,.389,.064,.404)
        f.b('Ivory',u,-.268,4.264,.389,.064,.371)
    for s in (-1,1):
        f.b('Band',s*1.459,-.321,1.723,.585,.323,3.683)
        f.b('Ivory',s*1.459,-.407,1.709,.464,.211,3.553)
        f.b('CutStone',s*1.459,-.41,.21,.612,.236,.52)
        f.b(BRASS,s*.563,-.311,1.21,1.121,.106,2.435)
        f.b('Glass2',s*.563,-.375,1.352,.891,.061,1.871)
        f.b('Pylon relief',s*.563,-.375,.191,.932,.044,.319)
        f.b(BRASS,s*.563,-.41,1.687,.019,.02,1.206)
        f.b(IRON,s*.563,-.416,1.017,.9,.055,.065)
        f.b('Gate Gilt',s*.118,-.44,1.18,.036,.072,.498)
    f.b('Glass1',0,-.343,2.888,2.248,.055,.835)
    for i in range(-2,3):f.b(IRON,i*.379,-.39,2.88,.025,.051,.836)
    for h,w,d,t,m in ((3.43,3.62,.255,.137,'Shade'),(3.634,3.89,.4,.312,'Band'),
                       (3.872,4.04,.52,.18,'Ivory')):
        f.b(m,0,-.339,h,w,d,t)
    _text(f,'EARL HALL',0,-.546,3.634,1.87,.177,IRON,10)


def _slope(x,y):
    # The lawn shoulders meet each cheek just below the stone coping. Blend
    # to the terrace's crossfall beyond the boxwood, leaving a level landing.
    z=np.interp(x,(GATE,START,PAUSE,RESUME,END),
                (1.22,LOW,LOW+RISE*13,LOW+RISE*13,HIGH))
    a=(x-GATE)/(END-GATE)
    b=min(1,max(0,(abs(y-CENTER)-2)/4))
    return z+.127+.13*sin(pi*a)+a*b*(upper(END,y)-HIGH)


def _grounds():
    group(MAT)
    terrain=np.load('output/relief/grade.npy')
    yy=sorted({SOUTH,NORTH,CENTER-1.46,CENTER+1.46,*range(86,121,2)})
    def apron(x,y):
        if x==-120:
            return float(sample(terrain,x,y))
        return 1.206+.004*(y-CENTER)
    for a,b in pairwise(yy):
        for x0,x1 in ((-120,GATE-.36),(GATE-.36,GATE)):
            quad('Pavers' if x0==-120 else 'CutStone',
                 (x0,a,apron(x0,a)),(x1,a,apron(x1,a)),
                 (x1,b,apron(x1,b)),(x0,b,apron(x0,b)),True)
    quad('CutStone',(GATE,CENTER-1.46,apron(GATE,CENTER-1.46)),
         (START,CENTER-1.46,LOW),(START,CENTER+1.46,LOW),
         (GATE,CENTER+1.46,apron(GATE,CENTER+1.46)),True)
    rng=Random(1171920)
    for side,edge in ((1,NORTH),(-1,SOUTH)):
        _rail(side,edge)
        # Returns close the cut ends of both the retaining wall and upper deck.
        y=edge-side*.065
        box('Limestone',-112.42,y,3.28,18.11,.14,5.49,collision=True)
        for z,w,h,m in ((1.32,.241,.54,'Granite'),(1.67,.275,.142,'Band'),
                        (5.65,.227,.28,'Band'),(5.913,.307,.261,'CutStone')):
            box(m,-112.414,y,z,18.14,w,h)
        for j in range(8):
            z=1.766+.461*j
            box('Band',-112.42,y,z,18.11,.156,.021)
            for i in range(11):
                box('Band',-120.93+i*1.623+.71*(j%2),y,z+.23,.02,.156,.455)
        # A slight splay in the lawn edge where the steps reach the fence.
        xs=[GATE,START,-114,-112,PAUSE,RESUME,-107,-105,END]
        ys=sorted([edge,*[CENTER+side*j for j in (1.76,2.87,4.25,6,9,12,15)]])
        for a,b in pairwise(xs):
            for c,d in pairwise(ys):
                soil=min(abs(c-CENTER),abs(d-CENTER))<2.87
                quad('Plant soil' if soil else 'Grass',
                     *((x,u,_slope(x,u)) for x,u in ((a,c),(b,c),(b,d),(a,d))),True)
        for a,b in pairwise(ys):
            face=[(END,a,_slope(END,a)),(END,b,_slope(END,b)),
                  (END,b,upper(END,b)-.35),(END,a,upper(END,a)-.35)]
            quad('Granite',*face)
        # Irregular clipped shrubs, a border of small purple flowers and a
        # darker return hedge against the high end of the turf.
        for i in range(65):
            x=GATE+.31+i*.20
            u=CENTER+side*(2.365+rng.uniform(-.086,.086))
            z=_slope(x,u)
            depth=rng.uniform(.42,.59)
            ball('Hedge',x,u,z+.242,.39,depth,.423,7)
            ball(rng.choice(('Box-leaf','Yew light','Grass')),x,u,z+.531,
                 .33,depth*.87,rng.uniform(.17,.295),7)
            sprigs(x,u,z+.51,.465,.29,rng,n=12)
            v=CENTER+side*1.862
            sprigs(x,v,z+.072,.127,.247,rng,n=6)
            for _ in range(3):
                a=x+rng.uniform(-.113,.113)
                b=v+side*rng.uniform(-.07,.09)
                h=z+rng.uniform(.177,.323)
                tri(rng.choice(('Plum blossom','Petunia')),(a-.038,b,h),
                    (a+.039,b,h+.032),(a,b-side*.062,h+.078))
        # Foreshortening makes the upper cross hedge read as a thin line.
        # Give its top varied light catchers rather than a single dark band.
        for j in range(34):
            x=END-.67
            y=CENTER+side*(3.2+j*.402)
            z=_slope(x,y)
            ball('Hedge',x,y,z+.256,.635,.427,.55,8)
            sprigs(x,y,z+.54,.425,.31,rng,n=16)
            sprigs(x-.37,y,z+.33,.29,.388,rng,n=9)
        for j in range(120):
            x=rng.uniform(GATE+.55,END-1.15)
            y=CENTER+side*rng.uniform(3.25,abs(edge-CENTER)-.61)
            sprigs(x,y,_slope(x,y),.256,.112,rng,n=4)


def refine(scene):
    scene['materials'][BRASS]=[135,114,74]
    for mesh in scene['meshes']:
        name=mesh['name']
        if name=='Earl Hall • Facade' and not mesh['collision']:
            # The old automatic first-storey windows were centred across
            # the west portal. Remove both arches, keeping continuous bands.
            v=np.asarray(mesh['vertices']).reshape(-1,3)
            f=np.asarray(mesh['indices']).reshape(-1,3)
            x,y,z=v[f].transpose(2,0,1)
            legacy=((x<-99.68)&(abs(y-CENTER)<3.09)&(z>6.98)&(z<11.14)).all(1)
            if legacy.any():
                ids,idx=np.unique(f[~legacy].ravel(),return_inverse=True)
                mesh.update(vertices=v[ids].ravel().tolist(),indices=idx.ravel().tolist())
        if name=='Ground • Terraces' and mesh['material'] in ('Pavers','Granite'):
            _cut(mesh,-122.,END,SOUTH,NORTH)
        if name=='City • Broadway and Amsterdam':
            # Keep the street lamps, and remove the projecting planters out
            # to their street face as well as the brick storefronts.
            _cut(mesh,-123.3,-120.2,SOUTH,NORTH)
    with _capture() as parts:
        _grounds()
        _flights()
        _letters()
    for m in parts.values():
        _weld(m,sharp=True)
    scene['meshes'].extend(parts.values())
    return scene
