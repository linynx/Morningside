"""Compile the UE/Blender source mesh to lossless, axis-wise delta packets."""
import gzip, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

base=Path(sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else "web/dist/assets")
base.mkdir(parents=True,exist_ok=True)
pbr=Path("data/pbr")
INDEX=json.loads((pbr/"sources.json").read_text())
# Use the same source tint choices as Cycles without importing bpy.
text=Path("src/photography.py").read_text()
exec(text[text.index("TYPES ="):text.index("def uv_metres")])
layers=list(TYPES)
def textures():
    for layer in layers:
        n=1024 if layer in ["brick","grass","pavers","limestone","concrete"] else 512
        def scan(kind):
            return Image.open(pbr/(layer+"_"+kind+".jpg")).convert("RGB").resize((n,n),Image.Resampling.LANCZOS)
        color=scan("color")
        color.save(base/(layer+".webp"),quality=84,method=5)
        channels=scan("normal").split()
        rough=scan("roughness").getchannel(0)
        Image.merge("RGB",(channels[0],channels[1],rough)).save(base/(layer+"-nr.webp"),quality=82)
    # Radiance RLE. Keep the equirectangular top half, with a thin horizon skirt.
    with (pbr/"clouds.hdr").open("rb") as f:
        while not (line:=f.readline()).startswith(b"-Y "):
            if not line: raise ValueError("bad HDR")
        h,w=map(int,line.split()[1::2])
        sky=np.zeros((h//2+2,w,4),dtype='u1')
        for i in range(len(sky)):
            assert f.read(4)==bytes([2,2,w>>8,w&255])
            for j in range(4):
                row=bytearray()
                while len(row)<w:
                    k=f.read(1)[0]
                    row+=f.read(1)*(k-128) if k>128 else f.read(k)
                sky[i,:,j]=np.frombuffer(row,'u1')
        l=sky[:,:,:3].astype('f')*np.exp2(sky[:,:,3:].astype('f')-136)
        y,x=np.unravel_index(np.argmax(l[:,:,0]),l.shape[:2])
        print("sky",x/w,y/h,'range',np.percentile(l,[5,50,95,99]))
        # Store 0..8 linear in gamma 2.2, sun azimuth aligned to southwest in shader.
        img=Image.fromarray(np.clip((np.roll(l,w//2-x,axis=1)/8)**(1/2.2)*255,0,255).astype('u1'))
        img.resize((3072,768),Image.Resampling.LANCZOS).save(base/"sky.webp",quality=93)
    (base/'materials.txt').write_text((pbr/'README.md').read_text())
def refined_scene():
    import stonework, reading
    from survey_city import clip_streets
    src=json.loads(Path("output/scene.json").read_bytes())
    from survey_east import refine_east
    refine_east(src)
    import survey_massing
    survey_massing.refine(src)
    stonework.refine(src)
    reading.refine(src)
    import butler_exterior
    butler_exterior.refine(src)
    import campus_roofs
    campus_roofs.refine(src)
    import section_fit
    section_fit.refine(src)
    import low_detail, public_floors
    low_detail.refine(src)
    public_floors.refine(src)
    import commons
    commons.refine(src)
    import uppercity
    uppercity.refine(src)
    clip_streets(src)
    import strip_legacy
    strip_legacy.strip_legacy(src)
    import landform
    landform.refine(src)
    import canopy_garden, facades_field, field
    import north, math_north, uris_north
    import south_grove
    canopy_garden.refine(src,north.MAPLES+south_grove.EXTRA)
    import walk_trees
    walk_trees.plant(src)
    south_grove.plant(src)
    facades_field.refine(src)
    field.refine(src)
    south_grove.refine(src)
    import walk_fronts
    walk_fronts.refine(src)
    import low_axis, butler_axis, axis
    low_axis.refine(src)
    butler_axis.refine(src)
    axis.refine(src)
    import garden, chapel_garden
    garden.refine(src,defer_trees=True)
    chapel_garden.refine(src)
    import math_garden, residence_garden
    math_garden.refine(src)
    residence_garden.refine(src)
    math_north.refine(src)
    north.refine(src)
    uris_north.refine(src)
    import walk_halls,broadway_gate,amsterdam_gate,college_grade
    walk_halls.refine(src)
    walk_trees.refine(src)
    broadway_gate.refine(src)
    amsterdam_gate.refine(src)
    college_grade.refine(src)
    import south_grade,east_residences,furnald
    east_residences.refine(src)
    furnald.refine(src)
    import southwest_halls
    southwest_halls.refine(src)
    south_grade.refine(src)
    science_courts(src)
    import east_courts
    east_courts.refine(src)
    import public_art28, earl_gate28, bookstore28, lerner_gate28, gatehouse28
    for part in (public_art28, earl_gate28, bookstore28, lerner_gate28, gatehouse28):
        part.refine(src)
    import cathedral36, thirty35, enclave36, park29, ballfield29, seligman30, playgrounds30
    for part in (cathedral36, thirty35, enclave36, park29, ballfield29, seligman30, playgrounds30):
        part.refine(src)
    return src

def science_courts(src):
    import schapiro_court, mudd_court, pupin_court, engineering_plaza
    for part in (schapiro_court,mudd_court,pupin_court,engineering_plaza):
        part.refine(src)

def compile_mesh():
    src=refined_scene()
    if '--bake' in sys.argv:
        import daylight
        daylight.bake(src,base)  # six retained campus grids
    for key,m in json.loads(Path("output/web-people.json").read_bytes()).items():
        src["materials"][m["material"]]=list(bytes.fromhex(key))
        src["meshes"].append(m)
    mats={}
    for mat,color in src["materials"].items():
        layer=MAP.get(mat)
        rgb=np.array(TINTS.get(mat,color))
        # Encode texture tint / mean of scan, proper transfer done in GPU.
        if layer:
            rgb=rgb/np.maximum(INDEX[layer]["rgb"],1)*112
        kind=0
        if mat in ["CutStone","Pavers","Wien graphite","Ancel clay","Path","Sidewalk","Road","Granite","Terrazzo","Floor","Columbia_Marble","Campus slate"]: kind=1
        if "Glass" in mat or mat in ["Lerner_Glazing","Columbia_Reflections","Columbia_Transom","Water"]:kind=2
        if any(s in mat for s in ["Bronze","Copper","Steel","Gilt","Metal","Iron"]): kind=3
        if mat in ["Glow","Lamp","Columbia_Opal"]:kind=4
        if mat.startswith('Leaf'):kind=5
        if mat in ['Jade','Lamp lip']:kind=6
        mats[mat]=[*(np.clip(rgb.round(),0,255).astype('u1').tolist()),(layers.index(layer)+1 if layer else 0),kind,round(40*DIST.get(mat,1))]
    ids=list(mats)
    groups={}
    buildings=src['buildings']
    names=[b["name"] for b in buildings]
    anchors=trees=None
    for m in src['meshes']:
        name=m["name"]
        if "trees" in m: trees=m["trees"]; anchors=m["anchors"]
        if name=="Garden • Crowns": continue
        # Each façade and interior can be culled separately, while sharing a single shader.
        owner,_,part=name.partition(" • ")
        if owner in names and part.startswith("Level "):
            batch="i"+str(names.index(owner))
        elif owner in names: batch="b"+str(names.index(owner))
        else: batch=name
        groups.setdefault(batch,[]).append(m)
    blocks=bytearray()
    def add(vals):
        a=np.array(vals,dtype='<i4').ravel()
        a[1:]-=a[:-1]
        # Shuffle identical significance bytes together before entropy coding.
        blocks.extend(a.view('u1').reshape(-1,4).T.copy().tobytes())
    batches=[]
    for name,ms in groups.items():
        parts=[]
        for m in ms:
            v=np.round(np.array(m['vertices']).reshape(-1,3)*1000)
            parts.append([len(v),len(m['indices']),ids.index(m["material"]),int(m['collision'])])
            for axis in v.T:add(axis)
            add(m["indices"])
        batches.append([name,parts])
    info=dict(buildings=buildings,spawns=src["spawns"],trees=trees,anchors=anchors,
              layers=layers,darkJoinery=ids.index("BrickBrown"),materials=list(mats.values()),batches=batches,bytes=len(blocks))
    header=json.dumps(info,ensure_ascii=False,separators=(',',':')).encode()
    raw=struct.pack("<I",len(header))+header+blocks
    packet=gzip.compress(raw,compresslevel=7,mtime=0)
    print(len(raw),len(packet),len(groups))
    (base/'campus.bin').write_bytes(packet)
if __name__=='__main__':
    if 'textures' not in sys.argv:
        compile_mesh()
        import subprocess,os
        subprocess.run([sys.executable,'-B','src/front_light32.py'],check=True,
                       env={**os.environ,'WEB_DIST':str(base.parent)})
    if 'mesh' not in sys.argv: textures()
