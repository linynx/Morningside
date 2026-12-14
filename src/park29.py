"""Morningside Park from 2017 lidar, NYC planimetry and OSM paths.

Single integer-metre grid for shoes, cameras and GPU, aligned with the
existing irregular grid on each of the four edges. Outside the park, retain
the original triangle heights. OSM outlines are kept as data, separate from
the authored stairs, wall details, boulders, plantings and monuments.
"""
from math import pi,sin,cos,atan2,hypot,ceil
from pathlib import Path
from random import Random
from functools import lru_cache
import struct,json,gzip,os
import numpy as np
from PIL import Image,ImageDraw
import shapely as shp
from shapely.geometry import Point,LineString,Polygon
from park_map29 import park,items,paths
from park_height29 import sample,Z,ground
from landform import smooth
import geom as g
from stonework import _capture
from landmarks import Frame,_sculpt,_text
X0,Y0,X1,Y1=236,-490,538,560
LAKE=-31.54
OUT=Path('output/lightwalk')
dem=np.load('output/terrain-data/dem-half.npy',mmap_mode='r')
def lidar(x,y):
    return dem[np.rint(2*(950+y)).astype(int),np.rint(2*(1100+x)).astype(int)]-40.5
def alt(p):
    x,y=p
    # In the sidewalk transition the public terrain takes precedence.
    w=float(smooth((park.exterior.distance(Point(p))-.12)/2.3)) if park.contains(Point(p)) else 0
    v=ground(x,y)
    return w*float(lidar(x,y))+(1-w)*v
def width(i,t,l):
    if t.get('footway')=='sidewalk':return 2.25
    if i==166429538:return 4.28
    if t.get('highway')=='steps':return 3.56 if l.length>24 else 2.94
    return 4.15 if l.length>115 else 3.28
def pts(line,d):
    return shp.get_coordinates(shp.line_interpolate_point(line,d))
def profile(i,t,line):
    # Keep all shared junctions at one elevation, including intermediate
    # nodes along the 114th Street switchback and both ends of short steps.
    l=line.length
    a,b=alt(line.coords[0]),alt(line.coords[-1])
    count=int(t.get('step_count',max(1,round(abs(a-b)/.157))))
    s=np.linspace(0,l,ceil(l/.42)+1)
    xy=pts(line,s)
    if t.get('highway')=='steps':
        z=a+(b-a)*s/l
    else:
        z=lidar(*xy.T)
        for _ in range(12):
            zv=np.pad(z,1,mode='edge')
            z=.25*(zv[2:]+zv[:-2]+2*z)
        z=z+(a-z[0])*smooth(1-s/4)+(b-z[-1])*smooth(1-(l-s)/4)
        if l<4:z=a+(b-a)*s/l
    return s,xy,z,count
def sampler(A,x,y):
    x=np.clip(x-X0,0,X1-X0-.001);y=np.clip(y-Y0,0,Y1-Y0-.001)
    i,j=np.asarray(x,dtype=int),np.asarray(y,dtype=int)
    u,v=x-i,y-j
    return np.where(u+v<=1,A[j,i]*(1-u-v)+A[j,i+1]*u+A[j+1,i]*v,
        A[j+1,i+1]*(u+v-1)+A[j,i+1]*(1-v)+A[j+1,i]*(1-u))
@lru_cache
def design():
    ways,nodes=items()
    lake=Polygon(ways[166084353][1].coords,[ways[166084357][1].coords])
    island=Polygon(ways[166084357][1].coords)
    routes=paths(ways)
    Y,X=np.mgrid[Y0:Y1+1,X0:X1+1]
    old=sample(Z,X,Y)
    inside=shp.contains_xy(park,X,Y)
    blend=sum(shp.contains_xy(park.buffer(-r),X,Y).astype(float) for r in (.4,1,2,3,4))/5
    A=old+(lidar(X,Y)-old)*blend
    # Gently regrade the paved walks across the natural rock, leaving the
    # steep banks between the terraces untouched. Nearest centreline wins.
    dist=np.full_like(A,50.); weight=A*0; deck=A.copy()
    for i,t,line in routes:
        if t.get('footway')=='sidewalk':continue
        s,xy,z,count=profile(i,t,line)
        r=width(i,t,line)/2
        for k,((x,y),h) in enumerate(zip(xy,z)):
            a,b=round(x-X0),round(y-Y0)
            if not(6<a<X1-X0-6 and 6<b<Y1-Y0-6):continue
            win=np.s_[b-5:b+6,a-5:a+6]
            d=np.hypot(X[win]-x,Y[win]-y)
            use=d<dist[win]
            w=np.clip((r+2.04-d)/1.72,0,1)
            if t.get('highway')=='steps':h-=.16*min(1,s[k],s[-1]-s[k])
            dist[win][use]=d[use]; deck[win][use]=h;weight[win][use]=w[use]
    A+=smooth(weight)*(deck-A)*inside
    for y in range(-450,442):
        if any(abs(yy-y)<9 for yy in (-405,-330,-248,-167,-3,90,167,242,321,400)):continue
        j=y-Y0;x=edge_x(y)
        start=int(x)-X0
        A[j,start:start+3]=ground(x-1.12,y)
    # 116th St. overlook is a projecting terrace, not a slope.
    radius=np.hypot(X-317.3,(Y+2.84)*.95)
    A=np.where((radius<9.55)&(X>=311),.405,A)
    A=np.where((X>=310)&(X<=313)&(Y>=-10)&(Y<8),.39,A)
    for poly,h in ((lake.buffer(1.14),LAKE+.065),(lake.buffer(.36),LAKE),(island.buffer(-.55),LAKE+.56)):
        take=shp.contains_xy(poly,X,Y)
        A[take]=h
    A+=shp.contains_xy(island.buffer(-1.1),X,Y)*(.36+.12*np.sin(X+Y*.7))
    A=np.round(A,2)
    # 3 texels per metre, red = walk mask, green = water, blue = sport.
    scale=3
    sz=((X1-X0)*scale,(Y1-Y0)*scale)
    masks=[Image.new('L',sz) for i in range(3)]
    walk,wet,court=map(ImageDraw.Draw,masks)
    def pix(l):return [(round((x-X0)*scale),round((y-Y0)*scale)) for x,y in l.coords]
    for i,t,l in routes:
        w=round(width(i,t,l)*scale)
        walk.line(pix(l),fill=255,width=w,joint='curve')
        for x,y in (pix(l)[0],pix(l)[-1]):walk.ellipse((x-w//2,y-w//2,x+w//2,y+w//2),fill=255)
    for ring,v in ((lake.exterior,255),(island.exterior,0)):wet.polygon(pix(ring),fill=v)
    for t,l in ways.values():
        if t.get('sport'):court.polygon(pix(l),fill={'baseball':255,'basketball':145}.get(t['sport'],74))
    data=np.array(Image.merge('RGB',masks))
    # This mesh overrides the coarser city DEM at the north transept.
    from enc_grade34 import grade as transept
    A=transept(X,Y,A)
    words=np.round(A*100).astype('<i2')
    words[:,1:]-=words[:,:-1].copy()
    raw=struct.pack('<4h',X0,Y0,X1,Y1)+words.tobytes()+data.tobytes()
    dest=Path(os.environ.get('WEB_DIST','web/dist'))/'assets/ravine.bin'
    dest.write_bytes(gzip.compress(raw,compresslevel=8,mtime=0))
    stats=dict(paths=len(routes),stairs=sum(t.get('highway')=='steps' for i,t,l in routes),
        length=round(sum(l.length for _,_,l in routes),2),size=dest.stat().st_size,
        grid=A.shape,pond=round(lake.area),bay=round(float(A[-3-Y0,323-X0]),2))
    (OUT/'park.json').write_text(json.dumps(stats,indent=2))
    print(stats)
    return ways,nodes,lake,island,routes,A
def grade(x,y):return float(sampler(design()[-1],x,y)) if X0<=x<X1 and Y0<=y<Y1 else ground(x,y)


S='Ravine granite';K='Schist';M='Green Iron';R='Cap granite';D='Granite reveal'
def band(material,l0,r0,l1,r1,collide=False):
    g.quad(material,l0,r0,r1,l1,collide)

def flight(i,t,l):
    a,b=alt(l.coords[0]),alt(l.coords[-1])
    if a>b:l=LineString(list(l.coords)[::-1]);a,b=b,a
    n=int(t.get('step_count',max(1,round((b-a)/.157))))
    n=max(n,ceil((b-a)/.194))
    if b-a<.1:return
    length=l.length
    w=width(i,t,l)/2
    g.group('Morningside Park • steps '+str(round(l.centroid.y/94)))
    def frame(d):
        x,y=l.interpolate(d).coords[0]
        u,v=l.interpolate(max(0,d-.75)).coords[0]
        p,q=l.interpolate(min(length,d+.75)).coords[0]
        return Frame(x,y,0,atan2(q-v,p-u)-pi/2)
    # A flight is broken with landings on long runs. The end elevations are
    # shared with the OSM walk, the riser spacing is inferred unless tagged.
    land=set(round(n*k/ceil(n/14)) for k in range(1,ceil(n/14)))
    ws=np.array([1. if j not in land else 2.95 for j in range(n)])
    dist=np.r_[0,np.cumsum(ws)]*(length/sum(ws))
    h=(b-a)/n
    def top(j):return a+(j+.61)*h+.044
    f=frame(0)
    for j in range(n):
        nxt=frame(dist[j+1]);z=top(j)
        band(S if j%6 else R,f.p(-w,0,z),f.p(w,0,z),nxt.p(-w,0,z),nxt.p(w,0,z),True)
        f.q(D,(-w,0,z-h-.11),(w,0,z-h-.11),(w,0,z),(-w,0,z),True)
        f.b(R,0,.032,z-.017,2*w,.083,.046)
        f=nxt
    for sgn in (-1,1):
        prev=None
        for d in np.linspace(0,length,ceil(length/1.62)+1):
            f=frame(d);z=np.interp(d,dist,np.linspace(a,b,n+1))
            r=sgn*(w+.125)
            g.rod(M,f.p(r,0,z+.215),f.p(r,0,z+.987),.036,7)
            g.cone(M,*f.p(r,0,z+.29),.089,.064,.079,7)
            if prev:
                fp,zp=prev
                for m,h0,h1,depth in [(K,-.77,.22,.193),(R,.22,.308,.219)]:
                    A,B=r-depth,r+depth
                    band(m,fp.p(A,0,zp+h1),fp.p(B,0,zp+h1),f.p(A,0,z+h1),f.p(B,0,z+h1))
                    for side in [A,B]:
                        band(m,fp.p(side,0,zp+h0),fp.p(side,0,zp+h1),f.p(side,0,z+h0),f.p(side,0,z+h1))
                for h0 in (.57,1.):g.rod(M,fp.p(r,0,zp+h0),f.p(r,0,z+h0),.034 if h0==1 else .023,7)
                # Raise the lower rail to the height at which the walker collides.
                g.rod(M,fp.p(r,0,zp+.71),f.p(r,0,z+.71),.017,4,True)
            prev=f,z
        for f,z in ((frame(0),a),(frame(length),b)):f.b(S,sgn*(w+.125),0,z+.02,.445,.43,.65)

def rock(x,y,z,u,v,h,rng,collision=False):
    # Three ragged strata, aligned with the trend of the local outcrop.
    phase=rng.random()*.6;ring=[];count=rng.randint(5,8)
    for level,r in [(-.62,.8),(.02,1),(.47,.77),(.65,.41)]:
        pts=[]
        for i in range(count):
            a=i*2*pi/count+phase
            dx=u*r*cos(a)*rng.uniform(.88,1.12);dy=v*r*sin(a)
            pts.append((x+dx+.27*dy-level*.29*u,y+dy+level*.17*v,z+h*(level+rng.uniform(-.12,.098))+.22*dx))
        ring.append(pts)
    m=rng.choice([K,D,'Ravine moss','Ravine gneiss','Ravine seam'])
    if u<1:return g._rings(m,ring,collision)
    # Split long faces with shared edge midpoints. Longitudinal ridges are
    # tilted through successive layers, with shorter inward chips below.
    rnd=Random(round(73*x+y*401))
    vtx=[list(p) for row in ring for p in row]
    quads=[(k+i,k+(i+1)%count,k+(i+1)%count+count,k+i+count) for k in range(0,3*count,count) for i in range(count)]
    for step in range(2):
        cache={}
        def mid(a,b):
            key=tuple(sorted([a,b]))
            if key in cache:return cache[key]
            A,B=vtx[a],vtx[b]
            f=rnd.uniform(.32,.68)
            r=rnd.uniform(-.21,.24)*u/(1.9**step)
            px,py,pz=[f*i+(1-f)*j for i,j in zip(A,B)]
            vtx.append([px+r,py+r*.37,pz+r*.52+.068*sin(px*.82+py*1.28)])
            cache[key]=len(vtx)-1
            return len(vtx)-1
        out=[]
        for a,b,c,d in quads:
            ab,bc,cd,da=mid(a,b),mid(b,c),mid(c,d),mid(d,a)
            h0=mid(ab,cd)
            out.extend([(a,ab,h0,da),(ab,b,bc,h0),(h0,bc,c,cd),(da,h0,cd,d)])
        quads=out
    faces=[k for a,b,c,d in quads for k in (a,b,c,a,c,d)]
    # Close both ends behind the exposed front.
    for i in range(1,count-1):faces.extend([0,i+1,i,3*count,3*count+i,3*count+i+1])
    g.emit(m,vtx,faces,False)

def shore(lake,island):
    rng=Random(219)
    g.group('Morningside Park • Manhattan schist')
    for y in np.arange(-240,-171,2.15):
        for x in np.arange(398,442,2.48):
            h=grade(x,y);dz=grade(x-1,y)-grade(x+1,y)
            if dz>1.65 and h>LAKE+1 and rng.random()<.83:
                rock(x+.06,y+rng.uniform(-.78,.8),h-.54,2.14,3.12,rng.uniform(2.,3.78),rng)
    for l in (lake.exterior,island.exterior):
        for x,y in pts(l,np.arange(0,l.length,.87)):
            rock(x,y,LAKE+.025,rng.uniform(.37,.89),rng.uniform(.54,1.19),rng.uniform(.27,.86),rng)
    for k in range(39):
        x=rng.uniform(412.6,432.1);y=rng.uniform(-223,-179)
        if abs(y+201)<2.4 or lake.contains(Point(x,y)):continue
        rock(x+.21,y,grade(x,y)-.28,1.37,1.67,1.42,rng)
    # Frames to either side of the recessed fall.
    for s in [-1,1]:
        for j in range(9):
            rock(426.6-j*.68,-201.2+j*.122+s*(2.14+.09*j),LAKE+.22+j*1.21,1.52,1.76,2.04,rng)
    g.group('Morningside Park • reeds and sedges')
    for l in (lake.exterior,island.exterior):
        for x,y in pts(l,np.arange(0,l.length,.71)):
            if rng.random()<.28 or (x<430 and -205<y< -198):continue
            z=grade(x,y)-.06
            for _ in range(rng.randint(9,21)):
                a=rng.random()*2*pi;u,v=cos(a),sin(a)
                h=rng.uniform(.38,1.38);r=rng.uniform(.07,.36)
                px=x+u*r;py=y+v*r
                p=rng.choice(['Sedge','Reed','Reed','Grass plume'])
                g.tri(p,(px-.055*v,py+.055*u,z),(px+.055*v,py-.055*u,z),(px+u*.34*h,py+v*.34*h,z+h))
                if rng.random()<.16:g.rod('Rush',(px,py,z+.81*h),(px+.036*u,py+.036*v,z+1.08*h),.024,4)
    for _ in range(52):
        x,y=rng.uniform(432,451),rng.uniform(-235,-201)
        if island.contains(Point(x,y)):
            g.ball('Reed',x,y,grade(x,y)+.25,1.32,1.58,rng.uniform(.58,1.54),6)
    for x,y in [(437.7,-209.4),(439.1,-221.3),(446.3,-226.6),(443,-231.3),(445.6,-222.7)]:
        for a in (0.,1.8,4.3):
            g.rod('Rush',(x,y,grade(x,y)-.3),(x+cos(a),y+sin(a),LAKE+6.7),.132)
def furniture(nodes):
    # Existing benches are instanced by streetscape.js. Add park lamps on
    # the long walk and up the 113th Street steps at estimated intervals.
    g.group('Morningside Park • promenade lanterns')
    for i,t,l in design()[4]:
        if l.length<65 and i!=758814207:continue
        for d in np.arange(10,l.length-3,30.5):
            p=l.interpolate(d);q=l.interpolate(d+1)
            a=atan2(q.y-p.y,q.x-p.x)
            x=p.x-2.46*sin(a);y=p.y+2.46*cos(a)
            if not park.contains(Point(x,y)) or design()[2].distance(Point(x,y))<.6:continue
            z=grade(x,y)
            for h,r1,r2,b in [(0,.206,.145,.35),(.35,.124,.089,.43),(.78,.086,.051,2.56),(3.34,.081,.183,.19),(3.53,.193,.149,.056),(4.12,.297,.082,.162),(4.282,.082,.019,.159)]:
                g.cone(M,x,y,z+h,r1,r2,b,8)
            g.cone('Columbia_Opal',x,y,z+3.586,.124,.224,.535,8)
            for a in np.arange(4)*pi/2:g.rod(M,(x+.13*cos(a),y+.13*sin(a),z+3.57),(x+.227*cos(a),y+.227*sin(a),z+4.133),.016,5)


def refine(scene):
    palette={S:'aaa194',K:'645f59',D:'524e4c',M:'26332f',R:'c4b9a4',
            'Ravine moss':'494c37','Ravine gneiss':'706a62','Ravine seam':'888078',
            'Sedge':'7b873a','Reed':'475628','Grass plume':'c99c4e','Rush':'664524',
            'Schurz Bronze':'425c54','Schurz patina':'668478','Relief granite':'8e8479'}
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in palette.items()})
    ways,nodes,lake,island,routes,A=design()
    with _capture() as parts:
        for i,t,l in routes:
            if t['highway']=='steps':flight(i,t,l)
        shore(lake,island)
        furniture(nodes)
        overlook()
        rim()
    for m in parts.values():scene['meshes'].append(m)


def overlook():
    g.group('Morningside Park • 116th Street overlook')
    metal='Schurz Bronze';verd='Schurz patina'
    # 50 foot circular brick forecourt, backed by a masonry drum.
    x,y,z=317.26,-2.83,.43
    g.cone(K,x,y,-15.8,9.34,9.25,16.04,68,True)
    g.cone(S,x,y,.22,9.31,9.32,.21,68,True)
    g.cone('Columbia_BurntClay',x,y,z,7.64,7.64,.04,68,True)
    for i in range(35):
        a=(i-17)*pi/35.
        def wall(rad,height,w,h,m,collide=False):
            g.box(m,x+cos(a)*rad,y+sin(a)*rad,z+height,rad*.091,w,h,a+pi/2,collide)
        wall(9,.23,.52,.74,K,True)
        wall(9,.684,.68,.156,R)
        if abs(i-17)<15:
            wall(7.46,.67,.64,1.51,S,True)
            wall(7.47,1.456,.76,.11,R)
            wall(6.99,.22,.67,.45,D,True)
            wall(6.99,.511,.70,.15,S)
        if i%4==1:
            wall(9.13,-6.9,.55,13.78,D)
    f=Frame(323.76,-2.808,z,-pi/2)
    for zz,w,d,h,m in ((.12,3.52,2.72,.22,R),(.32,3.14,2.36,.20,S),(.51,2.53,2.09,.19,D),(1.26,2.32,1.92,1.34,S),(1.963,2.49,2.02,.12,D),(2.083,2.65,2.21,.13,R),(2.217,1.68,1.21,.14,metal)):
        f.b(m,0,0,zz,w,d,h,True)
    _text(f,'CARL SCHURZ',0,-.972,1.54,1.94,.179,D)
    _text(f,'1829   1906',0,-.972,1.156,1.09,.13,D)
    for s in (-1,1):
        h=Frame(319.2,y+s*6.98,z,-pi/2)
        h.b(S,0,0,.81,1.67,1.56,1.64,True)
        h.b(R,0,0,1.68,1.78,1.67,.136)
        h.b(D,0,-.81,.86,1.42,.071,1.16)
        h.b('Relief granite',0,-.855,.86,1.32,.044,1.07)
        for dx in [-.34,0,.34]:
            g.ball(S,*h.p(dx,-.866,1.133),.07,.102,.121,7)
            _sculpt(h,[(dx,-.886,.453,.156,.041),(dx+.04,-.89,.732,.101,.051),(dx,-.886,.984,.142,.071),(dx,-.886,1.07,.064,.041)],8,S)
        for base,r0,r1,H in [(1.744,.46,.36,.13),(1.874,.29,.192,.24),(2.114,.172,.108,1.53),(3.644,.157,.33,.183),(3.827,.33,.33,.084),(4.524,.397,.189,.147),(4.67,.157,.016,.27)]:
            g.cone(metal,*h.p(0,0,base),r0,r1,H,14)
        g.cone('Columbia_Opal',*h.p(0,0,3.913),.243,.329,.611,10)
        for a in np.arange(8)*pi/4:g.rod(metal,h.p(.243*cos(a),.243*sin(a),3.913),h.p(.33*cos(a),.33*sin(a),4.522),.029,5)
    # Scaled nine-foot bronze, long coat and turned head, no animated likeness.
    f=f.wall(0,-.066,2.28)
    for s in (-1,1):
        g.ball(metal,*f.p(s*.183,-.109,.077),.232,.116,.096,9)
        _sculpt(f,[(s*.18,0,.065,.125,.14),(s*.162,0,.32,.117,.139),(s*.149,-.056,.69,.124,.155),(s*.153,0,1.12,.158,.172),(s*.143,0,1.44,.159,.177)],11,metal)
    _sculpt(f,[(0,.081,.93,.416,.181),(0,.053,1.22,.396,.217),(0,.017,1.66,.344,.223),(0,.0,1.957,.39,.244),(0,0,2.123,.411,.194),(0,0,2.22,.212,.161),(0,-.01,2.30,.119,.141)],18,metal,.015)
    for s in (-1,1):
        _sculpt(f,[(s*.312,0,2.14,.114,.105),(s*.429,0,2.013,.112,.137),(s*.474,-.038,1.754,.127,.115),(s*.424,-.221,1.602,.087,.09),(s*.289,-.252,1.53,.077,.084)],11,metal)
        g.ball(verd,*f.p(s*.23,-.274,1.51),.089,.115,.069,8)
        f.t(verd,(s*.186,-.181,2.195),(s*.227,-.214,2.103),(0,-.26,1.77))
    _sculpt(f,[(0,-.087,2.273,.075,.107),(0,-.082,2.344,.133,.167),(0,-.048,2.499,.158,.177),(0,-.004,2.635,.154,.162),(0,0,2.712,.082,.108),(0,0,2.73,.007,.015)],14,metal)
    g.ball(verd,*f.p(-.027,-.228,2.467),.071,.038,.068,7)
    g.ball(verd,*f.p(-.014,-.189,2.32),.087,.126,.093,9)
    for s in (-1,1):g.ball(verd,*f.p(s*.132,-.011,2.541),.123,.065,.136,9)


def edge_x(y):
    return park.intersection(LineString([(230,y),(535,y)])).bounds[0]

def rim():
    # Calvert Vaux's retaining wall and granite coping on Morningside
    # Drive. Break the run at the named street stairs and overlook bays.
    g.group('Morningside Park • promenade wall')
    for y in range(-450,440,2):
        if any(lo<y<hi for lo,hi in [(-418,-394),(-340,-320),(-258,-238),(-176,-160),(-15,8),(82,98),(156,178),(232,252),(308,333),(388,412)]):continue
        x=edge_x(y)+1.88;xx=edge_x(y+2)+1.88
        z=ground(x-3,y);zz=ground(xx-3,y+2)
        angle=atan2(xx-x,2)
        f=Frame((x+xx)*.5,y+1,(z+zz)/2,-angle)
        span=hypot(xx-x,2)
        dz=zz-z
        # The cap follows the grade longitudinally.
        wall=max(1.12,.57+max(z-grade(x+2,y),zz-grade(xx+2,y+2)))
        for m,off,w,h in [(K,.84,.495,wall+.81),(S,.94,.57,.17),(R,1.,.62,.072)]:
            p=[f.p(u,v,r+off+k*dz*.5) for r in (-h,0) for u,v,k in [(-w/2,-span/2,-1),(w/2,-span/2,-1),(w/2,span/2,1),(-w/2,span/2,1)]]
            g.emit(m,p,[4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7],m==K)
        if y%8==0:
            f.b(S,0,0,.56,.713,.694,1.17)
            f.b(R,0,0,1.19,.81,.784,.16)
            f.b(S,.091,0,.24-wall/2,.81,.725,.51+wall)
        if wall>3:
            for i in range(1,int(wall/.8)):f.b(D,.26,0,.74-i*.8,.035,span,.04)
