"""Morningside's web terrain. Coordinates are metres east/north in the campus
frame. Elevation in the game is NAVD88 minus DATUM. Camera, vehicle and
walking queries share the triangles that are actually drawn.
"""
from pathlib import Path
import gzip, json, struct, sys
import numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import box,Polygon
import shapely as shp
from survey_city import OUT, features, parts
from streets import write_mask
from stonework import _capture
import geom

DATUM=40.50
# Only retain the designed walks where they interlock with buildings. The
# north terrace is a separate raised deck, bordered by vertical retaining walls.
PADS=[(-122,-162,122,10,0),(144,-132,296,158,0),
      (146,170,286,236,-2.2),(146,408,214,472,-16.85)]
# Keep the grade correction over the entire east campus, but cut the deck
# at the two public cross streets. Terrain and walking geometry must share
# the exact even-metre breakpoints of the local DEM triangulation.
DECKS=PADS[:1]+[(144,-132,296,-96,0),(144,-80,288,-14,0),
                 (144,10,288,156,0)]+PADS[2:]
HOLES=DECKS+[(-120,10,120,306,0)]
HERE=Path('output/relief')
HERE.mkdir(exist_ok=True)
def kernel(a,n=1):
    for _ in range(n):
        a=np.pad(a,((0,0),(1,1)),mode='edge')
        a=(a[:,:-2]+2*a[:,1:-1]+a[:,2:])*.25
        a=np.pad(a,((1,1),(0,0)),mode='edge')
        a=(a[:-2]+2*a[1:-1]+a[2:])*.25
    return a

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def axis(lo,a,b,hi):
    return np.unique(np.r_[lo,np.arange(a-6,lo,-6),np.arange(a,b+2,2),np.arange(b+6,hi,6),hi]).astype('<i2')
XS=axis(-976,-320,322,960)
YS=axis(-924,-340,500,992)
def sample(z,x,y):
    i=np.clip(np.searchsorted(XS,x,side='right')-1,0,len(XS)-2)
    j=np.clip(np.searchsorted(YS,y,side='right')-1,0,len(YS)-2)
    u=np.clip((x-XS[i])/(XS[i+1]-XS[i]),0,1)
    v=np.clip((y-YS[j])/(YS[j+1]-YS[j]),0,1)
    return np.where(u+v<=1,z[j,i]*(1-u-v)+z[j,i+1]*u+z[j+1,i]*v,
        z[j+1,i+1]*(u+v-1)+z[j,i+1]*(1-v)+z[j+1,i]*(1-u))

def grids(dest):
    # Each cell is classified through the same projected polygons as the
    # streets and skyline, with priority for bridges and carriageways.
    write_mask(dest)
    streets=np.unpackbits(np.frombuffer(gzip.decompress((dest/'streets.bin').read_bytes()),dtype='u1')).reshape(4096,4096)
    _,flats,crowns=json.loads(gzip.decompress((OUT/'skyline.bin').read_bytes()))
    cover=Image.new('L',(4096,4096))
    draw=ImageDraw.Draw(cover)
    def pixels(v):return list(map(tuple,np.rint(np.array(v)*2+2048).astype(int)))
    for layer,rings,xy,ix in flats:
        if layer!=3:continue
        v=np.array(xy).reshape(-1,2)*.01
        for i,t in enumerate(rings):
            draw.polygon(pixels(v[(rings[i-1] if i else 0):t]),fill=2 if i==0 else 0)
    # Riverbank is independent of the road layer. Cut the water at the actual
    # mapped shore instead of treating every low inland depression as water.
    for props,geom0 in features('water'):
        for p in parts(geom0):
            if p.bounds[0]>-350:continue
            draw.polygon(pixels(p.exterior.coords),fill=3)
            for ring in p.interiors:draw.polygon(pixels(ring.coords),fill=0)
    cover=np.array(cover)
    cover[streets>0]=1
    for a,b,c,d,_ in HOLES:
        cover[2048+b*2:2048+d*2,2048+a*2:2048+c*2]=0
    from streetscape import outline
    objects=outline(cover,HOLES)
    assert cover[2048,548]==3
    road=cover==1
    (dest/'streets.bin').write_bytes(gzip.compress(np.packbits(road).tobytes(),mtime=0))
    small=cover[::2,::2]
    dem=np.load('output/terrain-data/dem.npy')
    orig=dem[YS[:,None]+950,XS[None,:]+1100].astype(float)
    # Preserve rock outcrops, soften isolated lidar spikes, and make a
    # four-wheel road surface by low passing cross-carriageway returns.
    xx,yy=np.meshgrid(XS.astype(float),YS.astype(float))
    x,y=xx.astype(int),yy.astype(int)
    water=small[y+1024,x+1024]==3
    drivable=small[y+1024,x+1024]==1
    raw=kernel(dem,2)
    local=raw[y+950,x+1100].astype(float)
    # Keep points away from the abutments on two campus avenues. A bridge
    # or the podium must not lift the road beneath it.
    for x1,x2,start,end in [(-158,-124,-358,500),(124,142,-358,500)]:
        ids=np.nonzero((XS>=x1)&(XS<=x2))[0]
        rows=np.nonzero((YS>=start)&(YS<=end))[0]
        g=local[np.ix_(rows,ids)]
        line=np.median(g,axis=1)
        line=np.convolve(np.pad(line,5,mode='edge'),np.hanning(11)/5,mode='valid')
        local[np.ix_(rows,ids)]=line[:,None]+np.clip(g-line[:,None],-.19,.19)*.37
    z=local-DATUM
    relax=kernel(drivable.astype(float),3)
    z+=np.clip((kernel(z,2)-z),-.5,.5)*relax
    adjusted=np.zeros_like(z)
    for a,b,c,d,h in PADS:
        radius=14 if b==408 else (20 if a<0 else 16)
        # Keep the west edge of the Amsterdam driving lane continuous.
        delta=np.hypot(np.maximum(0,np.maximum(a-xx,xx-c)),np.maximum(0,np.maximum(b-yy,yy-d)))
        weight=1-smooth(delta/radius)
        # The school sits below W 121st. Keep that pad off the public
        # carriageway. The height change belongs at its retaining edge.
        if b==408:weight*=smooth((yy-406)/2)
        if b==170:weight*=smooth((yy-158)/12)
        if b==-132:weight*=1-smooth((yy-158)/12)
        z+=weight*(h-z)
        adjusted=np.maximum(weight,adjusted)
    # Design surface of the retained upper campus has 6m elevation. This
    # area is cut out of the terrain mesh, as are the other manual pads.
    raised=(x>-120)&(x<120)&(y>=12)&(y<306)
    z[raised]=6.
    z[water]=-DATUM
    z=np.maximum(z,-DATUM)
    # Limit discontinuities along the two principal carriageways, keeping
    # intersections and compound grades represented by continuous triangles.
    for x1,x2 in [(-156,-126),(124,142)]:
        ids=np.nonzero((XS>=x1)&(XS<=x2))[0]
        rows=np.nonzero((YS>=-360)&(YS<=500))[0]
        band=np.ix_(rows,ids)
        g=z[band]
        line=np.median(g,axis=1)
        off=(x1>0)*(1-smooth((YS[rows]-165)/22))*smooth((YS[rows]+160)/32)
        line=line*(1-off)
        # Monotone slope envelope used only inside these road strips.
        for j in range(1,len(line)):line[j]=np.clip(line[j],line[j-1]-.212,line[j-1]+.212)
        for j in range(len(line)-2,-1,-1):line[j]=np.clip(line[j],line[j+1]-.212,line[j+1]+.212)
        z[band]=line[:,None]+np.clip(g-line[:,None],-.08,.08)*.22
    # Blend avenue crowns into the crossing street instead of exposing
    # the seam between the LiDAR street and a levelled campus foundation.
    # Keep both sidewalks and all driveway mouths at their existing grades.
    for ymid,lo,hi in [(-168,-126,-88),(-168,124,86),(-168,140,170),
                       (162,140,168),(242,140,172),(318,140,170)]:
        for j in np.where(abs(YS-ymid)<=6)[0]:
            if ymid==-168 and YS[j]>=-162:continue
            if ymid==162 and not 156<YS[j]<170:continue
            if ymid==242 and YS[j]<=236:continue
            idx=np.where((XS>=min(lo,hi))&(XS<=max(lo,hi)))[0]
            if hi<lo:idx=idx[::-1]
            target=z[j,idx[-1]]
            base=z[j,idx[0]]
            z[j,idx]=np.linspace(base,target,len(idx))
    from college_grade import road_grid
    import south_grade
    z=south_grade.road_grid(road_grid(np.round(z,2)))
    from east_grade import road_grid as east_grid
    z=east_grid(z)
    core=(x>-122)&(x<122)&(y>10)&(y<306)
    active=(~water)&(~core)&(adjusted<.01)
    dz=np.abs(z+DATUM-orig)
    results=dict(grid=[len(XS),len(YS)],datum=DATUM,pitch_m=[2,6],
        nominal_cell_count=int(z.size),exterior_unpadded_samples=int(active.sum()),
        delta_to_source_grid_m=[float(v) for v in np.percentile(dz[active],[50,90,95,99])],
        checks=[dict(local=[i,j],NAVD88_m=round(float(dem[950+j,1100+i]),2),
                modeled_m=round(float(sample(z,i,j))+DATUM,2)) for i,j in
                  [(0,0),(-132,-2),(133,-2),(0,55),(-62,243),(135,288),(295,100),(500,100),(-750,0),(-332,400),(-150,420),(136,488)]])
    print(results)
    (HERE/'grade.json').write_text(json.dumps(results,indent=2))
    np.save(HERE/'grade.npy',z)
    # Replace park proxies with inventoried NYC Parks trees. Prune points
    # outside the visible district and points in the widened simulation lanes.
    crowns=[]
    for kind in ['trees','parks']:
        data=json.loads((Path('output/street-trees')/(kind+'.json')).read_bytes())
        for px,py,h,r,t in data:
            if not (-970<px<955 and -919<py<987):continue
            if cover[round(2*py)+2048,round(2*px)+2048] in (1,3):continue
            if abs(px)<122 and -162<py<306:continue
            crowns.append([px,py,h,r,t])
        results[kind]=len(crowns)-results.get('trees',0)
    results['street_objects']=len(objects)
    print('Forestry points',len(crowns),results['trees'],results['parks'])
    (HERE/'grade.json').write_text(json.dumps(results,indent=2))
    meta=json.dumps(dict(nx=len(XS),ny=len(YS),datum=DATUM,holes=HOLES,trees=crowns,objects=objects),separators=(',',':')).encode()
    words=np.rint(z*100).astype('<i2')
    words[:,1:]=np.diff(words,axis=1)
    classes=np.zeros((4096,1024),dtype='u1')
    for k in range(4):classes|=cover[:,k::4]<<(k*2)
    buf=struct.pack('<I',len(meta))+meta+XS.tobytes()+YS.tobytes()+words.tobytes()+classes.tobytes()
    (dest/'terrain.bin').write_bytes(gzip.compress(buf,compresslevel=8,mtime=0))
    print('Terrain bytes', (dest/'terrain.bin').stat().st_size)
    return z

def refine(scene):
    z=np.load(HERE/'grade.npy')
    for b in scene['buildings']:
        pts=np.array(b['polygon'])
        x,y=np.mean(pts,axis=0)
        h=next((h for a,l,c,d,h in PADS if a<x<c and l<y<d),0)
        if h==0:continue
        b['ground']=round(b['ground']+h,3)
        b['z']=[round(i+h,3) for i in b['z']]
        if b.get('door'):b['door'][2]=round(b['door'][2]+h,3)
        for s in scene['spawns']:
            if s['building']==b['name']:s['z']=round(s['z']+h,3)
        for m in scene['meshes']:
            if m['name'].partition(' • ')[0]!=b['name']:continue
            p=m['vertices'];p[2::3]=[round(v+h,3) for v in p[2::3]]
    with _capture() as replacement:
        geom.group('Ground • Terraces')
        occupied=shp.union_all([Polygon(b['polygon']).buffer(-.09) for b in scene['buildings'] if b['style']!='below'])
        for a,l,c,d,h in DECKS:
            geom.poly('Sidewalk',box(a,l,c,d).difference(occupied),h-.06,.06,True)
        # Fit a foundation below the northern graded roads, leaving the podium
        # intact. The bottom is hidden even where the street drops by 9m.
        geom.group('City • Foundations')
        for s in [-1,1]:
            geom.box('Granite',s*120.9,158,-6.9,.18,296,14.,collision=True)
            for j in range(10,306,4):
                h=float(sample(z,s*121,j+2))
                if h<-.15:geom.box('Band',s*121.02,j+2,h*.5,.23,.29,-h+.5)
        geom.box('Granite',0,305.93,-6.95,242,.14,14.,collision=True)
        for x,w in [(-30.4,8.7),(32.2,11.5)]:
            geom.box('Steel',x,290,30.1,w,3.5,3.5)
            geom.box('Glass1',x,290,30.5,w+.02,3.61,1.89)
    keep=[]
    for m in scene['meshes']:
        n=m['name'];mat=m['material']
        if (n=='Ground • Terraces' and mat=='Sidewalk') or n=='City • Neighbors' or (n=='City • Streets' and mat!='Hedge'):continue
        if n in ('City • Broadway and Amsterdam','City • Streets','Garden • Trunks','Garden • Fallen leaves','Garden • Crowns'):
            if 'trees' in m:
                for t in m['trees']:
                    if abs(t['x'])<=122 and t['y']<=307: continue
                    delta=float(sample(z,t['x'],t['y']))
                    t['z']=round(t['z']+delta,3)
                    for a in m['anchors'][t['first']:t['first']+t['count']]:
                        a[2]=round(a[2]+delta,3)
            # Anchor median planting, sidewalk lamps and streetside trees to grade.
            v=np.array(m['vertices'],dtype=float).reshape(-1,3)
            if n=='City • Streets':
                q=v.reshape(-1,8,3)
                q[:,:,2]+=sample(z,q[:,:,0].mean(1),q[:,:,1].mean(1))[:,None]
            else:
                use=(np.abs(v[:,0])>122.4)
                if n.startswith('Garden'):use|=(v[:,1]>307)|(v[:,1]<-162)
                v[use,2]+=sample(z,v[use,0],v[use,1])
            m['vertices']=np.round(v,3).ravel().tolist()
        keep.append(m)
    scene['meshes']=keep+list(replacement.values())
    scene['terrain']='NAVD88'
    return scene
if __name__=='__main__':
    grids(Path(sys.argv[1] if len(sys.argv)>1 else 'web/dist/assets'))
