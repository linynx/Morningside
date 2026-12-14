"""Mudd Engineering Center, CS and Engineering Terrace in the Morningside frame.

The original survey parcels are kept for like-for-like laser comparisons.
Level outlines describe the actual open courts and tower setbacks.  The Grove
terrain, plaza paving and planting are supplied by engineering_plaza afterwards.
All floor plates are proxies.  No part of the interiors is opened for entry.
"""
from math import pi,cos,sin,atan2,hypot
from random import Random
from itertools import pairwise
import shapely
import numpy as np
from shapely import box as rect
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
import geom
from geom import box,poly,group,rod,cone
from architecture import edges
from landmarks import Frame, _text, BRONZE, LIGHT, ASH, SHADE, STONE, DARK, PATINA
from stonework import _capture

MUDD='Mudd Building'
CS='Computer Science'
ET='Engineering Terrace'
HALLS=(MUDD,CS,ET)
# One regular windowed level every 3.68 m between lobby and fan loft.
ZS={MUDD:[-11.07,-6.83,-2.64,1.54,5.78,10.17,13.85,17.53,21.21,24.89,
          28.57,32.25,35.93,39.61,43.31,47.0,50.66,54.52,58.38,62.24],
    CS:[5.74,9.48,12.96],ET:[-11.07,-6.83,-2.64,1.54,5.74]}
IRON='Graphite Steel'
ALL='Lerner_Aluminium'
TRIM='Court pearl'
ROSE='Stony rose'
BRICK='BrickBrown'
ROTUNDA=[(42.79-6.01*cos(pi*i/8),272.17-6.01*sin(pi*i/8)) for i in range(9)]
SOUTH=275.14
MASS=rect(37.35,276.03,117.87,300.78)
TOWER=rect(37.52,SOUTH,112.53,296.865)
PAVILION=Polygon([(37.35,276.03),(36.78,276.03)]+ROTUNDA+[(48.8,276.03)])
LOBBY=Polygon([(37.35,296.865),(37.35,276.03),(36.78,276.03)]+ROTUNDA+
              [(48.8,276.03),(112.53,276.03),(112.53,296.865)])
LOFT=Polygon([(47.18,278.27),(50.67,278.27),(50.67,275.14),(73.67,275.14),
              (73.67,277.14),(82.08,277.14),(82.08,288.39),(47.18,288.39)])
STACK=rect(57.61,275.36,69.68,285.29)
BASE=Polygon([(77.14,248.3),(98.65,248.3),(98.65,235.24),(117.87,235.24),
              (117.87,276.03),(70.24,276.03),(70.24,269.85),(77.14,269.85)])
COURT=Polygon([(70.24,269.85),(77.14,269.85),(77.14,248.3),(98.65,248.3),
               (98.65,235.24),(117.87,235.24),(117.87,276.03),
               (98.65,276.03),(98.65,258.73),(81.66,258.73),
               (81.66,276.03),(70.24,276.03)])
CS5=Polygon([(98.65,236.54),(117.87,236.54),(117.87,272.54),(112.3,272.54),
             (112.3,275.09),(107.1,275.09),(107.1,272.54),(103.91,272.54),
             (103.91,257.85),(102.15,257.85),(102.15,248.34),(98.65,248.34)])
PLANS={MUDD:[MASS]*4+[LOBBY]+[TOWER]*9+[LOFT]*2+[STACK]*3,
       ET:[BASE]*4,CS:[COURT,CS5]}

def ring(p):
    return [[round(x,3),round(y,3)] for x,y in orient(p).exterior.coords[:-1]]

def segment(a,b):
    x,y=a
    u,v=b
    return Frame((x+u)*.5,(y+v)*.5,0,atan2(v-y,u-x)),hypot(v-y,u-x)

def wall(f,w,lo,hi,m=BRICK):
    # Exactly 320 mm, the wall skin recognised by fenestration.js.
    f.b(m,0,0,(lo+hi)*.5,w,.32,hi-lo,True)

def windows(f,x,a,b,w,rng,frame=IRON,half=False,stone=True):
    h=b-a;z=(a+b)*.5
    f.panel('Ink',x,-.175,z,w+.135,h+.135)
    f.panel(rng.choice(('Glass0','Glass1','Glass1','Glass2','Glass3','Glass3')),x,-.185,z,w,h)
    for sign in (-1,1):
        f.b(STONE if stone else frame,x+sign*(w*.5+.049),-.201,z,.091,.083,h+.18)
        f.panel(frame,x+sign*(w*.5-.02),-.237,z,.049,h+.02)
    f.b(frame,x,-.221,z+.032*h,w,.079,.067)
    f.panel(frame,x,-.223,b-.018,w,.055)
    f.panel('Shade',x,-.179,b+.065,w+.154,.060)
    f.b(ASH if stone else frame,x,-.213,a-.039,w+.194,.134,.081)
    if half:f.b(frame,x,-.223,z,.048,.081,h)
    # A few window-mounted fan units on the brick tower.
    if stone and rng.random()<.054:
        x+=.342*w
        f.b('Grey',x,-.426,a+.166,.49,.51,.33)
        f.panel(DARK,x,-.69,a+.166,.426,.274)
        for j in range(6):f.panel('Grey',x,-.696,a+.07+j*.038,.399,.013)

def casing(f,x,a,b,w,hue=ASH):
    for s in (-1,1):
        f.b(hue,x+s*(w+.14)/2,-.211,(a+b)*.5,.14,.133,b-a)
    f.b(hue,x,-.208,b+.07,w+.28,.14,.14)

def sliding(f,x,z,w,height,count,modern=False):
    # Closed leaves with an integral collision backing. Recess the generic
    # outdoor portal behind this face, keeping its world anchor unmodified.
    a=f.wall(x,0,z)
    m=TRIM if modern else 'Lerner_Aluminium'
    s=w/count
    a.b(IRON,0,-.179,height/2,w+.03,.036,height)
    for i in range(count):
        u=(i+.5-count*.5)*s
        t=.016 if 0<i<count-1 else 0
        a.panel('Glass0' if i%2 else 'Glass3',u,-.205-t,height*.52,s-.103,height-.228)
        for sign in [-1,1]:
            a.b(m,u+sign*(s-.06)/2,-.235-t,height/2,.06,.075,height)
        for v,h in [(.091,.182),(height-.055,.11)]:
            a.b(m,u,-.235-t,v,s,.074,h)
        if i in (count//2-1,count//2):
            a.b(m,u,-.237-t,height*.447,s,.076,.127)
    a.b(m,0,-.246,height+.066,w+.108,.123,.132)
    a.b('Steel',0,-.267,.008,w+.29,.259,.02)
    a.b(DARK,0,-.334,height+.023,.283,.087,.062)
    for s in (-1,1):
        a.b(m,s*(w+.062)*.5,-.228,height*.5,.082,.134,height)

def bands(f,w,lo,hi,num,m):
    for i in range(1,num):
        f.panel(m,(-.5+i/num)*w,-.164,(lo+hi)/2,.012,hi-lo)

def main_entry(rng):
    # Curved pavilion, with the masonry sign return beside the sliders.
    p=ROTUNDA
    for j,(a,b) in enumerate(pairwise(p)):
        f,w=segment(a,b)
        cap=10.148 if j<5 else 9.59
        wall(f,w+.055,5.43,cap,'CutStone')
        f.b(ROSE,0,-.18,5.91,w+.078,.118,.54)
        f.b(ASH,0,-.189,cap-.068,w+.089,.092,.137)
        f.b(ASH,0,-.164,8.455,w+.065,.048,.052)
        if j!=7:
            windows(f,0,6.025,8.237,w-.43,rng,TRIM,True,False)
            for s in [-1,1]:f.b(TRIM,.258*s*(w-.43),-.231,7.13,.042,.083,2.21)
            f.b(TRIM,0,-.245,7.91,w-.429,.064,.051)
            f.panel('Glass1',0,-.18,8.963,.826,.733)
            for s in [-1,0,1]:
                f.b(TRIM,s*.424,-.216,8.963,.049,.096,.761)
                f.b(TRIM,0,-.216,8.963+s*.367,.885,.096,.048)
        for s in (-1,1):
            for k in range(3):f.panel('Shade',s*(w/2-.063-k*.033),-.175,8.841,.012,.74)
    f,w=segment((48.8,272.17),(48.8,276.04))
    wall(f,w,5.48,9.54,'CutStone')
    f.b(ROSE,0,-.194,5.926,w,.121,.581)
    f.b(ASH,0,-.195,8.491,w,.081,.071)
    f.panel('Glass1',-.89,-.182,8.95,.783,.713)
    for s in (-1,1):
        for j in range(4):f.panel('Shade',.436+s*(.766+.048*j),-.167,7.344,.017,2.24)
    logo=f.wall(.436,-.173,0)
    logo.b(STONE,0,.002,7.345,1.48,.02,2.211)
    for j,(line,width,h) in enumerate([('THE',.254,.079),('FU FOUNDATION',1.16,.092),('SCHOOL',.576,.091),('OF',.175,.068),('ENGINEERING',1.01,.102),('AND',.286,.072),('APPLIED SCIENCE',1.263,.096)]):
        _text(logo,line,0,-.022,7.81-.117*j,width,h,DARK,4)
    for s in (-1,1):
        logo.stroke(DARK,-s*.091,6.829,s*.081,7.016,-.022,.023)
        logo.b(DARK,s*.081,-.029,7.014,.112,.025,.031,turn=0)
        logo.stroke(DARK,s*.126,8.127,s*.078,7.946,-.022,.026)
        logo.stroke(DARK,s*.126,8.127,s*.034,8.057,-.022,.024)
        logo.sphere(BRONZE,s*.126,-.023,8.127,.023,n=6)
    logo.stroke(DARK,0,8.177,0,7.933,-.024,.027)
    logo.b(DARK,0,-.022,7.943,.192,.024,.036)
    # The roof is two interlocking height steps on the actual building.
    poly('Roof',PAVILION,9.44,.129,True)
    poly('Roof',PAVILION.intersection(rect(36,265,45.08,276.05)),9.566,.58,True)
    a,w=segment((36.78,276.03),p[0])
    wall(a,w,5.46,10.15,'CutStone')
    windows(a,0,6.04,8.24,3.105,rng,TRIM,True,False)
    a,w=segment((36.78,276.03),(37.52,276.03))
    wall(a,w,5.46,10.15,'CutStone')
    f=Frame(51.04,276.03,0)
    sliding(f,0,5.78,3.98,2.519,4,True)
    for i in (-1,1):
        f.b(ROSE,i*2.122,-.192,7.101,.065,.073,2.617)
        f.b(ASH,i*1.517,-.181,8.919,1.093,.049,.856)
        for j in range(3):f.panel(STONE,i*(1.144+j*.36),-.212,8.919,.337,.828)
        f.panel('Glass4',i*.49,-.183,8.919,.922,.818)
        f.panel('Shade',i*.49,-.207,8.919,.016,.818)
        f.panel('Shade',i*.49,-.207,8.919,.92,.016)
    f.b(STONE,0,-.247,8.479,4.376,.113,.179)
    _text(f,'SEELEY W. MUDD BUILDING',0,-.308,8.479,2.143,.108,DARK,5)
    f.b(ALL,2.205,-.245,8.13,.156,.098,.085)
    f.sphere(ALL,2.205,-.302,8.095,.084,n=10)
    f.sphere(DARK,2.205,-.347,8.083,.055,n=8)
    from fairchild_walk import gate
    gate()


def terrace_walk(f,w,rng,door=False):
    wall(f,w,5.49,9.54,'CutStone')
    n=round(w/3.43)
    step=w/n
    for i in range(n):
        x=(i+.5)*step-w/2
        if door and i==n//2:
            sliding(f,x,5.742,2.809,2.468,2,True)
            continue
        windows(f,x,5.939,8.087,step-.439,rng,ALL,True,False)
        f.panel('Glass1',x,-.19,8.72,step*.277,.711)
        f.panel(ALL,x,-.207,8.72,.038,.723)
        f.panel(ALL,x,-.207,8.72,step*.28,.039)
        for side in (-1,1):f.panel(ASH,x+side*step*.263,-.169,8.713,.015,1.01)
        f.b('Grey',x,-.269,8.095,step-.115,.201,.09)
        f.b(ALL,x+step*.44,-.342,7.971,.18,.241,.108)
    f.b(ASH,0,-.165,9.486,w,.143,.107)
    f.b(ASH,0,-.173,8.232,w,.056,.047)
    bands(f,w,8.21,9.411,n,'Shade')

def tower(rng):
    for n,a,b in [
        (22,(37.52,SOUTH),(112.53,SOUTH)),
        (22,(112.53,296.865),(37.52,296.865)),
        (6,(112.53,SOUTH),(112.53,296.865)),
        (6,(37.52,296.865),(37.52,SOUTH))]:
        f,w=segment(a,b)
        wall(f,w,10.17,43.31)
        pitch=3.354 if n==22 else 3.352
        for j,z in enumerate(ZS[MUDD][5:14]):
            for k in range(n):
                x=(k+.5-n*.5)*pitch
                u,v,_=f.p(x,0,0)
                # Fairchild abuts the tower directly. The elevated bridge
                # meets the west facade between the ninth and tenth levels.
                if v<276 and 53.785<u<71.13:continue
                if u<38 and 286.48<v<291.56 and 25.1<z<31.55:continue
                windows(f,x,z+.822,z+2.665,1.402,rng)
        f.b('BrickClaret',0,-.213,10.272,w+.137,.153,.203)
        f.b(ASH,0,-.217,43.22,w+.196,.144,.096)
        f.b('Shade',0,-.199,43.109,w+.132,.104,.084)
    # Deep, open-ended recesses between the entrance level and tower.
    for a,b in [((112.53,296.865),(37.35,296.865)),((112.53,276.03),(112.53,296.865)),((37.35,296.865),(37.35,276.03))]:
        f,w=segment(a,b)
        wall(f,w,5.48,10.17,'Shade')
        n=round(w/3.339)
        for j in range(n):
            x=(j+.5)*w/n-w/2
            windows(f,x,6.42,9.286,w/n-.642,rng,IRON,False,False)
            f.b(ROSE,x-w/n/2,-.317,7.967,.571,.432,4.402)
        f.b(ASH,0,-.228,9.971,w,.253,.389)
    # Closed four-leaf entrance, four-storey link to Fairchild and the garden.
    f,w=segment((48.8,276.03),(81.66,276.03))
    wall(f,w,5.45,10.17,'CutStone')
    f,w=segment((81.66,276.03),(98.65,276.03))
    terrace_walk(f,w,rng)
    f.b(BRICK,0,0,9.855,w,.321,.63,True)
    f,w=segment((98.65,276.03),(112.53,276.03))
    wall(f,w,5.478,10.17,BRICK)
    # Soffit across the recessed lobby and garden.
    poly('CutStone',TOWER.difference(LOBBY),9.916,.254,True)
    main_entry(rng)

def stone_portal(f,z):
    m='Garden shadow'
    sliding(f,0,z,3.81,2.648,4)
    for i in (-1,1):
        f.b(m,i*2.254,-.284,z+2.412,.569,.312,4.853)
        f.b(ASH,i*2.598,-.186,z+2.412,.106,.111,4.84)
        f.b(ASH,i*2.254,-.35,z+.214,.597,.322,.478)
        for j in range(1,6):
            f.panel('Shade',i*2.254,-.451,z+j*.783,.58,.024)
    f.b(m,0,-.305,z+3.99,4.08,.315,1.913)
    _text(f,'ENGINEERING CENTER',0,-.477,z+3.56,3.53,.227,'Ivory',6)
    _text(f,'COLUMBIA UNIVERSITY',0,-.478,z+3.976,2.903,.142,'Ivory',6)
    f.b('Steel',0,-.847,z+2.937,4.14,1.501,.158)
    f.b(IRON,0,-1.58,z+2.955,4.19,.071,.165)
    for x in (-1.55,-.53,.53,1.55):f.b('Lamp',x,-1.047,z+2.854,.21,.21,.018)

def street_base(rng):
    # Granite-clad, paired window groups on West 120th Street.
    north=Frame(60.03,300.78,0,pi)
    for a,b in [((117.87,300.78),(37.35,300.78)),((117.87,276.03),(117.87,300.78))]:
        f,w=segment(a,b)
        wall(f,w,-11.27,5.699,'BrickClaret')
        is_north=w>30
        centres=([f.x-(40.45+k*6.55) for k in range(12)] if is_north else [-9.654,-3.304,3.046,9.396])
        for j,x in enumerate(centres):
            if is_north and j==3:continue
            if is_north and j==4:
                f.b('Garden shadow',x,-.204,-.441,5.146,.092,9.536)
                f.b(ROSE,x,-.259,.462,4.66,.067,6.052)
                continue
            for u in (-1.011,1.011):
                for lo in (-5.029,-.761,3.223):
                    windows(f,x+u,lo,lo+1.91,1.225,rng,IRON,False,False)
            for z,h in [(-6.22,2.26),(-1.916,2.24),(2.197,2.031)]:
                f.b('Garden shadow',x,-.19,z,3.92,.073,h)
            for u in [-1.793,0,1.793]:
                f.b('Garden shadow',x+u,-.194,-.804,.309 if u else .605,.108,12.13)
            f.b(ASH,x,-.204,5.279,3.927,.096,.228)
        f.b(ASH,0,-.176,5.548,w,.157,.189)
        f.b(ASH,0,-.173,-7.675,w,.131,.43)
        f.b(ROSE,0,-.162,6.072,w+.171,.248,.916)
        f.b(ASH,0,-.177,6.587,w+.229,.319,.102)
        bands(f,w,5.635,6.535,len(centres)*3,'Shade')
    stone_portal(north,-6.83)
    wall(Frame(37.35,288.405,0,-pi/2),24.75,-11.27,5.69)
    wall(Frame(77.61,276.03,0),80.52,-11.27,5.695)
    ledge=MASS.difference(LOBBY.buffer(.011))
    poly('Roof',ledge,5.527,.169,True)
    for k in range(11):
        box('Grey',112.53-(2*k+1)*75.18/23,297.327,7.951,.636,.718,4.312)
        box('CutStone',112.53-(2*k+1)*75.18/23,297.33,10.093,.683,.821,.09)

def parapet(polyline,top,depth=.195,m=ASH):
    for e in edges(polyline):
        e.block(m,0,.027,top-.198,e.w+.14,depth,.359)
        e.block('Grey',0,.023,top-.021,e.w+.221,depth+.078,.055)

def roof_screen(f,n,w):
    # Raised continuous rim on the east and north edges, with individual
    # louvred panels. Roof runners and a continuous upstand sit behind it.
    f.b('Steel',0,.328,44.737,w,1.17,2.854)
    f.b(ASH,0,.322,46.186,w+.04,1.226,.094)
    for x in bay_centers(-w/2,w/2,n):
        f.b(IRON,x,-.274,45.238,w/n-.21,.051,1.411)
        f.b('Grey',x,.295,46.231,w/n-.167,.944,.051)
        for j in range(4):f.panel('Steel',x,-.318,44.769+j*.273,w/n-.211,.064)

def rooftop():
    # Roof equipment and lifelines follow the orthophoto rather than a
    # single bounding box. Five distinct fans run parallel to 120th Street.
    group(MUDD+' • Mechanical')
    for p,base,cap in [(TOWER,43.31,44.395),(LOFT,50.66,50.921),(STACK,62.24,62.648)]:
        poly('Roof',p,base-.159,.159,True)
        for e in edges(p):
            e.block('Grey',0,.012,(cap+base)/2,e.w+.131,.264,cap-base)
            e.block('CutStone',0,.061,cap,e.w+.252,.325,.094)
    for p,a,b in [(LOFT,43.31,50.66),(STACK,50.66,62.24)]:
        for e in edges(p):
            e.block('Steel',0,0,(a+b)/2,e.w,.32,b-a,True)
            n=max(1,round(e.w/2.06))
            for i in range(n):
                x=(i+.5)*e.w/n-e.w/2
                e.block('Grey',x-e.w/n*.5,.219,(a+b)/2,.093,.175,b-a)
                if i%4!=2:
                    e.panel(IRON,x,.18,b-2.33,e.w/n-.182,3.175)
                    for j in range(11):e.panel('Steel',x,.199,b-3.79+j*.283,e.w/n-.166,.114)
    box('Steel',95.188,291.176,45.926,21.225,6.70,5.236,collision=True)
    for j in range(5):
        x,y=86.738+j*4.222,291.176
        box('Grey',x,y,48.716,4.163,6.739,.347)
        cone('Metal',x,y,48.876,1.88,1.88,.267,24)
        cone(IRON,x,y,49.007,1.665,1.785,.141,24)
        cone('Grey',x,y,49.182,.378,.219,.297,10)
        for k in range(9):
            a=2*pi*k/9+j*.713
            box('Steel',x+.953*cos(a),y+.953*sin(a),49.111,1.375,.25,.052,a+.238)
        for side in (-1,1):
            box('Grey',x,y+side*3.378,46.137,4.111,.147,4.09)
            for i in range(10):box('Metal',x,y+side*3.471,44.483+i*.37,3.78,.082,.119)
            box('Grey',x+side*2.035,y,46.152,.11,6.792,5.659)
    for x in (85.058,91.65,98.21,105.0):
        for y in (277.43,284.796):
            box('Grey',x,y,46.131,1.017,1.003,5.687)
        rod('Steel',(x,277.16,49.927),(x,285.01,49.927),.559,8)
    for y in (277.36,284.68):
        rod('Steel',(81.81,y,49.919),(105.63,y,49.919),.51,8)
    for x in bay_centers(86.62,103.55,4):
        for y in (281.74,279.56):
            box('Steel',x,y,43.751,3.958,2.113,.928)
            for k in range(3):
                cone(IRON,x+k*1.205-1.206,y,44.272,.549,.524,.174,10)
    for x in (58.95,63.24,67.445):
        for y in (277.256,283.66):
            box('Steel',x,y,62.41,2.464,2.138,.385)
            cone(ASH,x,y,62.762,1.031,.996,.414,10)
            cone(IRON,x,y,62.991,.816,.826,.067,10)
    for x in (56.14,57.02,68.97):
        cone('Steel',x,276.368,58.176,.292,.274,15.521,10)
        cone(IRON,x,276.368,65.911,.236,.237,.062,10)
    roof_screen(Frame(75.025,296.976,0,pi),23,75.33)
    roof_screen(Frame(112.736,285.949,0,pi/2),7,21.965)
    # Service gallery under the north screen, 1 m above the main roof.
    box('Grey',60.975,295.161,43.782,46.94,1.923,1.075)
    box('Grey',75.038,297.302,10.034,75.12,.711,.159)
    for y in (275.873,):
        for j in range(23):
            x=39.046+j*3.286
            if y<282 and 50<x<74:continue
            box('Steel',x,y,44.593,2.706,1.301,2.731)
            box('Grey',x,y,45.957,2.769,1.36,.184)
            box(IRON,x,y,46.052,2.18,1.061,.088)
    for x in (37.725,112.303):
        box('Grey',x,285.934,43.82,.427,21.837,1.067)
    for k in range(4):
        box('Steel',109.57,289.657+1.458*k,44.771,3.292,1.29,2.975)
        box('Grey',109.57,289.657+1.458*k,46.26,3.35,1.33,.084)


def bay_centers(a,b,n):
    return [a+(j+.5)*(b-a)/n for j in range(n)]

def stripes(f,w,lo,hi,typ=0):
    for z in (lo+.27,lo+.81,hi-.42):
        f.b('Sand',0,-.18,z,w,.06,.103 if not typ else .142)

def roll_gate(f,x,z,w,h):
    f=f.wall(x,0,z)
    casing(f,0,-.08,h,w,ASH)
    f.b(IRON,0,-.189,h*.5,w,.055,h)
    for i in range(25):
        f.b('Steel',0,-.224,h*(i+.5)/25,w-.076,.032,h/25-.017)
    for i in (-1,1):
        f.b(METAL,i*(w/2-.065),-.228,h/2,.132,.099,h)
        f.b(ASH,i*(w/2+.112),-.197,h*.5,.173,.107,h+.393)
    f.b(IRON,0,-.332,h+.24,w+.442,.491,.235)
    f.b(IRON,0,-.215,-.14,w,.067,.331)

METAL='Metal'
def lower(rng):
    group(ET+' • Facade')
    # The Grove service court sits 10 to 14 metres below campus.
    # Narrow buff-brick lower windows, a strip of red brick and paired
    # transoms at the upper lab level. No tunnel interior is modelled.
    f,w=segment((77.14,248.30),(98.65,248.30))
    wall(f,w,-11.23,1.54,'Sand')
    wall(f,w,1.54,5.74,'BrickRose')
    for i,x in enumerate(bay_centers(-10.296,10.296,12)):
        for v in [-5.174,-1.226]:
            if i>=9 and v<0 and v<-4:continue
            windows(f,x,v,v+2.063,1.031,rng,IRON,False,False)
    stripes(f,w,1.54,5.74)
    for i,x in enumerate([-8.572,-5.143,-1.714,1.714,5.143,8.572]):
        windows(f,x,2.871,4.388,1.351 if i%3!=1 else 2.491,rng,ALL,True,False)
    roll_gate(f,-2.42,-8.081,4.862,2.697)
    f.b(IRON,8.02,-1.727,-1.92,4.122,3.344,.126)
    for k in range(25):
        f.b('Steel',6.077+k*.161,-1.738,-1.828,.044,3.32,.058)
    for u in (6.112,9.958):
        f.b(IRON,u,-3.35,-3.703,.113,.115,3.666)
    f,w=segment((98.65,248.3),(98.65,235.24))
    wall(f,w,-11.23,1.54,'Sand');wall(f,w,1.54,5.74,'Brick')
    stripes(f,w,1.54,5.74)
    for i,x in enumerate(bay_centers(-6.121,6.121,7)):
        windows(f,x,-1.226,.837,1.027,rng,IRON,False,False)
        windows(f,x,2.813,4.529,1.089,rng,ALL,True,False)
    roll_gate(f,241.77-242.76,-4.938,7.012,3.404)
    # Amsterdam Avenue. The light brick courses pass above the service doors.
    f,w=segment((117.87,235.24),(117.87,276.03))
    wall(f,w,-11.23,1.54,'Sand');wall(f,w,1.54,5.74,'BrickRose')
    stripes(f,w,1.54,5.74)
    for x in bay_centers(-19.844,19.844,21):
        y=f.y+x
        if abs(y-242.76)>4.422 and abs(y-266.719)>3.114:
            windows(f,x,-1.262,.865,1.081,rng,IRON,False,False)
            if y>258 and abs(y-266.719)>3.31:windows(f,x,-4.811,-2.866,1.087,rng,IRON,False,False)
        windows(f,x,2.803,4.598,1.164,rng,IRON,True,False)
    for y,z,w0,h in [(242.76,-4.94,6.97,5.614),(266.719,-6.333,4.872,4.761)]:
        roll_gate(f,y-f.y,z,w0,h)
        for k in [-1,1]:
            cone('Garden shadow',118.455,y+k*(w0/2+.137),z-.511,.069,.084,1.455,10)
            cone('Brass',118.455,y+k*(w0/2+.137),z+.942,.084,.057,.097,10)
    wall(Frame(108.26,235.24,0),19.22,-11.23,5.74)
    # Remaining party walls below the CS building.
    for a,b in [((77.14,269.85),(77.14,248.3)),((70.24,276.03),(70.24,269.85)),((70.24,269.85),(77.14,269.85))]:
        f,w=segment(a,b)
        wall(f,w,-11.23,5.74,'BrickClaret')
    poly('Roof',BASE,5.536,.17,True)

def science(rng):
    group(CS+' • Facade')
    for a,b in [((81.66,258.73),(81.66,276.03)),((98.65,276.03),(98.65,258.73)),
                ((98.65,258.73),(81.66,258.73))]:
        f,w=segment(a,b)
        terrace_walk(f,w,rng,a[0]==98.65 and a[1]>275)
    for a,b in [((77.14,269.85),(77.14,248.3)),((70.24,276.03),(70.24,269.85)),
                ((70.24,269.85),(77.14,269.85)),((98.65,248.30),(98.65,235.24)),
                ((98.65,235.24),(117.87,235.24)),((117.87,276.03),(112.53,276.03))]:
        f,w=segment(a,b)
        wall(f,w,5.74,9.509,'BrickRose')
        if a==(98.65,248.30):
            for x in bay_centers(-6.16,6.16,7):windows(f,x,6.684,8.811,1.193,rng,ALL,True,False)
    f,w=segment((77.14,248.30),(98.65,248.30))
    wall(f,w,5.74,9.225,'Brick')
    for i,x in enumerate(bay_centers(-9.968,9.968,7)):
        windows(f,x,6.591,8.314,1.638,rng,ALL,True,False)
    f,w=segment((117.87,235.24),(117.87,276.03))
    wall(f,w,5.74,9.479,'Brick')
    for i,x in enumerate(bay_centers(-19.3,19.3,16)):
        windows(f,x,6.575,8.914,1.588,rng,ALL,True,False)
    # College-side single storey corridors. Roof levels and the crown
    # of the bow window are independent of the upper, narrower CS slab.
    poly('Roof',COURT.difference(CS5),9.273,.197,True)
    for polyline,z in [(rect(81.81,251.09,102.34,257.69),9.994),(rect(86.03,255.853,95.67,258.953),10.869)]:
        poly('Roof',polyline,9.458,z-9.458)
        parapet(polyline,z+.105,.108)
    curve=Polygon([(86.07,258.621),(95.39,258.621),(95.372,258.893),
                   (93.272,259.312),(90.75,259.49),(88.411,259.367),(86.06,258.974)])
    poly('Grey',curve,8.623,2.241)
    parapet(curve,10.984,.113)
    for x in [82.962,85.32,87.72,90.182,92.451,94.655,96.6,98.75]:
        box('Steel',x,254.17,10.09,.079,6.083,.071)
    for e in edges(CS5):
        f=Frame(e.x,e.y,0,e.a)
        wall(f,e.w,9.48,12.91,'Brick')
        if e.w<3.5 or e.y>274:continue
        n=max(1,round(e.w/3.04))
        for x in bay_centers(-e.w*.5,e.w*.5,n):
            windows(f,x,10.299,12.197,min(1.81,e.w/n-.372),rng,ALL,True,False)
        f.b('BrickClaret',0,-.193,12.591,e.w,.09,.206)
    group(CS+' • Roof')
    poly('Roof',CS5,12.798,.163,True)
    parapet(CS5,13.693,.231,'BrickClaret')
    for j in range(3):
        x=104.03+j*4.284
        for k in range(9):
            box('Grey',x,238.65+k*3.735,12.993,4.218,3.683,.062)
    for x,y,a,b in [(102.864,251.81,2.526,5.456),(99.18,247.92,1.005,1.011),(109.58,273.65,3.816,1.558)]:
        box('Steel',x,y,13.44,a,b,1.002)
        box('Grey',x,y,13.958,a+.113,b+.123,.067)
    for x in bay_centers(104,117.8,8):
        box('Brass',x,272.202,13.799,.036,.036,1.405)
    for z in (13.95,14.467):box('Brass',110.93,272.202,z,13.675,.047,.047)

def refine(scene):
    buildings={b['name']:b for b in scene['buildings'] if b['name'] in HALLS}
    assert len(buildings)==3
    # The engineering terrace parcel includes an open, lower court.
    # No pre-existing interior furniture or slab may bridge the void.
    keep=[m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in buildings]
    for name,b in buildings.items():
        b['z']=list(ZS[name])
        b['survey_datum_m']=40.5
        b['ground']=5.78 if name==MUDD else 5.74
        b['level_polygons']=[ring(p) for p in PLANS[name]]
        assert len(PLANS[name])==len(b['levels']) and all(p.is_valid for p in PLANS[name])
    buildings[MUDD]['door']=[51.04,276.03,5.78]
    buildings[CS]['door']=[98.65,267.38,5.74]
    with _capture() as pieces:
        rng=Random(777076)
        for name,b in buildings.items():
            for i,(label,p) in enumerate(zip(b['levels'],PLANS[name])):
                group(name+' • Level '+label)
                poly('Terrazzo' if label==b['entry'] else 'Floor',p,b['z'][i]-.178,.178,True)
        group(MUDD+' • Facade')
        street_base(rng)
        tower(rng)
        rooftop()
        lower(rng)
        science(rng)
    for s in scene['spawns']:
        name=s.get('building')
        if name not in buildings:continue
        i=buildings[name]['levels'].index(s['level'])
        s['z']=ZS[name][i]
        if name==ET:s['y']=255.28
        assert shapely.contains_xy(PLANS[name][i],s['x'],s['y']),s
    # Millimetre rounding can collapse thin serifs and polar rings.
    for m in pieces.values():
        if m['material'] not in (ALL,DARK,BRONZE,'Ivory'):continue
        v=np.reshape(m['vertices'],(-1,3));ix=np.reshape(m['indices'],(-1,3))
        a,b,c=v[ix].transpose(1,0,2)
        m['indices']=ix[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-10].ravel().tolist()
    scene['meshes']=keep+[m for m in pieces.values() if m['indices']]
    return scene
