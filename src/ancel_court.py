"""Ancel Plaza, International Affairs, Casa Italiana and Jerome Greene Annex.

Metres in the project survey frame. The walkable plaza and lower street are
separate surfaces. Site photographs informed the bays, furniture and gardens.
See output/ancel-court/README.md for source links, assumptions and checks.
"""
from math import sin, cos, pi, tau, hypot, ceil
from itertools import pairwise
from random import Random
import numpy as np
from shapely import box as rect, Polygon, Point, union_all
from shapely.geometry.polygon import orient
from geom import group, box, poly, cone, ball, rod, tri, quad
from stonework import _capture
from landmarks import Frame, _text, _arch, STONE, DARK, SHADE, LIGHT, ASH, GILT, PATINA
from mudd_court import segment, wall, sliding, ring
from field import post, hedge, sprigs
from east_grade import ground

IAB='International Affairs Building'
CASA='Casa Italiana'
ANNEX='Jerome Greene Annex'
NAMES=(IAB,CASA,ANNEX)
DECK='Ancel Plaza • Courtyard'
PIT='Ancel Plaza • Fishbowl'
CROWN='Ancel Plaza • Tables'
CLAY='Ancel clay'
BRICK='BrickBrown'
SMOKE='Graphite Steel'
PAV=8.04
CX=189.40
UPPER=9.18
PLAZA=rect(148.48,79.82,247.46,153.48)
WELL=rect(181.17,100.05,197.97,113.82)
CASA_BASE=rect(147.94,91.96,161.16,122.06)
ANNEX_BASE=rect(221.61,62.59,231.91,73.595)
TOWER=Polygon([(160.46,129.73),(176.98,129.73),(176.98,123.75),
 (180.42,123.75),(180.42,125.16),(198.38,125.16),(198.38,123.75),
 (201.82,123.75),(201.82,129.73),(217.82,129.73),(217.82,147.21),(160.46,147.21)])
LOBBY=Polygon([(161.08,130.06),(176.98,130.06),(176.98,123.75),
 (180.42,123.75),(180.42,127.41),(198.38,127.41),(198.38,123.75),
 (201.82,123.75),(201.82,130.06),(217.2,130.06),(217.2,146.69),(161.08,146.69)])
PENTHOUSE=rect(165.16,130.52,213.73,145.32)
BASEMENT=rect(160.46,129.73,217.82,147.21)
STREET=Polygon([(160.46,129.73),(217.82,129.73),(217.82,147.21),(184.04,147.21),
 (184.04,152.90),(175.42,152.90),(175.42,147.21),(160.46,147.21)])
# The five lower floors step to the campus door at 9.18. Ten repeated
# window registers and two mechanical floors account for the upper mass.
ZS={IAB:[-10.20,-6.65,-3.10,.48,4.84,9.18]+[round(v,3) for v in np.linspace(13.89,49.61,11)]+[53.37,57.25],
    CASA:[1.10,5.77,12.11,17.77,21.63,25.58,30.35],
    ANNEX:[.95,3.89,6.94,9.95]}
PLANS={IAB:[BASEMENT]*3+[STREET,BASEMENT,LOBBY]+[TOWER]*10+[PENTHOUSE]*2,
    CASA:[CASA_BASE]*5+[rect(148.50,101.04,156.31,112.90)],ANNEX:[ANNEX_BASE]*3}
DOORS={IAB:[179.73,152.9,.48],CASA:[147.94,107.01,1.1],ANNEX:[229.44,73.595,3.89]}

def edges(p):
    yield from (segment(a,b) for a,b in pairwise(orient(p).exterior.coords))

def glass(f,x,z,w,h,rng,arch=False):
    # The 320 mm skin, lining margin and depth are consumed by fenestration.js.
    f.panel('Ink',x,-.175,z,w+.135,h+.135)
    f.panel(rng.choice(('Glass0','Glass0','Glass1','Glass1','Glass2','Glass3')),x,-.185,z,w,h)
    for s in (-1,1):
        f.panel(DARK,x+s*(w*.5-.026),-.212,z,.051,h+.05)
        if not arch or s<0:f.panel(DARK,x,-.213,z+s*(h*.5-.029),w,.056)

def precast(f,w,n,rng,blades=True):
    """Fluted tower skin. Project the fins beyond the recessed glass face."""
    wall(f,w,12.25,49.61,'Limestone')
    pitch=(w-.29)/n
    thick=.278 if blades else .214
    depth=.634 if blades else .26
    for j in range(n+1):
        x=(j-n*.5)*pitch
        f.b('Ivory',x,-.157-depth/2,31.87,thick,depth,37.27)
        f.b(STONE,x,-.159-depth,31.87,thick+.024,.05,37.27)
    for j,(a,b) in enumerate(pairwise(ZS[IAB][6:17])):
        low=a+.392
        high=b-(1.52 if j==9 else .488)
        for k in range(n):
            x=(k-(n-1)*.5)*pitch
            glass(f,x,(low+high)/2,pitch-thick-.055,high-low,rng)
            f.panel('Steel',x,-.217,high-.089,pitch-thick-.056,.029)
            if not blades:
                f.panel(SMOKE,x,-.217,(low+high)*.5,.066,high-low)
        top=49.97 if j==9 else b+.39
        f.b('CutStone',0,-.165-depth*.36,(top+high)*.5,w,depth*.69,top-high)
        f.panel(SHADE,0,-.176-depth*.73,high+.035,w,.048)
        for k in range(1,n):
            f.panel('Band',(k-n*.5)*pitch,-.197-depth,high-.01,.293,.027)
    f.b('CutStone',0,-.311,13.256,w,.364,2.067)
    f.b('Ivory',0,-.32,50.22,w,.348,.511)
    for k in range(n-1):
        f.panel(SHADE,(k+1-n*.5)*pitch,-.508,13.247,.021,2.061)
    f.b('Grey',0,-.176,50.48,w+.07,.392,.081)

def crown():
    group(IAB+' • Roof')
    poly('Roof',TOWER,49.438,.172,True)
    for x in (178.70,200.10):
        p=rect(x-1.71,123.75,x+1.71,130.5)
        poly('Roof',p,53.27,.162,True)
        poly('Band',p.difference(p.buffer(-.125,join_style=2)),53.43,.21)
    for f,w in edges(PENTHOUSE):
        wall(f,w,49.61,57.22,'Grey')
        n=round(w/1.492)
        for k in range(n):
            x=(k-(n-1)/2)*w/n
            f.b('CutStone',x,-.37,53.94,w/n-.171,.461,6.578)
            f.panel('Grey',x,-.613,53.54,w/n-.169,.017)
            f.panel(SMOKE,x-.5*w/n,-.182,53.844,.149,6.426)
        f.b('Band',0,-.312,57.09,w+.23,.636,.335)
    top=PENTHOUSE.difference(rect(205.34,133.17,211.49,142.76))
    poly('Roof',top,57.074,.176,True)
    # Fan pit in the eastern end of the machine room.
    box(SMOKE,208.42,137.965,55.08,6.17,9.62,.25,collision=True)
    for y in [135.64,140.34]:
        cone('Grey',208.402,y,55.19,2.23,2.269,1.82,24,True)
        cone(SMOKE,208.402,y,57.017,1.957,1.954,.025,24)
        for j in range(12):
            a=pi*j/6
            box('Steel',208.402+.972*cos(a),y+.972*sin(a),57.055,1.948,.071,.024,a)
        cone('Grey',208.402,y,57.042,.44,.44,.116,12)
    for x in [173.12,187.86,199.55]:
        cone('Steel',x,138.75,57.24,.154,.154,1.247,8)
        cone('Metal',x,138.75,58.46,.24,.31,.208,10)
    for x in [161.29,217.21]:
        for k in range(10):box(SMOKE,x,130.2+k*1.816,50.94,.029,.029,.991)
        for dz in [0.,.534]:box(SMOKE,x,138.394,50.87+dz,.039,16.451,.031)

def iab(rng):
    group(IAB+' • Facade')
    for f,w in edges(BASEMENT):wall(f,w,-10.33,.48,'Granite')
    # North lobby, street level, beneath the terrace. 420 W 118th is
    # marked west of the tower centre by OSM node 2796607384.
    for f,w in edges(STREET):
        wall(f,w,.31,7.71,'Granite')
        if f.y>152:
            sliding(f,0,.48,4.89,2.712,4)
            for x in (-3.26,3.26):
                glass(f,x,1.89,1.325,2.37,rng)
                f.b('Steel',x,-.242,1.584,1.43,.143,.082)
            f.b(STONE,0,-.286,3.789,8.65,.426,.969)
            _text(f,'420 WEST 118TH STREET',0,-.512,3.824,4.96,.261,DARK)
            for x in [-3.68,-1.88,0,1.88,3.68]:f.b('Lamp',x,-.322,3.292,1.026,.134,.026)
    for f,w in edges(LOBBY):
        if f.y<127:continue
        wall(f,w,7.87,13.93,SMOKE)
        if f.y<128:
            sliding(f,0,UPPER,5.24,2.741,4)
            for s in (-1,1):
                for k in range(4):
                    x=s*(4.363+k*1.283)
                    glass(f,x,10.657,1.142,2.62,rng)
                    f.panel('Grey',x,-.227,11.37,1.135,.052)
                f.b('Ivory',s*3.179,-1.239,10.791,.904,2.63,3.21,True)
            f.b('CutStone',0,-1.04,12.216,17.969,3.428,.249)
            for x in range(-8,9,2):
                f.cylinder('Lamp',x,-1.46,12.076,.086,.087,.018,8)
        else:
            n=max(1,round(w/1.84))
            for j in range(n):
                x=(j-(n-1)*.5)*w/n
                if j%4==0:
                    f.b('CutStone',x,-.312,10.262,w/n-.143,.61,4.446)
                else:
                    glass(f,x,10.811,w/n-.122,2.406,rng)
                    f.panel('Steel',x,-.23,11.264,w/n-.124,.041)
    # A cantilevered soffit ties the shaded level-six portico together.
    poly('CutStone',TOWER,12.257,.106)
    for x in (178.70,200.10):
        f=Frame(x,123.75,0)
        # The stair cores have striking paired dark reveals down their face.
        f.b('CutStone',0,3.36,30.67,3.45,6.88,45.518,True)
        for sign in (-1,1):
            f.b('Ivory',sign*.79,-.21,30.666,1.38,.33,45.514)
            f.b('Ink',sign*1.518,-.178,30.666,.066,.197,45.513)
            for j in range(1,12):
                f.panel('Band',sign*.79,-.386,9.17+3.579*j,1.379,.02)
            for j in range(1,12):f.b('Band',sign*1.729,2.997,9.17+3.579*j,.019,6.127,.02)
        f.panel(DARK,0,-.149,30.666,.187,45.514)
    for a,b,n,blade in [((160.46,129.73),(176.98,129.73),11,1),
                        ((180.42,125.16),(198.38,125.16),12,1),
                        ((201.82,129.73),(217.82,129.73),11,1),
                        ((217.82,129.73),(217.82,147.21),11,0),
                        ((217.82,147.21),(160.46,147.21),38,1),
                        ((160.46,147.21),(160.46,129.73),11,0)]:
        precast(*segment(a,b),n,rng,blade)
    f=Frame(CX,125.16,0)
    f.b('Ivory',0,-.667,12.988,17.964,.511,1.492)
    _text(f,'INTERNATIONAL AFFAIRS',0,-.937,12.665,5.097,.217,DARK,10)
    # Entry stair, limestone returns, shrub planters and the two handrails.
    group(DECK)
    box('CutStone',CX,124.066,8.607,17.916,6.712,1.144,collision=True)
    rise=(UPPER-PAV)/7
    for j in range(7):
        top=PAV+rise*(j+1)
        width=15.458-.686*j
        y=118.486+j*.343
        box('Limestone',CX,y+.172,(top+8.01)/2,width,.345,top-8.01,collision=True)
        box('Ivory',CX,y+.033,top-.023,width+.032,.084,.047)
        for k in range(1,7):box('Band',CX+width*(k/7-.5),y+.17,top+.004,.013,.326,.007)
    for x in [186.24,192.56]:
        for y,z in [(118.779,8.238),(120.93,UPPER)]:
            cone(SMOKE,x,y,z,.04,.04,.947,8,True)
        rod(SMOKE,(x,118.675,9.16),(x,121.06,10.151),.042)
        rod(SMOKE,(x,121.06,10.151),(x,122.72,10.151),.042)
    for s in (-1,1):
        x=CX+s*6.208
        box('CutStone',x,123.136,9.592,5.536,1.79,.845,collision=True)
        box('Ivory',x,123.136,10.003,5.61,1.87,.11)
        hedge(x,123.17,5.1,1.54,.59,10.006,rng,True)
        u=CX+s*3.614
        cone(SMOKE,u,122.002,UPPER,.236,.46,.668,10)
        cone('Yew dark',u,122.002,9.837,.472,.062,1.857,9)
        for j in range(7):
            radius=.427-j*.05
            for k in range(7):
                t=tau*(k/7+rng.random()*.045)
                ball(rng.choice(['Yew dark','Yew green','Yew green','Box-shade']),u+radius*.78*cos(t),122.002+radius*.78*sin(t),9.98+.231*j,.141,.14,.218,5)
                sprigs(u+radius*cos(t),122.002+radius*sin(t),9.876+.227*j,.118,.25,rng,n=7)
        x=CX+s*9.15
        post(x,118.997,PAV,4.302)
        box('CutStone',CX+s*19.79,129.825,8.585,14.874,1.256,1.099,collision=True)
        hedge(CX+s*19.79,129.832,14.497,1.035,.393,9.135,rng,True)
    crown()

def railing(f,x,y,z,w,count):
    f.b('CutStone',x,y,z+.064,w+.182,.367,.128)
    f.b(STONE,x,y,z+.754,w+.137,.226,.132)
    for j in range(count):
        u=x-.5*w+(j+.5)*w/count
        for dh,r,r1,h in [(.127,.061,.079,.134),(.26,.079,.042,.221),(.481,.042,.065,.211)]:
            f.cylinder('Sand',u,y,z+dh,r,r1,h,6)
    for s in [-1,1]:f.b(STONE,x+s*(w*.5+.045),y,z+.41,.14,.231,.73)

def grille(f,x,z,w,h,n=4,rows=5,m=DARK):
    for j in range(1,n):f.panel(m,x+w*(j/n-.5),-.241,z,.036 if j==n/2 else .022,h)
    for j in range(1,rows):f.panel(m,x,-.242,z+h*(j/rows-.5),w,.029)

def tuscan(f,x,a,w,b,rng,balcony=False):
    crest=b-w/2
    glass(f,x,(a+crest)/2,w,crest-a,rng,True)
    _arch(f,x,-.194,crest,w/2,.253,'Glass0',STONE,21)
    grille(f,x,(a+crest)/2,w,crest-a,6,7)
    f.b(DARK,x,-.275,crest,w+.019,.084,.139)
    for s in (-1,1):
        f.b(DARK,x+s*(w/2+.018),-.21,(crest+a)/2,.092,.086,crest-a)
        for j in range(6):
            h=(crest-a)/6
            f.b('Limestone',x+s*(w/2+.165),-.213,a+h*(j+.5),.223,.122,h-.014)
    for i in range(1,8):
        t=pi*i/8
        f.stroke(DARK,x,crest,x+cos(t)*w/2,crest+sin(t)*w/2,-.23,.032)
    for i in range(1,15):
        t=pi*i/15
        f.stroke(SHADE,x+cos(t)*w*.5,crest+sin(t)*w*.5,x+cos(t)*(w*.5+.25),crest+sin(t)*(w*.5+.25),-.258,.021)
    if balcony:railing(f,x,-.437,a,w,8)

def casement(f,x,a,w,h,rng,hood=False):
    glass(f,x,a+h/2,w,h,rng)
    grille(f,x,a+h/2,w,h,4,5)
    f.b('CutStone',x,-.211,a-.021,w+.264,.212,.112)
    for s in [-1,1]:
        f.b('Sand',x+s*(w+.117)/2,-.19,a+h/2,.115,.087,h+.118)
    f.b(STONE,x,-.238,a+h+.038,w+.389,.235,.147)
    if hood:
        f.t('Limestone',(x-1.09,-.248,a+h+.118),(x+1.09,-.248,a+h+.118),(x,-.248,a+h+.668))
        for s in [-1,1]:f.stroke('CutStone',x+1.132*s,a+h+.122,x,a+h+.682,-.355,.137)
        for s in [-1,1]:
            f.b('Band',x+.68*s,-.372,a-.358,.156,.371,.501)
            f.r('CutStone',(x+.68*s,-.211,a-.749),(x+.68*s,-.712,a-.146),.096,6)
        f.b('Ivory',x,-.527,a-.114,w+.558,.792,.177)
        railing(f,x,-.835,a-.01,w+.209,8)

def casa(rng):
    group(CASA+' • Facade')
    for f,w in edges(CASA_BASE):
        wall(f,w,-.19,25.67,'Limestone')
        short=w<17
        front=f.x<148.1
        for i in range(1,11):f.panel('Band',0,-.169,i*.454+.637,w,.029)
        for z,d,h,m in [(1.02,.171,.23,'Band'),(1.38,.118,.318,'CutStone'),
                        (5.321,.184,.217,'Sand'),(5.537,.354,.109,'Ivory'),
                        (5.65,.294,.124,'CutStone'),(5.777,.461,.132,'Ivory'),
                        (11.62,.107,.132,'CutStone'),(11.751,.176,.113,'Band'),
                        (11.944,.295,.196,'Sand'),(12.087,.381,.106,'Ivory'),
                        (21.344,.116,.214,'Sand'),(21.64,.244,.173,'Ivory'),
                        (23.788,.238,.248,'Band'),(23.943,.364,.132,'Ivory'),
                        (24.298,.511,.137,'Sand'),(24.461,.747,.188,'CutStone'),
                        (24.597,.815,.112,'Ivory')]:
            f.b(m,0,-.153-d*.5,z,w+d*2,d,h)
        for j in range(round(w/.368)):
            f.b(STONE,(j+.5)*w/round(w/.368)-w/2,-.47,24.113,.221,.294,.299)
        for side in (-1,1):
            for pos in ([w/2-.344] if short else [w/2-.344,9.148]):
                for k in range(29):
                    f.b('Ivory',side*pos,-.215,6.088+.614*k,.706,.134,.598)
        if short:
            for j in [-1,0,1]:
                x=3.661*j
                casement(f,x,1.62,1.28,2.953,rng)
                if not j:
                    tuscan(f,x,5.802,2.097,10.27,rng,True)
                    tuscan(f,x,12.428,2.097,16.54,rng,True)
                else:
                    casement(f,x,6.45,1.178,2.51,rng)
                    casement(f,x,9.849,1.032,.802,rng)
                    casement(f,x,12.786,1.315,2.577,rng)
                casement(f,x,18.24,1.341,2.182,rng,not j)
                casement(f,x,22.069,1.188,1.296,rng)
        else:
            for j in range(-3,4):
                x=3.472*j if abs(j)<3 else j*3.968
                if j or not front:
                    casement(f,x,1.74,1.37,2.588,rng)
                    for k in range(-4,5):f.b('Black',x+.155*k,-.297,3.026,.028,.029,2.622)
                if abs(j)<3:
                    tuscan(f,x,5.777,2.076,10.452,rng,True)
                    tuscan(f,x,12.221,2.076,16.548,rng,True)
                else:
                    casement(f,x,6.676,1.399,2.701,rng)
                    casement(f,x,9.82,1.074,.933,rng)
                    casement(f,x,12.942,1.375,2.698,rng)
                casement(f,x,18.038,1.476,2.401,rng,j in (-3,0,3))
                casement(f,x,21.912,1.143,1.451,rng)
            for i in range(-3,3):
                x=(i+.5)*3.472
                f.stroke(STONE,x-.181,22.614,x+.151,22.614,-.21,.389)
                f.stroke('Ivory',x,22.369,x,22.841,-.212,.188)
        if front:
            f.b('Ink',0,-.183,2.848,2.188,.051,3.479)
            for sign in [-1,1]:
                x=sign*1.281
                f.b('Ivory',x,-.246,2.848,.354,.239,3.491)
                f.b(SHADE,x*.89,-.337,2.848,.069,.118,3.457)
                f.b('CutStone',x,-.424,4.423,.499,.322,.312)
                f.panel('Glass0',sign*.532,-.217,2.823,1.033,3.314)
                for j in range(5):f.b('Black',sign*(.052+j*.232),-.257,2.854,.031,.041,3.41)
                for j in range(8):f.b('Black',sign*.529,-.277,1.237+j*.455,1.038,.046,.033)
                for j in range(3):
                    u=sign*.528
                    z=1.76+.91*j
                    for dx in [-1,1]:
                        for dz in [-1,1]:
                            f.stroke('Metal',u+.444*dx,z,u,z+.405*dz,-.289,.022)
                f.b('Steel',sign*.141,-.354,2.244,.044,.063,.426)
                rod(DARK,f.p(sign*1.939,-.301,3.351),f.p(sign*1.939,-.729,3.351),.037)
                f.cylinder(DARK,sign*1.939,-.745,3.206,.122,.207,.091,8)
                f.cylinder('Glow',sign*1.939,-.745,3.297,.181,.128,.413,8)
                f.cylinder(DARK,sign*1.939,-.745,3.71,.189,.047,.199,8)
                f.cylinder(DARK,sign*1.939,-.745,3.87,.045,.014,.181,8)
                f.r('Metal',(sign*1.724,-.328,8.824),(sign*1.724,-3.331,12.622),.036)
                f.sphere(PATINA,sign*1.724,-.351,9.07,.229,.213,.346,n=8)
            f.b('Ivory',0,-.323,4.919,3.103,.299,.668)
            _text(f,'CASA ITALIANA',0,-.485,4.922,2.579,.205,DARK)
            _arch(f,0,-.189,11.225,.548,.113,'Band','CutStone',20,True)
            f.sphere(SHADE,0,-.282,11.23,.346,.12,.419,n=11)
    group(CASA+' • Roof')
    # Hipped main roof and the small loggia with its own intersecting ridge.
    def hip(x,y,w,d,base,top,m):
        hw,hd=w/2,d/2
        a,b,c,e=[(x+i*hw,y+j*hd,base) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        u=(x,y-hd+hw,top);v=(x,y+hd-hw,top)
        tri(m,a,b,u,True);tri(m,c,e,v,True)
        quad(m,b,c,v,u,True);quad(m,e,a,u,v,True)
        for p,q in [(a,u),(b,u),(c,v),(e,v),(u,v)]:rod('Copper',p,q,.085,6)
        for i in range(1,19):
            t=i/19
            for p1,p2,p3,p4 in [(a,u,e,v),(b,u,c,v),(a,u,b,u),(e,v,c,v)]:
                pt=lambda j,k:tuple((1-t)*j[l]+t*k[l] for l in range(3))
                rod(m,pt(p1,p2),pt(p3,p4),.033,5)
    poly('Ivory',CASA_BASE.buffer(.342,join_style=2),25.449,.153,True)
    hip(154.55,107.01,13.875,30.699,25.64,30.188,'Columbia_Terracotta')
    for f,w in edges(PLANS[CASA][-1]):
        wall(f,w,25.58,30.344,'Limestone')
        if f.x<149:
            for j in range(-2,3):
                x=j*1.933
                glass(f,x,28.428,1.608,2.963,rng)
                f.b('Sand',x,-.289,26.992,1.643,.277,.118)
            for j in range(6):
                x=(j-2.5)*1.933
                f.cylinder('Ivory',x,-.372,26.832,.216,.156,2.928,10)
                f.b(STONE,x,-.347,29.855,.462,.465,.242)
                f.b(STONE,x,-.347,26.856,.457,.452,.171)
        f.b('Ivory',0,-.24,30.19,w+.714,.498,.316)
    hip(152.405,106.97,8.78,12.733,30.32,32.423,'Columbia_GlazedTile')
    for y in (100.29,113.71):
        box('CutStone',150.32,y,27.42,2.73,1.527,2.783)
        box(STONE,150.32,y,28.818,2.894,1.709,.249)
    box('Grey',158.72,118.72,29.05,3.609,3.749,4.033)
    box('Band',158.72,118.72,31.123,3.918,3.972,.141)
    for t in [-1,0,1]:cone('Steel',158.74+t,118.35,31.15,.267,.288,.531,10)

def annex(rng):
    group(ANNEX+' • Facade')
    for f,w in edges(ANNEX_BASE):
        wall(f,w,.76,9.85,BRICK)
        if f.x>231:continue
        for z,h,depth,m in [(3.719,.597,.11,'Granite'),(4.124,.219,.143,STONE),
                             (9.481,.124,.23,'Band'),(9.679,.276,.319,'CutStone')]:
            f.b(m,0,-.156-depth/2,z,w+.162,depth,h)
        for s in [-1,1]:
            for k in range(12):
                f.b('CutStone',s*(w/2-.232),-.189,4.181+.46*k,.454,.125,.443)
        railing(f,0,-.164,9.847,w-.102,round(w/.245))
        if f.y<63 or f.x<222:
            for x in (-2.22,2.22):
                tuscan(f,x,4.123,2.862,8.638,rng)
                f.b(SMOKE,x,-.261,6.702,2.859,.091,.151)
                f.b(SMOKE,x,-.26,5.457,.137,.089,2.621)
        else:
            for x in [-2.68,-.11,1.996,3.882]:
                for j,a in enumerate([4.332,7.359]):
                    if x< -1 and not j:continue
                    glass(f,x,a+.762,1.108,1.523,rng)
                    grille(f,x,a+.762,1.108,1.523,3,4,'Ivory')
                    f.b('Limestone',x,-.233,a-.012,1.322,.211,.132)
                    for s in [-1,1]:f.b('Sand',x+.602*s,-.239,a+.744,.114,.141,1.646)
                    f.b(STONE,x,-.227,a+1.538,1.334,.131,.126)
                    if not j:
                        for k in range(9):
                            u=x-.536+.134*k
                            f.r(DARK,(u,-.431,4.226),(u,-.432,5.227),.018,6)
                            f.r(DARK,(u,-.432,5.227),(u,-.193,5.347),.018,6)
                        for z in [4.342,5.228]:f.b(DARK,x,-.435,z,1.187,.037,.038)
            u=-2.68
            f.b('Ink',u,-.184,5.022,1.194,.045,2.276)
            for s in [-1,1]:
                f.b(STONE,u+s*.688,-.281,5.028,.181,.208,2.325)
                f.b('Sand',u+s*.58,-.249,5.031,.065,.144,2.364)
                for h in [4.298,5.04,5.764]:f.panel(DARK,u+.271*s,-.226,h,.452,.631)
            f.b('CutStone',u,-.257,6.345,1.632,.203,.359)
            f.b('Ivory',u,-.32,6.562,1.843,.33,.1)
            f.b('Steel',u+.437,-.344,4.976,.036,.074,.428)
            f.b('Steel',u+.365,-.374,5.042,.196,.048,.047)
            for k in range(12):f.b('CutStone',u+1.037,-.22,4.182+k*.46,.443,.163,.45)
            f.b('Gilt',u+1.046,-.321,5.181,.415,.041,.488)
            for j,s in enumerate(['JEROME','GREENE','ANNEX']):_text(f,s,u+1.043,-.348,5.229-.062*j,.316,.043,DARK)
    group(ANNEX+' • Roof')
    poly('Roof',ANNEX_BASE,9.771,.179,True)

def rail(x,y,u,v,z=PAV,h=1.12):
    f,w=segment((x,y),(u,v))
    for k in range(ceil(w/1.725)+1):
        f.b(SMOKE,(k/ceil(w/1.725)-.5)*w,0,z+h*.5,.061,.061,h)
    for a in [.17,.711,h]:f.b(SMOKE,0,0,z+a,w,.065,.04,a==.711)

def fishbowl(rng):
    # The lower fishbowl has its own court and radial seating, below a
    # planted concrete rim. Only the exterior is visible to players.
    group(PIT)
    poly(CLAY,WELL.buffer(.055,join_style=2),2.469,.207,True)
    for f,w in edges(WELL):
        f=f.wall(0,0,0,pi)
        f.b('Grey',0,.029,7.314,w+.075,.302,1.462,True)
        f.b('Ink',0,.096,4.57,w,.14,4.03,True)
        for i in range(3):
            x=(i-1)*w/3
            for j in range(4):
                u=x+(j-1.5)*(w/3-.436)/4
                f.panel('Glass1',u,-.054,4.654,(w/3-.436)/4-.042,3.817)
                f.panel('Glass4',u,-.077,6.237,(w/3-.436)/4-.033,.524)
                f.b(SMOKE,u+(w/3-.436)/8,-.093,4.612,.043,.081,3.888)
            if i<2:f.b('Ivory',x+w/6,-.082,4.671,.431,.584,4.039)
        if f.y>113:
            sliding(f,0,2.677,2.24,2.831,2)
        if f.x<182 or f.x>197:
            f.b('Sand',0,-.537,2.905,w-.612,.658,.497)
            hedge(*f.p(0,-.543,0)[:2],w-.848,.494,.24,3.138,rng)
    x,y=189.58,106.935
    cone('BrickBrown',x,y,2.679,1.672,1.596,.398,32,True)
    cone('CutStone',x,y,3.077,1.611,1.643,.134,32)
    cone('Grass2',x,y,3.204,1.536,1.533,.053,32)
    for i in range(34):
        a=tau*i/34
        sprigs(x+1.31*cos(a),y+1.31*sin(a),3.241,.272,.271,rng,n=8)
    cone('Steel',x,y,3.249,1.057,1.12,.169,32)
    ball('Columbia_Transom',x,y,3.397,1.041,1.041,.234,22)
    for k in range(8):
        for j in range(5):
            a=k*pi/4+.066+j*.13
            b=a+.131
            p=Polygon([(x+r*cos(t),y+r*sin(t)) for t,r in [(a,2.515),(a,3.989),(b,3.989),(b,2.515)]])
            poly(CLAY,p,2.675,.386,True)
            q=Polygon([(x+r*cos(t),y+r*sin(t)) for t,r in [(a,3.645),(a,4.015),(b,4.015),(b,3.645)]])
            poly('Ivory',q,3.056,.059)
    for i in (-1,1):
        for j in (-1,1):
            x0,y0=x+i*4.273,y+j*5.671
            box(SMOKE,x0,y0,3.153,2.73,.531,.104,collision=True)
            for s in [-1,1]:box(SMOKE,x0+s*1.118,y0,2.889,.051,.421,.441)
            for k in range(4):
                box(SMOKE,x0,y0+j*.252,3.276+.106*k,2.74,.048,.067)
    # Top course and ivy, including a few irregular trailing strands.
    surround=WELL.buffer(1.121,join_style=2)
    poly('CutStone',surround.difference(WELL),7.538,.688,True)
    poly('Yew dark',WELL.buffer(.883,join_style=2).difference(WELL.buffer(.042,join_style=2)),8.222,.115)
    for f,w in edges(WELL):
        for j in range(ceil(w/.159)):
            u=w*((j+.5)/ceil(w/.159)-.5)
            sprigs(*f.p(u,.417,8.268),.451,.253,rng,n=10)
            if rng.random()<.56:
                for k in range(rng.randrange(1,5)):
                    sprigs(*f.p(u+.016*k,-.161,8.111-.115*k),.13,.192,rng,n=4)
    for a,b in pairwise(surround.exterior.coords):rail(*a,*b,PAV,.986)
    for x in [178.71,200.41]:post(x,106.95,PAV,4.11)

def overlook():
    group(DECK)
    arc=Point(214.064,73.323).buffer(2.037,quad_segs=14)
    slab=union_all([rect(208.60,73.734,213.781,79.832),arc])
    slab=orient(slab)
    poly('BrickRose',slab,3.37,4.424,True)
    poly(CLAY,slab,7.793,.247,True)
    for a,b in pairwise(slab.exterior.coords):
        if max(a[0],b[0])<208.61 or min(a[1],b[1])>79.82:continue
        f,w=segment(a,b)
        f.b('BrickRose',0,.128,8.582,w+.031,.298,1.088,True)
        f.b('Band',0,.103,9.129,w+.069,.357,.061)
    f=Frame(211.161,73.734,3.851)
    f.b('Ink',0,-.035,1.351,3.127,.112,2.72)
    sliding(f,0,0,2.982,2.382,2)
    f.b('Lamp',0,-.189,3.257,.574,.387,.217)
    mural=Frame(219.68,79.82,3.898)
    mural.b('Plant soil',0,-.082,1.89,6.122,.15,3.805)
    sliding(mural,0,0,5.751,3.324,4)
    mural.b(SMOKE,0,-.388,3.402,6.119,.82,.089)

def stair():
    group('Ancel Plaza • East steps')
    end=247.25
    start=232.62
    low=3.13
    step=(end-start-1.89)/26
    rise=(PAV-low)/26
    for j in range(26):
        top=PAV-rise*j
        span=step+(1.89 if j==12 else 0)
        x=start+step*j+(1.89 if j>12 else 0)+span/2
        box('Granite',x,81.32,(top+2.771)/2,span+.006,2.96,top-2.771,collision=True)
        box('Limestone',x,81.32,top-.019,span+.008,2.98,.049)
        box('Dark steel',x+.5*span-.036,81.32,top+.009,.032,2.916,.008)
        for s in [-1,1]:
            y=81.32+1.39*s
            if j%3==0 or j==25:
                box(SMOKE,x+.5*span-.101,y,top+.468,.047,.048,.935)
            for z in [.487,.914]:
                rod('Steel',(x-span*.5,y,top+z+rise),(x+span*.5,y,top+z),.033,7)
            if s==-1:
                box('BrickRose',x,79.88,top+.008,span+.003,.19,1.663,collision=True)
                box('CutStone',x,79.88,top+.868,span+.008,.231,.075)
    box('BrickBrown',239.993,82.934,5.359,14.737,.252,5.328,collision=True)
    box('Band',239.993,82.934,7.937,14.718,.263,.172)
    for x in (233.29,238.51,244.21):
        box(SMOKE,x,82.784,9.393,.627,.164,.224)
        box('Lamp',x,82.772,9.301,.518,.178,.076)
        box('Steel',x,82.832,10.093,.064,.064,1.385)
    # The supportive front wall tapers into the steps at the lower landing.
    for i in range(3):
        a,b=[232.62,239.03,240.96,247.254][i:i+2]
        z,bz=[PAV,PAV-12*rise,PAV-12*rise,3.13][i:i+2]
        quad('BrickRose',(a,79.829,2.562),(b,79.829,2.562),(b,79.829,bz),(a,79.829,z),True)

def paving():
    group(DECK)
    # Bricked plaza over the lower court. Crop precisely at the building,
    # stair and light-well boundaries so no secondary surface bridges them.
    cuts=union_all([WELL,CASA_BASE.buffer(-.052,join_style=2),
                    rect(147,87.978,149.946,126.074),rect(232.62,79.50,248,82.943),
                    TOWER.buffer(-.399,join_style=2),rect(177.2,125.38,201.59,129.78)])
    surf=PLAZA.difference(cuts)
    poly('Band',surf,7.487,.475,True)
    poly(CLAY,surf,7.961,.079,True)
    # Cover the recessed strip of paving beneath the overhang.
    poly(CLAY,rect(180.42,125.176,198.38,127.382),7.859,.181)
    for a,b in [(148.48,160.46),(217.82,247.46)]:
        box('BrickBrown',(a+b)*.5,153.319,3.428,b-a,.324,8.581,collision=True)
    for f,w in [segment((148.48,153.44),(148.48,126.012)),
                segment((213.74,79.82),(232.62,79.82)),
                segment((247.46,82.93),(247.46,153.48)),
                segment((247.46,153.48),(148.48,153.48))]:
        f.b('BrickRose',0,.172,8.512,w,.344,.944,True)
        f.b('Granite',0,.166,9.019,w+.023,.411,.081)
        f.b('Ivory',0,.114,7.828,w,.284,.324)
    # Pillars below upper paving, with 118th St street fronts.
    f=Frame(197.97,153.321,0,pi)
    for x in (152.2,159.81,165.0,172.6,186.18,194.02,202.24,210.31,217.78,225.97,234.01,242.03):
        base=ground(x,153)
        box('Granite',x,152.933,(7.783+base-.56)/2,.613,.688,7.783-base+.56,collision=True)
        box('Band',x,152.933,7.407,1.276,.923,.345)
    for a,b in [(160.46,175.42),(184.04,217.82)]:
        for i in range(round((b-a)/2)):
            x=a+(i+.5)*(b-a)/round((b-a)/2)
            u=197.97-x
            low=ground(x,147.21)
            f.b('BrickBrown',u,5.97,(low+6.86)/2,2.121,.238,8.18-low)
            for h in (3.46,5.82):
                f.panel('Glass0',u,5.793,h,1.755,1.81)
                f.b('Steel',u,5.76,h,.074,.113,1.82)
    for a,b in [(126.071,153.42),(87.948,91.963),(122.064,126.122)]:
        x=148.694 if a>126 else 150.221
        box('BrickBrown',x,(a+b)/2,3.288,.442,b-a,8.931,collision=True)
    for y in [87.966,126.085]:
        box('Band',149.29,y,3.517,1.88,.181,8.963,collision=True)
    for y in [89.917,124.054]:rail(150.191,y-2.058,150.191,y+2.058)
    rail(148.478,86.7,148.478,87.98)
    # Retaining side of Wien Courtyard and closed service doors. There is
    # no passage from the elevated apron through the base.
    box('BrickRose',223.15,79.981,5.427,18.94,.321,4.518,collision=True)
    box('BrickRose',245.24,83.118,5.276,4.445,.296,5.446,collision=True)
    box('BrickBrown',235.893,82.966,5.172,17.189,.233,5.617,collision=True)
    # Lower walk stays outside the plant rooms behind the plaza footprint.
    overlook()
    stair()

def patio_table(x,y,umbrella):
    # Galvanised circular picnic tables with continuous curved benches.
    w=SMOKE
    cone(w,x,y,PAV+.741,.854,.853,.054,18,True)
    for k in range(4):
        a=k*pi/2
        f=Frame(x,y,PAV,a)
        f.b(w,0,.512,.408,.068,.068,.697,True)
        f.b(w,0,.864,.092,.078,.727,.061)
        f.b(w,0,1.224,.271,.073,.076,.381)
        for j in range(6):
            t=a+(j-3)*.173
            u=t+.174
            quad(w,*[(x+r*cos(v),y+r*sin(v),PAV+.463) for r,v in [(1.088,t),(1.404,t),(1.404,u),(1.088,u)]])
            rod(w,(x+1.404*cos(t),y+1.404*sin(t),PAV+.444),(x+1.404*cos(u),y+1.404*sin(u),PAV+.444),.026,5)
    if not umbrella:return
    cone(w,x,y,PAV+.798,.031,.029,2.069,8)
    for j in range(8):
        t,u=j*pi/4,(j+1)*pi/4
        a,b=[(x+1.656*cos(theta),y+1.656*sin(theta),PAV+2.192) for theta in (t,u)]
        mid=((a[0]+b[0])*.5,(a[1]+b[1])*.5,PAV+2.119)
        for c,d in [(a,mid),(mid,b)]:
            tri('Fir canvas' if j%2 else 'Green canvas',(x,y,PAV+2.843),c,d)
            quad('Bottle green',c,d,(*d[:2],d[2]-.065),(*c[:2],c[2]-.065))
        rod('Metal',(x,y,PAV+2.783),a,.02,5)
    cone(w,x,y,PAV+2.836,.088,.029,.098,8)

SAPLINGS=[(165.28,96.72,8.423,5.881,1.865),(165.33,115.35,8.421,6.112,1.89),
          (224.13,98.72,8.444,3.861,1.24),(224.05,112.55,8.444,3.582,1.07)]
def garden(rng):
    group(CROWN)
    lawn=rect(176.71,84.27,203.723,91.954)
    border=lawn.buffer(.165,join_style=2).difference(lawn)
    poly('BrickBrown',border,8.003,.563,True)
    poly('Ivory',border,8.566,.114,True)
    poly('Grass2',lawn,8.011,.659,True)
    for x in np.linspace(177.31,203.21,63):
        sprigs(x,84.561,8.657,.251,.157,rng,n=4)
    for y in [92.19,99.011,105.874,112.541]:
        for x in [211.935,218.962]:patio_table(x,y,True)
        for x in [208.463,215.44,222.472]:
            if x>222 and y in (99.011,112.541):continue
            box(SMOKE,x,y,PAV+.496,2.284,.441,.094,collision=True)
            for s in [-1,1]:box(SMOKE,x+s*.927,y,PAV+.259,.086,.413,.51)
    # Low roof directly behind Casa Italiana, with two open planting wells.
    gardens=union_all([Point(x,y).buffer(2.112,quad_segs=8) for x,y,*_ in SAPLINGS[:2]])
    roof=rect(161.07,87.27,170.02,126.322).difference(gardens)
    poly('CutStone',roof,10.767,.304,True)
    poly('Roof',roof,11.071,.046)
    for y in [87.7,93.6,99.7,105.8,111.9,118,125.7]:
        box('Band',169.48,y,9.512,.477,.471,2.971,collision=True)
        box('Lamp',166.487,y,10.702,1.88,.189,.058)
    for y in [96.84,109.55,122.71]:
        box('CutStone',170.214,y,8.514,.784,6.309,.984,collision=True)
        hedge(170.217,y,6.081,.734,.467,9.011,rng)
    for x,y,z,h,r in SAPLINGS:
        cone('BrickBrown',x,y,8.033,1.524 if x<170 else .585,1.547 if x<170 else .672,z-8.033,16,True)
        cone('Plant soil',x,y,z-.003,1.433 if x<170 else .593,1.43 if x<170 else .59,.017,16)
        for k in range(12):
            a=k*pi/6
            radius=1.035 if x<170 else .461
            sprigs(x+radius*cos(a),y+radius*sin(a),z,.143,.373,rng,n=11)
    for y in [91.217,102.841,119.843]:
        box('Ivory',171.491,y,8.482,.52,3.147,.12,collision=True)
        for side in (-1,1):box('Band',171.491,y+side,8.246,.419,.24,.462)
    for y in [94.468,109.04,119.41]:post(205.01,y,PAV,4.206)

def trees(scene):
    from canopy_field import _sample, TRUNKS
    if not any('trees' in m for m in scene['meshes']):return
    with _capture() as fresh:
        for x,y,h,t,r in SAPLINGS:
            _sample(dict(x=x,y=y,z=h,h=t,r=r,source='Walk'),rect(282,141,298,148))
    lookup={(m['name'],m['material'],m['collision']):m for m in scene['meshes']}
    for k,m in fresh.items():
        if k not in lookup:
            scene['meshes'].append(m)
            continue
        dst=lookup[k]
        start=len(dst['vertices'])//3
        dst['vertices'].extend(m['vertices'])
        dst['indices'].extend(start+i for i in m['indices'])
        if 'trees' in m:
            assert k==(TRUNKS,'Bark',True)
            offset=len(dst['anchors'])
            dst['trees'].extend(dict(item,first=item['first']+offset) for item in m['trees'])
            dst['anchors'].extend(m['anchors'])
            assert sum(t['count'] for t in dst['trees'])==len(dst['anchors'])

def refine(scene):
    """Replace the original survey assumptions without changing the masks used for lidar scoring."""
    byname={b['name']:b for b in scene['buildings'] if b['name'] in NAMES}
    scene['materials'].update({CLAY:[159,115,85]})
    keep=[m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in (*NAMES,'Ancel Plaza')]
    with _capture() as bufs:
        rng=Random(482852)
        for name in NAMES:
            b=byname[name]
            b.setdefault('comparison_polygon',b['polygon'])
            b['polygon']=ring({IAB:TOWER,CASA:CASA_BASE,ANNEX:ANNEX_BASE}[name])
            if name==ANNEX:b['entry']='2'
            b['door']=DOORS[name]
            b['z']=ZS[name]
            b['survey_datum_m']=40.5
            b['ground']=DOORS[name][-1]
            b['level_polygons']=[ring(p) for p in PLANS[name]]
            assert len(b['levels'])==len(PLANS[name])==len(ZS[name])-1
            for level,p,h in zip(b['levels'],PLANS[name],b['z']):
                group(name+' • Level '+level)
                poly('Terrazzo' if level==b['entry'] else 'Floor',p,h-.183,.183,True)
        iab(rng)
        casa(rng)
        annex(rng)
        paving()
        fishbowl(rng)
        garden(rng)
    for s in scene['spawns']:
        name=s.get('building')
        if name not in byname:continue
        j=byname[name]['levels'].index(s['level'])
        p=PLANS[name][j]
        s['z']=ZS[name][j]
        if name==CASA and j==5:s.update(x=151.46,y=107.03)
        if not p.contains(Point(s['x'],s['y']).buffer(.61)):
            s.update(x=round(p.centroid.x,3),y=round(p.centroid.y,3))
    for m in bufs.values():
        assert m['material'] in scene['materials'],m['material']
        v=np.asarray(m['vertices']).reshape(-1,3)
        ix=np.asarray(m['indices']).reshape(-1,3)
        a,b,c=v[ix].transpose(1,0,2)
        m['indices']=ix[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-10].ravel().tolist()
    scene['meshes']=keep+[m for m in bufs.values() if m['indices']]
    trees(scene)
    return scene
