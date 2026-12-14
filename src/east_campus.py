"""East Campus high-rise, townhouse range and Heyman. Historical levels
kept for the native cutaways. Measured exterior offsets are independent of
the approximate interior plate sequence.
"""
import numpy as np
from itertools import pairwise
from math import pi,cos,sin,hypot,ceil
from random import Random
from shapely import Polygon,box as rect
from geom import group,quad,poly,box,cone,rod
from landmarks import Frame, _text, LIGHT, DARK, ASH
from mudd_court import wall, windows, segment, sliding, ring
from stonework import _capture
from east_courts import balustrade
EC='East Campus'
HC='Heyman Center'
UMBER='East umber'
CREAM='East cream'
TILE='East russet'
METAL=STEEL='Dark steel'
Z=[-3.41,.13,3.14,6.11,9.03,11.98,14.96,17.92]+np.linspace(20.547,62.57,17).round(3).tolist()
TOWER=rect(267.21,79.97,280.62,149.14)
COURT=Polygon([(247.42,82.46),(267.21,82.46),(267.21,79.97),(280.62,79.97),(280.62,149.14),(268,149.14),(268,139),(247.42,139)])
HALL=rect(247.40,139.04,267.21,153.55)
HOUSING=rect(232.73,87.91,247.41,146.17)
def walls(p):
    for a,b in pairwise(list(p.exterior.coords)):
        yield segment(a,b)
def strip(x1,y1,x2,y2,z,h,d,mat):
    f,w=segment((x1,y1),(x2,y2))
    f.b(mat,0,0,z+h/2,w,d,h)
def cap(p,z,h=.51):
    poly('Roof',p,z-.17,.17,True)
    for f,w in walls(p):
        f.b(UMBER,0,0,z+h*.5,w,.197,h)
        f.b('Grey',0,0,z+h,w+.062,.242,.054)
def bulk(a,b,c,d,z,high):
    box('Grey',(a+c)/2,(b+d)/2,(z+high)/2,c-a,d-b,high-z,collision=True)
    box('Roof',(a+c)/2,(b+d)/2,high,c-a+.126,d-b+.126,.067)
    for u in np.arange(a+.42,c-.12,1.48):
        for j in range(8):box(STEEL,u,b-.04,high-.5-j*.129,1.12,.11,.061)
def tower(rng):
    for f,w in walls(TOWER):
        wall(f,w,-3.59,62.55,UMBER)
        long=w>30
        n=11 if long else 2
        spacing=(w-(2.06 if long else 1.59))/n
        for i,(a,b) in enumerate(pairwise(Z[1:])):
            if i in [0,1,5,6,20,22]:
                f.b('BrickClaret',0,-.19,a+.12,w,.085,.151)
            # Alternating paired and triplet bays on the split-level flats.
            for j in range(n):
                x=(j+.5-n*.5)*spacing
                if (j in (4,5) and i<3) or (not long and i in [1,2,4,19] and j==0):continue
                pair=(j%3==1) if long else True
                count=2 if pair or i%2 else 1
                for k in range(count):
                    u=x+(-1.24 if k==0 else 1.27)
                    # The west gallery bays terminate at four masonry stair towers.
                    if i in (3,4,5) and long:
                        px,py,_=f.p(u,0.,0.)
                        if px<268 and min(abs(py-v) for v in (94.,105.72,117.24,128.91))<2.64:continue
                    width=1.746 if pair else 2.101
                    windows(f,u,a+.883,b-.497,width,rng,STEEL,True,False)
                    if (i+j*2)%5==0:
                        f.b(ASH,u,-.189,a+.65,width,.048,.32)
                        for m in range(4):f.b('Grey',u,-.22,a+.53+.07*m,width-.164,.052,.022)
            if i in (0,3,7,15) and long:
                f.b(CREAM,0,-.183,a+.266,w,.04,.075)
    cap(TOWER,62.57,1.28)
    bulk(272.3,84.3,276.92,92.91,62.58,68.86)
    bulk(272.2,122.94,276.6,133.76,62.58,68.43)
    bulk(268.2,130.68,271.89,135.12,62.58,65.15)
    bulk(276.96,82.87,280.03,88.94,62.58,65.75)
    for j in range(5):
        x=270.7+1.61*j
        for i in range(8):box('Grey',x,97.35+2.75*i,62.588,1.46,2.64,.045)
    for u,v in [(269,147),(279,145),(278,86)]:
        cone('Steel',u,v,62.61,.076,.031,4.6,7)
def wing(rng):
    # Buff tiled, four-row west range. Alternating square cutouts and
    # red-brown spandrel fields follow the plaza photograph.
    for side,x in [(-1,232.77),(1,247.36)]:
        f=Frame(x,117.02,0,side*pi/2)
        wall(f,58.24,8.013,21.68 if side<0 else 22.98,CREAM)
        f.b('Stony rose',0,-.186,8.61,58.22,.083,1.135)
        for h in [9.193,10.317,21.232]:
            f.b(UMBER,0,-.184,h,58.22,.063,.186)
        for j in range(9):
            a=(j-4)*6.311
            for i in range(4):
                z=11.211+2.746*i
                for u in [a-1.051,a+1.051]:
                    if side>0:
                        py=f.p(u,0,0)[1]
                        if py>138.18 or (z<17.95 and min(abs(py-b) for b in (94.,105.72,117.24,128.91))<2.35):continue
                    windows(f,u,z,z+1.283,1.264,rng,STEEL,True,False)
                    f.b(UMBER,u,-.184,z-.118,1.436,.045,.191)
            if j!=8:f.b(TILE,a+3.155,-.175,14.604,2.51,.034,4.932)
    # South end floats above the lower stairs. Keep the reveal over the
    # entrance deep enough for the stair and turnback ramp.
    f=Frame(240.07,79.91,0)
    wall(f,14.73,10.88,22.91,TILE)
    for i in range(4):
        for j in range(-2,3):
            z=11.35+i*2.86
            windows(f,j*2.69,z,z+1.38,1.50,rng,STEEL,True,False)
    f=Frame(240.08,146.18,0,pi)
    wall(f,14.78,8.06,22.99,CREAM)
    for i in range(4):
        for j in range(-2,3):windows(f,j*2.64,10.92+2.91*i,12.22+2.91*i,1.54,rng,STEEL,True,False)
    for x,angle in [(232.77,-pi/2),(247.36,pi/2)]:
        f=Frame(x,83.91,0,angle)
        wall(f,8.01,10.86 if angle>0 else 17.18,22.98,CREAM)
        for i in range(2 if angle<0 else 1):
            for j in [-2.,0,2.]:
                a=20.14-2.75*i
                windows(f,j,a,a+1.31,1.31,rng,STEEL,True,False)
    box('Band',240.09,83.9,17.17,14.64,7.98,.212,collision=True)
    box('Band',240.09,81.48,10.82,14.64,3.16,.182,collision=True)
    box(TILE,240.09,82.98,13.91,14.59,.28,6.12,collision=True)
    for x in [233.36,245.63]:
        box(CREAM,x,83.56,6.857,.77,.654,7.91,collision=True)
    # Opaque corridor and spandrels provide a background to the masonry
    # reveals. The dark return sits deep behind the tinted outer glazing.
    for z in (10.24,13.03,15.77,18.55,21.55):
        box('Floor',240.12,117.036,z,14.44,57.95,.169)
    box('Shade',240.02,117.04,15.24,.25,57.9,13.56)
    for y in np.arange(88.62,146.14,6.31):
        box('Band',240.12,y,15.064,14.19,.128,13.234)
    cap(rect(232.68,87.91,239.12,146.2),21.68,.53)
    cap(rect(239.12,79.74,247.69,146.2),22.99,.382)
    cap(rect(232.68,79.74,239.19,87.91),22.99,.41)
    bulk(238.57,84.24,240.34,145.77,22.992,24.33)
    bulk(232.82,84.02,238.72,87.99,23.,25.96)
    for y in np.arange(90.5,146.,5.06):
        box('Metal',245.75,y,23.29,1.57,.91,.68)
        for j in range(6):box('Grey',245.75,y-.32+.13*j,23.678,1.41,.072,.108)
    box('BrickClaret',239.91,118.14,8.824,14.88,55.84,1.97,collision=True)
def portal():
    # Scroll-ended terracotta shaft and blue enamel sign.
    f=Frame(232.78,85.45,0,-pi/2)
    for i in range(18):
        a,b=[pi*(j/18-1) for j in (i,i+1)]
        p=lambda v,z:(233.39+1.63*sin(v),89.16+1.63*cos(v),z)
        for lo,hi,m in [(7.98,12.77,TILE),(12.77,14.71,'Glass3' if i in range(11,15) else TILE),
                        (14.71,17.22,TILE),(17.22,18.91,'Glass3' if i in range(11,15) else TILE),
                        (18.91,23.,TILE)]:
            quad(m,p(b,lo),p(a,lo),p(a,hi),p(b,hi),True)
            rod(UMBER,p(a,hi),p(b,hi),.026,5)
    box(TILE,233.52,88.24,10.48,1.33,1.366,4.97,collision=True)
    f=Frame(231.78,85.45,0,-pi/2)
    f.b('Engineering blue',-3.52,-.024,10.65,1.54,.10,.30)
    f.b(DARK,-3.52,-.028,10.057,1.54,.10,.89)
    for text,x,h,w in [('EAST CAMPUS',-2.89,10.649,1.369),('RESIDENCE HALL',-2.87,10.237,1.31),('HEYMAN CENTER',-2.87,9.956,1.31)]:
        _text(f,text,-3.52,-.084,h,w,.116 if h>10.5 else .091,LIGHT)
    f=Frame(232.78,85.45,0,-pi/2)
    f.b('Grey',0,1.94,12.87,4.011,.325,8.11,True)
    sliding(f,0,9.03,3.821,2.64,4,True)
    f.b('Glass1',0,.03,12.14,3.75,.051,.779)
    for i in range(6):
        h=8.04+.165*(i+1);x=229.375+i*.325
        box('CutStone',x,85.45,h-.115,.326,3.74,.230,collision=True)
        box('Shade',x-.147,85.45,h-.002,.023,3.74,.012)
    box('Granite',231.91,85.45,8.91,1.86,3.9,.24,collision=True)
    for y in [83.62]:
        balustrade((229.2,y,8.16),(231.20,y,9.03))
        balustrade((231.20,y,9.03),(232.62,y,9.03))
    balustrade((229.2,87.23,8.16),(231.2,87.23,9.03))
    box('Sand',230.09,87.855,8.96,3.36,1.27,.14,collision=True)
    balustrade((229.94,88.45,9.03),(231.66,88.45,9.03))
    # Switchback ramp. Two 6.27 m runs on a common landing and a bridge
    # from the return to the recessed doors.
    for x,y0,y1,z0,z1 in [(227.55,88.48,94.85,8.045,8.54),(229.16,88.48,94.85,9.03,8.54)]:
        for k in [-1,1]:
            u=x+.761*k
            balustrade((u,y0,z0),(u,y1,z1))
            quad(METAL,(u,y0,z0-.126),(u,y1,z1-.126),(u,y1,z1),(u,y0,z0))
            for j in range(34):
                t=j/34;v=y0+(y1-y0)*t;z=z0+(z1-z0)*t
                rod(METAL,(u,v,z),(u,v,z+1.),.017,5)
                if j%9==0:rod(METAL,(u,v,8.021),(u,v,z),.04,7)
        quad('Sand',(x-.781,y0,z0),(x+.781,y0,z0),(x+.781,y1,z1),(x-.781,y1,z1),True)
    box('Sand',228.355,95.65,8.472,3.194,1.604,.136,collision=True)
    balustrade((226.76,96.41,8.54),(229.92,96.41,8.54))
    for x in (226.78,229.93):balustrade((x,94.85,8.54),(x,96.41,8.54))


def courtyard(rng):
    # Front of townhouse range facing the high-rise. The outdoor court
    # sits on a roof slab, behind the locked lobby.
    box('Ancel clay',257.27,110.68,8.89,20.28,56.72,.28,collision=True)
    f=Frame(247.42,110.72,0,pi/2)
    wall(f,56.7,-.8,9.012,UMBER)
    # The eastern townhouse wall above is the west side of this court.
    for y in [94.,105.72,117.24,128.91]:
        for x in [250.2,264.38]:
            box(UMBER,x,y,13.34,5.38,3.32,8.73,collision=True)
            cone(TILE,x+(2.48 if x<255 else -2.48),y,9.03,1.64,1.64,8.66,18,collision=True)
            box('Band',x,y,17.78,5.49,3.46,.24)
            for z in [11.34,14.17,17.12]:
                for j in [-1,1]:box('Glass3',x,y+j*1.684,z,3.04,.036,.939)
        box('Ancel clay',257.28,y,9.279,7.88,2.16,.505)
    for x in [254.97,259.67]:
        for j in range(16):box('Grey',x,89.08+j*3.22,9.047,.101,3.225,.021)
    for j in range(8):
        y=90.47+j*6.247
        box(UMBER,257.36,y,9.26,2.92,2.62,.494)
        box('Hedge',257.36,y,9.54,2.67,2.37,.165)
        for k in range(6):
            cone('Yew green',257.36+rng.uniform(-1.,1.),y+rng.uniform(-.8,.8),9.6,.36,.13,rng.uniform(.53,1.36),8)
    box('Band',257.2,85.22,17.4,20.,5.45,.389)
    for x in (248.,251.,255.,260.,263.,266.):
        box(UMBER,x,83.31,10.22,.63,.79,14.04,collision=True)
    for y in (82.72,87.98):
        f=Frame(257.26,y,0,0 if y<86 else pi)
        wall(f,20.2,8.96,17.49,TILE)
        for j in range(-3,4):
            for z in [10.06,12.91,15.78]:windows(f,j*2.62,z,z+1.304,2.33,rng,STEEL,True,False)
    f=Frame(257.38,82.43,0)
    wall(f,19.92,-.9,9.,CREAM)
    cap(rect(247.31,82.42,267.21,88.14),17.62,.879)
    for j in range(5):
        windows(f,3.91*(j-2),4.3,6.26,2.43,rng,STEEL,True,False)
    f=Frame(257.35,138.94,0)
    wall(f,19.76,-.68,8.96,TILE)
def humanities(rng):
    for f,w in walls(HALL):
        wall(f,w,-3.51,17.69,CREAM)
        n=max(1,round(w/3.32))
        for j in range(n):
            for i in range(3):
                x=(j+.5-n/2)*(w-2)/n
                if i==1 and f.p(0,0,0)[1]<139.11 and abs(x)<3.05:continue
                windows(f,x,4.83+4.31*i,7.58+4.31*i,1.71,rng,STEEL,True,False)
        for z in [3.6,8.41,12.59,17.33]:f.b(UMBER,0,-.183,z,w,.065,.27)
    cap(HALL,17.69,.86)
    bulk(247.56,139.25,250.02,146.09,17.71,20.96)
    f=Frame(256.9,138.94,0)
    sliding(f,0,9.03,3.8,2.96,4,True)
    f.b('Band',0,-1.1,12.6,6.33,2.24,.22)
    _text(f,'HEYMAN CENTER',0,-.201,12.974,4.066,.247,DARK)
def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in {
      UMBER:'784339',CREAM:'bea58a',TILE:'944c35','Wien graphite':'70645d','Ancel clay':'9f7355'}.items()})
    bs={b['name']:b for b in scene['buildings'] if b['name'] in (HC,EC)}
    old={n:b['z'][:] for n,b in bs.items()}
    # The 2014 parcel and the narrower tower share a municipal ID.
    # Floor level 4 is the upper courtyard, level 2 faces the service yard.
    for name,b in bs.items():
        b['survey_datum_m']=40.5
        if name==EC:
            b.update(z=Z,entry='4',ground=9.03,door=[232.68,85.42,9.03],
                     level_polygons=[ring(q) for q in [COURT]*4+[TOWER]*20],
                     surface_cut=ring(COURT),
                     wings=[dict(base=8.02,cap=23.,ring=ring(HOUSING)),
                            dict(base=10.82,cap=23.,ring=ring(rect(232.72,79.72,247.46,87.93))),
                            dict(base=9.,cap=17.59,ring=ring(rect(247.4,82.61,267.21,88.12)))])
        else:
            b.update(z=[-3.33,.27,4.74,9.03,17.69],ground=.27,door=[256.9,138.95,9.03],
                     front='S',level_polygons=[ring(HALL)]*4)
    keep=[]
    for m in scene['meshes']:
        name,_,part=m['name'].partition(' • ')
        if name not in bs:
            keep.append(m);continue
        if not part.startswith('Level ') or name==HC:continue
        i=bs[name]['levels'].index(part[6:])
        if i<7:continue
        # Translate the existing upper common-space studies, retaining their footprints.
        a,b=old[name][i:i+2]
        pos=np.array(m['vertices'][2::3])
        m['vertices'][2::3]=(Z[i]+(pos-a)*(Z[i+1]-Z[i])/(b-a)).round(3).tolist()
        keep.append(m)
    with _capture() as parts:
        for name,b in bs.items():
            for i,level in enumerate(b['levels']):
                if name==EC and i>=7:continue
                group(name+' • Level '+level)
                poly('Floor',Polygon(b['level_polygons'][i]),b['z'][i]-.177,.177,True)
        rng=Random(173692)
        group(EC+' • Facade')
        for f,w in walls(COURT):wall(f,w,-3.60,-.77,'Granite')
        tower(rng);courtyard(rng);wing(rng);portal()
        group(HC+' • Facade')
        humanities(rng)
    for m in parts.values():
        v=np.reshape(m['vertices'],(-1,3));f=np.reshape(m['indices'],(-1,3))
        a,b,c=v[f].transpose(1,0,2)
        m['indices']=f[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9].ravel().tolist()
        if m['indices']:keep.append(m)
    scene['meshes']=keep
    for s in scene['spawns']:
        name=s.get('building')
        if name not in bs:continue
        b=bs[name];i=b['levels'].index(s['level'])
        s['z']=float(b['z'][i])
        if name==EC and i<7:s.update(x=273.89,y=108.34)
        if name==HC:s.update(x=257.44,y=145.5)
