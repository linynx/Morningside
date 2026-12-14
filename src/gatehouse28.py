"""Street furniture on Broadway and Amsterdam. 2025 news photo studies.
No interior, controls or access checks. Each booth occupies its real game footprint.
"""
from math import pi
import geom
from stonework import _capture, _weld
from landmarks import Frame, _text
from college_grade import designed
from broadway_gate import IRON, DARK, GOLD
from landform import sample

PANEL='Lacquer Iron'
EDGE='Bole Steel'
SHADOW='Post Iron'
WINDOW='Street Glass'
CAP='Cap Steel'
PLATE='Buff Bronze'
SATIN='Satin Metal'
SOFT='Inox Steel'
PALETTE={PANEL:'292c30',EDGE:'44484b',SHADOW:'15191e',WINDOW:'3f5357',
    CAP:'39393e',PLATE:'c3aa77',SATIN:'b4afa1',SOFT:'838181'}

def black(f):
    """Square pedestal and seam roof. Front looks toward the avenue."""
    f.b(SHADOW,0,0,.034,1.846,1.846,.232,True)
    f.b(PANEL,0,0,1.242,1.724,1.724,2.198,True)
    f.b(EDGE,0,0,.184,1.782,1.782,.069)
    f.b(SHADOW,0,0,.25,1.759,1.759,.059)
    f.b(WINDOW,0,0,1.679,1.741,1.741,1.04)
    for j in range(4):
        g=f.wall(0,0,0,j*pi/2)
        for s in [-1,1]:
            g.b(EDGE,.833*s,-.861,1.244,.094,.061,2.136)
            g.b(SHADOW,.821*s,-.898,1.244,.051,.027,2.115)
            g.b(IRON,.76*s,-.875,.679,.041,.038,.763)
            g.b(PANEL,.754*s,-.885,1.666,.046,.043,1.059)
            if j==1:
                g.b(SHADOW,s*.243,-.879,1.649,.026,.039,1.037)
                g.b(EDGE,s*.223,-.884,1.649,.022,.044,1.035)
            for h in [.356,1.021,2.266]:
                g.sphere(CAP,.811*s,-.918,h,.013,n=6)
        for h in [.324,1.031,1.125,2.164]:
            g.b(EDGE,0,-.879,h,1.5,.037,.037)
        g.b(SHADOW,0,-.91,1.085,1.612,.177,.059)
        g.b(PLATE,0,-.912,1.137,1.605,.172,.014)
        g.b(PANEL,0,-.879,.678,1.429,.024,.608)
        g.b(SHADOW,0,-.887,2.215,1.52,.058,.098)
        if j in (0,2):
            g.b(PLATE,0,-.896,.849,.909,.015,.137)
            _text(g,'Public Safety',0,-.907,.851,.737,.071,SHADOW,3)
        if j==3:
            for k in range(9):g.b(SHADOW,0,-.898,.44+k*.037,.518,.035,.022)
        # Hip roof, raised seams and metal drip trim
        g.t(CAP,(-1.012,-1.012,2.521),(1.012,-1.012,2.521),(0,0,3.067))
        for u in [-1.004,-.507,0,.507]:
            g.r(EDGE,(u,-1.009,2.526),(0,0,3.074),.014,5)
    f.b(EDGE,0,0,2.295,2.04,2.04,.059)
    f.b(PANEL,0,0,2.408,2.021,2.021,.195)
    f.b(SHADOW,0,0,2.517,2.061,2.061,.042)
    f.cylinder(CAP,0,0,3.047,.064,.038,.084)
    f.sphere(EDGE,0,0,3.142,.039)

def twin(f):
    """Flat stainless booth, shared mullion and riveted metal panels."""
    f.b(SHADOW,0,0,.02,2.625,1.538,.304,True)
    f.b(SOFT,0,0,1.233,2.476,1.411,2.13,True)
    f.b(WINDOW,0,0,1.623,2.485,1.422,.988)
    f.b(SATIN,0,0,2.302,2.558,1.516,.058)
    f.b(SOFT,0,0,2.352,2.604,1.554,.047)
    f.b(SATIN,0,0,2.379,2.638,1.588,.024)
    for j in range(4):
        g=f.wall(0,0,0,j*pi/2)
        d=1.246 if j%2 else .719
        for a in ([0] if j%2 else [-.576,.576]):
            r=g.wall(a,-d,0)
            r.b(SHADOW,0,0,.723,1.101,.036,.892)
            r.b(SOFT,0,-.024,.667,.902,.022,.488)
            r.b(SATIN,0,-.045,.667,.866,.023,.462)
            r.b(PANEL,0,-.035,1.628,.034,.045,.99)
            r.b(SATIN,0,-.059,1.628,.019,.022,.99)
            for s in [-1,1]:
                r.b(SATIN,.552*s,-.022,1.156,.07,.081,1.971)
                r.b(PANEL,.509*s,-.047,1.614,.033,.04,.978)
            for z in [1.136,2.109]:
                r.b(SATIN,0,-.054,z,1.047,.059,.043)
            r.b(PLATE,0,-.036,1.011,.634,.017,.108)
            _text(r,'Public Safety',0,-.048,1.009,.535,.053,SHADOW,3)
            for k in range(-3,4):
                for z in [.223,2.188]:r.sphere(EDGE,k*.156,-.032,z,.009,n=5)

def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in PALETTE.items()})
    with _capture() as bins:
        geom.group('Gate • Street furniture')
        for x,y,a in [(-118.67,3.24,-pi/2),(119.23,1.34,pi/2)]:
            black(Frame(x,y,float(designed(x,y)),a))
        twin(Frame(-118.23,99.42,1.157,-pi/2))
    for mesh in bins.values():
        _weld(mesh,sharp=True)
        scene['meshes'].append(mesh)
    return scene
