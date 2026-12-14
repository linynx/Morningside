"""Reconstruct the main-campus tree layer, in scene metres.

Input and provenance: output/canopy-field/{field.json,README.md}.
Call refine(scene) after landform.refine, before the light bake and export.
"""
from pathlib import Path
import json
from random import Random
import numpy as np
from shapely import Polygon, Point, union_all
import geom
from planting import TRUNKS, CROWNS, tree, crown
from stonework import _capture

DATA = Path('output/canopy-field/field.json')


def main_campus(x,y):
    return abs(x)<120 and -160<y<306


def _keep_others(old, recs, anchors):
    # Preserve the exact trunk vertices (already graded), collision, seeds
    # and canopy anchors for the rest of the district. This is the same
    # storage order as planting.tree() and the bark LOD in web/grove.js.
    keep=[not main_campus(t['x'],t['y']) for t in recs]
    for source in old:
        sizes=[]
        for t in recs:
            k=t['lod']
            n=[5,7,10][k] if source['collision'] else (
                [5,6,8][k]+(20 if k==2 else 0)+[5,7,9][k]*([3,4,5][k]+[6,6,18][k]))
            sizes.append(2*n)
        mask=np.repeat(keep,sizes)
        pts=np.reshape(source['vertices'],(-1,3))
        tri=np.reshape(source['indices'],(-1,3))
        assert len(mask)==len(pts)
        assert (mask[tri].all(1)==mask[tri].any(1)).all()
        remap=mask.cumsum()-1
        geom.group(TRUNKS)
        geom.emit('Bark',pts[mask],remap[tri[mask[tri[:,0]]]].ravel(),source['collision'])
    table=geom.meshes[(TRUNKS,'Bark',True)]
    geom.group(CROWNS)
    for t,save in zip(recs,keep):
        if not save: continue
        i=t['first']
        tips=anchors[i:i+t['count']]
        table['trees'].append({**t,'first':len(table['anchors'])})
        table['anchors'].extend(tips)
        # This fan mesh is used only by the native renderer. WebGL and
        # Blender instantiate their own leaf clusters from the same tips.
        rng=Random(t['seed'])
        for x,y,z,r,tone in tips:
            crown((x,y,z),r,tone,t['lod'],rng)


def _sample(record,walls):
    x,y,z=(record[k] for k in ('x','y','z'))
    target=record['h']
    gap=Point(x,y).distance(walls)
    if gap<1.0:
        raise ValueError(f'Blocker overlaps revised building at {x,y}')
    width=min(record['r'],gap*.74)
    # Generate a complete fork structure independent of the final height.
    # A suppressed sapling otherwise has missing tips in the web bark LOD.
    with _capture() as temp:
        tree(x,y,z,12.)
    stem=temp[TRUNKS,'Bark',True]
    tree_row=stem['trees'][0]
    tips=stem['anchors']
    assert len(tips)==(11,15,28)[tree_row['lod']]
    height=tree_row['height']
    lateral=width/tree_row['radius']
    cherry=record['source']=='Walk' and abs(x)<110
    linden=record['source']=='Walk' and not cherry
    # A high crown and narrow trunk make the newer understorey noticeably
    # different from older lindens. Keep the low canopy clear of passersby.
    t0=height*(.38 if tree_row['species']=='elm' else .29)
    t1=max(2.1,target*(.31 if cherry else .36))
    bole=min(.54,target*(.015 if cherry else .019))
    bscale=bole/(stem['vertices'][3*(5,7,10)[tree_row['lod']]]-x)
    def convert(v):
        h=v[:,2]-z
        mix=np.clip((h-t0)/(height*.28),0,1)
        m=bscale+(lateral-bscale)*mix
        v[:,:2]=[x,y]+(v[:,:2]-[x,y])*m[:,None]
        v[:,2]=z+np.where(h<=t0,h*t1/t0,t1+(h-t0)*(target-t1)/(height-t0))
        return np.round(v,3)
    for item in temp.values():
        if item['name']!=TRUNKS:continue
        geom.group(TRUNKS)
        geom.emit('Bark',convert(np.array(item['vertices'],float).reshape(-1,3)),
                   item['indices'],item['collision'])
    table=geom.meshes[(TRUNKS,'Bark',True)]
    out=table.setdefault('anchors',[])
    first=len(out)
    rng=Random(tree_row['seed']^117)
    if cherry:
        tint=rng.choice([1,2,3,3,4,4,5])
    elif linden:
        tint=rng.choice([1,2,3])
    elif record['source']=='Uris landscape':
        tint=5
    elif record.get('osm')=='3907629320':
        tint=2
    else:
        tint=rng.choice([0,1,1,1,2,2,3,4,5,6])
    geom.group(CROWNS)
    for pt,(_,_,_,sz,_) in zip(convert(np.array(tips)[:,:3].copy()),tips):
        radius=min(sz*lateral,(pt[2]-z-2.0)/1.48,
                   max(.16,Point(*pt[:2]).distance(walls)*.62))
        radius=round(max(.14,float(radius)),3)
        tone=tint if rng.random()<.81 else min(6,tint+1)
        crown(tuple(pt),radius,tone,tree_row['lod'],rng)
        out.append([*pt.tolist(),radius,tone])
    table.setdefault('trees',[]).append({
        **tree_row,'height':target,'radius':round(width,3),'tint':tint,'first':first,
        'species':'cherry' if cherry else 'linden' if linden else tree_row['species']})


def refine(scene):
    bodies=union_all([Polygon(b['polygon']).buffer(0) for b in scene['buildings'] if b['style']!='below'])
    records=json.loads(DATA.read_bytes())
    old=[m for m in scene['meshes'] if m['name']==TRUNKS]
    meta=next(m for m in old if 'trees' in m)
    with _capture() as result:
        for row in records:_sample(row,bodies)
        _keep_others(old,meta['trees'],meta['anchors'])
    table=result[TRUNKS,'Bark',True]
    assert sum(t['count'] for t in table['trees'])==len(table['anchors'])
    scene['meshes']=[m for m in scene['meshes'] if m['name'] not in (TRUNKS,CROWNS)]
    scene['meshes'].extend(result.values())
    print('Main campus trees',len(records),'total',len(table['trees']),'anchors',len(table['anchors']))
    return scene
