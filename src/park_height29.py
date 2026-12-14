"""Use the same triangle diagonals as readTerrain. Heights in campus metres."""
from pathlib import Path
import gzip, json, struct, os
import numpy as np
from landform import XS,YS,sample

def heights():
    raw=gzip.decompress((Path(os.environ.get('WEB_DIST','web/dist'))/'assets/terrain.bin').read_bytes())
    end=4+struct.unpack_from('<I',raw)[0]
    header=json.loads(raw[4:end])
    m,n=header['ny'],header['nx']
    assert (m,n)==(len(YS),len(XS))
    return np.frombuffer(raw,dtype='<i2',offset=end+2*(m+n),count=m*n).reshape(m,n).cumsum(axis=1)*.01
Z=heights()

def ground(x,y):
    return float(sample(Z,x,y))
