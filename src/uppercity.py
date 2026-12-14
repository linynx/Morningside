"""Columbia roof and section reconstruction, 2014 survey and 2017 first returns.

Use after commons.refine(), before landform.refine(). The latter will lower
the complete Butler Hall and Social Work models by 2.20 and 16.85 m. Surveyed
heights are normally absolute NAVD88 with 40.5 m subtracted. XY registration
is the same as survey_massing and section_fit. No adjustment to the public
level labels, building footprint, entry coordinate or entrance elevation.

References and approximation notes: output/uppercity/README.md.
"""
from itertools import pairwise
from math import pi, sin, cos
from random import Random
from pathlib import Path
import gzip
import json

import numpy as np
import shapely as shp
from shapely.geometry import Polygon, box as rect

import architecture as arch
import campus_roofs as roofs
import geom
from geom import group, poly, box, cone, rod
from stonework import _capture
from survey_massing import outline, upper

# Index of the roof slab above a group of stories, top of the group
# after grading, GML roof height used to select the projected upper plan.
# No aerial product measures the actual floor-to-floor intervals here.
HAVE = "Havemeyer Hall"
PUP = "Pupin Hall"
PUL = "Pulitzer Hall"
HAM = "Hamilton Hall"
PHIL = "Philosophy Hall"
BUT = "Butler Hall"
SOC = "School of Social Work"
WJ = "William and June Warren Hall"
WC = "William C. Warren Hall"
SCH = "Schapiro CEPSR"
FAIR = "Fairchild Center"
URIS = "Uris Hall"
STEPS = {
    HAVE: ("BrickRed", [(5, 15.48, None), (8, 27.22, 32.42)]),
    HAM:  ("BrickRed", [(2, 5.49, None), (8, 27.24, 31.32)]),
    PHIL: ("BrickRed", [(8, 27.25, None)]),
    PUL:  ("BrickRed", [(9, 27.12, None)]),
    PUP:  ("BrickBrown", [(6, 10.09, None), (15, 39.08, 42.55)]),
    WJ:   ("Grey", [(6, 24.34, None), (10, 43.27, 44.42)]),
    WC:   ("Band", [(3, 6.37, None), (9, 26.20, 26.20), (11, 34.75, 34.75)]),
    BUT:  ("BrickClaret", [(2, 2.11, None), (14, 44.44, 44.44), (15, 47.95, 47.95), (16, 50.54, 50.54)]),
    SOC:  ("Grey", [(3, -7.55, None), (5, 1.91, 1.91), (11, 26.08, 26.08),
                     (12, 30.68, 30.68), (13, 36.13, 36.13)]),
}
GRADE = {BUT: -2.2, SOC: -16.85}
NORTH = (SCH, FAIR, URIS)


def surfaces(record):
    for rings in record['RoofSurface']:
        points = [[(x-.55, y+.75) for x,y,_ in ring] for ring in rings]
        yield Polygon(points[0], points[1:]).buffer(0), rings[0][0][2]-40.5


def raised(record, previous, threshold, name):
    # The lot behind the School of Social Work contains a second high
    # structure. Keep the west stack for playable floors. The detached
    # eastern wing is modelled below as an exterior only.
    if name == SOC:
        previous = previous.intersection(rect(140,400,177.3,480))
    if name == BUT and threshold > 50:
        # Pick the large northeast penthouse, not rooftop equipment.
        return max((g.intersection(previous) for g,z in surfaces(record)
                    if z > 50), key=lambda g:g.area).simplify(.08)
    return upper(record, threshold+40.5, previous)


def story_walls(b,p,bottom,cap,rows,material,entry):
    door = arch.front(b,p) if entry else None
    for e in arch.edges(p):
        cut = entry and abs(e.x-door.x)+abs(e.y-door.y)<.015
        # Red corner quoins on stepped wings should not span lower roofs.
        face = b if entry or b['style']!='red' else {**b, 'style':'brick'}
        arch.wall(e,face,bottom,cap,rows,material,cut)


def surface_cap(footprint,z):
    """Low two-piece coping on actual exposed edges."""
    for e in arch.edges(footprint):
        if e.w<.33: continue
        e.block("Band",0,-.086,z+.116,e.w,.19,.232)
        e.block("Steel",0,-.086,z+.248,e.w+.026,.232,.035)


def shed(g, z, cap, material="Grey"):
    if cap-z < .1 or g.area<2: return
    poly(material,g,z-.015,cap-z+.015,True)
    poly('Roof',g,cap+.012,0)
    for e in arch.edges(g):
        if e.w<.8: continue
        e.block('Steel',0,.015,cap-.048,e.w+.065,.14,.094)
        if e.w<2.5 or cap-z<.85: continue
        n=max(1,round(e.w/4.1))
        for j in range(n):
            mid=(j-(n-1)*.5)*e.w/n
            width=e.w/n-.8
            h=min(1.78,(cap-z)*.61)
            e.block('Ink',mid,.016,(z+cap)*.5,width,.042,h)
            for k in range(7):
                e.block('Metal',mid,.061,(z+cap)*.5+(k-3)*h/7,width+.02,.11,h/14)


def step_mass(b,record,section=None):
    name=b['name']
    material,steps=section or STEPS[name]
    grade=GRADE.get(name,0.)
    entry=b['levels'].index(b['entry'])
    level=entry
    storeys=b['z'][:entry+1]
    previous=Polygon(b['polygon'])
    pieces=[]
    for end,roof,threshold in steps:
        footprint=previous if threshold is None else raised(record,previous,threshold,name)
        assert footprint.geom_type=='Polygon' and footprint.is_valid, (name,end)
        target=roof-grade
        points=np.linspace(storeys[-1],target,end-level+1)
        storeys.extend(round(float(z),3) for z in points[1:])
        pieces.append((0 if not pieces else level,end,footprint))
        previous=footprint
        level=end
    assert len(storeys)==len(b['levels'])+1 and min(np.diff(storeys))>2.45,(name,storeys)
    original=b.pop('door')
    b['z']=storeys
    b['survey_datum_m']=40.5
    b['level_polygons']=[]
    landings=[]
    for k,(start,stop,p) in enumerate(pieces):
        group(name+' • Facade')
        floor=storeys[start]
        rows=list(pairwise(storeys[max(start,entry):stop+1]))
        story_walls(b,p,floor-(0 if k else .18),storeys[stop],rows,material,k==0)
        if k:
            before=pieces[k-1][2]
            poly("Roof",before.difference(p.buffer(.045)),floor+.007,0)
            surface_cap(before,floor)
        for j in range(start,stop):
            group(name+' • Level '+b['levels'][j])
            plate=pieces[k-1][2] if k and j==start else p
            poly('Terrazzo' if j==entry else 'Floor',plate,storeys[j]-.19,.19,True)
            if name==WC and k:
                # A long, narrow plate has several equally wide clearance
                # circles. Centre the landing in the aisle rather than at
                # the extreme north end returned by polylabel.
                from study import commons
                x,y=p.centroid.coords[0]
                level=b['levels'][j]
                commons(name,level,p,(x,y),storeys[j],storeys[j+1]-storeys[j])
                landings.append(arch.spawn(name+' / '+level,x,y,storeys[j],0,name,level))
            else:
                landings.append(arch.inside(b,p,j,*storeys[j:j+2]))
            b['level_polygons'].append(outline(p))
    assert b['door']==original,(name,b['door'],original)
    group(name+' • Roof')
    p=pieces[-1][2]
    top=storeys[-1]
    poly('Roof',p,top-.19,.19,True)
    if name in roofs.ROOFS:
        group(name+' • Copper roof')
        ident,target,_,hue=roofs.ROOFS[name]
        # Align the main ridge to its archived elevation, preserving each
        # hall's dormers, chimney groups and roof lanterns.
        assert ident==b['city_id']
        assert min(abs(target-f[0][0][2]) for f in record['RoofSurface'])<.05
        wings=name==HAVE
        fn=roofs._wings if wings else roofs._simple
        fn(b,target-40.5-top-(.13 if wings else .128),hue,Random(ident),[])
    elif name==PUP:
        pupin(b,top)
    else:
        surface_cap(p,top)
        if name==SOC:
            companion(b,record,grade)
        for g,z in surfaces(record):
            if z-grade>top+.25:
                for q in shp.get_parts(g.intersection(p)):
                    if q.geom_type=='Polygon': shed(q,top,z-grade)
    return landings


def companion(b,record,grade):
    """Separate structure sharing the low connecting volume on a single parcel."""
    threshold=-7.55
    g=Polygon(b['polygon']).intersection(rect(179.8,410,216,438))
    base=threshold-grade
    shape=upper(record,52.98,g)
    for stop,shape in [(12.52,shape),(37.9,upper(record,78.4,shape))]:
        cap=stop-grade
        count=round((cap-base)/3.86)
        rows=list(pairwise(np.linspace(base,cap,count+1)))
        story_walls(b,shape,base,cap,rows,'Band',False)
        poly('Roof',shape,cap-.2,.2,True)
        surface_cap(shape,cap)
        base=cap
    for q,z in surfaces(record):
        if z<39:continue
        for piece in shp.get_parts(q.intersection(shape)):
            if piece.geom_type=='Polygon':shed(piece,base,z-grade)


def dome(x,y,z,r,height):
    """Ribbed hemispherical shell with twin shutter runners."""
    cone('Grey',x,y,z,r*.94,r*.94,height,32,True)
    for offset in (.16,height-.35,height-.13):
        cone('Band',x,y,z+offset,r*1.01,r*1.01,.16,32)
    origin=z+height
    for j in range(8):
        a,b=j*pi/16,(j+1)*pi/16
        cone('Verdigris3',x,y,origin+sin(a)*r,cos(a)*r,max(.022,cos(b)*r),(sin(b)-sin(a))*r,32)
        for k in range(0,32,2):
            t=k*pi/16
            def arc(phi):
                return x+cos(phi)*(r+.018)*cos(t), y+cos(phi)*(r+.018)*sin(t),origin+sin(phi)*(r+.018)
            rod('Verdigris1',arc(a),arc(b),.028,5)
    for side in (-1,1):
        for i in range(-8,8):
            def runner(j):
                return x+side*r*.176,y+sin(j*pi/16)*r,z+height+cos(j*pi/16)*r
            rod('Steel',runner(i),runner(i+1),.096,8)


def pupin(b,top):
    # Observatory coordinates from the surveyed roof envelope, not from
    # the geometric center of the full footprint.
    group(PUP+' • Observatory')
    for x in (-83.39,-41.86):
        roofs._hip(roofs.Frame(x,291.71,top+.10,pi/2),9.77,7.21,3.42,2,Random(145+int(x)),flat=.92)
    roofs._hip(roofs.Frame(-62.73,293.25,top+.12),20.6,8.12,3.35,2,Random(55),flat=1.28)
    # The recessed south entrance has its own low roof and coping.
    shed(rect(-70.83,285.55,-67.08,291.75),top,45.3,'BrickBrown')
    for x in (-70.91,-55.23):
        shed(rect(x-.76,291.37,x+.76,297.29),top,45.87,'BrickRose')
    dome(-62.92,289.81,top,3.77,7.49)
    dome(-57.28,287.83,top,1.64,5.08)


def fan(x,y,z,r):
    """Tapered discharge ring, grille, hub and pitched vanes."""
    cone('Metal',x,y,z,r,r*.91,.84,20)
    cone('Ivory',x,y,z+.84,r*.96,r*.96,.12,20)
    cone('Ink',x,y,z+.966,r*.856,r*.856,.04,20)
    cone('Grey',x,y,z+1.01,r*.185,r*.17,.19,12)
    for i in range(9):
        f=roofs.Frame(x,y,z+1.04,i*pi*2/9)
        f.q('Steel',(.12*r,-.084,0),(.77*r,-.22,.04),(.82*r,.047,.136),(.16*r,.088,.074))
    for i in range(5):
        offset=.285*r*(i-2)
        extent=((.83*r)**2-offset**2)**.5
        rod('Metal',(x-extent,y+offset,z+1.23),(x+extent,y+offset,z+1.23),.028,5)


def array_bank(x,y,w,d,z,cap,n,along_y):
    shed(rect(x-w/2,y-d/2,x+w/2,y+d/2),z,cap)
    radius=min(min(w,d)*.425, max(w,d)*.434/n)
    for i in range(n):
        t=(i+.5)/n-.5
        dx,dy=(0,d*t) if along_y else (w*t,0)
        fan(x+dx,y+dy,cap+.022,radius)
    for side in (-1,1):
        for h in (.20,.41):
            if along_y:
                start=(x+side*(w/2+.3),y-d/2,cap-h)
                end=(start[0],y+d/2,start[2])
            else:
                start=(x-w/2,y+side*(d/2+.3),cap-h)
                end=(x+w/2,start[1],start[2])
            rod("Steel",start,end,.083,8)
        for j in range(n+1):
            t=j/n-.5
            if along_y:box('Metal',x+side*(w/2+.19),y+d*t,cap-.54,.6,.06,.08)
            else:box('Metal',x+w*t,y+side*(d/2+.19),cap-.54,.06,.6,.08)


def schapiro(b):
    """Four-sided sloping perimeter with an actual open court at its center."""
    group(SCH+' • Copper court')
    base=b['z'][-1]
    cx,cy=.399,279.913
    w,d=20.32,17.09
    inset=5.995
    hip=55.87
    # Long, folded copper pans span from the projecting drip edge to
    # the inner parapet. The open sky well preserves the old penthouse.
    for side in range(4):
        angle=side*pi/2
        u,v=(w,d) if not side%2 else (d,w)
        f=roofs.Frame(cx,cy,base,angle)
        h=47.96-base
        f.b('BrickBrown',0,-v+.21,h*.5,2*u,.42,h)
        f.b('Band',0,-v,h-.12,2*u+.25,.57,.22)
        f.b('Steel',0,-v+inset,(hip-base)*.5,(u-inset)*2,.3,hip-base)
        f.b('Band',0,-v+inset,hip-base,2*(u-inset)+.35,.51,.214)
        roofs._slope(f.wall(0,-v,h),u,u-inset,inset,hip-base-h,2,Random(381+side))
        for sign in (-1,1):
            f.r('Verdigris4',(sign*u,-v,h),(sign*(u-inset),-v+inset,hip-base),.1,8)
        for j in range(1,12):
            f.b('Metal',(u-inset)*2*(j/12-.5),-v+inset+.18,(hip-base)*.5,.1,.17,hip-base-.09)
    # The compact east and west raised plant rooms straddle the sky court.
    for x in (-11.38,12.06):
        shed(rect(x-2.08,274.12,x+2.08,284.87),base,52.67)
    shed(rect(-8.60,274.25-4.75,9.33,274.96),base,52.60)
    shed(rect(-25.24,267.38,-22.54,274.05),37.5,39.28)
    for x in (-9.13,8.71):
        for j in range(4):
            d=2.28+.14*(j%2)
            cone('Grey',x+j*.54,279.2,base,.17,.17,d,8)
            cone('Metal',x+j*.54,279.2,base+d,.21,.21,.11,8)


def decks(b):
    name=b['name']
    if name==SCH:
        schapiro(b)
    elif name==FAIR:
        group(name+' • Mechanical spine')
        array_bank(62.46,248.14,7.29,43.0,43.90,51.61,9,True)
        # The narrow end over the lower south wing is set back from
        # the 2014 edge; provide a maintenance landing and pipe risers.
        for x in (60.45,64.43):
            box('Metal',x,269.94,48.04,.49,.34,8.38)
            box('Grey',x,270.51,52.11,.51,1.41,.33)
    elif name==URIS:
        group(name+' • Cooling banks')
        for x in (-12.11,12.27):
            array_bank(x,199.13,15.7,6.98,44.82,50.76,3,False)
        for x in (-10.36,10.78):
            shed(rect(x-9.08,191.38,x+9.08,194.96),42.22,49.46)
        shed(rect(-17.28,209.04,17.62,213.03),19.8,22.56)
        for x in (-18.35,18.34):
            shed(rect(x-2.22,178.44,x+2.22,185.36),19.8,22.47)


def trim_retaining_walls(scene):
    # The two outer decks are raised beside the steps until y=54.
    # Farther north the decks meet a flush central terrace and its edge
    # faces run through several basements, including Pupin levels 3 and 4.
    # Only shorten the inside faces. Keep the perimeter walls unchanged.
    modified=0
    for mesh in scene['meshes']:
        if (mesh['name'],mesh['material'],mesh['collision'])!=('Ground • Terraces','Granite',True):
            continue
        v=np.reshape(mesh['vertices'],(-1,3))
        for sign in (-1,1):
            side=np.abs(v[:,0]-sign*53.06)<.0501
            end=side&(np.abs(v[:,1]-305.98)<.001)
            assert end.sum()==4 and (side&(np.abs(v[:,1]-9.98)<.001)).sum()==4
            v[end,1]=54.
            modified+=1
        mesh['vertices']=v.ravel().tolist()
    assert modified==2


def refine(scene):
    trim_retaining_walls(scene)
    archive=Path(__file__).resolve().parent.parent/'output/survey/campus-2014.json.gz'
    records=json.loads(gzip.decompress(archive.read_bytes()))
    replacements={}
    state=arch.rnd.getstate()
    try:
        with _capture() as blocks:
            for b in scene['buildings']:
                name=b['name']
                if name in STEPS:
                    arch.rnd.seed(b['city_id'])
                    for row in step_mass(b, records[str(b['city_id'])]):
                        replacements[row['name']]=row
                elif name in NORTH:
                    decks(b)
        assert all(m['material'] in scene['materials'] for m in blocks.values())
        assert sum(s['name'] in replacements for s in scene['spawns'])==len(replacements)
        scene['spawns']=[replacements.get(s['name'],s) for s in scene['spawns']]
        scene['meshes']=[m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in STEPS]
        scene['meshes'].extend(blocks.values())
    finally:
        arch.rnd.setstate(state)
    return scene
