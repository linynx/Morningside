"""2922 Broadway and the Lerner podium. See output/bookstore28/README.md."""
from math import pi, sin, cos

import numpy as np

import geom
from landmarks import Frame, _text, _letter, _face, GLASS, PEARL, DARK, BLUE
from stonework import _capture
from southwest_halls import LERNER

W = Frame(-118.23, -93.56, -2.83, -pi/2)
WIDTH = 41.37
MODULE = WIDTH/14
ASHLAR = "Stony rose"
STAINLESS = "Lerner stainless Steel"
BEAD = "Lerner light Metal"
INK = "Lerner ink"
INDIGO = "Lerner indigo"
VELLUM = "Lerner paper"
TINT = "Lerner bronze Glass"
JOINT = "Lerner joint"


def _drop(m, vertices, faces):
    if not faces.size:
        return True
    used, ids = np.unique(faces.ravel(), return_inverse=True)
    m["vertices"] = vertices[used].ravel().tolist()
    m["indices"] = ids.ravel().tolist()
    return False


def _prepare(scene):
    # Select only the original Broadway podium and leave both returns, upper
    # masonry and all floors alone. Rebuild the projecting street fascia.
    keep = []
    for m in scene["meshes"]:
        street = m["name"] == "Ground • Terraces" and m["material"] in ("Granite", "Pavers", "Sidewalk")
        if street or m["name"] == LERNER + " • Broadway and campus wings":
            a = np.reshape(m["vertices"], (-1,3)).astype(float)
            f = np.reshape(m["indices"], (-1,3))
            if street:
                # The generic terrace curb passed right through both doorways.
                # Regrade the apron smoothly from Broadway up to the threshold.
                x,y,z=a.T
                apron = (x > -122.01)&(x < -117.8)&(y < -92)&(y > -137)
                if m["material"] == "Sidewalk":
                    u = np.clip(np.minimum(-93-y,y+136),0,1)*np.clip((x+122)/2,0,1)
                    h = np.interp(y,[-136,-109,-103,-94,-92],[-2.877,-2.92,-2.85,-2.85,-2.84])
                    z[apron] += (u*(h-z))[apron]
                    m["vertices"] = a.round(3).ravel().tolist()
                else:
                    xx,yy,zz = a[f].mean(1).T
                    north = -84 if m["material"] == "Granite" else -93
                    trim = (xx > -121.1)&(xx < -117.91)&(yy < north)&(yy > -135)
                    if _drop(m,a,f[~trim]):
                        continue
            else:
                tri=a[f]
                x,y,z = tri.mean(1).T
                if m["material"] == "Granite" and m["collision"]:
                    # West wall is the first box of _offices. Test the extent
                    # so a changed input cannot accidentally cut the end wall.
                    assert np.allclose(a[:8].min(0),[-118.23,-134.93,-4.12])
                    assert np.allclose(a[:8].max(0),[-117.91,-93.56,5.55])
                    # Use the same stone on the corner return. Keep the
                    # 320 mm wall intact for automatic aperture matching.
                    v = a[16:24]
                    assert np.allclose(v.min(0),[-118.07,-93.72,-4.12])
                    back = ((f>=16)&(f<24)).all(1)
                    keep.append(dict(m,material=ASHLAR,vertices=v.ravel().tolist(),
                                     indices=(f[back]-16).ravel().tolist()))
                    trim = (f < 8).all(1) | back
                else:
                    trim = (tri[:,:,0].max(1)<-118.17)&(y<-93.6)&(y>-134.91)&(z<5.15)
                    trim |= (tri[:,:,0].max(1)<-118.06)&(y<-107)&(y>-124)&(z>1.25)&(z<1.7)
                if _drop(m,a,f[~trim]):
                    continue
        keep.append(m)
    scene["meshes"]=keep


def _slabs(a,b,low,high,parts):
    """Broken vertical joints across the pink stone cladding."""
    if b<=a:
        return
    W.b(ASHLAR,(a+b)/2,.18,(low+high)/2,b-a,.36,high-low,True)
    for i in range(parts):
        y = low+(high-low)*i/parts
        W.panel(JOINT,(a+b)/2,-.005,y,b-a,.012)
        x=(int(a/1.52)+.5*(i%2))*1.52
        while x<b-.075:
            if x>a+.075:
                W.panel(JOINT,x,-.005,y+.5*(high-low)/parts,.012,(high-low)/parts)
            x+=1.52


def _door(f,width,z0,h,hand,address=False):
    f.panel(TINT,0,.028,z0+h/2,width,h)
    for s in [-1,1]:
        f.b(STAINLESS,s*(width/2-.034),0,z0+h/2,.062,.097,h)
        f.panel(BEAD,s*(width/2-.018),-.051,z0+h/2,.009,h)
    for z,r in [(z0+.089,.171),(z0+h-.043,.086),(z0+1.034,.038)]:
        f.b(STAINLESS,0,-.008,z,width-.071,.09,r)
    x=hand*(width/2-.115)
    for z in (.93,1.23):
        f.r(BEAD,(x,-.048,z),(x,-.142,z),.017,7)
    f.r(STAINLESS,(x,-.142,.93),(x,-.142,1.23),.019,9)
    if address:
        _text(f,str(address),0,.017,1.828,.423,.134,VELLUM,3)
        title = ('ALFRED','LERNER','HALL') if address==2920 else ('COLUMBIA','UNIVERSITY','BOOKSTORE')
        for i,t in enumerate(title):
            _text(f,t,0,.014,1.525-i*.09,min(.47,len(t)*.056),.068,VELLUM,3)
        f.panel(VELLUM,0,.014,.74,.208,.27)
        for j in range(5):
            f.panel(INK,0,.009,.819-.027*j,.149 if j!=4 else .076,.009)


def _drum(f):
    # Recessed entry with two paired side doors. Outer cylinder segments do
    # not span the entrance. A fixed, angled pair of glass wings meets behind
    # the opening. The center and side door leaves form the collision line.
    f.b(INK,0,.355,1.25,6.05,.232,2.5,True)
    f.panel(TINT,0,.029,1.241,2.005,2.461)
    f.b(STAINLESS,0,.005,1.03,2.021,.046,.051)
    f.b(INK,0,.121,1.21,1.94,.123,2.337,True)
    for s in [-1,1]:
        for i in [0,1]:
            _door(f.wall(s*(1.517+i*1.004),0,0),1.004,.037,2.416,s*(1-2*i),2921+s if i else 0)
    f.cylinder(INK,0,0,2.454,1.063,1.063,.104,36)
    f.cylinder(STAINLESS,0,0,2.394,1.031,1.031,.071,36)
    f.cylinder(DARK,0,0,2.381,.984,.984,.014,36)
    f.cylinder(PEARL,0,-.573,2.372,.108,.108,.012,14)
    f.cylinder(STAINLESS,0,0,.038,1.014,1.014,.034,36)
    for s in [-1,1]:
        for i in range(8):
            a,b=i*.132,(i+1)*.132
            p=(s*cos(a),-sin(a))
            q=(s*cos(b),-sin(b))
            g=[(*p,.088),(*q,.088),(*q,2.406),(*p,2.406)]
            f.q(GLASS if i%4!=3 else TINT,*(g if s==1 else g[::-1]))
            for h in [.098,2.359]:
                f.r(STAINLESS,(*p,h),(*q,h),.049,6)
        f.r(BEAD,(*q,.046),(*q,2.374),.035,8)
    for d in (-1.15,.42):
        w=f.wall(0,0,0,d)
        w.b(STAINLESS,.955,0,1.223,.057,.059,2.286)
        for z in [.14,1.02,2.28]:
            w.b(BEAD,.49,0,z,.939,.059,.048)
        w.panel(TINT,.48,.004,1.21,.93,2.16)
    f.cylinder(STAINLESS,0,0,.05,.055,.055,2.33,10)


def _banner(f):
    for z in [3.15,5.83]:
        f.r(STAINLESS,(0,.01,z),(0,-1.56,z),.035,10)
        f.sphere("Brass",0,-1.57,z,.054)
        f.b(STAINLESS,0,-.022,z,.15,.063,.195)
    # Both faces read upright to a pedestrian approaching along Broadway.
    for s in [-1,1]:
        b=f.wall(0,-.834,4.49,s*pi/2)
        b.panel(INDIGO,0,-.016,0,1.206,2.657)
        b.panel("Lerner sky",0,-.021,1.19,1.206,.256)
        _text(b,'BARNES & NOBLE',0,-.024,1.19,1.066,.096,VELLUM,2)
        for i,t in enumerate(['BOOKSTORE','COLUMBIA']):
            chars=[_letter(q) for q in t]
            scale=2.154/(sum(w for w,_ in chars)+4*(len(chars)-1))
            start=.993
            for width,tris in chars:
                for tri in tris:
                    b.t(VELLUM,*[(.063-i*.431+y*.353/_face().getmask('M').size[1],-.026,start-x*scale) for x,y in tri])
                start-=(width+4)*scale


def _bookstore():
    f=W.wall(3.95,0,0)
    f.b("CutStone",0,-.556,-.052,6.08,2.826,.129,True)
    f.b(ASHLAR,0,.383,2.714,6.04,.766,.393,True)
    for s in [-1,1]:
        f.b(ASHLAR,s*3.104,.373,1.251,.169,.758,2.602,True)
        f.b(STAINLESS,s*3.007,.642,1.25,.048,.125,2.545)
        for h in [.817,1.646]:
            f.b(JOINT,s*3.018,.312,h,.006,.63,.009)
    _drum(f.wall(0,.681,0))
    f.b(INK,0,-.235,2.541,6.038,1.99,.068)
    f.b(STAINLESS,0,-.26,2.697,6.049,1.986,.275)
    f.b(BEAD,0,-1.257,2.697,6.041,.012,.215)
    f.b(INDIGO,0,-.274,2.89,6.072,2.012,.111)
    f.b(BEAD,0,-1.256,2.581,6.04,.019,.023)
    for i in [-2.52,-1.55,-.64,.64,1.55,2.52]:
        f.b(PEARL,i,-.492,2.499,.039,1.206,.016)
    for delta,ink in [(.014,INK),(0,VELLUM)]:
        _text(f,'BARNES & NOBLE',delta,-1.28+delta,2.703-delta,1.53,.201,ink,-2)
    # Thin freestanding metal letters on the upper edge of the canopy.
    for x,v,z,m in [(.009,-1.16,3.063,INK),(0,-1.176,3.075,BEAD)]:
        _text(f,'COLUMBIA UNIVERSITY BOOKSTORE',x,v,z,5.61,.251,m,2)
    f.b(STAINLESS,0,-1.158,2.951,5.776,.041,.027)
    for i,t in enumerate(('ALFRED','LERNER','HALL')):
        _text(f,t,-3.484,-.026,2.211-i*.19,.686 if i<2 else .516,.128,INK)
    _banner(W.wall(8.554,0,0))
    # Stone apron joints and the circular flush iron cover by the north pier.
    for i in [-2,-1,0,1,2]:
        f.b(JOINT,i*1.176,-.562,.015,.009,2.79,.002)
    W.cylinder("Drain iron",.677,-1.07,-.057,.517,.517,.069,32)
    W.cylinder("Axial granite",.677,-1.07,.011,.478,.478,.006,32)
    W.cylinder("Drain iron",.677,-1.07,.017,.454,.454,.006,32)
    for i in range(-5,6):
        d=(.434**2-(i*.075)**2)**.5
        W.b(DARK,.677+i*.075,-1.07,.026,.033,2*d,.007)
    W.b(ASHLAR,-9.554,-1.77,.57,.094,.566,.895)
    W.b(ASHLAR,41.43,-1.76,.354,.124,.566,.859)


def _podium():
    # Continue the original street wing around the corner, including the
    # second register of deeply punched narrow windows below the glass band.
    _slabs(0,.93,-1.29,2.887,5)
    _slabs(.93,6.97,-1.29,-.07,1)
    _slabs(6.97,WIDTH,-1.29,2.887,5)
    _slabs(0,WIDTH,2.887,5.951,4)
    for i in range(14):
        u=MODULE*(i+.5)
        for tier in [0,1]:
            if tier and 5<=i<=9:
                W.panel(INK,u,-.015,4.896,.976,1.412)
                W.panel(BLUE,u,-.026,4.896,.829,1.385)
                for sign in [-1,1]:
                    W.b('Fleck',u+sign*.46,-.055,4.896,.085,.122,1.414)
                continue
            if not tier and (i<3 or 5<=i<=9):
                continue
            z=4.699 if tier else 1.67
            w,h=(.937,1.768) if tier else (1.065,2.648)
            W.panel(INK,u,-.015,z,w+.085,h+.085)
            W.panel([BLUE,GLASS,TINT][(i+tier)%3],u,-.026,z,w-.107,h-.088)
            W.b("Axial granite",u,-.092,z-h/2,w+.118,.204,.074)
            for s in [-1,1]:
                W.b("Fleck",u+s*(w/2+.002),-.055,z,.092,.122,h+.079)
    # Match ashlar joints at the corner with the street-side plinth.
    north=Frame(-98,-93.40,-2.83,pi)
    for i in range(8):
        u=20.07*i/7
        if 0<i<7:
            north.panel(JOINT,u,-.009,2.93,.013,5.94)
        if i<7:
            for z in [.404,1.08,1.891,2.717,3.505,4.36,5.21]:
                if z>1.46 and z<4.58:
                    for side in [-1,1]:
                        north.panel(JOINT,u+20.07/14+side*1.163,-.009,z,.536,.012)
                else:
                    north.panel(JOINT,u+20.07/14,-.009,z,20.07/7,.012)
    # Curved glass-block strip across the podium. Narrow grout joints wrap
    # each course and the ends roll back into the wall.
    _slabs(0,WIDTH,5.951,8.38,3)
    for j in range(9):
        a,b=pi*j/9,pi*(j+1)/9
        def pt(x,t):
            return (x,-.033-.374*sin(t),7.11-.97*cos(t))
        W.q(("Lerner ice","Lerner milk","Lerner milk")[min(j//3,2)],
            pt(.46,a),pt(WIDTH-.46,a),pt(WIDTH-.46,b),pt(.46,b))
        W.r(STAINLESS,pt(.46,a),pt(WIDTH-.46,a),.011,4)
        for x in np.linspace(.46,WIDTH-.46,148):
            W.q(BEAD,*[(u,v-.005,z) for u,v,z in (pt(x-.006,a),pt(x+.006,a),pt(x+.006,b),pt(x-.006,b))])
        for x in [7.68,14.89,22.1,29.31,36.52]:
            W.q("Fleck",*[(u,v-.019,z) for u,v,z in (pt(x-.102,a),pt(x+.102,a),pt(x+.102,b),pt(x-.102,b))])
        for x in [.46,WIDTH-.46]:
            W.t(BEAD,pt(x,a),pt(x,b),(x,0,7.11))
    # Long silver canopy under the inscribed name. 2019 west-side photos
    # distinguish the flat fascia below and widely tracked capitals above.
    W.b(STAINLESS,22.08,-.515,3.966,14.94,1.055,.365)
    W.b(BEAD,22.08,-1.048,4.119,14.96,.016,.041)
    W.b(INK,22.08,-.516,3.772,14.89,1.032,.037)
    _text(W,'ALFRED LERNER HALL',22.08,-1.063,3.975,5.264,.192,INK,4)
    _text(W,'ALFRED LERNER HALL',20.686,-.043,5.78,21.532,.283,JOINT,47)
    for i in range(11):
        W.b(PEARL,22.08+(i-5)*1.34,-.567,3.741,.069,.771,.019)
    c=W.wall(22.08,-.073,-.049)
    c.panel(TINT,0,0,1.911,14.62,3.819)
    for i in range(-5,6):
        c.b(STAINLESS,i*1.459,-.055,1.904,.102,.14,3.805)
    for z in [.089,2.616,3.798]:
        c.b(STAINLESS,0,-.049,z,14.598,.159,.101)
    for i in [-2,-1,0,1]:
        _door(c.wall((i+.5)*1.459,-.113,0),1.346,.077,2.45,-1 if i%2 else 1)


def refine(scene):
    _prepare(scene)
    scene["materials"].update({STAINLESS:[198,204,204],BEAD:[217,221,219],
        TINT:[82,107,112],INK:[23,27,33],JOINT:[111,94,87],INDIGO:[19,49,127],
        VELLUM:[240,239,229],"Lerner sky":[93,154,210],"Lerner ice":[145,169,173],
        "Lerner milk":[180,199,200]})
    with _capture() as detail:
        geom.group(LERNER+" • Broadway podium")
        _podium()
        geom.group(LERNER+" • Columbia University Bookstore")
        _bookstore()
    # At 1 mm packet resolution a few fine serifs collapse. Discard
    # zero-area faces before tangent and normal calculation.
    for m in detail.values():
        v = np.reshape(m["vertices"],(-1,3))
        faces = np.reshape(m["indices"],(-1,3))
        a,b,c = v[faces].transpose(1,0,2)
        ok = np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-10
        if ok.all() or not _drop(m,v,faces[ok]):
            scene["meshes"].append(m)
    return scene
