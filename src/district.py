"""Common metre-space source for the detailed UE and Blender editions.

Reuses the exact web ground and city-shell packets, in local east/north/up.
No geodata service is required by either editor at load time.
"""
from collections import Counter
import gzip, json, hashlib, math, os, struct
from pathlib import Path
import numpy as np
from landform import XS, YS, sample
from web_export import refined_scene
import geom
from stonework import _capture

OUT=Path('output/district')
ASSETS=Path(os.getenv('WEB_DIST','web/dist'))/'assets'

def ground(scene):
    raw=gzip.decompress((ASSETS/'terrain.bin').read_bytes())
    start=4+struct.unpack('<I',raw[:4])[0]
    meta=json.loads(raw[4:start])
    pos=start+2*(len(XS)+len(YS))
    z=np.frombuffer(raw,'<i2',count=len(XS)*len(YS),offset=pos).reshape(len(YS),-1).cumsum(axis=1)*.01
    cov=np.frombuffer(raw,'u1',offset=pos+2*z.size).reshape(4096,1024)
    cover=np.stack([(cov>>(j*2))&3 for j in range(4)],axis=2).reshape(4096,4096)
    def at(x,y):
        return cover[np.floor(y*2+2048.5).astype(int),np.floor(x*2+2048.5).astype(int)]
    trees=meta['trees']
    levels=sample(z,*np.array(trees)[:,:2].T)
    scene['district']={'datum':meta['datum'],'trees':[[x,y,round(float(h),3),height,r,t]
        for (x,y,height,r,t),h in zip(trees,levels)],'objects':meta['objects'],
        'sha256':{k:hashlib.sha256((ASSETS/k).read_bytes()).hexdigest() for k in ['terrain.bin','shells.bin','fronts.json','campus.bin']}}
    xy=np.stack(np.meshgrid(XS,YS),axis=-1).astype(float)
    lo=xy[:-1,:-1]; span=xy[1:,1:]-lo
    mask=np.ones(lo.shape[:2],dtype=bool);X,Y=lo.transpose(2,0,1)
    for a,b,c,d,_ in meta['holes']:mask&=~((X>=a)&(X<c)&(Y>=b)&(Y<d))
    origin=lo[mask];step=span[mask]
    def sample_class(o):return at(*(origin+step*o).T)
    central=sample_class(.5)
    split=np.zeros(len(origin),dtype=bool)
    for i in [.065,.5,.935]:
        for j in [.065,.5,.935]:split|=central!=sample_class([i,j])
    # Midpoint subdivisions of a base cell keep the web triangle diagonal.
    # Split the shoreline, road edges and park paths, never the complete DEM.
    for sub,s in [(1,~split),(2,split & (step.max(1)<=2)),(3,split & (step.max(1)>2))]:
        d=step[s]/sub;o=origin[s]
        for ix in range(0,len(o),31000):
            a=o[ix:ix+31000];b=d[ix:ix+31000]
            grid=np.stack(np.meshgrid(np.arange(sub+1),np.arange(sub+1)),axis=2).reshape(-1,2)
            u=(a[:,None]+b[:,None]*grid).reshape(-1,2)
            v=np.column_stack([u,sample(z,*u.T)])
            i=np.arange((sub+1)**2).reshape(sub+1,sub+1)[:-1,:-1].ravel()
            tri=(i[:,None,None]+np.array([[0,1,sub+1],[1,sub+2,sub+1]])).reshape(-1,3)
            tri=(np.arange(len(a))[:,None,None]*(sub+1)**2+tri).reshape(-1,3)
            cx,cy=u[tri].mean(axis=1).T
            kind=at(cx,cy)
            for k,m in enumerate(['Sidewalk','Road','Grass','Water']):
                sel=tri[kind==k]
                if not len(sel):continue
                ids,faces=np.unique(sel.ravel(),return_inverse=True)
                scene['meshes'].append(dict(name=f'District • Terrain / {sub}-{ix}',material=m,
                    vertices=v[ids].round(3).ravel().tolist(),indices=faces.ravel().tolist(),collision=k!=3))
    return z

def blocks(scene,z):
    rows=json.loads(gzip.decompress((ASSETS/'shells.bin').read_bytes()))
    fronts=json.loads((ASSETS/'fronts.json').read_bytes())
    nwin=0
    with _capture() as out:
        for ident,year,base,h,kind,raw,roof,walls in rows:
            pts=np.array(raw).reshape(-1,3)*.01
            sides=np.array(walls).reshape(-1,5)
            edge=pts[sides[:,:2]]
            start,stop=edge[:,0],edge[:,1]
            use=(start[:,2]==0)&(stop[:,2]==0) if kind!=2 else np.ones(len(edge),bool)
            intervals=np.maximum(1,np.ceil(np.linalg.norm(start[:,:2]-stop[:,:2],axis=1)/2)).astype(int)
            xy=np.concatenate([a[:2]+(b-a)[:2]*np.arange(n)[:,None]/n for a,b,n,t in zip(start,stop,intervals,use) if t])
            land=np.sort(sample(z,*xy.T));street=land[int(len(land)*.2)]
            elev=street if base is None else base*.01-40.5
            if elev<land[0]-1.75 or elev>land[-1]+1.75:elev=street
            if kind==2:elev=max(elev,land[-1]+9-h*.01)
            pts[:,2]=np.where(pts[:,2]==0,min(elev,land[0])-1.25,pts[:,2]+elev)
            px,py=pts[0,:2]
            geom.group(f'District • Blocks / {int(px//280)},{int(py//280)}')
            face,remap=np.unique(roof,return_inverse=True)
            geom.emit(['Roof','Grey','Shade'][ident%3],pts[face],remap.ravel(),True)
            modern=year>=1960
            wall=(['Skyline','Skyline2','Skyline3','Band','Granite'] if modern else
                ['BrickBrown','Brick','BrickClaret','Skyline2','BrickRose','BrickRed','Skyline'])[ident% (5 if modern else 7)]
            levels,shops,*_=fronts.get(str(ident),[0,{}])
            grounds=sorted(float(sample(z,*((start[int(k),:2]+stop[int(k),:2])*.5))) for k in shops)
            floor=grounds[len(grounds)//2] if grounds else elev
            height=h*.01;pitch=height/max(1,int(.5+height/(3.39 if modern else 3.24)))
            if levels and 2.25<=(height+elev-floor)/levels<=6:pitch=(height+elev-floor)/levels
            for k,(i,j,r,l,bays) in enumerate(sides):
                a,b,c,d=pts[[i,j,r,l]]
                faces=([0,1,2] if j!=r else [])+([0,2,3] if i!=l else [])
                geom.emit(wall,[a,b,c,d],faces,True)
                if not bays or kind==2:continue
                vx,vy=b[:2]-a[:2];L=math.hypot(vx,vy)
                if L<.8:continue
                vx/=L;vy/=L
                near=abs(a[0])<365 and abs(a[1])<440
                step=L/bays
                if not near and step<2:continue
                hw=min(1.24,step*(.36 if modern else .223));hh=min(1.43,pitch*.277)
                first=max(0,math.ceil((max(a[2],b[2])-floor+hh)/pitch-.5))
                last=math.floor((min(c[2],d[2])-floor-hh)/pitch-.5)
                for level in range(first,last+1):
                    center=floor+pitch*(level+.5)
                    for q in range(int(bays)):
                        t=step*(q+.5)
                        x=a[0]+vx*t;y=a[1]+vy*t
                        if center-hh<land[0]-.13:continue
                        seed=(ident*133+q*37+level*41+int(i)*5)%17
                        mat='GlassGold' if seed==0 else 'Glass'+str(seed%4)
                        def panel(mat,b0,b1,l0,l1,offset):
                            X=x+vy*offset;Y=y-vx*offset
                            geom.quad(mat,(X+vx*b0,Y+vy*b0,center+l0),(X+vx*b1,Y+vy*b1,center+l0),
                                (X+vx*b1,Y+vy*b1,center+l1),(X+vx*b0,Y+vy*b0,center+l1))
                        panel(mat,-hw,hw,-hh,hh,.054)
                        if near:
                            panel('Band',-hw-.10,hw+.10,-hh-.13,-hh,.084)
                            panel('Metal',-hw,hw,-.047,.047,.082)
                        nwin+=1
    scene['meshes'].extend(out.values())
    scene['district'].update(neighbors=len(rows),window_quads=nwin)
    print('Buildings',len(rows),'estimated panes',nwin,flush=True)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    scene=refined_scene()
    print('Campus',len(scene['meshes']),flush=True)
    z=ground(scene)
    print('Terrain',len(scene['meshes']),flush=True)
    blocks(scene,z)
    stats=Counter()
    for m in scene['meshes']:
        assert m['material'] in scene['materials'],m['material']
        assert m['indices'] and len(m['indices'])%3==0 and min(m['indices'])>=0 and max(m['indices'])<len(m['vertices'])//3
        stats[m['name'].split(' /')[0] if m['name'].startswith('District') else 'Campus']+=len(m['indices'])//3
    print(stats,flush=True)
    print('Materials',len(scene['materials']),flush=True)
    path=OUT/'scene.json';part=OUT/'scene.part'
    part.write_text(json.dumps(scene,allow_nan=False,ensure_ascii=False,separators=(',',':')))
    part.replace(path)
    record={k:v for k,v in scene['district'].items() if k not in ('trees','objects')}
    record.update(bytes=path.stat().st_size,sha256_scene=hashlib.sha256(path.read_bytes()).hexdigest(),triangles=stats,
        tree_count=len(scene['district']['trees']),object_count=len(scene['district']['objects']))
    (OUT/'manifest.json').write_text(json.dumps(record,indent=2))
    print(record,flush=True)
if __name__=='__main__':main()
