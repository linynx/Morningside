"""Low Library south face. Keep original stairs and all physical volumes.

Coordinates for the two crown returns and the two runs of horizontal coping
are derived from the 2017 LiDAR. Finish, mouldings and bay details are
inferred from the Low4, Low18, Low19 and Alma4 photographs.
"""
from collections import Counter
from math import cos, pi, sin, tau
from random import Random

import numpy as np
import geom
from landmarks import (
    Frame, _lamp, _window, _lathe, _palmette, _ribbon,
    ASH, BRONZE, DARK, GLASS, LIGHT, SHADE, STONE, PEARL, VERDIGRIS,
)
from stonework import _capture, _weld, _faces, HALL

JADE='Axis malachite'
SHADOW='Axis deep patina'
RIDGE='Axis verdigris'
SASH='Axis slate'
PANE='Axis Glass blue'
SOOT='Axis weathering'
MATERIALS={JADE:'629b92',SHADOW:'2b504f',RIDGE:'83b3a8',SASH:'44454b',
           PANE:'204775',SOOT:'625950'}
ROWS=((11.57,3.12),(17.016,2.56))
WING=((10.49,2.60,1.85),(15.84,2.29,1.92),(22.15,1.94,1.24))


def _previous():
    """Precisely reconstruct surfaces to replace. Retain original piers."""
    f=Frame(0,77,6)
    geom.group(HALL)
    for s in (-1,1):
        _lamp(f,s*15.48,-6.71,4.18,4.34)
        for x in (6*s,9*s,12*s):
            for z,h in ROWS:
                mid=z-6
                _window(f,x,-.26,mid,1.31,h,1,2,GLASS,SHADE)
                f.b(ASH,x,-.339,mid-.754,.047,.099,1.247)
                f.b(BRONZE,x,-.378,mid+.06,1.328,.135,.076)
                top=mid+(1.128 if mid<7 else .967)
                f.b(DARK,x,-.427,top,.802,.264,.436)
                f.panel(ASH,x,-.566,top,.741,.402)
                for j in range(6):
                    f.panel(DARK,x,-.575,top+(j-2.5)*.054,.649,.032)
        wing=Frame(s*25.525,85,6)
        for z,h,w in WING:
            _window(wing,0,-.449,z-6,w,h,1,2,GLASS,SHADE)


def _strip(scene):
    with _capture() as prev:
        _previous()
    # Value-match at the mm precision of all three exporters. Include winding
    # so that backing and front faces cannot be confused on thin profiles.
    masks={}
    for (_,mat,solid),m in prev.items():
        assert not solid
        _weld(m)
        masks[mat]=Counter(v.tobytes() for v in _faces(m))
    for m in scene['meshes']:
        rem=masks.get(m['material'])
        if m['name']!=HALL or m['collision'] or not rem:continue
        tri=_faces(m)
        keep=np.ones(len(tri),dtype=bool)
        for i,t in enumerate(tri):
            k=t.tobytes()
            if rem[k]:
                keep[i]=False
                rem[k]-=1
                if not rem[k]:del rem[k]
        if keep.all():continue
        m['indices']=np.array(m['indices']).reshape(-1,3)[keep].ravel().tolist()
        if m['indices']:_weld(m)
    left={k:v.total() for k,v in masks.items() if v}
    if left:raise ValueError(f'Low exterior geometry has changed: {left}')
    scene['meshes']=[m for m in scene['meshes'] if m['indices']]


def _coping(side):
    # The lower ends were previously only ~1 m high, tapering upward.
    # A stepped cap wraps the existing collision cheek. Limit its overhang
    # onto the usable 26 m upper flight to 27 cm at the projecting cornice.
    x=side*13.79
    f=Frame(x,0,0)
    f.b('Shade',0,64.29,7.65,1.906,9.76,3.30)
    for j,(a,b,tint) in enumerate(((6.006,6.305,'Band'),(6.319,7.288,STONE),
                                  (7.307,8.426,STONE),(8.447,9.095,'Ivory'))):
        f.b(tint,0,60.267,(a+b)/2,1.944,1.751,b-a)
        ys=[61.17,62.30+.93*(j%2),64.49+.93*(j%2),66.67+.93*(j%2),69.27]
        for t,(u,v) in enumerate(zip(ys,ys[1:])):
            f.b('Sand' if (j+t)%4==1 else STONE,0,(v+u)/2,(a+b)/2,1.921,v-u-.021,b-a)
        f.panel('Band',0,59.383,b-.022,1.932,.023)
    for width,z,h,m in [(1.617,9.115,.089,'Band'),(1.69,9.193,.079,'Ivory'),
                        (1.736,9.255,.047,ASH),(1.812,9.314,.074,STONE),
                        (1.821,9.373,.056,'Ivory')]:
        f.b(m,0,64.245,z,width+.288,10.01,h)
    for j in range(5):
        f.b('Ivory',0,60.246+2*j,9.402,2.086,1.984,.026)
    # Individual voussoirs and a stepped sill in the return at the bottom.
    for x0 in (-.926,.926):
        f.panel('Ivory',x0,59.384,8.757,.048,.627)
    for z,w,d,h,m in [(6.107,1.77,2.006,.197,'Granite'),(6.245,1.687,1.943,.078,'Ivory')]:
        f.b(m,0,60.246,z,w+.29,d,h)
    for k in range(28):
        off=.741*sin(k*4.392)
        z=9.178 if k%2 else 8.421
        f.t('Band',(off-.032,59.381,z),(off+.059,59.381,z),
            (off+.001,59.376,z-.059-.186*((k*3)%7)/7))


def _urn(f):
    # Cast base and a neck of alternating reeds and overhanging leaves.
    # Heights are relative to the surveyed horizontal top of the pier.
    outer=[(.466,.0),(.558,.041),(.563,.113),(.514,.15),(.481,.203),(.41,.243),
           (.343,.337),(.252,.46),(.221,.594),(.237,.625),(.28,.647),
           (.306,.729),(.297,.752),(.218,.832),(.171,.887),(.164,1.028),
           (.202,1.143),(.303,1.244),(.348,1.351),(.36,1.464),(.319,1.584),
           (.277,1.686),(.216,1.728),(.172,1.792),(.148,1.926),(.166,2.024),
           (.302,2.073),(.326,2.131),(.255,2.217),(.268,2.324),(.332,2.406),
           (.559,2.539),(.618,2.581),(.633,2.636),(.584,2.667),(.585,2.742),
           (.656,2.778),(.673,2.823),(.637,2.852),(0,2.852)]
    _lathe(f,outer,[VERDIGRIS if j%4 else JADE for j in range(len(outer)-1)],32)
    for z,r in ((.154,.53),(.682,.318),(1.228,.319),(1.702,.283),(2.112,.341),
                (2.601,.633),(2.731,.617),(2.811,.679)):
        _lathe(f,[(r-.019,z-.033),(r+.012,z-.017),(r+.013,z+.013),(r-.027,z+.029)],
            [SHADOW,RIDGE,JADE],32)
    for j in range(12):
        face=f.wall(0,0,0,j*tau/12)
        face.sphere(JADE,0,-.601,2.704,.077,.067,.044,n=6)
        for k in (-1,1):
            # Relief ribs sprouting under the bowl.
            face.t(JADE if k>0 else SHADOW,(0,-.261,2.213),(k*.093,-.503,2.514),(0,-.566,2.505))
            face.t(RIDGE,(0,-.566,2.505),(k*.093,-.503,2.514),(0,-.586,2.56))
        face.r(JADE,(0,-.349,1.357),(0,-.352,1.527),.022,5)
        face.r(JADE,(0,-.419,.24),(0,-.218,.578),.018,5)
        if j%2==0:
            _palmette(face,0,-.315,1.234,.263,JADE,5)
            _palmette(face,0,-.195,1.804,.179,JADE,5)
    for j in range(4):
        face=f.wall(0,0,0,j*pi/2+pi/4)
        face.sphere(SHADOW,0,-.356,1.472,.146,.112,.129,n=8)
        face.sphere(JADE,0,-.433,1.472,.104,.062,.101,n=8)
        for side in [-1,1]:
            _ribbon(face,[(side*u,z) for u,z in [(.022,1.433),(.159,1.58),
                (.228,1.648),(.242,1.709),(.215,1.759),(.154,1.753),(.151,1.71)]],
                -.307,.032,JADE,SHADOW)
    # One taller globe with four lower opal lamps.
    for x,y,rise,r in [(0.,0.,.113,.193),(.461,0.,.01,.128),(-.461,0.,.01,.128),
                         (0.,.461,.01,.128),(0.,-.461,.01,.128)]:
        face=f.wall(x,y,2.852)
        _lathe(face,[(.131,0),(.086,.035),(.07,.039+rise),(.089,.064+rise)],
                [SHADOW,VERDIGRIS,RIDGE],12)
        face.sphere(PEARL,0,0,.041+rise+r,r,n=14)


def _reveal(f,width,height,wing,vent):
    """One recessed sash with independent frame, sill and return faces.

    y=0 is the opaque weather skin. The decorative surround is hollow, with
    glazing at the rear of the reveal. No new opening into a modelled room.
    """
    w=width*.5
    h=height*.5
    d=.128 if wing else .199
    # Exterior shadow gap into the light stone arris, then a bevel.
    f.panel(DARK,0,-.006,0,width+.184,height+.187)
    for s in (-1,1):
        if not wing:
            f.b('Band',s*(w+.221),-.075,0,.315,.174,height+.366)
            f.b(STONE,s*(w+.212),-.136,0,.267,.123,height+.318)
        f.b(ASH,s*(w+.098),-d*.497,0,.129,d,height+.114)
        f.b(SHADE,s*(w+.112),-d-.018,0,.118,.058,height+.247)
        f.b(LIGHT,s*(w+.164),-d-.055,0,.043,.059,height+.368)
        f.b(SASH,s*(w+.009),-.034,0,.079,.039,height+.076)
        f.b(BRONZE,s*(w-.009),-.057,0,.029,.02,height+.057)
        f.panel(ASH,s*(w-.021),-.07,0,.013,height-.012)
    f.b('Shade',0,-d*.512,h+.081,width+.148,d*.973,.17)
    f.b(STONE,0,-d-.031,h+.117,width+.368,.079,.149)
    f.b(SHADE,0,-d-.016,-h-.105,width+.337,.256,.117)
    f.b('Ivory',0,-d-.059,-h-.052,width+.367,.22,.049)
    # The sash meeting rail sits higher than halfway on the lower tier.
    split=h*(.088 if wing else (.283 if f.z<13 else .025))
    for j,(a,b) in enumerate([(-h+.055,split-.032),(split+.045,h-.044)]):
        f.panel(PANE if (f.z<13 and not j) or int(abs(f.x))%3==1 else GLASS,
                0,-.028-j*.007,(a+b)*.5,width-.047,b-a)
        f.b(DARK,0,-.042,(a+b)*.5,.046,.036,b-a)
        f.panel(ASH,.014,-.065,(a+b)*.5,.012,b-a)
        f.b('Shade',0,-.046,b-.026,width-.031,.048,.056)
        f.panel(DARK,0,-.078,b-.061,width-.045,.015)
        if j and not vent:
            f.b(BRONZE,0,-.041,h*.712,width-.044,.042,.046)
            f.panel('Band',0,-.069,h*.712+.013,width-.048,.019)
    for z in (-h+.021,split,h-.018):
        f.b(SASH,0,-.06,z,width+.064,.077,.081)
        f.b('Shade',0,-.082,z+.027,width+.067,.053,.025)
    if vent:
        # Projecting metal grille, two fields of different louver spacing.
        z=h-.297
        f.b(SASH,0,-.141,z,.813,.235,.475)
        f.b('Band',0,-.258,z,.802,.032,.452)
        f.panel(DARK,0,-.281,z,.721,.378)
        for j in range(8):
            f.b(ASH,-.064,-.289,z+(j-3.5)*.043,.558,.016,.014)
        for j in range(4):
            f.b('Shade',.242+j*.031,-.292,z,.012,.022,.364)
        f.panel(LIGHT,0,-.288,z+.214,.808,.021)
        f.b(SOOT,0,-.207,z-.253,.907,.214,.045)


def _bays():
    for s in (-1,1):
        for i in (1,2,3):
            x=3.0*s*(i+1)
            for z,h in ROWS:
                # Narrow stone returns on the existing recessed wall.
                _reveal(Frame(x,76.744,z),1.31,h,False,z>14 or s<0 and i in (1,3))
        for z,h,w in WING:
            _reveal(Frame(s*25.525,84.581,z),w,h,True,False)
        # Cast shadow below the side cornice, moulded bed and central band.
        g=Frame(s*25.525,85,0)
        for z,d,w,h,col in [(18.288,.692,8.76,.074,SOOT),(18.354,.733,8.77,.081,SHADE),
                             (19.757,.703,8.78,.069,ASH),(23.991,.691,8.74,.092,SOOT)]:
            g.b(col,0,-d+.089,z,w,.18,h)
        for j in range(-15,16):
            g.b(STONE,j*.278,-.677,18.315,.13,.153,.105)
        for z,h,w in WING:
            for t in (-1,1):
                g.b('Band',t*(w*.5+.33),-.692,z,.031,.135,h+.405)
            g.b(SOOT,0,-.693,z+h*.5+.3,w+.814,.158,.042)
        # The main doorway's upper sash and edge mouldings sit in a deep
        # painted framework. Narrow returns allow the original leaves to open.
        d=Frame(0,77,6)
        for j in range(3):
            u=s*(1.664+.084*j)
            d.b(SASH,u,-.62,8.535,.061,.074,3.751)
        for j in (-1,1):
            d.b(SASH,s*.988+j*.571,-.606,8.501,.069,.102,2.139)
        d.b(SASH,.991*s,-.608,8.453,.038,.047,1.889)
        d.b(DARK,s*1.102,-.667,6.567,2.147,.115,.121)
        # Lighter lintel under the scrolls above the door.
        d.b('Ivory',s*1.48,-.927,11.007,2.951,.068,.083)
        for j in range(2):
            u=s*(.448+1.127*j)
            d.sphere(ASH,u,-.735,11.532,.165,.067,.168,n=10)
            d.sphere(STONE,u,-.773,11.532,.11,.083,.116,n=12)
    # Upper lintel and drip-edge with oxidised copper highlights.
    d=Frame(0,77,0)
    for i in [-1,0,1]:
        d.b('Band',0,-.739-i*.051,16.591+i*.057,5.69,.177,.051)
    for j in range(22):
        d.b(STONE,(j-10.5)*.242,-.824,16.501,.131,.084,.129)


def _hymn():
    """Portico detail from the south view and the close-up of the inscription."""
    f=Frame(0,77,0)
    # The geometry of the engraved letters already exists. Recess darkening
    # sits clear of the inscription, on the projecting cornice profiles.
    for z,d,w,h,mat in [(22.154,6.026,31.449,.087,SOOT),
                        (22.503,6.213,31.765,.054,SOOT),
                        (22.934,6.259,31.964,.074,SOOT),
                        (23.126,5.747,30.781,.064,ASH),
                        (25.952,5.562,30.616,.054,SOOT),
                        (26.521,5.832,30.921,.045,SOOT),
                        (21.936,5.906,31.165,.052,SOOT)]:
        f.b(mat,0,-d+.083,z,w,.168,h)
    for j in range(-30,31):
        # Darkened beam ends reveal the open gap between successive modillions.
        x=j*.51
        f.b('Shade',x,-6.028,22.369,.293,.258,.217)
        f.b(ASH,x,-6.089,22.306,.257,.189,.073)
        f.b(STONE,x,-6.104,22.269,.19,.185,.056)
    # Narrow channels of old runoff on the tablet and at the cornice.
    r=Random(1754)
    for j in range(81):
        x=r.uniform(-14.19,14.19)
        z=25.908
        v=r.uniform(.017,.053)
        f.t('Band',(x-v,-5.446,z),(x+v,-5.447,z),(x,-5.446,z-r.uniform(.079,.432)))
        f.t('Shade',(x-v,-5.925,21.949),(x+v,-5.924,21.948),(x,-5.927,21.898))
    # Central crest and cap flashing just above the tablet.
    f.b(ASH,0,-5.434,26.989,1.128,.286,.108)
    _palmette(f,0,-5.522,27.033,.278,ASH,7)
    for s in (-1,1):
        _palmette(f,s*.391,-5.52,27.033,.195,ASH,5)
        # Perimeter cresting appears against the sky on both flanking wings.
        g=Frame(s*25.5,85.08,26.91)
        for j in range(-6,7):
            _palmette(g,j*.692,-.52,0,.451,'Band',7)
        for j in (-1,1):
            g.b(STONE,j*4.145,-.418,.038,.335,.353,.207)
            _palmette(g,j*4.145,-.597,.139,.541,STONE,7)
    # Dark skotia on the Ionic volutes make the coiled ridge legible.
    for j in range(10):
        g=Frame((j-4.5)*3.02,72.41,9)
        for s in (-1,1):
            path=[]
            for i in range(29):
                a=3.8*pi*i/28
                radius=.227-.183*i/28
                path.append((s*(.611+radius*sin(a)),10.392+radius*cos(a)))
            _ribbon(g,path,-.764,.016,ASH,SOOT)
        for i in range(7):
            g.b(ASH,(i-3)*.106,-.718,10.525,.069,.033,.022)
        g.b('Shade',0,-.677,10.693,1.598,.151,.051)


def refine(scene):
    if JADE in scene['materials']:
        raise ValueError('The Low Library axis pass may run only once.')
    _strip(scene)
    scene['materials'].update({name:list(bytes.fromhex(rgb)) for name,rgb in MATERIALS.items()})
    with _capture() as new:
        geom.group(HALL)
        _bays()
        _hymn()
        for s in (-1,1):
            _coping(s)
            # Historic pulses show an offset to the east. Split the residual
            # with the centred cheek to stay supported by the existing step.
            _urn(Frame(-13.735 if s<0 else 14.226,60.015,9.416))
    for m in new.values():
        assert not m['collision'] and m['material'] in scene['materials']
        _weld(m)
        if m['indices']:scene['meshes'].append(m)
    return scene
