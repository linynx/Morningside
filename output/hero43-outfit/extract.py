from pathlib import Path
from PIL import Image,ImageFilter
from io import BytesIO
import numpy as np, struct, json
OUT=Path('output/hero43-outfit')
SRC=Path('output/people-research/raw')
name='andre'
data=(SRC/(name+'_casual.glb')).read_bytes()
n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n])
def buffer(i):
 b=g["bufferViews"][i];off=20+n+8+b.get('byteOffset',0);return data[off:off+b['byteLength']]
def read(i):
 a=g['accessors'][i];b=buffer(a['bufferView'])
 return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def image(i):
 t=g['textures'][i];source=t["source"] if "source" in t else t['extensions']['EXT_texture_webp']['source']
 return Image.open(BytesIO(buffer(g['images'][source]['bufferView']))).convert('RGB')
obj=next(v for v in g['nodes'] if v.get('name')=='Outfit_original')
part=g['meshes'][obj['mesh']]['primitives'][0]
attrs=part["attributes"]
P,N,T,B,W=[read(attrs[a]).astype(float) for a in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
B=B.astype(int)
F=read(part["indices"]).reshape(-1,3).astype(int)
Mat=g['materials'][part['material']]
skin=g['skins'][obj['skin']]
at=np.linalg.inv(read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1))[:,:3,3]
names=[g['nodes'][i]['name'].split(':')[-1] for i in skin['joints']]
groups=np.arange(len(P))
for a,b,c in F:
 for j in [b,c]:groups[groups==groups[j]]=groups[a]
# Matched left and right denim UV islands and topology from the original
# Rocketbox outfit. No other parts of the model are included.
import hashlib
assert hashlib.sha256(data).hexdigest()=='65c2dd49191505efe01546ff73dd98a0eada760059628612f1aa5e07785b2953'
sel=np.isin(groups,[193,1358])
assert sum(sel)==340
F=F[sel[F].all(axis=1)]
F=np.cumsum(sel)[F]-1
spec=[0,1,2,3,4,6,7,8]
assert [names[i] for i in spec]==['Hips','Spine','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot']
weights=np.array([np.sum((B==i)*W,axis=1) for i in spec]).T[sel]
assert np.max(np.abs(weights.sum(axis=1)-1))<.002
P=P[sel][:,[0,2,1]]*100;T=T[sel];N=N[sel][:,[0,2,1]]
BIND=at[spec][:,[0,2,1]]*100
# Preserve UV splits at the outer seams while joining normals, positions
# and weights. Two rounds of Loop refinement give shoulders to the folds.
def weld(pos):
  _,map=np.unique(np.round(pos,3),axis=0,return_inverse=True)
  return map.flatten()
def smooth(pos,uv,wt,tris):
  merged=weld(pos);count=max(merged)+1
  left=np.zeros((count,11));np.add.at(left,merged,np.c_[pos,wt])
  left=left/np.bincount(merged)[:,None]
  adj=[set() for i in left];opps={}
  for a,b,c in merged[tris]:
    for i,j,k in [(a,b,c),(b,c,a),(c,a,b)]:
      adj[i].add(j);adj[j].add(i)
      opps.setdefault(tuple(sorted((i,j))),[]).append(k)
  result=left.copy()
  for i,a in enumerate(adj):
    border=[j for j in a if len(opps[tuple(sorted((i,j)))])==1]
    if border:
      result[i]=left[i]*.93+.07*left[border].mean(axis=0)
    else:result[i]=left[i]*.736+.264*left[list(a)].mean(axis=0)
  edge={};s=result[merged].tolist();t=uv.tolist();ft=[]
  def midpoint(i,j):
    key=tuple(sorted((i,j)))
    if key in edge:return edge[key]
    a,b=sorted((merged[i],merged[j]));opp=opps[(a,b)]
    h=.5*(left[a]+left[b])
    if len(opp)==2:h=h*.819+.181*left[opp].mean(axis=0)
    edge[key]=len(s);s.append(h.tolist());t.append(((uv[i]+uv[j])*.5).tolist())
    return edge[key]
  for a,b,c in tris:
    ab,bc,ca=midpoint(a,b),midpoint(b,c),midpoint(c,a)
    ft.extend(((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)))
  s=np.array(s)
  return s[:,:3],np.array(t),s[:,3:],np.array(ft)
for _ in range(2):P,T,weights,F=smooth(P,T,weights,F)
# Restrict output to the cropped denim and keep the atlas islands separate.
im=image(Mat['pbrMetallicRoughness']['baseColorTexture']['index'])
assert im.size==(2048,2048)
packed=Image.new("RGB",(1152,896))
packed.paste(im.crop((0,0,576,896)),(0,0))
packed.paste(im.crop((1472,0,2048,896)),(576,0))
T[:,0]=np.where(T[:,0]<.5,T[:,0]*2048,T[:,0]*2048-896)/1152
T[:,1]=T[:,1]*2048/896
assert T.min()>0 and T.max()<1
packed=packed.resize((1024,1024),Image.Resampling.LANCZOS)
# Cool wash and subtle thread contrast. The baked fly, belt, side seams,
# pocket rivets and knee wrinkles come from the material, not generated decals.
pixels=np.asarray(packed,dtype=float)
threads=pixels-np.asarray(packed.filter(ImageFilter.GaussianBlur(2)),float)
grain=np.random.default_rng(43).normal(0,1.25,(1024,1024,1))
pixels=np.clip((pixels+threads*.32+grain)*np.array([.674,.718,.768])+[1,2,3],3,254).astype(np.uint8)
# Restrict micro-displacement to joined verts away from the hard seam.
def norm(pos,tris):
  nor=np.zeros_like(pos);a,b,c=pos[tris].transpose(1,0,2)
  v=np.cross(c-a,b-a)
  for col in tris.T:np.add.at(nor,col,v)
  group=weld(pos);sn=np.zeros_like(pos);np.add.at(sn,group,nor)
  v=sn[group];return v/np.maximum(1e-9,np.linalg.norm(v,axis=1,keepdims=True))
uv=(T*1024).astype(int)
shadow=pixels[uv[:,1],uv[:,0]].mean(axis=1)
blur=np.asarray(Image.fromarray(pixels).filter(ImageFilter.GaussianBlur(16)),float)
delta=np.clip((shadow-blur[uv[:,1],uv[:,0]].mean(axis=1))*.011,-.215,.215)
gp=weld(P);delta=np.bincount(gp,weights=delta)[gp]/np.bincount(gp)[gp]
P+=norm(P,F)*delta[:,None]
N=norm(P,F)
assert np.min(np.linalg.norm(N,axis=1))>.99
# Shift bulk weight away from the foot as the toe leaves the ground so the
# cuffs ride on the ankle instead of flattening with the shoe.
for foot in (4,7):
  weights[:,foot-1]+=weights[:,foot]*.87;weights[:,foot]*=.13
weights/=weights.sum(axis=1,keepdims=True)
gp=weld(P);assert max(gp)<65535
out=bytearray(struct.pack('<4sII',b'DM43',len(P),F.size))
out+=BIND.astype('<f4').tobytes()
for p,n,uv,w in zip(P,N,T,weights):out+=struct.pack('<16f',*p,*n,*uv,*w)
out+=F.astype('<i4').tobytes()
out+=Image.fromarray(pixels).convert('RGBA').tobytes('raw','BGRA')
(OUT/'Denim43.bin').write_bytes(out)
(OUT/'Denim43-LICENSE.txt').write_text('Denim43 includes a cropped, adjusted version of the Andre outfit mesh and texture from Microsoft Rocketbox / Avatar Studio. The original rig weights have been transferred to the new skeleton.\n\n'+(SRC/'LICENSE').read_text()+'\n\n'+(SRC/'MICROSOFT-LICENSE.md').read_text())
print('Vertices',len(P),'triangles',len(F),'base bounds',P.min(axis=0),P.max(axis=0),'bytes',len(out),'ref',BIND)
