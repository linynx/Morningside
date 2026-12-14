"""Fitted sections in the northeast court. Run after campus_roofs.refine.
Source elevations are 2014 CityGML NAVD88 metres. Interior heights are inferred.
See output/section-study/README.md for historical section, uncertainties and tests.
"""
from itertools import pairwise
from pathlib import Path
from math import floor, ceil, dist
import gzip
import json

import mapbox_earcut as earcut
import numpy as np
from shapely.geometry import Polygon, box
import architecture as arch
from campus_roofs import PAN
import geom
from stonework import _capture

AVERY='Avery Hall'
FAYER='Fayerweather Hall'
SCHERM='Schermerhorn Hall'
# City ID, main eave, main ridge, patina.
HALLS={AVERY:(292783,67.573,72.063,2),FAYER:(526972,67.630,71.577,1),SCHERM:(765125,67.721,72.277,2)}
DATUM=40.5
GML=Path(__file__).resolve().parents[1]/'output/survey/campus-2014.json.gz'


def _strip(poly,axis,u,side):
    """Clip in 3D; retain the sampled pitch through every sheet-metal joint."""
    result=[]
    for a,b in zip(poly[-1:]+poly,poly):
        va,vb=side*(a[axis]-u),side*(b[axis]-u)
        if (va<0)!=(vb<0):
            t=va/(va-vb)
            result.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
        if vb>=0:
            result.append(b)
    return result


def _skin(mat,ring):
    points=[tuple(round(k,3) for k in pt) for pt in ring]
    for j in range(2,len(points)):
        a,b,c=points[0],points[j-1],points[j]
        if abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))>1.e-6:
            geom.tri(mat,a,b,c)


def _roof(record,name):
    """Use registered survey facets, including hips, lanterns and stepped roofs."""
    geom.group(name+' • Copper roof')
    _,eave,ridge,hue=HALLS[name]
    def ring(coords):
        return [(round(x-.55,3),round(y+.746,3),round(z-DATUM,3)) for x,y,z in coords[:-1]]
    elevations={p[2] for face in record['RoofSurface'] for p in face[0]}
    assert {eave,ridge}.issubset(elevations)
    for i,face in enumerate(record['RoofSurface']):
        assert len(face)==1
        pts=ring(face[0])
        xy=np.array(pts)
        triangles=earcut.triangulate_float64(xy[:,:2].copy(),np.array([len(pts)],dtype='u4'))
        assert len(triangles)
        # Flat or pitched skylight housings, stone on the rear apse.
        z=xy[:,2]
        flat=np.ptp(z)<.003
        housing=min(z)>ridge-DATUM+.01
        if flat or housing or np.ptp(xy[:,:2],axis=0).min()<.35:
            mat='Roof' if max(z)<eave-DATUM-.01 else ('Glass3' if housing and name!=AVERY else PAN[hue])
            geom.emit(mat,pts,triangles.tolist())
            continue
        normal=sum((np.cross(a-xy[0],b-xy[0]) for a,b in pairwise(xy[1:])),np.zeros(3))
        axis=int(np.argmin(np.abs(normal[:2])))
        for tri in triangles.reshape((-1,3)):
            corners=[pts[j] for j in tri]
            lo,hi=min(p[axis] for p in corners),max(p[axis] for p in corners)
            for n in range(floor(lo/.765),ceil(hi/.765)):
                left=n*.765
                band=_strip(_strip(corners,axis,left,1),axis,left+.765,-1)
                tint=hue+(((n*17+i*29)%9==1)-((n*7+i*13)%13==4))
                _skin(PAN[tint],band)
                # Double-sided folded copper upstand; it ends at the measured ridge.
                for a,b in zip(band[-1:]+band,band):
                    if abs(a[axis]-left)<.0001 and abs(b[axis]-left)<.0001 and dist(a,b)>.04:
                        def fold(q):
                            return (*q[:2],q[2]+max(0,min(.040,ridge-DATUM-q[2])))
                        if min(a[2],b[2])<ridge-DATUM-.01:
                            geom.quad(PAN[hue-1],a,b,fold(b),fold(a))
    geom.group(name+" • Roof walls")
    # Only raised parapets and plant enclosures; structural walls rebuilt separately.
    for face in record['WallSurface']:
        pts=ring(face[0])
        # A single CityGML wall may run from the foundation all the way
        # to the apex of a gable. Retain the part above the new cornice.
        gable=name==SCHERM and min(p[2] for p in pts)<0 and max(p[2] for p in pts)>27.225
        if gable:
            pts=_strip(pts,2,27.20,1)
            for a,b in zip(pts[-1:]+pts,pts):
                if min(a[2],b[2])>=27.21 and dist(a,b)>.05:
                    geom.rod('Band',a,b,.102,6)
                    geom.rod('Ivory',(*a[:2],a[2]-.22),(*b[:2],b[2]-.22),.078,6)
        if min(p[2] for p in pts)<(15.67 if name==SCHERM else 26.90):
            continue
        xyz=np.array(pts)
        axis=int(np.argmax(np.ptp(xyz[:,:2],axis=0)))
        indices=earcut.triangulate_float64(xyz[:,[axis,2]].copy(),np.array([len(pts)],dtype='u4'))
        if len(indices):
            mat=('BrickClaret' if name==AVERY else 'Steel')
            if name==SCHERM and min(xyz[:,2])<20:
                if max(xyz[:,2])>20:continue  # Main apse wall is in the rebuilt facade.
                mat='Band'
            geom.emit('Limestone' if gable else mat,pts,indices.tolist())


def _studio(x,y,z,last):
    """Inferred drafting workspaces below Avery's measured roof pitch."""
    for j in range(-3,4):
        dy=j*4.15
        for sign in (-1,1):
            geom.box('Oak',x+sign*1.63,y+dy,z+.783,1.18,2.92,.094,collision=True)
            for end in (-1,1):
                geom.box('Steel',x+sign*1.63,y+dy+1.22*end,z+.37,.86,.080,.74)
                geom.box('Ivory',x+1.65*sign,y+dy+.78*end,z+.836,.72,1.09,.012)
                geom.box('Shade',x+sign*.89,y+dy+.78*end,z+.425,.42,.42,.103)
                geom.box('Steel',x+sign*.89,y+dy+.78*end,z+.207,.058,.058,.414)
            geom.box('Metal',x+sign*1.99,y+dy,z+1.17,.04,.04,.73)
            geom.box('Lamp',x+sign*1.82,y+dy,z+1.55,.46,.19,.083)
            if (j+sign)%3==0:
                for h,(k,material) in enumerate([(1.2,'BrickClaret'),(1.2,'Ivory'),(1.25,'Steel')]):
                    geom.box(material,x+sign*k,y+dy,z+.858+.056*h,.24,.34,.056)
            elif (3*j+sign)%4==1:
                for k in range(4):
                    geom.box('Ivory',x+sign*1.4,y+dy+(k-1.5)*.106,z+.925+.056*k,.25,.078,.19+.112*k)
            if last:
                geom.box('Steel',x+sign*2.47,y+dy-1.71,z+1.22,.13,.16,2.44)
                geom.rod('Steel',(x+sign*2.47,y+dy-1.71,z+2.19),
                         (x+sign*1.01,y+dy-1.71,z+2.91),.09,6)
        if last:
            geom.box('Steel',x,y+dy-1.71,z+2.89,4.98,.15,.12)
            for sign in (-1,1):
                for t in (-1,1):
                    geom.box('Oak',x+sign*2.369,y+dy+t*.67,z+1.75,.065,1.20,.88)
                    geom.box('Ivory',x+sign*2.325,y+dy+t*.67,z+1.75,.028,1.12,.79)
                    for k in range(5):
                        geom.box('Granite',x+sign*2.303,y+dy+t*.67,z+1.55+k*.083,.024,.58+k*.077,.018)
        geom.box('Lamp',x,y+dy,(z+2.81 if last else z+3.37),.27,2.27,.084)


def _cornice(p,z):
    for edge in arch.edges(p):
        for mat,off,h,d,t in [('Shade',.14,z-.64,.38,.083),('Band',.25,z-.43,.46,.093),
                              ('Ivory',.24,z-.19,.51,.099),('Copper',.12,z-.065,.43,.13)]:
            edge.block(mat,0,off,h,edge.w+.1,d,t)
        if edge.w<5 or (edge.y<155 and abs(edge.x)<111):continue
        count=max(1,round(edge.w/.585))
        for j in range(count):
            edge.block('Ivory',edge.w*((j+.5)/count-.5),.293,z-.305,.155,.206,.18)


def _build(b,record,ext):
    name=b['name']
    bid,eave,ridge,hue=HALLS[name]
    assert b['city_id']==bid
    eave=round(eave-DATUM,3)
    levels=b['levels'];entry=levels.index(b['entry']);ground=b['ground']
    assert ground==6 and b['z'][entry]==ground
    base=b['z'][0]-.18
    p=Polygon(b['polygon'])
    plans=[p]*len(levels)
    # Only upper-level modelling is changed. Preserve below-grade and entry elevations.
    zs=b['z'][:entry+1]
    if name==AVERY:
        # AIANY May 1977, p.6. Approximate pixel positions in the transverse section
        # for the datum and four above-grade floor lines. Highest studio in the attic.
        zs.extend(round(ground+(eave-.128-ground)*(642-y)/(642-188),3)
                  for y in [484,375,282,188])
        zs.append(round(zs[-1]+3.12,3))
        plans[-1]=box(61.13,126.8,66.25,158.8)
    elif name==FAYER:
        # Preserve the unverified 1..8 game designations. The historical section
        # records four main facade registers and does not resolve today's mezzanines.
        zs.extend(round(float(h),3) for h in np.linspace(ground,eave-.128,7)[1:])
    else:
        # Sixth floor connection. Extension sixth floor is also an interpolated level.
        assert ext['entry']=='4' and ext['levels'][5]=='6'
        zs.extend(ext['z'][4:6])
        zs.extend(round(float(h),3) for h in np.linspace(zs[-1],eave-.128,5)[1:])
        # Rear apse stops at 56.18 NAVD88. Retain a wall across the chord upstairs.
        main=p.difference(box(76.068,200.106,96.319,216.))
        main=main.simplify(.022)
        assert main.geom_type=='Polygon' and main.is_valid
        plans[6:]=[main]*3
    assert len(zs)==len(levels)+1 and min(np.diff(zs))>2.80
    b['z']=zs
    b['survey_datum_m']=DATUM
    b['section_2014']={'eave':round(eave+DATUM,3),'ridge':ridge,'interior':'inferred'}
    if name!=FAYER:
        b['level_polygons']=[[[round(x,3),round(y,3)] for x,y in floor.exterior.coords[:-1]] for floor in plans]

    geom.group(name+' • Facade')
    cap=round(eave-.128,3)
    face=arch.front(b,p)
    old_door=b['door']
    windows=zs[entry:-1] if name==AVERY else zs[entry:]
    if name==FAYER:
        windows=[ground]+[round(ground+(cap-ground)*(642-y)/(642-174),3)
                              for y in (508,389,275,174)]
    for e in arch.edges(p):
        door=dist((e.x,e.y),(face.x,face.y))<.15
        apse=name==SCHERM and 76.01<e.x<96.33 and e.y>200.12
        top=15.68 if apse else cap
        rows=[z for z in windows[:-1] if z<top-.5]+[top]
        arch.wall(e,b,base,top,list(pairwise(rows)),'BrickRed',door)
    if name==SCHERM:
        edge=arch.Edge((96.319,200.106),(76.068,200.115))
        arch.wall(edge,b,15.68,cap,list(pairwise(zs[6:])),'BrickRed')
        geom.poly('Roof',p.difference(main),15.45,.19,True)
    _cornice(plans[6] if name==SCHERM else p,eave)
    assert b['door']==old_door
    landings=[]
    for j,level in enumerate(levels):
        geom.group(name+' • Level '+level)
        floor=plans[j];a,z=zs[j:j+2]
        geom.poly('Terrazzo' if j==entry else 'Floor',p if name==AVERY else floor,a-.19,.19,True)
        if name==AVERY and level in ['5','6','7']:
            x,y=63.69,142.8
            if level=='7':
                for edge in arch.edges(floor):
                    edge.block('Panel',0,0,(a+z)*.5,edge.w,.16,z-a,True)
            _studio(x,y,a,level=='7')
            dest=arch.spawn(name+' / '+level,x,y-9.7,a,0,name,level)
        elif name==SCHERM and j==5:
            # Keep furniture and partitions under the tall part of the room.
            dest=arch.inside(b,main,j,a,z)
        else:
            dest=arch.inside(b,floor,j,a,z)
        landings.append(dest)
    geom.group(name+' • Roof')
    geom.poly('Roof',plans[-1],zs[-1]-.19,.19,True)
    _roof(record,name)
    return landings


def refine(scene):
    """Rebuild only the three affected halls, restoring the caller's random stream."""
    rec=json.loads(gzip.decompress(GML.read_bytes()))
    state=arch.rnd.getstate()
    try:
        buildings={b['name']:b for b in scene['buildings']}
        landings={}
        with _capture() as blocks:
            for name,(bid,*_) in HALLS.items():
                arch.rnd.seed(bid)
                for spot in _build(buildings[name],rec[str(bid)],buildings['Schermerhorn Extension']):
                    landings[spot['name']]=spot
        assert sum(s['name'] in landings for s in scene['spawns'])==len(landings)==25
        scene['spawns']=[landings.get(s['name'],s) for s in scene['spawns']]
        scene['meshes']=[m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in HALLS]
        scene['meshes'].extend(blocks.values())
    finally:
        arch.rnd.setstate(state)
    return scene
