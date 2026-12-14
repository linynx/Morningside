"""Replace only the ten generic campus copper lids. Call after survey_massing.

Sources (all dimensions in metres, x east/y north in the campus grid)
- NYC DoITT CityGML 2014, DA13, output/survey/campus-2014.json.gz
  https://maps.nyc.gov/download/3dmodel/DA_WISE_GML.zip
  Avery, Schermerhorn and Fayerweather have eaves and slopes. The others
  have a single main roof Z. Use that Z as a ridge estimate. All parts of
  the model above existing floor slabs are decorative, not walkable.
- NYS ITS orthoimagery (output/relief/detail.jpg), https://gis.ny.gov/orthoimagery
  Hip lines, orientation, groups of skylights, stacks and dormers traced
  visually. Exact openings, materials, equipment, flashing and seam spacing
  are approximations. No source photography is included in the model.
- DASNY Barnard College, chapter 4 pp.4-4, 4-5, Havemeyer & Mathematics
  https://www.dasny.org/sites/default/files/inline-files/Barnard_College_Neg_Dec_3_10_2015.pdf#page=69
- CUFO copper work and roof detail references
  https://cufo.columbia.edu/news/facade-inspections-and-repair-projects-academic-buildings-during-fall-2020
  https://designconstruct.cufo.columbia.edu/sites/designconstruct.cufo.columbia.edu/files/content/Design%20Requirements/TMP%20SECTION%2007%2061%2013%20-%20STANDING%20SEAM%20METAL%20ROOF.pdf

Floors stay intact. This fixes the proportion and articulation of the
roofs, not floor heights. Where the top ceiling already reaches the survey
ridge or nearly does, constrain pitch rather than burying an upper storey.
Rear lecture halls and the little Hamilton connector retain their high
slabs even though their survey roofs are substantially lower.
"""
from math import atan2, cos, sin, pi, dist
from pathlib import Path
import gzip
import json
from random import Random

from shapely.geometry import Polygon

import geom
from landmarks import Frame
from stonework import _capture

# DoITT ID, nominal ridge elevation (NAVD88), minimum roof rise over the
# existing cornice, weathering index. The nominal value also identifies
# the principal roof when the survey contains higher mechanical elements.
ROOFS = {
    'Avery Hall': (292783, 72.063, 2.88, 2),
    'Dodge Hall': (510053, 71.984, 2.65, 4),
    'Fayerweather Hall': (526972, 71.577, 2.74, 1),
    'Hamilton Hall': (42345, 71.820, 2.98, 3),
    'Havemeyer Hall': (1264159, 72.921, 3.02, 3),
    'Lewisohn Hall': (77434, 72.130, 2.94, 2),
    'Mathematics': (824231, 72.525, 3.08, 1),
    'Philosophy Hall': (165715, 72.314, 2.75, 2),
    'Pulitzer Hall': (586334, 71.494, 3.52, 1),
    'Schermerhorn Hall': (765125, 72.277, 3.14, 2),
}
# The aged oxide finish is matte. Only exposed corners use the reflective
# copper shader. Colors represent the coating before daylight and GI.
TONES = [(113,153,143), (127,166,154), (140,177,163), (151,185,171),
         (163,192,176), (171,199,181), (181,203,184)]
PAN = tuple('Verdigris'+str(i) for i in range(len(TONES)))
TRIM = 'Copper'
BASE = Path(__file__).resolve().parents[1]


def _slope(f, w, top, d, rise, hue, rng):
    """A trapezoidal (or triangular) facet, built up from folded sheets.

    Local +Y runs up the pitch. Split at both hips so no strip bridges a
    ridge and no coincident full-size roof sits underneath the panels.
    """
    widths = ((-w,-top), (-top,top), (top,w))
    for left, right in widths:
        if right-left < .01:
            continue
        count = max(1,round((right-left)/.81))
        for j in range(count):
            a = left + (right-left)*j/count
            b = left + (right-left)*(j+1)/count
            def edge(x):
                u = min(1.,(w-abs(x))/(w-top))
                return x, u*d, u*rise
            p, q = edge(a), edge(b)
            m = PAN[hue+rng.choice((-1,0,0,0,0,0,1))]
            if a == -w:
                f.t(m,(a,0,0),(b,0,0),q)
            elif abs(b-w)<1e-6:
                f.t(m,(a,0,0),(b,0,0),p)
            else:
                f.q(m,(a,0,0),(b,0,0),q,p)
            if a > -w + .01:
                # Single double-sided raised hem for the distant web model.
                f.q(PAN[hue-1],(a,0,0),p,(a,p[1],p[2]+.047),(a,0,.047))
    f.b(TRIM,0,.042,-.049,w*2,.134,.155)
    f.b(PAN[hue],0,.033,.022,w*2+.044,.172,.054)


def _hip(f, w, d, rise, hue, rng, flat=0, inset=None):
    """Half extents w,d, ridge on local X. Optional narrow flat spine."""
    run = inset or d-flat
    end = w-run
    for angle in (0,pi):
        rim = f.wall(0,0,0,angle)
        _slope(rim.wall(0,-d,0), w,end,d-flat,rise,hue,rng)
        _slope(rim.wall(w,0,0,pi/2), d,flat,run,rise,hue,rng)
        for sign in (-1,1):
            rim.r(PAN[hue+1],(w,d*sign,.02),(end,flat*sign,rise+.02),.094,6)
    if flat:
        f.b(PAN[hue],0,0,rise-.038,end*2,flat*2,.076)
        for sign in (-1,1):
            f.r(PAN[hue+1],(-end,flat*sign,rise),(end,flat*sign,rise),.095,6)
    else:
        f.r(PAN[hue+1],(-end,0,rise+.036),(end,0,rise+.036),.127,8)


def _stack(f, x, y, peak, w=1.05, d=1.15):
    """Paired coping courses and a dark flue in each brick stack."""
    f.b('BrickClaret',x,y,peak*.5,w,d,peak)
    f.b('Band',x,y,peak-.31,w+.10,d+.10,.113)
    f.b('Granite',x,y,peak,w+.21,d+.21,.145)
    f.b('Ink',x,y,peak+.085,w-.17,d-.17,.038)


def _lantern(f, x, y, z, w, d):
    k = f.wall(x,y,z)
    k.b('Steel',0,0,-z/2,w,d,z)
    k.b('Metal',0,0,0,w+.12,d+.12,.17)
    k.b('Glass4',0,0,.095,w-.14,d-.14,.065)
    n = max(2,round(w/.66))
    for j in range(1,n):
        k.b('Grey',-w/2+w*j/n,0,.137,.052,d,.042)
    k.b('Grey',0,0,.144,w,.063,.04)


def _dormer(f, x, width, pitch, height=1.5):
    """Window at a slope's lower edge with metal cheeks and pitched cap."""
    k = f.wall(x,1.62,1.62*pitch)
    r = width/2
    k.b(PAN[1],0,.03,height*.48,width,.17,height*1.06)
    k.panel('Ink',0,-.067,height*.5,width-.24,height-.13)
    k.panel('Glass1',0,-.083,height*.5,width-.38,height-.24)
    k.panel('Grey',0,-.092,height*.5,.063,height-.19)
    k.b(TRIM,0,-.045,.022,width+.19,.28,.106)
    k.t(PAN[3],(-r,-.06,height),(r,-.06,height),(0,-.06,height+.39))
    for s in (-1,1):
        # Clips into the main pitch along the roof valley.
        x0 = s*r
        k.t(PAN[2],(x0,0,0),(x0,height/pitch, height),(x0,0,height))
        k.q(PAN[3],(s*(r+.07),-.19,height),(s*(r+.07),height/pitch,height),
            (0,(height+.43)/pitch,height+.43),(0,-.19,height+.43))
        k.r(TRIM,(s*(r+.07),-.19,height),(0,-.19,height+.43),.059,5)


def _simple(b,rise,hue,rng,crest):
    name=b['name']
    # A low link south of Hamilton is already part of the uncut floor
    # plate. Stop the hip at the main hall and keep this deck flat.
    p=Polygon(b['polygon'])
    if name=='Hamilton Hall':
        ring=b['polygon']
        p=Polygon([ring[1],ring[2],ring[3],(117.56,-34.53)])
    corners=list(p.minimum_rotated_rectangle.exterior.coords)
    a,c=max(zip(corners,corners[1:]),key=lambda q:dist(*q))
    angle=atan2(c[1]-a[1],c[0]-a[0])
    if cos(angle)<-.5 or sin(angle)<-.5:
        angle+=pi
    w=dist(a,c)*.5+.245
    d=p.minimum_rotated_rectangle.area/(4*(w-.245))+.245
    f=Frame(*p.minimum_rotated_rectangle.centroid.coords[0],b['z'][-1]+.128,angle)
    # Use the measured north and south hip junctions on the two halls
    # whose CityGML surfaces resolve the longitudinal ridge endpoints.
    run=None
    if name in ("Avery Hall","Fayerweather Hall"):
        ys=[y for x,y,z in crest]
        run=w-(max(ys)-min(ys))*0.5
    _hip(f,w,d,rise,hue,rng,inset=run)
    pitch=rise/d
    if name=='Mathematics':
        _stack(f,10.2,.16,rise+1.75,1.36,1.17)
        for x in (-10.1,-5.45):
            _dormer(f.wall(0,d,0,pi),-x,2.25,pitch,1.29)
        _lantern(f,-.9,2.8,rise-.18,3.3,2.35)
    elif name=='Lewisohn Hall':
        for x in (-11.65,11.55):
            for side in (-1,1):
                _stack(f,x,side*3.65,rise+1.13,1.52,1.18)
        _dormer(f.wall(0,-d,0),0,2.68,pitch)
    elif name=='Dodge Hall':
        for x in (-5.52,3.86):
            _stack(f,x,4.42,rise+1.44,1.29,1.08)
        for x in (-22,-13.35,-4.5,4.5,13.35,22):
            _lantern(f,x,-4.9,rise*.58,1.53,1.13)
            _dormer(f.wall(0,d,0,pi),-x,2.22,pitch,1.27)
    elif name=='Pulitzer Hall':
        for j in range(-5,6):
            _dormer(f.wall(0,-d,0),4.21*j,1.76,pitch,1.76)
            if j not in (1,2,3):
                _dormer(f.wall(0,d,0,pi),-4.21*j,2.32,pitch,1.9)
        _lantern(f,9.55,2.45,rise+.41,4.42,4.95)
    elif name=='Hamilton Hall':
        for x in (-14.15,14.15):
            for y in (-3.22,3.22):
                _stack(f,x,y,rise+1.49,1.27,1.19)
        for x in (-6.16,0,6.16):
            _dormer(f.wall(0,d,0,pi),x,3.21,pitch,1.5)
            _lantern(f,x,-4.83,rise*.62,1.22,1.66)
    elif name=='Avery Hall':
        for x in (-11.87,11.87):
            _lantern(f,x,0,rise+.18,4.45,5.73)
        for x in (-4.75,4.75):
            for y in (-2.35,2.35):
                _lantern(f,x,y,rise-.13,2.74,1.28)
        _lantern(f,0,6.56,rise*.54,4.04,1.93)
        _stack(f,0,-3.95,rise+.43,2.96,2.64)
    elif name=='Philosophy Hall':
        for x in (-9.68,9.68):
            _stack(f,x,.24,rise+1.62,1.39,1.06)
    elif name=='Fayerweather Hall':
        _lantern(f,0,0,rise+.81,9.6,6.13)
        for x in (-11.72,11.72):
            _stack(f,x,-.04,rise+1.1,1.24,1.16)


def _wings(b,rise,hue,rng,crest):
    """Two cross hips, recessed centre range, rear lecture hall drum."""
    west=b['name']=='Havemeyer Hall'
    z=b['z'][-1]+.13
    x,y=(-86.45,189.69) if west else (86.69,189.30)
    f=Frame(x,y,z)
    # Schermerhorn has a 4.67 m flat spine. Havemeyer uses the
    # corresponding profile of the opposite pavilion in the air photo.
    length=44.48 if west else max(x for x,y,z in crest)-min(x for x,y,z in crest)
    _hip(f,29.28,11.09,rise,hue,rng,flat=2.33,inset=29.28-length*.5)
    for s in (-1,1):
        leg=f.wall(22.96*s,-1.04,0,pi/2)
        _hip(leg,12.68,8.92,rise+.19,hue,rng,flat=.13)
    if west:
        for x1 in (-15.7,13.1):
            _stack(f,x1,-4.56,rise+2.36,2.58,2.16)
        _lantern(f,0,0,rise+.23,13.72,3.52)
        _lantern(f,18.7,16.9,rise+.67,7.48,7.83)
    else:
        for x1 in (-1.1,8.03,16.54):
            _lantern(f,x1,0,rise+1.1,3.13,2.3)
        _stack(f,16.3,-3.52,rise+1.85,1.82,1.48)
        for x1 in (6.05,13.45):
            _dormer(f.wall(0,11.09,0,pi),-x1,2.41,rise/8.76)
    # Close the flat decks at the apse and links to the adjoining labs.
    for a,c in zip(b['polygon'],b['polygon'][1:]+b['polygon'][:1]):
        if max(a[1],c[1])>201.87:
            geom.rod(TRIM,(*a,z),(*c,z),.168,6)


def refine(scene):
    rows=json.loads(gzip.decompress((BASE/'output/survey/campus-2014.json.gz').read_bytes()))
    changed=set()
    with _capture() as blocks:
        for b in scene['buildings']:
            name=b['name']
            if name not in ROOFS:
                continue
            bid,target,minimum,hue=ROOFS[name]
            assert b['city_id']==bid
            sampled=[z for rings in rows[str(bid)]['RoofSurface'] for x,y,z in rings[0]]
            ridge=min(sampled,key=lambda z:abs(z-target))
            assert abs(ridge-target)<.05
            rise=max(minimum,ridge-40.5-b['z'][-1]-.128)
            geom.group(name+' • Copper roof')
            fn=_wings if name in ('Havemeyer Hall','Schermerhorn Hall') else _simple
            crest=[pt for rings in rows[str(bid)]['RoofSurface'] for pt in rings[0] if pt[2]==ridge]
            fn(b,rise,hue,Random(bid),crest)
            changed.add(name)
    def replaced(m):
        name,_,part=m['name'].partition(' • ')
        return name in changed and not m['collision'] and (
            part=='Copper roof' or
            (part=='Facade' and m['material'] in ('Copper','CopperDark')))
    scene['materials'].update({key:list(value) for key,value in zip(PAN,TONES)})
    scene['meshes']=[m for m in scene['meshes'] if not replaced(m)]
    scene['meshes'].extend(blocks.values())
    return scene
