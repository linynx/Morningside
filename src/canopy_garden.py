"""Reconstruct branch trim from per-tree LiDAR-derived lobes.

The offline delineation in output/canopy-garden/shape.py contributes only
the upper crowns. All roots keep their prior placements except two on
the Lewisohn lawn, where a low return cluster corresponds to Pan. Execute after landform.refine().
"""
from pathlib import Path
from random import Random
import json
import numpy as np
from shapely import Point,Polygon,union_all
import geom
from stonework import _capture
from planting import TRUNKS,CROWNS,crown,limb
from canopy_field import DATA as ROOTS,_keep_others,_sample

DATA=Path('output/canopy-garden/canopies.json')


def sprays(pt,r,color,k,rng,ground):
    """Keep the native whorls inside the envelope even at grazing angles."""
    with _capture() as parts:
        geom.group(CROWNS)
        crown(pt,r,color,k,rng)
    geom.group(CROWNS)
    for p in parts.values():
        v=np.array(p['vertices']).reshape(-1,3)
        d=v[:,:2]-pt[:2]
        v[:,:2]=pt[:2]+d/np.maximum(1,np.linalg.norm(d,axis=1)[:,None]/(r*1.55))
        v[:,2]=np.maximum(v[:,2],ground+2.14)
        geom.emit(p['material'],v,p['indices'])


def survey_tree(row,fit,walls):
    with _capture() as source:
        _sample(row,walls)
    stem=source[TRUNKS,'Bark',True]
    t=stem['trees'][0]
    x,y,z,h,k=t['x'],t['y'],t['z'],t['height'],t['lod']
    assert (x,y)==(fit['x'],fit['y']) and len(fit['buds'])==t['count']
    # Lewisohn lawn. Preserve the surveyed canopy lobes. Refit the boles
    # below their first forks and rejoin each branch to its original lobe.
    adjusted={(-54.8,72.293):(-55.65,65.14),(-59,81):(-57.78,77.08)}
    if (x,y) in adjusted:
        assert k==1
        px,py=adjusted[x,y]
        v=np.array(stem['vertices'],float).reshape(-1,3)
        v[:,:2]+=[px-x,py-y]
        stem['vertices']=v.round(3).ravel().tolist()
        x,y=t['x'],t['y']=px,py
    geom.group(TRUNKS)
    geom.emit('Bark',np.reshape(stem['vertices'],(-1,3)),stem['indices'],True)
    table=geom.meshes[(TRUNKS,'Bark',True)]
    anchors=table.setdefault('anchors',[])
    # The trunk radius, branch-base height and first five root buttresses
    # match the original static and render-time tree layouts exactly.
    stem_top=np.reshape(stem['vertices'],(-1,3))[(5,7,10)[k]]
    girth=stem_top[0]-x
    rng=Random(t['seed']^484)
    if k==2:
        old=source[TRUNKS,'Bark',False]
        geom.emit('Bark',np.reshape(old['vertices'][:120],(-1,3)),old['indices'][:120])
    buds=np.array(fit['buds'])
    lead=buds[-1,:3]
    joint=np.array([x,y,stem_top[2]-.17])
    limb(joint,lead,girth*1.06,girth*.22,(5,6,8)[k])
    groups=buds[:-1,:3].reshape(-1,(2,2,3)[k],3)
    for j,targets in enumerate(groups):
        f=j/(len(groups)-1)
        base=joint+(lead-joint)*(.016+.51*f)
        average=targets.mean(axis=0)
        elbow=base+(average-base)*rng.uniform(.46,.58)
        elbow[:2]+=np.array([rng.uniform(-.08,.08),rng.uniform(-.08,.08)])
        elbow[2]+=min(h*.035,abs(average[2]-base[2])*.1)
        limb(base,elbow,girth*(.61-.18*f),girth*.265,(3,4,5)[k])
        for p in targets:
            limb(elbow,p,girth*.302,girth*.053,3)
            if k==2:
                mid=elbow+(p-elbow)*rng.uniform(.40,.65)
                toward=p-mid
                side=np.array([-toward[1],toward[0],0.])*rng.choice([-.22,.22])
                limb(mid,mid+.78*toward+side,girth*.147,.009,3)
    table.setdefault('trees',[]).append({**t,'radius':fit['r'],'first':len(anchors)})
    for (a,b,c,r),original in zip(fit['buds'],stem['anchors']):
        # Refuse a stale fit after a change to building footprints.
        margin=Point(a,b).distance(walls)-1.55*r
        if margin<=0:raise ValueError(f'Canopy and facade overlap at {a}, {b}. Refit crowns.')
        tone=original[-1]
        sprays((a,b,c),r,tone,k,rng,z)
        anchors.append([a,b,c,r,tone])


def refine(scene, extra=()):
    walls=union_all([Polygon(b['polygon']).buffer(0) for b in scene['buildings'] if b['style']!='below'])
    records=json.loads(ROOTS.read_bytes())+list(extra)
    fits={t['i']:t for t in json.loads(DATA.read_bytes())}
    old=[m for m in scene['meshes'] if m['name']==TRUNKS]
    meta=next(m for m in old if 'trees' in m)
    spans=[]
    with _capture() as result:
        for i,r in enumerate(records):
            offsets={k:len(p['vertices']) for k,p in result.items()}
            if i in fits:
                assert r['source']!='Walk'
                survey_tree(r,fits[i],walls)
            else:
                _sample(r,walls)
            spans.append([(*k,offsets.get(k,0),len(p['vertices']))
                          for k,p in result.items() if len(p['vertices'])>offsets.get(k,0)])
        _keep_others(old,meta['trees'],meta['anchors'])
    table=result[TRUNKS,'Bark',True]
    table['_canopy_spans']=spans
    assert sum(t['count'] for t in table['trees'])==len(table['anchors'])
    scene['meshes']=[m for m in scene['meshes'] if m['name'] not in (TRUNKS,CROWNS)]
    scene['meshes'].extend(result.values())
    print('Main campus roots',len(records),'surveyed crowns',len(fits),
          'total',len(table['trees']),'anchors',len(table['anchors']))
    return scene


def shift_grade(scene,delta):
    """Rigidly offset all parts of each campus tree by the change at its root.

    Call once *after* grading paving and tree wells. Never derive these
    shifts per-vertex, as neighbouring trees can have overlapping limbs.
    The per-tree spans are discarded before the scene goes to the renderer.
    """
    meshes={(m['name'],m['material'],m['collision']):m
            for m in scene['meshes'] if m['name'] in {TRUNKS,CROWNS}}
    table=meshes[TRUNKS,'Bark',True]
    spans=table.pop('_canopy_spans')
    changed=0
    for t,parts in zip(table['trees'],spans):
        dz=round(float(delta(t['x'],t['y'])),3)
        if not dz:continue
        assert np.isfinite(dz)
        changed+=1
        t['z']=round(t['z']+dz,3)
        for a in table['anchors'][t['first']:t['first']+t['count']]:
            a[2]=round(a[2]+dz,3)
        for name,mat,collision,start,end in parts:
            pos=meshes[name,mat,collision]['vertices']
            assert end<=len(pos)
            for j in range(start+2,end,3):
                pos[j]=round(pos[j]+dz,3)
    print('Rigidly shifted campus trees:',changed)
    return scene
