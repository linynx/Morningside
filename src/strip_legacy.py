"""Remove only superseded, non-colliding street parts from the web copy.
Call once before landform.refine() in web_export.refined_scene.
"""
import numpy as np


def strip_legacy(scene):
    keep=[]
    gone=set()
    for m in scene['meshes']:
        if m['name']!='City • Broadway and Amsterdam':
            keep.append(m)
            continue
        mat=m['material']
        if mat in ('Copper','Lane','BrickRed','CopperDark'):
            assert not m['collision'] and len(m['vertices'])==12*3*(8 if mat=='CopperDark' else 18)
            gone.add(mat)
            continue
        if mat in ('Granite','Metal','Hedge'):
            assert not m['collision']
            v=np.reshape(m['vertices'],(-1,3))
            ix=np.reshape(m['indices'],(-1,3))
            if mat=='Granite':
                # Expansion hairlines and the stretched floating kerb. Preserve planters.
                mask=v[:,2]<.081
                mask=np.repeat(np.all(mask.reshape(-1,8),axis=1),8)
                assert np.sum(mask)==(2*117+2)*8
            elif mat=='Hedge':
                mask=np.zeros(len(v),dtype=bool)
            else:
                # First vertex of first cone and contiguous legacy signal assembly.
                start=np.where(np.all(v==(-124.884,-178.5,0),axis=1))[0].item()
                mask=np.zeros(len(v),dtype=bool)
                mask[start:start+36*12]=True
                assert np.allclose(v[start:start+36*12:36,1], [-178.5,-157.5]*2+[-12.5,8.5]*2+[306.5,327.5]*2)
            if mat in ('Granite','Hedge'):
                # Clear the stair approaches on the east side of Broadway.
                centers=v.reshape(-1,8,3).mean(axis=1)
                planted=(np.abs(centers[:,0]+122.6)<.02)&(np.abs(centers[:,1]-28)<17)
                assert np.allclose(sorted(centers[planted,1]),[12.,28.])
                mask|=np.repeat(planted,8)
            assert np.array_equal(mask[ix].any(axis=1),mask[ix].all(axis=1))
            m['vertices']=v[~mask].ravel().tolist()
            m['indices']=(np.cumsum(~mask)-1)[ix[~mask[ix[:,0]]]].ravel().tolist()
            gone.add(mat)
        keep.append(m)
    assert gone=={'Copper','Lane','BrickRed','CopperDark','Granite','Metal','Hedge'}
    scene['meshes']=keep
    return scene
