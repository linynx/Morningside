"""Build a standalone V32 facade companion for the native district loader."""
import gzip, json, os, struct, subprocess, hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
os.chdir(root)
web=root/os.environ.setdefault('WEB_DIST','web-stone32/.sites-checkout/dist')/'assets'
out=root/'output/ue-front32'
out.mkdir(parents=True,exist_ok=True)
from ue_district import packet
import district
from landform import sample

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,ob):
    p.write_text(json.dumps(ob,ensure_ascii=False,separators=(',',':'),allow_nan=False))
def generate():
    base=root/'output/ue-steps19/scene.json'
    assert sha(base)==json.loads((base.parent/'input.json').read_text())['scene_sha256']
    source=sha(web/'campus.bin')
    data,stats=packet()
    (out/'district.dat.tmp').write_bytes(data)
    replacement={'meshes':[],'materials':{}}
    z=district.ground(replacement)
    rows=json.loads(gzip.decompress((web/'shells.bin').read_bytes()))
    cut={228616,1215074,1283939,1283940}
    def tile(r):return (r[5][0]//28000,r[5][1]//28000)
    gone=[r for r in rows if r[0] in cut]
    assert len(gone)==4
    tiles={tile(r) for r in gone}
    assert tiles=={(1,-1),(0,-1),(0,-2)}
    fresh=[r for r in rows if tile(r) in tiles and r[0] not in cut]
    patch=out/'subset'
    patch.mkdir(exist_ok=True)
    (patch/'shells.bin').write_bytes(gzip.compress(json.dumps(fresh).encode()))
    (patch/'fronts.json').write_bytes((web/'fronts.json').read_bytes())
    district.ASSETS=patch
    district.blocks(replacement,z)
    replacement['district']['neighbors']=len(rows)-4
    replacement['district']['replacement_window_quads']=replacement['district'].pop('window_quads')
    replacement['omit']=['District • Blocks / %d,%d'%t for t in sorted(tiles)]
    assert set(m['name'] for m in replacement['meshes'] if 'Blocks /' in m['name'])==set(replacement['omit'])
    raw=gzip.decompress((web/'campus.bin').read_bytes())
    k=4+struct.unpack('<I',raw[:4])[0]
    meta=json.loads(raw[4:k])
    cursor=k
    groups={n:(start,end) for n,region,start,end in meta['sunStudy']}
    assert len(groups)==17
    means=json.loads(Path('data/pbr/sources.json').read_text())
    summary={}
    labels={1:'granite',2:'glass',3:'metal',4:'lamp',5:'leaf',6:'bronze'}
    def unpack(count):
        nonlocal cursor
        a=np.frombuffer(raw,'u1',4*count,cursor).reshape(4,-1).T.copy()
        cursor+=count*4
        return a.view('<i4').ravel().cumsum(dtype=np.int32)
    n=0
    for name,parts in meta['batches']:
        if name not in groups:
            cursor+=sum(4*(3*nv+ni) for nv,ni,*_ in parts)
            continue
        assert n==groups[name][0]
        info=summary[name]={'vertices':0,'faces':0,'solid':0}
        for nv,ni,index,collision in parts:
            v=np.column_stack([unpack(nv) for _ in range(3)]).astype(float)*.001
            f=unpack(ni)
            assert ni%3==0 and f.min()>=0 and f.max()<nv and np.isfinite(v).all()
            r,g,b,l,t,_=meta['materials'][index]
            rgb=np.array([r,g,b],float)
            label=labels.get(t,'cast')
            if l:
                layer=meta['layers'][l-1]
                rgb*=np.asarray(means[layer]['rgb'])/112.
                if t<2:label=layer
            mat='Facade %s %d'%(label,index)
            replacement['materials'][mat]=np.clip(rgb.round(),0,255).astype(int).tolist()
            replacement['meshes'].append(dict(name=name,material=mat,collision=bool(collision),
                                              vertices=v.round(3).ravel().tolist(),indices=f.tolist()))
            n+=nv
            info['vertices']+=nv
            info['faces']+=ni//3
            info['solid']+=(ni//3)*collision
        assert n==groups[name][1]
    assert cursor==k+meta['meshBytes'] and len(raw)==cursor+n and set(summary)==set(groups)
    assert source==sha(web/'campus.bin')
    spots=[('Cathedral West Front',144.24,-329.076,90),
           ('30 Morningside Drive',318.97,-208.83,-89.54),
           ('Enclave at the Cathedral',248.8,-255.5,180),
           ('North Transept',267.85,-259.03,180),
           ('West 113th Street',171.5,-258.1,104)]
    replacement['views']=[dict(name=title,x=x,y=y,z=round(float(sample(z,x,y))+.012,3),yaw=yaw,level='',building='') for title,x,y,yaw in spots]
    write(out/'replacement.json',replacement)
    print('New meshes',len(summary),n,'vertices',sum(v['faces'] for v in summary.values()),'triangles',flush=True)
    subprocess.run(['node','--max-old-space-size=5000','src/ue_front32.mjs'],check=True)
    (out/'district.dat.tmp').replace(out/'district.dat')
    stats.update(native_entry_panes=24,extra_solid_triangles=54,
                 base_scene_sha256=sha(base),retained_base='V19 campus, streetscape outside the rebuilt blocks',
                 tile_replacements=replacement['omit'],views=replacement['views'],
                 sources=summary,vertices=n,removed=sorted(cut),rebuilt_blocks=len(fresh),web_dist=os.environ['WEB_DIST'],web_source=source,
                 scene_sha256=sha(out/'scene.json'),district_sha256=sha(out/'district.dat'))
    (out/'input.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
if __name__=='__main__':generate()
