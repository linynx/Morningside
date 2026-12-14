"""Street elevations of College Walk. 2017 pulse fitting notes in output/walk-halls."""
from math import pi,cos,sin
from random import Random
import numpy as np
from shapely.geometry import Polygon
from geom import group
from architecture import edges
from landmarks import Frame,STONE,SHADE,ASH,LIGHT,BRONZE,GLASS,DARK,PEARL,_ionic,_text
from field import remove
from stonework import _capture
from campus_roofs import _hip,_stack,_dormer,_lantern

DODGE='Dodge Hall'
KENT='Kent Hall'
PUL='Pulitzer Hall'
HAM='Hamilton Hall'
NORTH=(DODGE,KENT)
SOUTH=(PUL,HAM)
CAP=27.04


def window(f,x,w,a,b,rng,paired=False,hood=False,trim=False):
    """All lights cut the 320 mm structural wall at the original wall plane."""
    z=(a+b)*.5
    h=b-a
    f.panel('Ink',x,-.175,z,w+.135,h+.135)
    mat=rng.choice(('Glass0','Glass1','Glass2','Glass3','Glass3','Glass4'))
    f.panel(mat,x,-.185,z,w,h)
    # Raised side and bottom returns shade the glazing without covering it.
    for s in (-1,1):
        f.b(SHADE if paired else BRONZE,x+s*(w*.5+.018),-.225,z,.077,.142,h+.055)
        if trim:f.b(STONE,x+s*(w*.5+.172),-.268,z,.202,.236,h+.148)
    f.panel(SHADE if paired else 'Metal',x,-.265,z+.111*h,w,.066)
    if paired:
        f.b(STONE,x,-.281,z,.128,.18,h+.04)
        f.panel(LIGHT,x,-.375,z,.056,h+.017)
    f.b(ASH,x,-.229,a-.095,w+.376,.214,.088)
    f.b(LIGHT,x,-.312,a-.042,w+.433,.262,.093)
    if hood:
        f.b(STONE,x,-.261,b+.197,w+.585,.279,.279)
        f.b(SHADE,x,-.376,b+.286,w+.769,.181,.115)
        f.b(LIGHT,x,-.416,b+.386,w+.892,.285,.109)
        f.b(STONE,x,-.258,b+.114,w+.338,.193,.184)
    # A few individual air handlers, as seen on the Broadway return.
    if paired and a<13 and w>2.04 and rng.random()<.204:
        f.b('Grey',x+.323*w,-.394,a+.267,.254*w,.462,.424)
        f.panel('Metal',x+.323*w,-.628,a+.267,.211*w,.343)
        for j in range(6):f.panel('Grey',x+.323*w,-.641,a+.128+.052*j,.202*w,.018)


def arch(f,x,w,a,spring,rng,stack=True,iron=False,lintel=None):
    """Stone voussoirs, arched head and a clerestory over the first sash."""
    r=w*.5
    if stack:
        window(f,x,w,a,a+2.189,rng,True)
        window(f,x,w,a+2.591,spring,rng,True)
        f.b(STONE,x,-.242,a+2.39,w+.155,.171,.338)
        for j in range(14):
            f.b(SHADE,x+(j-6.5)*w/14,-.345,a+2.425,.071,.091,.154)
        f.b(LIGHT,x,-.318,a+2.508,w+.242,.207,.094)
    else:
        window(f,x,w,a,lintel or spring,rng,True)
        if lintel is not None:
            # The curved head and transom sit above the regular window cut.
            f.panel('Glass0',x,-.187,(lintel+spring)/2,w,spring-lintel)
            f.b(STONE,x,-.265,(lintel+spring)/2,.116,.141,spring-lintel)
            f.b(STONE,x,-.256,lintel+.056,w+.036,.205,.125)
    for s in (-1,1):
        for j in range(7):
            h=(spring-a)/7
            f.b(STONE,x+s*(r+.178),-.258,a+(j+.5)*h,.319,.241,h-.014)
        f.b(LIGHT,x+s*(r+.186),-.313,spring,.39,.279,.109)
    for j in range(15):
        aa,bb=j*pi/15,(j+1)*pi/15
        def p(t,R,d):return (x+cos(t)*R,-d,spring+sin(t)*R)
        f.t(GLASS,(x,-.186,spring),p(aa,r,.186),p(bb,r,.186))
        u,v=aa+.005,bb-.005
        q=.061*(j==7)
        f.q(LIGHT if j==7 else STONE,p(u,r,.405+q),p(u,r+.341+q,.405+q),
            p(v,r+.341+q,.405+q),p(v,r,.405+q))
        f.q(SHADE,p(u,r,.173),p(u,r,.405+q),p(v,r,.405+q),p(v,r,.173))
        f.q(LIGHT,p(aa,r+.341,.412),p(aa,r+.382,.412),
            p(bb,r+.382,.412),p(bb,r+.341,.412))
        if iron and j%2:f.sphere(BRONZE,*p((aa+bb)/2,r+.17,.427),.057,n=5)
    f.b(STONE,x,-.26,spring+.5*r,.114,.147,r)
    if iron:
        for j in (1,2,4,5):
            t=pi*j/6
            f.stroke(LIGHT,x,spring,x+r*cos(t),spring+r*sin(t),-.316,.036)
        f.b(STONE,x,-.225,spring,w+.14,.131,.102)


def quoins(f,x,w,a,b,side=1):
    n=max(2,round((b-a)/.55))
    h=(b-a)/n
    for j in range(n):
        width=w-.041*(j%2)
        f.b(STONE,x+side*(w-width)*.5,-.229,a+(j+.5)*h,
            width,.192,h-.022)
        if j%2==0:f.panel(LIGHT,x,-.331,a+.016+j*h,width,.024)


def cornice(f,width,z,deep=True):
    for dz,d,h,m in [(-.807,.36,.167,SHADE),(-.646,.477,.136,LIGHT),
                      (-.48,.532,.191,STONE),(-.338,.799,.101,SHADE),
                      (-.229,.924,.089,LIGHT),(-.143,.984,.077,'Copper'),
                      (-.043,1.016,.124,'Verdigris4')]:
        f.b(m,0,-.5*d,z+dz,width+2*d,d,h)
    n=round(width/.376)
    for i in range(n):
        x=(i+.5)*width/n-width*.5
        f.b(STONE,x,-.533,z-.476,.174,.394,.247)
        if deep and i%2==0:
            f.b('Verdigris2',x,-.885,z+.128,.229,.129,.313)
            f.q('Verdigris4',(x-.144,-.953,z+.256),(x,-.951,z+.126),
                (x+.144,-.953,z+.256),(x,-.951,z+.398))
    if deep:
        for dz,h in [(0,.102),(.24,.051)]:
            f.b('Verdigris3',0,-.873,z+dz,width+1.917,.084,h)


def strings(f,w,z,decor=True):
    for dz,d,h,m in [(-.517,.354,.204,STONE),(-.344,.523,.157,SHADE),
                      (-.19,.683,.122,STONE),(-.076,.814,.129,LIGHT)]:
        f.b(m,0,-.5*d,z+dz,w+2*d,d,h)
    if decor:
        for i in range(round(w/.418)):
            x=(i+.5)*w/round(w/.418)-w*.5
            f.b(LIGHT,x,-.338,z-.486,.15,.248,.234)


def silhouette(f,w,top,bottom,base=True):
    cornice(f,w,top)
    strings(f,w,top-7.896)
    if base:
        for d,z,h,m in [(.323,bottom-.063,.258,ASH),(.524,bottom+.122,.166,STONE),
                        (.728,bottom+.239,.087,LIGHT)]:
            f.b(m,0,-d*.5,z,w+1.22*d,d,h)
    for s in [-1,1]:
        quoins(f,s*(w*.5-.508),1.784,bottom+.287,top-8.404,s)
        quoins(f,s*(w*.5-.508),1.784,top-7.95,top-.853,s)


def upper(f,x,w,z,rng,paired=False):
    window(f,x,w,z-7.021,z-3.486,rng,paired,True,True)
    window(f,x,w*.903,z-2.533,z-1.045,rng,paired)
    for j in (-1,1):
        f.b(SHADE,x+j*(w*.5+.144),-.207,z-1.828,.149,.137,1.42)


def south_face(f,w,hall,rng,short=False,top_frame=None):
    # On the street end, Dodge's two central upper lights share one wider
    # stone hood. Kent has three separate upper frames and a single arch.
    dodge=hall==DODGE
    silhouette(f,w,CAP,6.016)
    pitch=(w-3.16)/3 if short else (w-3.45)/13
    count=1 if short else 6
    for i in range(-count,count+1):
        x=pitch*i
        pair=dodge and (not i or (not short and i%2==0))
        upper(top_frame or f,x,2.327 if pair else 1.558,CAP,rng,pair)
        if not dodge:
            for q in (-1,1):
                if i==count and q==1 or i==-count and q==-1:continue
                if q==1:
                    quoins(f,x+pitch*.5,.935,6.299,18.588)
                    quoins(f,x+pitch*.5,.935,19.137,26.224)
            f.b(STONE,x,-.229,14.618,pitch+.044,.166,.161)
        if dodge or i%2==0:
            arch(f,x,2.497 if dodge else 2.287,6.98,12.513,rng,dodge,not dodge,11.084)
        else:
            window(f,x,1.621,6.98,11.084,rng,False,True,True)
            f.b(STONE,x,-.241,12.95,1.884,.166,.737)
            f.panel(SHADE,x,-.329,12.95,1.61,.55)
        window(f,x,2.067 if pair else 1.474,14.931,17.995,rng,pair)
        if not dodge and not short:f.b(STONE,x,-.221,18.243,3.622,.155,.327)


def portal(f,name):
    dodge=name==DODGE
    width=15.648
    top=19.451 if dodge else 19.698
    off=2.345 if dodge else 1.058
    # The lower Kent wall projects four metres beyond the upper eave.
    # Keep its previously surveyed closed entrance behind a shallow portico.
    for i in (-1.5,-.5,.5,1.5):
        _ionic(f,4.344*i,-off,6.017,10.832,.575)
    for d,z,h,m in [(.938,16.923,.173,LIGHT),(.921,17.181,.297,SHADE),
                    (.824,17.861,1.104,STONE),(.938,18.487,.187,LIGHT),
                    (1.096,18.724,.234,SHADE),(1.223,18.953,.157,LIGHT),
                    (1.304,19.084,.134,ASH)]:
        f.b(m,0,-(d+off)*.5,z,width+2*d-1.628,d+off,h)
    for i in range(60):f.b(STONE,(i-29.5)*.262,-off-1.044,18.74,.119,.206,.227)
    f.b(SHADE,0,-off-.897,17.89,5.66,.171,.895)
    f.panel(STONE,0,-off-.996,17.89,5.57,.794)
    _text(f,'DODGE' if dodge else 'KENT',0,-off-1.014,17.706,3.76,.366,DARK,64)
    for s in (-1,1):
        f.b(STONE,s*2.917,-off-.968,17.9,.186,.178,.941)
        for j in range(7):f.sphere(SHADE,s*(3.382+j*.657),-off-.835,17.91,.084,n=6)
    f.panel('Glass0',0,-.228,11.28,2.686,4.518)
    for j in range(-3,4):
        f.b(BRONZE,j*.431,-.305,11.276,.039,.093,4.463)
    f.b(BRONZE,0,-.285,11.194,2.629,.095,.063)
    for i in range(13):
        def p(t,r,d):return (r*cos(t),-d,12.406+r*sin(t))
        a,b=i*pi/13,(i+1)*pi/13
        f.t('Glass0',(0,-.291,12.406),p(a,1.423,.291),p(b,1.423,.291))
        f.q(STONE,p(a+.008,1.418,.463),p(a+.008,1.884,.463),
                  p(b-.008,1.884,.463),p(b-.008,1.418,.463))
        f.stroke(BRONZE,0,12.406,1.409*cos(a),12.406+1.409*sin(a),-.382,.045)
    for q in (-1,1):
        for i in range(11):
            f.b(STONE,q*1.692,-.27,6.305+i*.556,.424,.426,.528)
        f.b(BRONZE,q*1.414,-.343,10.497,.108,.15,3.836)
    for i in range(9):f.b(STONE,0,-.273,14.386+i*.062,3.818,.177,.069)


def north_face(b,rng):
    dodge=b['name']==DODGE
    foot=Polygon(b['polygon'])
    upper_plan=foot if dodge else Polygon(b['level_polygons'][-1])
    for e in edges(foot):
        f=Frame(e.x,e.y,0,e.a)
        if e.c>.99 or (abs(e.s)>.99 and e.w>10):
            top=next(k for k in edges(upper_plan) if abs(k.x-e.x)<.02 and abs(k.y-e.y)<.02)
            south_face(f,e.w,b['name'],rng,e.w<20,Frame(top.x,top.y,0,top.a))
        elif e.c<-.99:
            center=e.w<20 or dodge
            if center:
                portal(f,b['name'])
                for i in (-1,1):
                    x=i*4.344
                    if dodge:
                        arch(f,x,2.453,6.961,12.394,rng,True)
                    else:
                        window(f,x,2.006,6.937,11.415,rng,True,True)
                        f.b(STONE,x,-.243,13.017,1.916,.209,.943)
                        f.panel(SHADE,x,-.364,13.021,1.694,.698)
                for i in (-1,0,1):
                    window(f,i*4.344,1.629,14.942,16.678,rng)
            if not center or dodge:
                for s in (-1,1):
                    if not dodge and (e.x>86)!=(s>0):continue
                    for i in range(2,7):
                        x=s*(i*4.581 if dodge else i*4.581-19.568)
                        if dodge or i%2==0:
                            arch(f,x,2.346,6.961,12.394,rng,dodge,not dodge,11.117)
                        else:
                            window(f,x,1.599,6.961,11.117,rng,False,True,True)
                            f.b(STONE,x,-.256,12.978,1.939,.186,.898)
                        window(f,x,1.589,14.942,17.748 if dodge else 17.691,rng)
                        if not dodge and i<6:
                            quoins(f,x+s*2.29,.966,6.23,17.918)
                    quoins(f,s*(e.w*.5-.655),1.353,6.23,18.03,s)
        else:
            # A shallow reveal marks the end return of the Kent portico.
            for i in range(2):
                quoins(f,(i-.5)*1.894,1.899,6.016,18.065)
    e=next(e for e in edges(upper_plan) if e.c<-.99 and e.w>54)
    f=Frame(e.x,e.y,0,e.a)
    cornice(f,e.w,CAP)
    strings(f,e.w,19.144)
    for i in range(-6,7):
        pair=dodge and abs(i)<=2
        x=i*4.561
        upper(f,x,2.401 if pair else 1.607,CAP,rng,pair)
        if not dodge and i<6:quoins(f,x+2.281,1.062,19.174,26.19)
    for s in (-1,1):quoins(f,s*(e.w*.5-.674),1.36,19.122,26.184,s)


def roof(name,rng):
    dodge=name==DODGE
    x,y,z=(-86.41,21.642,31.542) if dodge else (86.316,20.882,31.284)
    d=8.855 if dodge else 8.192
    rise=z-27.09
    f=Frame(x,y,27.09,-.001)
    group(name+' • Hipped copper')
    _hip(f,31.726,d,rise,4 if dodge else 3,rng)
    # Gutter on the narrower return at the north eave.
    f.b('Verdigris2',0,d+.213,-.029,63.016,1.267,.136)
    if dodge:
        for u in (-18.296,-9.124,0,9.139,18.335):
            _dormer(f.wall(0,-d,0),u,2.071,rise/d,1.673)
            _dormer(f.wall(0,d,0,pi),-u,2.142,rise/d,1.729)
        for s in [-1,1]:
            _dormer(f.wall(31.726*s,0,0,pi*s/2),0,2.034,rise/d,1.711)
            _stack(f,5.40*s,5.073,5.236,1.743,2.722)
    else:
        for s in [-1,1]:
            for j in [-1,1]:
                _stack(f,s*15.77,j*4.988,5.443,1.786,2.117)
        for u in [-17.66,-13.847]:
            _lantern(f,u,-.692,4.776,2.97,2.515)


def north_shell(m):
    # Keep every measured floor base. The wall top and roof deck are lower
    # than the old generic cap. Shorten tall partitions without moving them
    # sideways or moving a landing. Furniture below 2.1 m is left alone.
    name,part=m['name'].split(' • ',1)
    z=29.0 if name==DODGE else 29.15
    if part=='Copper roof':return False
    if part in ('Facade','Roof') and not m['collision']:
        return part=='Facade' and m['material']=='Roof'
    if part in ('Facade','Roof','Level 7' if name==DODGE else 'Level 6'):
        v=np.asarray(m['vertices'],dtype=float).reshape(-1,3)
        h=v[:,2]
        # Preserve the top slab thickness and the last wall-to-slab joint.
        start=26.475
        mask=h>start
        h[mask]=np.interp(h[mask],[start,z-.19,z],[start,CAP-.19,CAP])
        m['vertices']=v.ravel().round(3).tolist()
    return True


def opposite(e,name,side,rng):
    """The north and avenue faces opposite Dodge and Kent."""
    pul=name==PUL
    top=27.12 if pul else 27.24
    foot=6.217 if pul else 5.714
    f=Frame(e.x,e.y,0,e.a)
    w=e.w
    silhouette(f,w,top,foot)
    n=1 if side else 6
    pitch=(w-2.65)/(2*n+1)
    # A little below both road grades to return smoothly into the ground.
    low=-1.14 if pul else 1.48
    high=foot-.201
    for j in range(-n,n+1):
        x=j*pitch
        wide=not (not pul and j%2)
        half=.652
        a=1.703 if pul else 2.184
        b=foot-1.167
        window(f,x,half*2,a,b,rng)
        for i in range(-4,5):f.b(DARK,x+.126*i,-.307,(a+b)*.5,.035,.042,b-a)
        for z in (a+.186,(a+b)*.5,b-.187):f.b(BRONZE,x,-.317,z,1.284,.044,.051)
        for i in range(11):
            z0=low+(high-low)*i/11
            z1=low+(high-low)*(i+1)/11
            if z1<a-.153 or z0>b+.118:
                f.b(STONE,x,-.193,(z0+z1)/2,pitch-.019,.089,z1-z0-.021)
            else:
                for s in [-1,1]:
                    width=pitch/2-.719
                    f.b(STONE,x+s*(.719+width*.5),-.193,(z0+z1)/2,width-.019,.089,z1-z0-.021)
        if wide:
            arch(f,x,2.299 if pul else 2.409,foot+.684,foot+5.401,rng,not pul,pul)
        else:
            window(f,x,1.589,foot+.684,foot+2.873,rng,False,False,True)
            f.panel('Glass2',x,-.193,foot+3.687,1.589,1.628)
            for side in (-1,1):f.b(STONE,x+side*.967,-.268,foot+3.699,.202,.236,1.648)
            f.b(STONE,x,-.276,foot+4.613,2.247,.287,.187)
            f.b(LIGHT,x,-.344,foot+4.739,2.455,.361,.097)
            f.b(STONE,x,-.223,foot+5.896,2.106,.22,.88)
        window(f,x,1.511,14.462,17.905,rng)
        upper(f,x,1.476,top,rng)
        if not pul and j<n:
            quoins(f,x+pitch/2,.821,foot+.318,18.714)
            quoins(f,x+pitch/2,.821,19.366,26.378)
    if pul:
        for sign in [-1,1]:
            x=sign*(w*.5-.68)
            quoins(f,x,1.36,low,foot-.182,sign)
        if not side:
            # Slim orders on the central group, with a shallow entablature.
            for j in [-1.5,-.5,.5,1.5]:
                _ionic(f,j*pitch,-.634,foot+.208,11.304,.452)
            for z,d,h,m in [(17.873,.885,.364,STONE),(18.207,1.163,.289,SHADE),
                            (18.628,1.302,.557,STONE),(19.016,1.376,.18,LIGHT)]:
                f.b(m,0,-d*.5,z,16.25,d,h)


def refine(scene):
    buildings={b['name']:b for b in scene['buildings']}
    saved=[]
    for m in scene['meshes']:
        name,_,part=m['name'].partition(' • ')
        if name in NORTH:
            if not north_shell(m):continue
        elif name in SOUTH and part=='Facade' and not m['collision']:
            # Preserve the south entrance and internal quadrangle return.
            # Strip just the two generic elevations backing onto College Walk.
            b=buildings[name]
            north=next(e for e in edges(Polygon(b['polygon'])) if e.c<-.98 and e.w>56)
            end=next(e for e in edges(Polygon(b['polygon'])) if e.w>12 and e.s*(1 if name==HAM else -1)>.98)
            remove(m,lambda x,y,z: ((x-north.x)*north.s-(y-north.y)*north.c>.001)|
                   ((x-end.x)*end.s-(y-end.y)*end.c>.001))
        elif m['name']=='Ground • College Walk masonry':
            remove(m,lambda x,y,z:z>6.066)
        if m['indices']:saved.append(m)
    with _capture() as parts:
        for name in NORTH:
            b=buildings[name]
            b['z'][-1]=CAP
            rng=Random(b['city_id'])
            group(name+' • College Walk')
            north_face(b,rng)
            roof(name,rng)
        for name in SOUTH:
            b=buildings[name]
            rng=Random(b['city_id'])
            group(name+' • College Walk')
            for e in edges(Polygon(b['polygon'])):
                if e.c<-.98 and e.w>56:
                    opposite(e,name,False,rng)
                if e.s*(1 if name==HAM else -1)>.98 and e.w>12:
                    if name==HAM:
                        e=next(q for q in edges(Polygon(b['level_polygons'][-1])) if q.s>.98 and q.w>14)
                    opposite(e,name,True,rng)
    scene['meshes']=saved+list(parts.values())
    return scene
