"""Audit the real web packet against three geodata sources and scene.json.

uv run --frozen python src/survey_audit.py [path/to/campus.bin]
"""
from collections import Counter,defaultdict
import csv,sys,re,struct
from math import sin,cos
from hashlib import sha256
import gzip,json
from pathlib import Path
import shapely as shp
from shapely.geometry import Polygon,Point,mapping
from pyproj import Transformer
import numpy as np
from gis import project,a,x0,y0,polygons,osm
from survey_roofs import load_roofs,OUT,CRS,URL,xy

def profile(edges):
    """Maximum south elevation at 320 vertical cuts, not a rendered photo."""
    left=np.min(edges[:,:,0]);right=np.max(edges[:,:,0])
    n=320
    xs=np.linspace(left,right,n,endpoint=False)+(right-left)/(2*n)
    lo=np.searchsorted(xs,np.minimum(edges[:,0,0],edges[:,1,0]))
    hi=np.searchsorted(xs,np.maximum(edges[:,0,0],edges[:,1,0]))
    nz=hi>lo
    edges,lo,hi=edges[nz],lo[nz],hi[nz]
    counts=hi-lo
    c=counts.cumsum()
    i=np.arange(c[-1])+np.repeat(lo-c+counts,counts)
    (x,z),(u,v)=np.repeat(edges,counts,axis=0).transpose(1,2,0)
    roof=np.full(n,-1e3)
    np.maximum.at(roof,i,z+(xs[i]-x)*(v-z)/(u-x))
    return [[round(float(x),3),round(float(h),3)] for x,h in zip(xs,roof) if h>-950]

def read_packet(path):
    compressed=path.read_bytes()
    payload=gzip.decompress(compressed)
    offset=struct.unpack_from('<I',payload)[0]+4
    info=json.loads(payload[4:offset])
    assert len(payload)-offset==info['bytes']
    def read(n):
        nonlocal offset
        code=np.frombuffer(payload,'u1',n*4,offset).reshape(4,n).T.copy().view('<i4').ravel()
        offset+=n*4
        return code.cumsum()
    names={f'b{i}':b['name'] for i,b in enumerate(info['buildings'])}
    names.update({f'i{i}':b['name'] for i,b in enumerate(info['buildings'])})
    names.update({'Low • Rotunda and portico':'Low Library',
                  'Butler • Colonnade':'Butler Library',
                  'Chapel • Sanctuary':"St. Paul's Chapel"})
    heights=defaultdict(lambda:-999)
    triangles=defaultdict(list)
    ridges=defaultdict(list)
    decks=[]
    for group,parts in info['batches']:
        label=names.get(group)
        for n,m,mat,collision in parts:
            if not label and not group.startswith('Ancel Plaza • '):
                offset+=(n*3+m)*4
                continue
            coords=np.column_stack((read(n),read(n),read(n)))*.001
            f=read(m).reshape(-1,3)
            assert min(f.ravel())>=0 and max(f.ravel())<n
            if not label:
                if group in ('Ancel Plaza • Courtyard','Ancel Plaza • East wing'):
                    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
                    ridges['International Affairs Building'].append(coords[e][:,:,[0,2]])
                if collision and group in ('Ancel Plaza • Courtyard','Ancel Plaza • East wing'):
                    a=coords[f]
                    decks.extend(shp.polygons(a[(np.ptp(a[:,:,2],axis=1)<.001)&(a[:,0,2]>=5.5),:,:2]))
                continue
            heights[label]=max(heights[label],float(np.max(coords[:,2])))
            if not group.startswith('i'):
                e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
                ridges[label].append(coords[e][:,:,[0,2]])
            if collision and group.startswith('i'):
                b=info['buildings'][int(group[1:])]
                p=b['z'][b['levels'].index(b['entry'])]
                idx=np.all(np.abs(coords[f,2]-p)<.0006,axis=1)
                if np.any(idx):
                    triangles[label].extend(shp.polygons(coords[f[idx],:2]))
    assert offset==len(payload)
    plates={k:shp.union_all([p for p in polys if p.area>1e-6]) for k,polys in triangles.items()}
    deck=shp.union_all([p for p in decks if p.area>1e-6]).buffer(.01,join_style=2).buffer(-.01,join_style=2)
    return info,heights,plates,sha256(compressed).hexdigest(),{k:profile(np.vstack(v)) for k,v in ridges.items()},deck


def metric(p,q):
    if q is None or p is None:return (None,)*3
    return round(100*p.intersection(q).area/p.union(q).area,3),round(p.centroid.distance(q.centroid),3),round(p.hausdorff_distance(q),3)


def unproject(x,y):
    u=(x+17.15)*cos(a)+y*sin(a)
    v=-(x+17.15)*sin(a)+y*cos(a)
    return x0+u,y0+v

def write_matrix():
    # Coordinate changes between geographic CRSs are nonlinear. This affine
    # matrix is exact only after the transformation to EPSG:32618.
    M=np.array([[cos(a),-sin(a),0.,-x0*cos(a)+y0*sin(a)-17.15],
                [sin(a), cos(a),0.,-x0*sin(a)-y0*cos(a)],
                [0,0,1200/3937,0],[0,0,0,1]])
    center=np.array(Transformer.from_crs(4326,2263,always_xy=True).transform(-73.9626,40.8075))
    offsets=np.array([(i,j) for i in (-1,0,1) for j in (-1,0,1)])*1000.
    def local(a):
        return xy(np.column_stack(CRS.transform(a[:,0],a[:,1])))
    A=np.linalg.lstsq(np.column_stack((offsets,np.ones(len(offsets)))),local(center+offsets),rcond=None)[0]
    L=np.eye(4)
    L[:2,:2]=A[:2].T
    L[:2,3]=A[2]-A[:2].T@center
    L[2,2]=1200/3937
    test=center+np.array([(i,j) for i in range(-2000,2001,100) for j in range(-2000,2001,100)])
    err=np.max(np.linalg.norm((L[:2,:2]@test.T).T+L[:2,3]-local(test),axis=1))
    data=dict(units='meters, positive X east along College Walk, positive Y north along Broadway, Z absolute survey elevation',
              source='CityGML DA13 EPSG:2263 horizontal US survey feet. Height in survey feet; shifts to game level are separate.',
              operation='Use pyproj with always_xy=True, EPSG:2263 to 4326 then 32618 on XY only. Multiply the column [E_32618,N_32618,Z_ftUS,1] by the following row-major matrix.',
              utm_and_elevation_to_local=M.tolist(),local_to_utm_and_elevation=np.linalg.inv(M).tolist(),
              linearized_2263_to_local=L.tolist(),linearized_grid_check_max_m=float(err),linearized_test='41 x 41 control points within +/-2000 ft of center, not an error bound outside this region.',
              center_2263=center.tolist(),local_to_three_xyz=[[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],
              east_block_registration_m=dict(x=-.55,y=.75,z=-40.5),
              note='East Campus. Horizontal offset for the historical CityGML overlay. Surface elevations use NAVD88 minus 40.50 m. Ancel deck z=8.04 m. Individual facade edges may use more recent footprints.')
    (OUT/'coordinates.json').write_text(json.dumps(data,indent=2))

def ground(r):
    return shp.union_all([Polygon([(x,y) for x,y,z in rings[0]], [[(x,y) for x,y,z in hole] for hole in rings[1:]]).buffer(0)
                          for rings in r['GroundSurface']])

def main():
    master=json.loads(Path('output/scene.json').read_bytes())['buildings']
    orig=json.loads(Path('data/plan.json').read_bytes())
    assert master==orig
    target=Path(sys.argv[1] if len(sys.argv)>1 else 'web/dist/assets/campus.bin')
    info,heights,plates,checksum,profiles,deck=read_packet(target)
    bs=info['buildings']
    assert [b['name'] for b in bs]==[b['name'] for b in orig]
    assert sum(len(b['levels']) for b in bs)==595
    provenance={}
    guide=Path('output/daylight/Floors.csv')
    if guide.exists():
        with guide.open(encoding='utf-8-sig',newline='') as f:
            for line in csv.DictReader(f):
                provenance[(line['建筑'],line['游戏层名'])]=(float(line['模型标高 m']),line['建模依据'])
    old={b['name']:b for b in orig}
    city={k:(p,h,z) for k,p,h,z in polygons()}
    refreshed={int(f['properties']['doitt_id']):f for f in json.loads((OUT/'outer.geojson').read_bytes())['features']}
    base={int(f['properties']['doitt_id']):f for f in json.loads(Path('references/nyc.geojson').read_bytes())['features']}
    all_gml=load_roofs()
    floors={b['name']:b for b in json.loads(Path('data/floors.json').read_bytes())}
    ids=Counter(b['city_id'] for b in bs if b['city_id'])
    model={b['name']:Polygon(b['polygon']) for b in bs}
    source_labels={b['name']:b for b in orig}
    grouped={k:shp.union_all([model[b['name']] for b in bs if b['city_id']==k]) for k in ids}
    if not deck.is_empty:grouped[482852]=grouped[482852].union(deck)
    legacy={1273173:41212,1273174:195086}
    records={}
    for k in ids:
        matches=[r for r in all_gml if r['DOITT_ID']==legacy.get(k,k)]
        assert len(matches)==1,(k,len(matches))
        r=matches[0]
        if k in legacy:assert metric(ground(r),city[k][0])[0]>80
        records[k]=r
    labels={b['name'] for b in bs}
    shapes={int(k):(t['name'],Polygon(ps).buffer(0)) for k,t,ps in osm()
            if t.get('name') and 'building' in t and len(ps)>3 and ps[0]==ps[-1]}
    geographic=Transformer.from_crs(32618,4326,always_xy=True)
    rows=[]; full=[]; mismatches=[]
    for b in bs:
        n=b['name']
        p=model[n]
        x,y=p.centroid.coords[0]
        lon,lat=geographic.transform(*unproject(x,y))
        k=b['city_id']
        q,h,z=city[k] if k else (None,None,None)
        group=grouped.get(k)
        r=records.get(k)
        if k and refreshed[k]['geometry']!=base[k]['geometry']:mismatches.append(n)
        s=floors.get(n,{})
        pin=Point(project(s['lon'],s['lat'])) if s.get('lon') else None
        cap=b['z'][-1]-b['ground']
        top=heights[n]-b['ground']
        iou,shift,hd=metric(p,q)
        giou,gshift,ghd=metric(group,q)
        points=[(i,v) for i,v in shapes.items() if p.intersects(v[1])]
        osm_id,(osm_name,ref)=max(points,key=lambda kv:metric(p,kv[1][1])[0],default=(None,(None,None)))
        oiou,odiff,_=metric(p,ref)
        if oiou is None or oiou<30:osm_id=osm_name=oiou=odiff=None
        oldrec=old[n]
        roof_z=max((z for part in r['RoofSurface'] for ring in part for x,y,z in ring),default=None) if r else None
        ground_z=min((z for part in r['GroundSurface'] for ring in part for x,y,z in ring),default=None) if r else None
        # Representative roof of a complex includes different sub-buildings.
        rows.append(dict(name=n,doitt_id=k,scope=('tower' if n=='International Affairs Building' else 'shared' if k and ids[k]>1 else 'single' if k else 'underground'),
            group_size=ids[k],levels=len(b['levels']),x_m=round(x,3),y_m=round(y,3),lon=round(lon,7),lat=round(lat,7),
            model_m2=round(p.area,2),doitt_m2=round(q.area,2) if q else None,
            footprint_iou_pct=iou,centroid_delta_m=shift,boundary_hausdorff_m=hd,
            group_iou_pct=giou,group_centroid_delta_m=gshift,
            decoded_entry_slab_vs_model_iou_pct=metric(p,plates.get(n))[0],
            model_ground_m=b['ground'],model_cap_agl_m=round(cap,3),model_peak_agl_m=round(top,3),
            city_ground_m=z,city_roof_agl_m=h,cap_delta_m=round(cap-h,3) if h else None,peak_delta_m=round(top-h,3) if h else None,
            city_source=refreshed[k]['properties']['geom_source'] if k else None,
            historical_doitt_id=r['DOITT_ID'] if r else None,gml2014_ground_m=ground_z,gml2014_peak_m=roof_z,
            gml2014_height_m=round(roof_z-ground_z,3) if r else None,
            gml2014_ground_iou_pct=metric(p,ground(r))[0] if r else None,
            nearest_osm_way=osm_id,osm_label=osm_name,osm_iou_pct=oiou,osm_centroid_delta_m=odiff,
            cu_pin_outside_m=round(pin.distance(p),2) if pin else None,source=s.get('source'),
            master_xy_delta_m=round(p.centroid.distance(Polygon(oldrec['polygon']).centroid),3),
            master_doitt=oldrec.get('city_id')))
        historic=None
        if r:
            geom=np.vstack([np.column_stack((np.array(rings[0])[:-1,[0,2]],np.array(rings[0])[1:,[0,2]])).reshape(-1,2,2) for rings in r['RoofSurface']])
            historic=profile(geom)
        basis=[]
        for j,level in enumerate(b['levels']):
            value=provenance.get((n,level))
            basis.append(value[1] if value and abs(value[0]-b['z'][j])<.005 else '模型估算 · 待核实')
        full.append(dict(**rows[-1],model=b['polygon'],city=mapping(q) if q else None,
                         master=oldrec['polygon'],pin=[pin.x,pin.y] if pin else None,
                         entry=b['entry'],level_names=b['levels'],level_z=b['z'][:-1],basis=basis,
                         floor_plates=b.get('level_polygons'),datum=b.get('survey_datum_m'),profile=profiles[n],historic=historic,
                         deck=mapping(deck) if k==482852 and not deck.is_empty else None,
                         osm=mapping(ref) if osm_id else None,ground_gml=mapping(ground(r)) if r else None))
    # Include all historical polygons, not just a bounding-box proxy.
    (OUT/'campus-2014.json.gz').write_bytes(gzip.compress(json.dumps(records,separators=(',',':')).encode(),mtime=0))
    singles=[r for r in rows if r['scope']=='single']
    for tag,rs in [('single',singles),('all with city record',[r for r in rows if r['doitt_id']])]:
        print(tag,len(rs),'median IoU, centroid, cap MAE, peak MAE, entry plate IoU')
        print(np.median([r['footprint_iou_pct'] for r in rs]),np.median([r['centroid_delta_m'] for r in rs]),np.mean([abs(r['cap_delta_m']) for r in rs]),np.mean([abs(r['peak_delta_m']) for r in rs]),np.median([r['decoded_entry_slab_vs_model_iou_pct'] for r in rs]))
    print('worst plate matches',sorted([(r['decoded_entry_slab_vs_model_iou_pct'] or -1,r['name']) for r in rows])[:8])
    print('historical unmatched',len(legacy),'changes relative to current master',[r['name'] for r in rows if r['master_xy_delta_m']])
    print('geometry differs from current OTI extract',mismatches)
    with (OUT/'audit.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    data=dict(packet_sha256=checksum,source_sha256=sha256(Path('output/scene.json').read_bytes()).hexdigest(),campus_records=len(rows),levels=sum(r['levels'] for r in rows),
              city_ids=len(ids),shared_ids=[k for k,count in ids.items() if count>1],historic_crosswalk=legacy,city_record_count=sum(ids.values()),
              changed_in_disjoint_extract=mismatches,registered_direct_ids=len(ids)-len(legacy),
              references=dict(city="https://data.cityofnewyork.us/d/5zhs-2jue",citygml=URL,osm="https://www.openstreetmap.org/copyright"),buildings=full)
    (OUT/'audit.json').write_text(json.dumps(data,ensure_ascii=False,indent=1))
    if (OUT/'audit-template.html').exists():
        (OUT/'index.html').write_text((OUT/'audit-template.html').read_text().replace('/* GEODATA */',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
    write_matrix()

if __name__=='__main__':main()
