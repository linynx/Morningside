"""Resample the local rigged MIT cast and their native walk clips for UE."""
import gzip, os, struct, json, shutil, io, hashlib, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

here=Path(__file__).resolve().parent
assets=Path(os.environ.get("WEB_DIST","web-cross36/.sites-checkout/dist"))/'assets/cast'
names=['andre','priya','carlos','hannah','ethan','mei']
frames=30
index={}

def bake(name):
    src=assets/(name+'.glb.bin')
    file=gzip.decompress(src.read_bytes())
    header=struct.unpack_from('<I',file,12)[0]+20
    g=json.loads(file[20:header])
    binary=memoryview(file)[header+8:]
    def view(i):
        v=g['bufferViews'][i]
        k=v.get('byteOffset',0)
        return binary[k:k+v['byteLength']]
    def get(i):
        a=g['accessors'][i]
        dt={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
        n={'MAT4':16,'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        r=np.frombuffer(view(a['bufferView']),dtype=dt,offset=a.get('byteOffset',0),count=a['count']*n)
        if a.get('normalized'):r=r/np.iinfo(r.dtype).max
        return r.reshape(-1,n)
    joints=g['skins'][0]
    inv=get(joints['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    seq=next(s for s in g['animations'] if s['name']=='Walk')
    nodes=g['nodes']
    tracks={}
    duration=max(get(s['input'])[-1,0] for s in seq['samplers'])
    for c in seq['channels']:
        s=seq['samplers'][c['sampler']]
        path=c['target']['path']
        assert s.get('interpolation','LINEAR')=='LINEAR'
        t=get(s['input']).reshape(-1)
        q=get(s['output'])
        x=np.arange(frames)*duration/frames
        if len(t)==1:
            value=np.tile(q,(frames,1))
        else:
            i=np.clip(np.searchsorted(t,x)-1,0,len(t)-2)
            f=np.clip((x-t[i])/(t[i+1]-t[i]),0,1)[:,None]
            a,b=q[i],q[i+1]
            if path=='rotation':b=b*np.where((a*b).sum(1,keepdims=True)<0,-1,1)
            value=a+(b-a)*f
        tracks[c['target']['node'],path]=value
    world={}
    def recur(i,parent):
        node=nodes[i]
        def value(k,default):return tracks.get((i,k),np.tile(node.get(k,default),(frames,1)))
        q=value('rotation',[0,0,0,1])
        x,y,z,w=(q/np.linalg.norm(q,axis=1,keepdims=True)).T
        p=np.tile(np.eye(4),(frames,1,1))
        p[:,:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                             [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                             [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]).transpose(2,0,1)
        p[:,:3,:3]*=value('scale',[1.,1.,1.])[:,None,:]
        p[:,:3,3]=value('translation',[0,0,0])
        world[i]=parent@p
        for j in node.get('children',[]):recur(j,world[i])
    for i in g['scenes'][0]['nodes']:recur(i,np.eye(4))
    bone=np.stack([world[i] for i in joints['joints']],1)@inv[None]
    ankle=next(world[i] for i,n in enumerate(nodes) if n['name'].endswith('RightFoot'))
    toe=next(world[i] for i,n in enumerate(nodes) if n['name'].endswith('RightToeBase'))
    forward=np.sign((toe-ankle)[:,2,3].mean())
    hips=next(world[i] for i,n in enumerate(nodes) if n['name'].endswith('Hips'))
    root=hips[:,2,3]
    shift=(root[-1]-root[0]) if np.ptp(root)>.23 else 0
    stride=abs(float(shift)) or 1.33
    parts=[]
    for mesh in g['meshes']:
        p=mesh['primitives'][0]
        a={k:get(v) for k,v in p['attributes'].items()}
        uv=a['TEXCOORD_0']
        ix=get(p['indices']).reshape(-1,3).astype('<i4')
        weights=a['WEIGHTS_0']
        skin=sum(bone[:,a['JOINTS_0'][:,h]]*weights[None,:,h,None,None] for h in range(4))
        pos=(skin[:,:,:3,:3]@a['POSITION'][None,:,:,None])[...,0]+skin[:,:,:3,3]
        nor=(skin[:,:,:3,:3]@a['NORMAL'][None,:,:,None])[...,0]
        # Source models face +Z. Derive from foot joints rather than the name.
        pos[:,:,2]-=(np.linspace(0.,shift,frames)+root[0])[:,None]
        points=pos[:,:,[2,0,1]]*np.array([forward,forward,1])*100
        norms=nor[:,:,[2,0,1]]*np.array([forward,forward,1])
        mat=g['materials'][p['material']]
        tex=g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
        src_id=tex['extensions']['EXT_texture_webp']['source']
        im=Image.open(io.BytesIO(view(g['images'][src_id]['bufferView']))).convert('RGBA')
        im.thumbnail((512,512))
        image=np.array(im)
        if mat.get('alphaMode')=='BLEND':
            sample=(uv[ix].mean(1)%1*[im.width,im.height]).astype(int)
            ix=ix[image[sample[:,1],sample[:,0],3]>50]
        # UE procedural mesh front-face winding.
        ix=ix[:,[0,2,1]]
        parts.append((points,norms,uv,ix,image[:,:,[2,1,0,3]]))
    floor=np.min([p[0][:,:,2].min(1) for p in parts],0)
    top=max(float(p[0][:,:,2].max()) for p in parts)
    assert 135<top<225 and np.max(np.abs(floor))<25
    meta={'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'height_cm':round(top,2),'vertices':sum(len(p[2]) for p in parts),
        'faces':sum(len(p[3]) for p in parts),'bone_count':len(inv),'stride':stride,'foot_min_cm':round(float(floor.min()),2),'foot_max_cm':round(float(floor.max()),2)}
    print(name,meta)
    index[name]=meta
    out.write(struct.pack('<If',len(parts),stride*100))
    for points,norms,uv,ix,pixels in parts:
        points[:,:,2]-=floor[:,None]
        out.write(struct.pack('<4I',len(uv),ix.size,pixels.shape[1],pixels.shape[0]))
        out.write(pixels.tobytes())
        out.write(np.asarray(uv,'<f4').tobytes())
        out.write(ix.tobytes())
        out.write(np.concatenate([points,norms],2).astype('<f4').tobytes())

paths=json.loads(subprocess.check_output(['node',str(here/'crowd-routes.mjs')]))
with (here/'district.dat.cast.tmp').open('wb') as out:
    out.write(struct.pack('<4s3I',b'C113',len(names),frames,len(paths)))
    for p in paths:
        out.write(struct.pack('<IIf',p['count'],len(p['points']),p['total']*100))
        out.write(np.asarray(p['points'],'<f4').tobytes())
    for name in names:bake(name)
(here/'district.dat.cast.tmp').replace(here/'district.dat.cast')
shutil.copy2(assets/'LICENSE.txt',here/'CAST-LICENSE.txt')
(here/'cast.json').write_text(json.dumps(dict(cast=index,frames=frames,routes=[{k:v for k,v in p.items() if k!='points'} for p in paths]),indent=2))
