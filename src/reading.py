"""Reconstructed study furniture and College Walk lamp cages.
Decorative furniture only. Desk tops and their collision remain in place.
"""
from math import cos, sin, tau, pi
from random import Random
import numpy as np
from geom import box, cone, group, quad, rod, tri
from stonework import _capture

room="Butler Library • Level 3"
brass='Bronze trim'

def lamp(x,y):
    for h,ra,rb,l in [(0,.134,.126,.017),(.018,.094,.055,.024),(.041,.033,.022,.29),(.324,.055,.055,.029)]:
        cone(brass,x,y,5.045+h,ra,rb,l,16)
    rod(brass,(x,y-.396,5.39),(x,y+.396,5.39),.018)
    for v in [-.395,.395]:
        rod(brass,(x,y+v,5.39),(x,y+v,5.492),.013)
        rod(brass,(x,y+v,5.478),(x,y+v*1.071,5.478),.035)
    def shade(j,k):
        a=pi*j/16
        return x+.147*cos(a),y+k*.361,5.398+.129*sin(a)
    for j in range(16):
        quad('Lamp lip' if j in (0,15) else 'Jade',shade(j,-1),shade(j,1),shade(j+1,1),shade(j+1,-1))
        for end in [-1,1]:
            tri('Jade',(x,y+.361*end,5.398),shade(j,end),shade(j+1,end))
    box('Glow',x,y,5.397,.277,.682,.012)

def seat(x,y,v,t,rng):
    u=rng.uniform
    cx=x+v*u(.96,1.12)
    cy=y+t*u(.73,.94)
    a=u(-.17,.17)
    def pt(X,Y,H):
        return cx+v*(X*cos(a)-Y*sin(a)),cy+v*(X*sin(a)+Y*cos(a)),4.2+H
    def b(col,X,Y,H,w,d,h):
        box(col,*pt(X,Y,H),w,d,h,a)
    b('Oak',0,0,.446,.48,.491,.051)
    b('BrickBrown',-.001,0,.388,.421,.429,.07)
    for j in [-1,1]:
        for side in [-1,1]:
            rod('BrickBrown',pt(j*.204,side*.204,.007),pt(j*.18,side*.18,.428),.028,6)
        rod('Oak',pt(.20,j*.216,.404),pt(.265,j*.216,.941),.026,7)
        rod('BrickBrown',pt(-.188,j*.19,.205),pt(.19,j*.19,.205),.016,5)
    for slat in range(-2,3):
        rod('Oak',pt(.2,.068*slat,.469),pt(.26,.068*slat,.915),.014,6)
    b('BrickBrown',.265,0,.912,.058,.505,.10)
    b('Oak',.267,0,.964,.064,.527,.025)
    if rng.random()<.63:
        bx=x+v*u(.306,.47);by=y+t*u(.65,1.11)
        bottom=5.046
        for k in range(rng.choice([1,1,1,2,3])):
            ang=u(-.24,.24)
            w=u(.248,.309);d=u(.16,.239);h=u(.014,.046)
            color=rng.choice(['Forest','Book cloth','Indigo','Ink'])
            for h1 in [bottom+.002,bottom+.006+h]:
                box(color,bx,by,h1,w+.006,d+.006,.004,ang)
            box('Paper',bx,by,bottom+h*.5+.004,w-.006,d-.006,h,ang)
            box(color,bx+sin(ang)*d*.5,by-cos(ang)*d*.5,bottom+h*.5+.004,w,.007,h,ang)
            for pc in (-.38,.34):
                box('Spine',bx+sin(ang)*(d*.5+.004)+pc*w*cos(ang),by-cos(ang)*(d*.5+.004)+pc*w*sin(ang),bottom+h*.5+.004,.004,.002,.85*h,ang)
            bottom+=h+.008
    elif rng.random()<.59:
        box('Paper',x+v*.378,y+t*.81,5.048,.31,.217,.004,u(-.24,.24))
        rod('Ink',(x+v*.322,y+t*.851,5.056),(x+v*.433,y+t*.8,5.056),.005,6)

def refine(scene):
    rng=Random(301)
    count=0
    for m in scene['meshes']:
        if m['name']!=room or m['collision'] or m['material'] not in (
            'BrickBrown','Oak','GlassGold','CopperDark','Glow','Ivory','Glass1'):continue
        verts=np.array(m['vertices']).reshape(-1,3)
        ids=np.array(m['indices']).reshape(-1,3)
        t=verts[ids].mean(axis=1)
        sel=(abs(t[:,0])<25.1)&(t[:,1]<-109.7)&(t[:,1]>-119.3)&(t[:,2]<5.70)&(t[:,2]>=4.19)
        if m['material']=='BrickBrown':
            sel &= (abs(t[:,0,None]-np.array([s*(4.9+4.6*i) for s in (-1,1) for i in range(5)])).min(axis=1)>.65)
        count+=int(sel.sum())
        keep,remap=np.unique(ids[~sel].ravel(),return_inverse=True)
        m['vertices']=verts[keep].ravel().tolist()
        m['indices']=remap.ravel().tolist()
    scene['meshes']=[m for m in scene['meshes'] if m['indices']]
    print('Replaced reading-room details',count)
    colors={'Paper':'E9DFCA','Book cloth':'6C2D24','Forest':'173F39','Indigo':'203044','Bronze trim':'A07E44','Jade':'1E553C','Lamp lip':'246749','Spine':'DAC695'}
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in colors.items()})
    with _capture() as detail:
        group(room)
        for s in (-1,1):
            for i in range(5):
                for y in (-111.55,-117.5):
                    x=s*(4.9+i*4.6)
                    lamp(x,y)
                    for v in [-1,1]:
                        box('BrickBrown',x+v*.642,y,4.876,.054,3.07,.143)
                        box(brass,x+v*.717,y,5.002,.006,3.203,.007)
                        box('BrickBrown',x,y+v*1.516,4.882,1.302,.072,.126)
                        for t in [-1,1]:
                            seat(x,y,v,t,rng)
        group("Garden • Lanterns")
        for x in range(-112,113,16):
            if not x:continue
            for side in [-1,1]:
                y=-2+side*4.58
                for j in range(8):
                    a=tau*j/8
                    def p(r,h):return x+r*cos(a),y+r*sin(a),h
                    profile=[(.246,4.81),(.34,4.971),(.352,5.148),(.299,5.425),(.319,5.49)]
                    for l,r in zip(profile,profile[1:]):
                        rod('Metal',p(*l),p(*r),.020,5)
                for z,r in [(1.16,.154),(4.55,.119),(4.87,.286),(5.15,.352),(5.43,.317)]:
                    cone('Black',x,y,z,r,r,.031,16)
        scene['meshes'].extend(detail.values())
