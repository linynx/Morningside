"""NYC CityGML 2014 massing survey, DA13. Regenerate the campus clips offline.

The delivery-area shapefile and archive central directory are in the last
62,500 bytes of DA_WISE_GML.zip. EPSG:2263 at Low Plaza is in area 13. Only
the 44 MB compressed DA13 entry is needed, verified against its original CRC.
"""
from pathlib import Path
import json,sys,zlib,gzip,struct,re,hashlib
from urllib.request import Request,urlopen

import numpy as np
from shapely.geometry import Polygon
from pyproj import Transformer

from survey_city import xy,OUT

URL='https://maps.nyc.gov/download/3dmodel/DA_WISE_GML.zip'
CRS=Transformer.from_crs(2263,4326,always_xy=True)

def read_range(name,lo,hi):
    path=OUT/name
    if not path.exists() or '--download' in sys.argv:
        with urlopen(Request(URL,headers={'Range':f'bytes={lo}-{hi}'}),timeout=240) as f:
            assert f.status==206
            path.write_bytes(f.read())
    content=path.read_bytes()
    assert len(content)==hi-lo+1
    return content

def members():
    tail=read_range('gml-tail.bin',916307166,916369665)
    directory={int.from_bytes(x[38:42],'little'):x for x in tail.split(b'PK\x01\x02')[1:] if x[42:][:int.from_bytes(x[24:26],'little')].endswith(b'DA13_3D_Buildings_Merged.gml')}
    assert len(directory)==1
    pos,desc=next(iter(directory.items()))
    n=int.from_bytes(desc[16:20],'little')
    total=n+int.from_bytes(desc[24:26],'little')+30
    data=read_range('gml-da13.bin',pos,pos+total-1)
    assert data[:4]==b"PK\x03\x04" and int.from_bytes(data[8:10],'little')==8
    crc,size=0,0
    decoder=zlib.decompressobj(-15)
    buf=b''
    for i in range(total-n,total,65536):
        chunk=decoder.decompress(data[i:i+65536])
        crc=zlib.crc32(chunk,crc)
        size+=len(chunk)
        block=(buf+chunk).split(b'</core:cityObjectMember>')
        buf=block.pop()
        yield from block
    assert decoder.eof and size==int.from_bytes(data[22:26],'little')
    assert crc==int.from_bytes(data[14:18],'little')
    print('Verified DA13 compressed block',len(data),'bytes; XML',size,'bytes; CRC32',hex(crc))

def convert(gml):
    A=np.fromstring(gml,sep=" ").reshape(-1,3)
    lonlat=np.column_stack(CRS.transform(A[:,0],A[:,1]))
    coords=np.column_stack([xy(lonlat),A[:,2]*(1200/3937)])
    return np.round(coords,3).tolist()

def load_roofs():
    return json.loads(gzip.decompress((OUT/'citygml.json.gz').read_bytes()))

def main():
    records=[]
    direct={b['city_id'] for b in json.load(open('data/plan.json'))}
    for member in members():
        attrs={k.decode():int(v) for k,v in re.findall(rb'<gen:stringAttribute name="(BIN|DOITT_ID|SOURCE_ID)">\s*<gen:value>([0-9]+)</gen:value>',member[:2750])}
        if not attrs: continue
        xy0=re.search(rb'<gml:posList>(\S+) (\S+)',member)
        if not xy0:continue
        px,py=map(float,xy0.groups())
        if not (989600<px<999800 and 228000<py<239000) and attrs['DOITT_ID'] not in direct:continue
        geom={}
        for ty in ('RoofSurface','GroundSurface','WallSurface'):
            geos=[]
            for part in re.findall(rb'<bldg:'+ty.encode()+rb' .*?</bldg:'+ty.encode()+rb'>',member,flags=re.S):
                for p in re.findall(rb'<gml:Polygon>(.*?)</gml:Polygon>',part,flags=re.S):
                    rings=[convert(g) for g in re.findall(rb'<gml:posList>(.*?)</gml:posList>',p)]
                    if rings:geos.append(rings)
            geom[ty]=geos
        if geom['RoofSurface']:records.append(dict(**attrs,**geom))
    print(len(records),'building records. Matched',len(direct.intersection({r['DOITT_ID'] for r in records})), 'campus IDs.')
    target=OUT/'citygml.json.gz'
    target.write_bytes(gzip.compress(json.dumps(records,separators=(',',':')).encode(),compresslevel=5,mtime=0))
    print(target, target.stat().st_size, hashlib.sha256(target.read_bytes()).hexdigest())

if __name__=='__main__':main()
