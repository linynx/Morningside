"""Bake the actual OTI roadbed boundary into the playable UE district height grid.

Run from the repository root with uv run --frozen python output/hero44/avenue50.py.
XY input is East,North in m. Output is North,East,Up in cm, boundary distance
in m and finish. No air photographs or street imagery are packed into the mesh.
"""
import gzip
import json
import struct
import sys
from pathlib import Path
import numpy as np
import shapely as s
from shapely.geometry import shape, box

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gis import utm, x0, y0, a

OUT = BASE / "Campus/Content/Broadway50"
# Stop on the edge of the original campus, never on the flat interpolator
# inside the campus holes. That interpolation previously covered the two
# doors of Lerner with a three metre wedge of sloping pavement.
PATCH = s.union_all([box(-190,-544,-96,-424),box(-164,-424,-118,-162),
                     box(-164,-162,-122,10),box(-164,10,-120,144),
                     box(-224,-20,-164,14)])
# Street crossing stationing. 110 St paint and island noses reference the
# 2024 OTI image tiles. Elsewhere the prior crossing offsets are conformed
# to the new curb outlines and should be considered approximate.
STOPS = [(-490.66, -502.05, -478.80), (-408, -415.3, -400.2),
         (-328, -335.4, -320.4), (-248, -255.9, -240.7),
         (-168.5, -176, -161), (-88.5, -96.5, -81), (-2.4, -14.1, 9.35)]
STAIRS = [(-158.60,-472.38,-476.7),(-124.52,-470.11,-474.34),(-124.51,-509.10,-504.90),
          (-123.4,17.85,22.45),(-123.48,36.65,31.67),(-157.55,17.78,22.49),
          (-157.59,36.65,31.72),(-123.52,-53.12,-57.47)]

def project(coords):
    e,n=utm.transform(*coords.T)
    e,n=e-x0,n-y0
    return np.column_stack((e*np.cos(a)-n*np.sin(a)-17.15,e*np.sin(a)+n*np.cos(a)))

def roadbed(simplified=True):
    raw=(ROOT/"output/street-trees/roadbed.geojson.gz").read_bytes()
    data=json.loads(gzip.decompress(raw))["features"]
    zone=PATCH.buffer(5)
    curves=[g for r in data if (g:=s.transform(shape(r["geometry"]),project)).intersects(zone)]
    joined=s.union_all(curves).intersection(zone)
    return joined.simplify(.032) if simplified else joined

def grade():
    with (ROOT/"output/ue-cathedral36/district.dat").open("rb") as f:
        assert f.read(4)==b"MSD2"
        nx,ny,*_=np.fromfile(f,"<u4",4)
        ew=np.fromfile(f,"<i2",nx)
        ns=np.fromfile(f,"<i2",ny)
        z=np.fromfile(f,"<i2",nx*ny).reshape(ny,nx).astype(np.float64)
    def height(p):
        e,n=p.T
        i,j=np.searchsorted(ew,e)-1,np.searchsorted(ns,n)-1
        u,v=(e-ew[i])/(ew[i+1]-ew[i]),(n-ns[j])/(ns[j+1]-ns[j])
        return np.where(u+v<=1.,z[j,i]*(1-u-v)+z[j,i+1]*u+z[j+1,i]*v,
             z[j+1,i+1]*(u+v-1)+z[j,i+1]*(1-v)+z[j+1,i]*(1-u))
    # Explicit east/west and north/south vertices keep every original
    # diagonal, including the change to the 6m southern sampling interval.
    polys=[]
    for n,v in zip(ns[:-1],ns[1:]):
        if n < -544 or n>=144: continue
        for e,u in zip(ew[:-1],ew[1:]):
            east=-96 if n<-424 else -118 if n<-162 else -122 if n<10 else -120
            west=-190 if n<-424 else -224 if -20<=n<14 else -164
            if not west<=e<east: continue
            polys.extend([[(e,n),(u,n),(e,v)],[(u,v),(e,v),(u,n)]])
    cell=s.polygons(np.array(polys))
    assert s.area(cell).sum()==PATCH.area
    return height,cell

def paint():
    white,yellow,warning=[],[],[]
    for j,(middle,lo,hi) in enumerate(STOPS):
        x=-141.42+.00235*(middle+490.)
        half=2.18 if not j else 1.57
        for y in (lo,hi):
            for side in [-1,1]:
                for k in range(11):
                    e=x+side*(3.95+1.082*k)
                    white.append(box(e-.265,y-half,e+.265,y+half))
                for edge in (3.1,15.37):
                    e=x+edge*side
                    warning.append(box(e-.4,y-1.3,e+.4,y+1.3))
        for stop,side in [(lo-half-1.62,1),(hi+half+1.62,-1)]:
            white.append(box(x+side*8.33-4.7,stop-.24,x+side*8.33+4.7,stop+.24))
        # North-south crosswalks across the side streets. E side ends at W 114th.
        for side in (-1,1):
            if side>0 and j>=5: continue
            e=x+side*(18.25 if not j else 17.52)
            w=1.92 if not j else 1.44
            count=6 if not j or j==6 else 3
            for k in range(-count,count+1):
                n=middle+k*1.1
                white.append(box(e-w,n-.27,e+w,n+.27))
            for h in (-1.,1.):
                n=middle+h*(7.65 if not j else 9.72 if j==6 else 4.62)
                warning.append(box(e-1.1,n-.46,e+1.1,n+.46))
        if j==6:
            # Divided cross street at W 116. The mall east of the stop bar
            # is a pedestrian refuge, not the centre of a through lane.
            for z in (-3.31,-2.92):
                yellow.append(box(-224,z-.066,-176.32,z+.066))
            white.append(box(-161.42,-11.10,-160.95,-4.05))
            for sgn in (-1,1):
                y=-3.12+sgn*5.36
                for e in np.arange(-222.,-163.,9.1):
                    white.append(box(e,y-.064,e+3.04,y+.064))
        if not j:
            white.extend([box(-163.88,-497.95,-163.44,-491.06),box(-119.56,-490.52,-119.12,-483.39)])
            for e1,e2 in [(-190,-161.91),(-120.82,-96)]:
                for shift in (-.13,.13):
                    yellow.append(box(e1,middle+shift-.054,e2,middle+shift+.054))
                for side in [-1,1]:
                    n=middle+side*5.10
                    white.append(box(e1,n-.064,e2,n+.064))
    # W 117 is a pedestrian-only crossing through a continuous island.
    north=102.94
    x=-140.07
    for sign in (-1,1):
        for k in range(11):
            e=x+sign*(3.91+1.082*k)
            white.append(box(e-.27,north-2.31,e+.27,north+2.31))
        stop=94.30 if sign>0 else 111.30
        white.append(box(x+sign*8.42-4.96,stop-.24,x+sign*8.42+4.96,stop+.24))
        for d in (3.21,15.42):
            e=x+sign*d
            warning.append(box(e-.43,north-2.1,e+.43,north+2.1))
    for lo,hi in zip([-544]+[v+4.1 for _,_,v in STOPS]+[112.],[v-4.1 for _,v,_ in STOPS]+[93.6,144.]):
        if hi<=lo: continue
        for sign in (-1,1):
            def bar(offset,a,b,w,arr):
                f=lambda n: -141.42+.00235*(n+490)+sign*offset
                arr.append(s.Polygon([(f(a)-w,a),(f(a)+w,a),(f(b)+w,b),(f(b)-w,b)]))
            bar(3.61,lo,hi,.055,yellow)
            for y in np.arange(lo,hi-.4,9.1):
                for d in (6.67,9.94):
                    bar(d,y,min(y+3.04,hi),.064,white)
    return s.union_all(white),s.union_all(yellow),s.union_all(warning)

def mesh():
    surf,blocks=grade()
    r=roadbed()
    walk=PATCH.difference(r)
    lip=r.buffer(.205,quad_segs=3).intersection(walk)
    gutter=r.boundary.intersection(PATCH)
    shrubberies=[]
    for lo,hi in zip([-560]+[v+6.4 for _,_,v in STOPS]+[107.9],[v-6.4 for _,v,_ in STOPS]+[98.,145.]):
        if hi<=lo: continue
        shrubberies.append(box(-145.,lo,-136,hi))
    soil=walk.buffer(-.55).intersection(s.union_all(shrubberies)).simplify(.045)
    white,gold,dots=paint()
    dots=dots.intersection(walk).difference(lip)
    paving=walk.difference(lip).difference(dots).difference(soil)
    deck=r.intersection(PATCH)
    steps=s.union_all([box(e-1.18,min(l,h)-.23,e+1.18,max(l,h)+.23) for e,l,h in STAIRS])
    # The lift from roadway to paving fades to zero across step-free
    # crossing ramps and close to all of the independently surveyed stairs.
    def lift(p):
        pts=s.points(p)
        def blend(g,width):
            t=np.clip(s.distance(pts,g)/width,0.,1.)
            return t*t*(3-2*t)
        return 9.0*blend(steps,1.15)*blend(PATCH.boundary,1.8)*(.09+.91*blend(dots,1.13))
    # Resolve changing curb height on a finer lattice at each ramp. Cut both
    # surface layers and the vertical reveal against that same lattice, so a
    # long curb stone cannot float above the recessed crossing apron.
    grade_edges=s.union_all([dots.boundary,steps.boundary])
    slopes=s.buffer(grade_edges,1.45)
    shared=s.intersects(slopes,blocks)
    small=[]
    for idx in np.flatnonzero(shared):
        t=s.get_coordinates(blocks[idx])[:3]
        a,b,c=t
        n=int(np.ceil(max(abs((c-a)[1]),abs((b-a)[0]))/.55))
        u,v=(b-a)/n,(c-a)/n
        for i in range(n):
            for j in range(n-i):
                q=a+i*u+j*v
                small.append([q,q+u,q+v])
                if i+j<n-1:
                    small.append([q+u+v,q+v,q+u])
    blocks=np.concatenate((blocks[~shared],s.polygons(np.array(small))))
    layers=[]
    stats={}
    extent=0.
    def record(kind,p,h):
        delta=s.distance(s.points(p),gutter)
        v=np.column_stack((100*p[:,1],100*p[:,0],surf(p)+h,np.minimum(delta,3.0),np.full(len(p),kind)))
        layers.append(v.astype('<f4'))
        stats[kind]=len(v)//3
    for k,geom in enumerate([deck,paving,lip,soil,white.intersection(deck),gold.intersection(deck),dots]):
        chunks=[]
        s.prepare(geom)
        hit=s.intersects(geom,blocks)
        chosen=blocks[hit]
        full=s.contains(geom,chosen)
        chunks.extend(chosen[full])
        if not full.all():
            # Spatial query first. Intersecting the whole avenue with every
            # cell repeatedly is unnecessarily expensive on mixed curb cuts.
            parts=s.get_parts(geom)
            tree=s.STRtree(parts)
            ii,gg=tree.query(chosen[~full],predicate="intersects")
            split=s.intersection(chosen[~full][ii],parts[gg])
            split=split[s.area(split)>1e-7]
            chunks.extend(s.get_parts(s.constrained_delaunay_triangles(split)))
        t=s.get_coordinates(s.orient_polygons(chunks)).reshape(-1,4,2)[:,:3]
        a,b=(t[:,1]-t[:,0]).T
        c,d=(t[:,2]-t[:,0]).T
        keep=a*d-c*b>1.e-7
        assert abs((a*d-c*b)[keep].sum()*.5-geom.area)<.01
        if k not in (4,5): extent+=geom.area
        p=t[keep].reshape(-1,2)
        dz=0. if k==0 else .48 if k in (4,5) else lift(p)
        record(k,p,dz)
    # Vertical curb faces at asphalt edge, including the rounded island noses.
    chunks=s.get_parts(s.intersection(blocks[s.intersects(blocks,gutter)],gutter))
    runs=[]
    for path in chunks:
        coords=s.get_coordinates(path)
        runs.extend(zip(coords[:-1],coords[1:]))
    ab=np.array(runs)
    h=lift(ab.reshape(-1,2)).reshape(-1,2)
    record(7,ab[:,[0,0,1,0,1,1]].reshape(-1,2),np.column_stack((
        -1+0*h[:,0],h[:,0],h[:,1],-1+0*h[:,0],h[:,1],-1+0*h[:,0])).ravel())
    vertices=np.concatenate(layers)
    assert abs(extent-PATCH.area)<.02 and np.isfinite(vertices).all()
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"Avenue50.bin").open("wb") as f:
        f.write(struct.pack("<4sI",b"AV50",len(vertices)))
        f.write(vertices.tobytes())
    print(json.dumps(dict(surface_m2=extent,road_m2=deck.area,curb_m=gutter.length,
        triangles=stats,points=len(vertices),source="NYC OTI i36f-5ih7"),indent=2))

def audit():
    """Compare the serialized curb faces with the unsimplified municipal vectors.

    This measures tessellation, simplification and float conversion in the same
    projected coordinate frame. It cannot validate georeferencing or site accuracy.
    """
    raw=(OUT/"Avenue50.bin").read_bytes()
    key,points=struct.unpack_from("<4sI",raw)
    if key!=b"AV50" or points%3 or len(raw)!=8+20*points:
        raise ValueError("Invalid paving data")
    tri=np.frombuffer(raw,dtype="<f4",offset=8).reshape(-1,3,5).astype(np.float64)
    kind=tri[:,0,4]
    if not np.isfinite(tri).all() or (tri[:,:,4]!=kind[:,None]).any() or set(kind)!=set(range(8)):
        raise ValueError("Bad paving face")
    xy=tri[:,:,1::-1]/100
    a,b=(xy[:,1]-xy[:,0]).T
    c,d=(xy[:,2]-xy[:,0]).T
    area=(a*d-b*c)*.5
    surface=float(area[np.isin(kind,[0,1,2,3,6])].sum())
    if abs(surface-PATCH.area)>.05:
        raise ValueError(f"Unexpected paving area {surface}")
    # Each curb quad has one upper edge and the same XY endpoints below.
    edge=xy[kind==7].reshape(-1,6,2)
    if not np.array_equal(edge,edge[:,[0,0,2,0,2,2]]):
        raise ValueError("Curb edges do not match")
    baked=s.multilinestrings(s.linestrings(edge[:,[0,2]]))
    original=roadbed(simplified=False).boundary.intersection(PATCH)
    def offsets(line,reference):
        samples=s.get_coordinates(s.segmentize(line,.2))
        gaps=100*s.distance(s.points(samples),reference)
        if not np.isfinite(gaps).all() or gaps.max()>3.3:
            raise ValueError(f"Curb reference mismatch {gaps.max()} cm")
        return dict(samples=len(gaps),p95_cm=float(np.percentile(gaps,95)),max_cm=float(gaps.max()))
    print(json.dumps(dict(source="NYC OTI i36f-5ih7",scope="mesh conversion only",
        area_m2=surface,export_m=baked.length,source_m=original.length,
        export_to_source=offsets(baked,original),source_to_export=offsets(original,baked)),indent=2))


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--audit",action="store_true",help="check the exported mesh without writing files")
    if cli.parse_args().audit:
        audit()
    else:
        mesh()
