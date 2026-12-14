"""Crop NOAA 9307 bare-earth 1 US-foot GeoTIFF directly by HTTP byte ranges.
Run from morningside/ using uv run --frozen python src/terrain_data.py.
"""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from math import cos,sin
import struct, json,zlib,hashlib,sys,subprocess
import numpy as np
from pyproj import Transformer
from shapely.geometry import Polygon,box
from gis import x0,y0,a
OUT=Path('output/terrain-data')
OUT.mkdir(exist_ok=True,parents=True)
URL='https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/dem/NYC_topobathy_BE_DEM_2017_9307/be_NYC_029.tif'
ETAG='"08feb34cd42ac1e41f25299feb959e40-38"'
USFT=1200/3937
X0,X1,Y0,Y1=-1100,1100,-950,1100
S=512
convert=Transformer.from_crs(32618,6539,always_xy=True)

def get(path,lo,hi):
    """Download a range from one pinned TIFF, never a full 300 MB object."""
    expected=hi-lo+1
    if not path.is_file() or path.stat().st_size!=expected:
        response=subprocess.run(['curl','--silent','--show-error','--fail','--retry','3','--max-time','120',
                    '--range',f'{lo}-{hi}','--max-filesize',str(expected),
                    '--header','If-Match: '+ETAG, URL],check=True,capture_output=True)
        assert len(response.stdout)==expected
        path.write_bytes(response.stdout)
    return path.read_bytes()

def geotiff():
    h=get(OUT/'tiff-header.bin',0,65535)
    assert h[:4]==b'II*\0'
    p=struct.unpack_from('<I',h,4)[0]
    n=struct.unpack_from('<H',h,p)[0]
    tags={}
    for i in range(n):
        tag,dtype,count,offset=struct.unpack_from('<HHII',h,p+2+12*i)
        if count==1:tags[tag]=offset
        elif dtype in (3,4,12):tags[tag]=np.frombuffer(h,{3:'<u2',4:'<u4',12:'<f8'}[dtype],count,offset)
    assert (tags[256],tags[257],tags[258],tags[259],tags[317],tags[322],tags[323],tags[339])==(12511,25000,32,8,3,512,512,3)
    assert np.allclose(tags[33550],[1,1,1]) and np.allclose(tags[33922],[0,0,0,987489,250000,0])
    crs=tags[34735][4:].reshape(-1,4)
    keys={int(tag):int(code) for tag,_,_,code in crs}
    assert (keys[1025],keys[3072],keys[4096],keys[3076],keys[4099])==(1,6539,6360,9003,9003)
    return tags[324].reshape(-1,25),tags[325].reshape(-1,25)

def pixel(x,y):
    """Floating native pixel center index, origin at northwest."""
    east=x0+(x+17.15)*cos(a)+y*sin(a)
    north=y0-(x+17.15)*sin(a)+y*cos(a)
    u,v=convert.transform(east,north)
    return u-987489.5,249999.5-v

def ranges():
    offsets,counts=geotiff()
    boundary=Polygon([pixel(x,y) for x,y in [(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]]).buffer(4)
    assert box(0,0,12510,24999).contains(boundary)
    for j in range(len(offsets)):
        cols=[i for i in range(25) if boundary.intersects(box(i*S,j*S,(i+1)*S,(j+1)*S))]
        if cols:
            x,y=cols[0],cols[-1]
            lo,hi=int(offsets[j,x]),int(offsets[j,y])+int(counts[j,y])-1
            assert hi-lo+1==int(sum(counts[j,x:y+1]))
            yield j,cols,lo,hi

def fetch():
    def one(spec):
        row,cols,a,b=spec
        path=OUT/f'row{row}_{a}-{b}.bin'
        data=get(path,a,b)
        print('native tile row',row,cols[0],cols[-1],len(data),flush=True)
        return dict(row=row,columns=cols,start=a,end=b,file=path.name,sha256=hashlib.sha256(data).hexdigest())
    with ThreadPoolExecutor(max_workers=4) as ex:
        records=list(ex.map(one,list(ranges())))
    (OUT/'ranges.json').write_text(json.dumps(dict(tif=URL,etag=ETAG,ranges=records),indent=1))
    print('retrieved',sum(r['end']-r['start']+1 for r in records),'bytes')
    return records

def decode_tile(compressed):
    # Floating point predictor 3 is a horizontal delta across the four byte
    # planes, with high bytes stored first. The accumulator resets each row.
    buf=np.frombuffer(zlib.decompress(compressed),dtype=np.uint8).reshape(S,4*S)
    planes=np.cumsum(buf,axis=1,dtype=np.uint8).reshape(S,4,S)
    return planes.transpose(0,2,1).copy().view('>f4').reshape(S,S)

def native(records):
    off,length=geotiff()
    ix=min(min(r['columns']) for r in records)
    iy=min(r['row'] for r in records)
    nx=max(max(r['columns']) for r in records)+1-ix
    ny=max(r['row'] for r in records)+1-iy
    src=np.full((ny*S,nx*S),np.nan,dtype='<f4')
    for rec in records:
        data=(OUT/rec['file']).read_bytes()
        assert hashlib.sha256(data).hexdigest()==rec['sha256']
        j=rec['row']
        for i in rec['columns']:
            start=int(off[j,i])-rec['start']
            end=start+int(length[j,i])
            x=(i-ix)*S;y=(j-iy)*S
            src[y:y+S,x:x+S]=decode_tile(data[start:end])
    src[src<-1e10]=np.nan
    src*=USFT
    return src,ix*S,iy*S

def grid(source,step):
    """Bilinear sampling at exact grid nodes. Set uncovered Hudson cells
    to NAVD88 zero while preserving a separate mask of measured coverage."""
    arr,xo,yo=source
    x=np.arange(X0,X1+.1,step)
    y=np.arange(Y0,Y1+.1,step)
    result=np.full((len(y),len(x)),np.nan,dtype=np.float32)
    for k in range(0,len(y),64):
        gx,gy=np.meshgrid(x,y[k:k+64])
        u,v=pixel(gx,gy)
        u-=xo;v-=yo
        l=np.floor(u).astype(np.int32);t=np.floor(v).astype(np.int32)
        assert np.min(l)>=0 and np.min(t)>=0 and np.max(l)+1<arr.shape[1] and np.max(t)+1<arr.shape[0]
        du,dv=u-l,v-t
        h=(arr[t,l]*(1-du)+arr[t,l+1]*du)*(1-dv)+(arr[t+1,l]*(1-du)+arr[t+1,l+1]*du)*dv
        result[k:k+64]=h
    ok=np.isfinite(result)
    print('Step',step,'coverage',np.mean(ok),'heights',np.nanpercentile(result,[0,1,5,25,50,75,95,99,100]),flush=True)
    if not np.all(ok):
        print('Nodata along x',x[np.any(~ok,axis=0)][[0,-1]],'y',y[np.any(~ok,axis=1)][[0,-1]],flush=True)
    result[~ok]=0.
    suffix='' if step==1 else '-half'
    np.save(OUT/f'dem{suffix}.npy',result)
    np.save(OUT/f'valid{suffix}.npy',ok)
    for X,Y in [(0,0),(-132,-2),(133,-2),(0,55),(0,57),(-62,243),(135,288),(500,100),(-600,0),(295,100)]:
        ij=round((Y-Y0)/step),round((X-X0)/step)
        print(X,Y,result[ij],ok[ij],flush=True)
    return result,ok

def verify():
    """Off-line grid checks, local comparison heights and provenance."""
    import csv
    from shapely.geometry import shape
    import shapely as shp
    from survey_city import xy
    h,v=np.load(OUT/'dem.npy'),np.load(OUT/'valid.npy')
    fine=np.load(OUT/'dem-half.npy',mmap_mode='r')
    valid_fine=np.load(OUT/'valid-half.npy',mmap_mode='r')
    assert np.array_equal(h,fine[::2,::2]) and np.array_equal(v,valid_fine[::2,::2])
    river=shp.transform(shape(next(f for f in json.loads(Path('output/survey/water.geojson').read_bytes())['features']
                         if f['properties']['name']=='HUDSON RIVER')['geometry']),xy)
    shp.prepare(river)
    stat=[]
    for step,z,ok in [(1,h,v),(.5,fine,valid_fine)]:
        y,x=np.where(~ok)
        dry_missing=int(np.count_nonzero(~shp.contains_xy(river,x*step+X0,y*step+Y0)))
        assert dry_missing==0
        stat.append(dict(step_m=step,shape=z.shape,valid=int(np.sum(ok)),missing=len(x),
                         missing_outside_hudson=dry_missing,missing_max_x=float(np.max(x)*step+X0),
                         min_navd88_m=float(np.min(z[ok])),max_navd88_m=float(np.max(z[ok]))))
    with (OUT/'profiles.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['section','x_m','y_m','height_navd88_m','valid'])
        for x in [-540,-515,-366,-330,-323,-236,-150,-132,-103,0,64,120,133,182,280,295,309,365,420,500]:
            for y in range(-525,676,5):
                w.writerow([f'X={x}',x,y,round(float(h[y-Y0,x-X0]),3),int(v[y-Y0,x-X0])])
        for y in [-248,-168,-88,-2,0,30,55,60,82,100,163,242,317,396]:
            for x in range(-650,641,5):
                w.writerow([f'Y={y}',x,y,round(float(h[y-Y0,x-X0]),3),int(v[y-Y0,x-X0])])
    manifest=dict(source=URL,etag=ETAG,metadata=URL.rsplit('/',1)[0]+'/NYC_topobathy_dem_BE_2017_m9307_met.xml',
                  reference='https://github.com/CityOfNewYork/nyc-geo-metadata/blob/main/Metadata/Metadata_BareEarthDigitalElevationModel.md',
                  source_xy='EPSG:6539',source_z='EPSG:6360, NAVD88 GEOID12B, ftUS',usft_m=USFT,
                  source_resolution_ftUS=1,source_origin_upper_left_edge_ftUS=[987489,250000],
                  interpolation='bilinear on pixel centers, no extrapolation',x0=X0,y0=Y0,x1=X1,y1=Y1,
                  indexing='z[i,j] = height_m_NAVD88(x0+j*step_m, y0+i*step_m), zero if unknown, see valid mask',
                  grids=stat,checksums={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*.npy')})
    (OUT/'grid.json').write_text(json.dumps(manifest,indent=2))
    print(stat)

def crosscheck_libtiff():
    """Independently decode all cached TIFF tiles using Homebrew's libtiff."""
    import ctypes as c,tempfile
    t=c.CDLL('/opt/homebrew/opt/libtiff/lib/libtiff.dylib')
    t.TIFFOpen.argtypes=[c.c_char_p,c.c_char_p]
    t.TIFFOpen.restype=c.c_void_p
    t.TIFFReadEncodedTile.argtypes=[c.c_void_p,c.c_uint,c.c_void_p,c.c_ssize_t]
    t.TIFFReadEncodedTile.restype=c.c_ssize_t
    t.TIFFClose.argtypes=[c.c_void_p]
    pointers,sizes=geotiff()
    records=json.loads((OUT/'ranges.json').read_bytes())['ranges']
    total=0
    with tempfile.NamedTemporaryFile(dir=OUT) as temp:
        temp.write((OUT/'tiff-header.bin').read_bytes())
        for r in records:
            temp.seek(r['start'])
            temp.write((OUT/r['file']).read_bytes())
        temp.flush()
        tif=t.TIFFOpen(temp.name.encode(),b'r')
        if not tif: raise ValueError('opening TIFF')
        try:
            tile=np.zeros((512,512),dtype='<f4')
            for r in records:
                j=r['row']
                for i in r['columns']:
                    a=int(pointers[j,i]);b=int(sizes[j,i])
                    temp.seek(a)
                    expected=decode_tile(temp.read(b))
                    result=t.TIFFReadEncodedTile(tif,j*25+i,tile.ctypes.data,tile.nbytes)
                    assert result==tile.nbytes and np.array_equal(expected,tile)
                    total+=1
        finally:t.TIFFClose(tif)
    print('All',total,'tiles match libtiff at every pixel')

if __name__=='__main__':
    records=fetch()
    if '--fetch' in sys.argv:sys.exit(0)
    source=native(records)
    grid(source,1)
    grid(source,.5)
    del source
    verify()
    if '--libtiff' in sys.argv:crosscheck_libtiff()
