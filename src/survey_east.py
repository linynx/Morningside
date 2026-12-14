"""Ancel Plaza, IAB tower and the west wing of Wien from the 2014 DA13 survey.

Use refine_east(scene) before mesh export. See output/survey/East.md for the
source data, exclusions and local height registration. Nothing is written to
the UE / Blender master. Run this file to build the small physics fixture.
"""
import json
from pathlib import Path
from itertools import pairwise
import shapely as shp
from shapely.geometry import Polygon,box as rect
from shapely.geometry.polygon import orient
import architecture as build
import geom
from geom import group,box,rod,poly

ROOT=Path("output/survey")
IAB="International Affairs Building"
ANNEX="Jerome Greene Annex"
WIEN="Wien Hall"
AFFECTED=(IAB,ANNEX,WIEN)

def refresh_reference():
    """Save the original polygons in local XY, with their absolute height in m."""
    from survey_roofs import load_roofs
    records={row["DOITT_ID"]:row for row in load_roofs() if row["DOITT_ID"] in (482852,47114)}
    assert len(records)==2
    (ROOT/'east-survey.json').write_text(json.dumps(records,separators=(',',':')))

def exterior(p):
    return [[round(x,3),round(y,3)] for x,y in orient(p).exterior.coords[:-1]]

def rail(x1,y1,x2,y2,z=6):
    length=((x2-x1)**2+(y2-y1)**2)**.5
    n=max(1,round(length/1.64))
    for i in range(n+1):
        x=x1+(x2-x1)*i/n
        y=y1+(y2-y1)*i/n
        box("Steel",x,y,z+.53,.07,.07,1.06)
    for h in (.24,.62,1.07):
        rod("Steel",(x1,y1,z+h),(x2,y2,z+h),.037,6)
    # Keep a single waist-high blocking plane at every edge of the light well.
    if x1==x2 or y1==y2:
        box("Metal",(x1+x2)/2,(y1+y2)/2,z+.83,abs(x1-x2)+.028,abs(y1-y2)+.028,.035,collision=True)

def terraces(record,tower):
    group("Ancel Plaza • Courtyard")
    # The low horizontal slab is the public plaza. Its hole is also present in
    # the city's current 2-D outline and OSM's campus multipolygon.
    shell=shp.union_all([Polygon([(x-.55,y+.75) for x,y,z in rings[0]]) for rings in record['GroundSurface']]).buffer(0)
    shell=shell.intersection(rect(147,79.82,246.45,154))
    # Model the sunken court as a rectangular opening inside its surveyed edges.
    court=rect(181.28,100.19,197.96,113.72)
    floor=Polygon(shell.exterior).difference(court).difference(tower.buffer(-.08))
    floor=floor.difference(rect(232.63,79.8,247.9,83.94))
    # Door on IAB 4 opens onto 118th St under this canopy. The stair top
    # meets the path from Revson Plaza at the same 6 m grid elevation.
    poly("Band",floor,5.52,.44,True)
    poly("Limestone",floor,5.96,.04,True)
    for offset in range(156,238,4):
        poly('Band',floor.intersection(rect(offset,80,offset+.018,153)),6.002,0)
    for offset in range(84,152,4):
        poly('Band',floor.intersection(rect(149,offset,246,offset+.018)),6.002,0)
    for x in (181.1,198.14):
        rail(x,100.04,x,113.87)
        box("Granite",x,106.955,6.1,.29,14.13,.2,collision=True)
    for y in (100.04,113.87):
        rail(181.1,y,198.14,y)
        box("Granite",189.62,y,6.1,17.24,.29,.2,collision=True)
    poly('Grass2',court.buffer(-.6),.016,.05)
    for x in [151.4,164.7,177.2,202.5,215,229.2]:
        for y in [84.8,96,116.7,150.4]:
            if 151<x<161.5 and 91<y<122:continue
            box("Granite",x,y,2.76,.67,.67,5.55,collision=True)
            box("Band",x,y,5.38,1.25,1.25,.31)
    for y in (89.05,111.74):
        for x in (168.1,210.0,223.6):
            box("Limestone",x,y,6.23,6.4,2.02,.46,collision=True)
            box("Hedge",x,y,6.66,6.15,1.77,.46)
            for j in range(3):
                box("Oak",x,y-1.15-j*.14,6.46,5.96,.126,.075)
    rail(149.1,153.23,246,153.23)
    rail(209,80.22,232.2,80.22)
    rail(232.49,83.96,246.1,83.96)
    # 26 steps per OSM 387468101. One mid-flight landing. Clip the north edge
    # at the eastern end to clear the south face of East Campus.
    group('Ancel Plaza • East steps')
    for j in range(26):
        z=6*(26-j)/26
        span=.49+(1.89 if j==12 else 0)
        x=232.624+.49*j+(1.89 if j>12 else 0)+span*.5
        box("Granite",x,81.32,z*.5,span+.004,2.86,z,collision=True)
        box("Limestone",x,81.32,z-.025,span+.01,2.89,.062)
        box("Band",x+span*.5-.05,81.32,z+.009,.033,2.8,.005)
        for s in (-1,1):
            y=81.32+s*1.414
            box("Steel",x,y,z+.45,.047,.047,.9)
            if j<25:
                rail_end=x+span*.5
                rod("Steel",(x-span*.5,y,z+.98),(rail_end,y,z+.75),.04,6)
    # East wing forms a passage over the stairs. Keep the original ground
    # access to East Campus open, and don't extrude the wing to street level.
    group('Ancel Plaza • East wing')
    wing=rect(232.79,79.91,246.33,145.91)
    poly("Granite",wing,8.05,.34,True)
    poly("Roof",wing,20.76,.16,True)
    rows=[(8.39+3.0925*i,8.39+3.0925*(i+1)) for i in range(4)]
    for e in build.edges(wing):
        build.wall(e,{'style':'brick','entry':'1','levels':['1'],'z':[8.39]},8.39,20.76,rows,"BrickRose")
    for y in (84.82,95.5,106.9,118.3,129.5,140.8):
        for x in (233.53,244.84):
            box('Limestone',x,y,7.03,.61,.61,2.16,collision=True)
    for x in (233.53,244.84):
        box("Lamp",x,81.32,8,.87,.32,.11)

def iab(b,record):
    # Tie the horizontal 2014 model to the newer DoITT footprint by the
    # northwest corner (2014 148.913,152.912 ; latest 148.363,153.658).
    roofs=record["RoofSurface"]
    polygons=[Polygon([(x-.55,y+.75) for x,y,z in parts[0]],
                      [[(x-.55,y+.75) for x,y,z in hole] for hole in parts[1:]]).buffer(0)
              for parts in roofs]
    high=[i for i,parts in enumerate(roofs) if parts[0][0][2]>80]
    tower=shp.union_all([polygons[i] for i in high]).buffer(.012,join_style=2).buffer(-.012,join_style=2).simplify(.08)
    assert tower.geom_type=='Polygon' and 1040<tower.area<1200
    p=Polygon(exterior(tower))
    b['polygon']=exterior(p)
    b['front']='N'
    b['z']=[-11.25,-7.5,-3.75,0.,3.,*[round(6+(47.433-6)*j/13,3) for j in range(14)]]
    positions=[]
    group(IAB+" • Facade")
    z=b['z']
    edges=build.edges(p)
    # The street portal lies under the deck at the north entrance. A second
    # opening reaches plaza level at the middle of the south facade.
    for e in edges:
        north=e.y>146.9 and e.w>35
        south=124.8<e.y<125.45 and e.w>12
        build.wall(e,b,z[0]-.2,z[5],list(pairwise(z[3:6])),"Grey",north)
        build.wall(e,{**b,"entry":"6"},z[5],z[-1],list(pairwise(z[5:])),"Band",south)
    assert 'door' in b and abs(b['door'][1]-147.18)<.1
    # Span measured roof breaks above the main parapet, without fictitious
    # extra floors. Retain the lower facade roof as a contiguous collision slab.
    for i in high:
        height=roofs[i][0][0][2]-42.348
        if height<z[-1]+.05:continue
        poly("Grey",polygons[i],z[-1],height-z[-1],True)
        poly("Roof",polygons[i],height+.004,0)
        for e in build.edges(polygons[i]):
            if e.w>4:
                for k in range(1,5):
                    e.panel("Steel",0,.011,height-.4*k,e.w-.25,.15)
    for j,h in enumerate(z):
        roof=j==len(b['levels'])
        group(IAB+" • "+("Roof" if roof else "Level "+b['levels'][j]))
        poly("Roof" if roof else ("Terrazzo" if j in (3,5) else "Floor"),p,h-.19,.19,True)
        if roof:break
        if j in (3,5):
            lev=b['levels'][j]
            positions.append(build.spawn(IAB+" / "+lev,189.4,137.85,h,180 if j==5 else 0,IAB,lev))
            for x in [163,173,182,194,204,214]:
                box('Lamp',x,138,h+2.71,2.33,.6,.07)
                if x!=194:
                    box('Oak',x,133,h+.59,3.9,.82,.14,collision=True)
                    for dx in (-1.6,1.6):
                        box('Steel',x+dx,133,h+.275,.12,.62,.55)
        else:
            positions.append(build.inside(b,p,j,h,z[j+1]))
    terraces(record,p)
    return positions

def annex(b):
    """Low flat-roofed end of the Wien block, modelled separately."""
    shape=Polygon(b['polygon'])
    z=b['z']
    group(ANNEX+' • Facade')
    for e in build.edges(shape):
        build.wall(e,b,-.18,z[-1],list(pairwise(z)),'BrickRose',e.y>73)
    positions=[]
    for j,h in enumerate(z):
        roof=j==len(b['levels'])
        group(ANNEX+" • "+("Roof" if roof else "Level "+b["levels"][j]))
        poly('Roof' if roof else 'Terrazzo',shape,h-.19,.19,True)
        if not roof:
            positions.append(build.inside(b,shape,j,h,z[j+1]))
    return positions

def refine_east(scene):
    """Replace affected meshes, footprint records and spawns, preserving order."""
    reference=json.loads((ROOT/'east-survey.json').read_bytes())
    by_name={b['name']:b for b in scene['buildings']}
    w=by_name[WIEN]
    a=by_name[ANNEX]
    if a.get('city_id')!=671179:raise ValueError('unexpected Annex source or already transformed')
    # This small roof shares the 47114 outline with Wien and Faculty House.
    # Resolve it by the abrupt 21 m change in the DA13 roof levels.
    original=Polygon(w['polygon'])
    wing=next(face[0] for face in reference['47114']['RoofSurface'] if min(q[0] for q in face[0])<223)
    edge=max(x for x,y,z in wing)-.55
    west=rect(215,60,edge,78)
    west_wing=original.intersection(west)
    w['polygon']=exterior(original.difference(west))
    a.update(polygon=exterior(west_wing),city_id=47114,city_roof_m=w['city_roof_m'],city_ground_m=w['city_ground_m'],
             z=[0.,3.02,6.04,9.06],front="N",style="brick")
    for b in (a,w):
        b.pop('door',None)
    by_name[IAB].pop('door',None)
    backup=geom.meshes,geom.active,build.rnd.getstate()
    geom.meshes={}
    build.rnd.seed(482852)
    try:
        rebuilt=iab(by_name[IAB],reference['482852'])
        rebuilt.extend(annex(a))
        rebuilt.extend(build.build(w))
        group("Ancel Plaza • Wien Courtyard")
        # Restore a path through the former Annex box.
        poly('Path',rect(215.35,54.7,218.45,77),.026,0)
        poly('Path',rect(216.3,74.1,246.12,77.01),.026,0)
        # Cover any new ground removed by the street level overlap with the
        # former 4th-floor footprint. The old ground needs a new courtyard cut.
        site=rect(-690,-530,690,670)
        occupied=shp.union_all([Polygon(b['polygon']).buffer(-.09) for b in scene['buildings'] if b['style']!='below'])
        group("Ground • Terraces")
        poly('Sidewalk',site.difference(occupied).difference(rect(-121,10,121,306)),-.06,.06,True)
        lookup={(s['building'],s['level']):s for s in rebuilt}
        assert len(lookup)==sum(len(by_name[k]['levels']) for k in AFFECTED)
        scene['spawns']=[lookup.get((s['building'],s['level']),s) for s in scene['spawns']]
        scene['meshes']=[m for m in scene['meshes'] if m['name'].partition(" • ")[0] not in AFFECTED
                         and not (m['name']=='Ground • Terraces' and m['material']=='Sidewalk')]
        assert all(m["material"] in scene["materials"] for m in geom.meshes.values())
        scene['meshes'].extend(geom.meshes.values())
    finally:
        geom.meshes,geom.active,seed=backup
        build.rnd.setstate(seed)
    return scene

if __name__=='__main__':
    refresh_reference()
    s=json.loads(Path('output/scene.json').read_bytes())
    refine_east(s)
    print([(b['name'],b['door'],b['polygon']) for b in s['buildings'] if b['name'] in AFFECTED])
    s['meshes']=[m for m in s['meshes'] if m['collision'] and (m['name'].startswith('Ancel Plaza') or m['name'].partition(' • ')[0] in (*AFFECTED,'East Campus','Jerome Greene Hall','Ground','Faculty House'))]
    (ROOT/'east-fixture.json').write_text(json.dumps(s,separators=(',',':')))
