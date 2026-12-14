"""Mudd approach at the campus datum. See output/loggia27/README.md.
Use the 2017 returns to locate the upper wall, not as a ground-floor footprint.
The loggia and the ceiling fall are estimated from the south and west views.
"""
from math import pi,sin,cos
from random import Random
from geom import box, cone, rod, quad
from landmarks import Frame, _text, GLASS, ASH, LIGHT, DARK, STONE
from schapiro_court import AL,TILE,JOINT,wall,screen,pane,tiles,slab,W

def colonnade():
    # Six pairs on the long west front. The three deep windows on the
    # perpendicular front above the name are deliberately not repeated.
    f=Frame(47.823,269.731,0,-pi/2)
    step=40.48/6
    wall(f,0,40.48,11.37,43.92,TILE)
    for i in range(6):
        a=i*step
        for j in range(7):
            z=11.40+j*4.26
            c=a+step*.5
            tiles(f,a,a+step,z,z+1.29,4,1)
            tiles(f,a,a+1.23,z+1.29,z+4.26,1,2)
            tiles(f,a+step-1.23,a+step,z+1.29,z+4.26,1,2)
            pane(f,c,z+2.753,step-2.59,2.835,i+j,'split')
            f.b(AL,c,-.24,z+1.292,step-2.37,.16,.079)
        screen(f,a,a+step,41.23,43.82,4,[42.4],GLASS,v=-.216)
    f.b(AL,20.24,-.163,11.34,40.48,.183,.114)
    # Deep window reveal and setback visible from the statue.
    g=Frame(54.775,269.73,0,-pi/2)
    wall(g,0,42.24,5.52,11.6,"Band")
    g.b("Stony rose",21.11,-.22,5.99,42.24,.184,.482)
    for i in range(7):
        a=i*6.033
        c=a+3.016
        screen(g,a+.214,a+5.819,6.32,9.438,3,[7.89,8.67],GLASS)
        g.b(AL,c,-.268,6.259,5.672,.257,.09)
        # Frosted campaign panels on the two north bays. Unreadable
        # poster art is represented by colour fields, not photo decals.
        if i<2:
            g.panel('Porcelain',c,-.287,7.89,5.54,3.056)
            for j in range(11):
                g.panel('Court pearl',c,-.301,6.405+j*.134,5.535,.012)
            _text(g,'COLUMBIA  ENGINEERING',c,-.312,7.193,4.66,.311,'Prussian')
            _text(g,'The Fu Foundation School of Engineering and Applied Science',c,-.313,6.884,4.47,.109,'Prussian')
            g.b('Metal',c,-.335,7.89,.053,.071,3.056)
            for z in (7.89,8.67):
                g.b('Metal',c,-.335,z,5.58,.064,.056)
    for i in range(8):
        u=i*6.033
        g.b('Band',u,-.285,7.681,.455,.742,4.041,True)
        g.b('CutStone',u,-.666,7.681,.41,.032,3.965)
        g.b('Granite',u,-.303,5.838,.484,.768,.19)
    # The pale soffit climbs towards the open edge. Model actual triangles
    # for shadows, collision and the rain height field.
    def z(x):return 11.31-(x-47.74)*.241
    a,b=47.72,54.79
    for j in range(24):
        y=229.246+j*40.5/24
        for x,t in [(a,51.49),(51.49,b)]:
            q=y+40.5/24
            quad('Porcelain',(x,y,z(x)),(x,q,z(x)),(t,q,z(t)),(t,y,z(t)),True)
            W.r('Grey',(x,y,z(x)-.01),(t,y,z(t)-.01),.011,5)
        if j%2==0:spotlight(51.48,y+.84,z(51.48))
    W.r('Grey',(51.49,229.29,z(51.49)),(51.49,269.72,z(51.49)),.014,5)
    for y in (229.265,269.74):
        quad('Band',(a,y,z(a)),(b,y,z(b)),(b,y,13.52),(a,y,13.52),True)
    # Infill over the kink at the south entrance, away from the footway.
    slab('Band',47.75,54.84,226.6,229.28,9.55,9.75,True)
    slab('Band',52.55,54.84,220.5,226.64,9.55,9.75,True)
    g.b("Granite",21.1,-.047,9.622,42.24,.285,.26)

def spotlight(x,y,h):
    cone('Steel',x,y,h-.066,.078,.078,.062,10)
    rod('Steel',(x,y,h-.03),(x,y,h-.182),.02,6)
    rod('Court pearl',(x-.053,y,h-.122),(x+.079,y,h-.288),.065,12)
    rod('Lamp',(x+.079,y,h-.288),(x+.085,y,h-.3),.051,12)

def gate():
    # End bay. A vertical beam hangs above eye level where the colonnade
    # overlaps the circular vestibule. Skylight slots between the ribs.
    f=Frame(54.775,275.98,0,-pi/2)
    wall(f,0,6.24,5.57,9.78,'CutStone')
    f.b('Stony rose',3.09,-.213,5.951,6.18,.179,.425)
    f.b(AL,3.09,-.19,8.43,6.18,.064,.037)
    f.panel('Metal',3,-.17,8.958,.96,.734)
    for i in range(10):f.panel(AL,2.55+i*.096,-.182,8.958,.031,.732)
    for i in range(4):
        c=.998+i*1.378
        f.b(AL,c,-.221,7.291,1.28,.111,1.99)
        f.panel('Ivory',c,-.28,7.291,1.197,1.912)
        for j in range(4):
            for k in range(2):
                f.panel(['Prussian','Engineering blue','Porcelain','Steel','Glass1','Gilt'][(i*3+j+k*k+j*k)%6],
                        c+(k-.5)*.562,-.287,7.944-.435*j,.54,.413)
        f.panel('Prussian',c,-.293,6.446,1.103,.086)
    # Thin board lights and small fixings on the exposed side of the beam.
    x=48.19
    slab('Band',x-.083,x+.083,269.58,275.18,9.774,10.737,True)
    for i in range(5):
        y=269.77+i*1.324
        slab('CutStone',x-.07,49.4,y-.148,y+.148,10.58,11.294,True)
        for a in (x-.107,x+.109):
            box('Steel',a,y,10.144,.038,.533,.358)
            for j in (-1,0,1):
                for k in (-1,1):box('Dark steel',a+(.024 if a>x else -.024),y+j*.181,10.144+k*.108,.032,.032,.035)
    a,b=49.16,54.8
    def z(x):return 11.25-(x-a)*.284
    for j in range(4):
        y=269.7+j*1.38
        q=y+1.38
        quad("Porcelain",(a,y,z(a)),(a,q,z(a)),(b,q,z(b)),(b,y,z(b)),True)
        W.r("Grey",(a,y,z(a)),(b,y,z(b)),.012,5)
        spotlight(52.1,y+.637,z(52.1))
    quad('Band',(a,275.216,z(a)),(b,275.216,z(b)),(b,275.216,9.48),(a,275.216,9.48))
    box('Band',52.35,275.49,9.513,5.48,.885,.183,collision=True)
