"""Mathematics, east entrance. Leave structural walls, levels and roof intact."""
from math import pi, cos, sin, tau
from shapely import Polygon
from architecture import front
from landmarks import Frame,STONE,SHADE,LIGHT,ASH,DARK,BRONZE,VERDIGRIS,PEARL,_text
from geom import group,emit
from field import remove
from stonework import _capture

NAME='Mathematics • Facade'

def sash(f,x,w,lo,hi,i,key):
    # Match the existing building-geometry parser: 185 mm from wall centre,
    # paired dark backing 135 mm larger and rendered as a true opening.
    h=hi-lo
    z=(lo+hi)*.5
    f.panel('Ink',x,-.175,z,w+.135,h+.135)
    f.panel('Glass'+str((key+2*i)%5),x,-.185,z,w,h)
    if i==3 and abs(abs(x)-7.62)<.01:return
    f.b('Steel',x,-.234,z,w+.047,.077,.074)
    for sign in (-1,1):
        for t,d,width,mat in [(.054,.245,.077,SHADE),(.127,.273,.079,STONE),(.217,.294,.114,LIGHT)]:
            f.b(mat,x+sign*(w*.5+t),-d,z,width,2*(d-.16),h+.15)
        f.b(SHADE,x+sign*(w*.5+.041),-.204,z,.091,.104,h+.11)
        if i:f.b(SHADE,x+sign*w*.385,-.289,lo-.225,.196,.246,.198)
    for offset,mat,d,h0 in [(-.05,SHADE,.304,.135),(.05,LIGHT,.39,.084)]:
        f.b(mat,x,-d,lo-.129+offset,w+.708,.255,h0)
    for j in range(3):
        f.b((SHADE,STONE,LIGHT)[j],x,-(.233+.047*j),hi+.05+j*.083,w+.287+.141*j,.126+.092*j,.09)
    if not i and w>1.36:
        for s in (-1,1):
            for m in range(6):
                f.b(STONE,x+s*(w*.5+.303),-.317,lo+h*(m+.5)/6,.444,.324,h/6-.049)
        for j in range(-2,3):
            def corner(side,u):
                return x+(j+side)*u,-.531,hi+.026+(.504+.174*(j==0))*(u>.41)
            f.q(LIGHT if j==0 else STONE,corner(-.453,.39),corner(.453,.39),corner(.453,.565),corner(-.453,.565))
    if i>0 and i<3 and w>1.36:
        f.q(LIGHT,(x-.141,-.515,hi-.09),(x+.141,-.515,hi-.09),(x+.279,-.515,hi+.565),(x-.279,-.515,hi+.565))
    if i==2 and abs(abs(x)-7.6)<.4:
        for j in range(15):
            def p(t,r):return x+1.49*r*cos(t),-.579,hi+.367+.817*r*sin(t)
            a,b=j*pi/15,(j+1)*pi/15
            for r,m in [(.83,SHADE),(.95,LIGHT)]:
                f.q(m,p(a,r),p(a,r+.12),p(b,r+.12),p(b,r))

def column(f,x):
    # Narrow fillets between the flutes. Taper the shafts toward the cap.
    for z,r,h,m in [(6.59,.515,.18,ASH),(6.77,.456,.17,STONE),(6.94,.486,.095,LIGHT),
                    (10.63,.391,.136,STONE),(10.76,.444,.135,LIGHT),(10.89,.513,.145,SHADE)]:
        f.cylinder(m,x,-.817,z,r,r*.975,h,24)
    for z,w,h in [(6.31,1.07,.575),(11.095,1.128,.18),(11.263,1.211,.165)]:
        f.b(STONE,x,-.819,z,w,w,h)
    for j in range(20):
        for k in range(5):
            def p(u,z,r):
                a=(j+u/5)*tau/20
                R=r-(.039*sin(pi*u/5) if u<4 else 0)
                return x+R*cos(a),-.817+R*sin(a),z
            f.q(LIGHT if k==4 else SHADE if k==1 else STONE,p(k,7.01,.416),p(k+1,7.01,.416),
                p(k+1,10.67,.346),p(k,10.67,.346))

def portal(f):
    for s in (-1,1):
        column(f,s*2.54)
        for j in range(3):
            f.b((SHADE,LIGHT,STONE)[j],s*(1.62+.119*j),-.257-.086*j,7.6,.144,.264+.089*j,3.21)
        f.b(STONE,s*1.73,-.362,10.61,.32,.371,1.227)
        f.b(SHADE,s*1.73,-.39,10.09,.469,.466,.211)
        # Paired bronze standards and globe shades flank the door.
        x=s*2.918
        f.cylinder(VERDIGRIS,x,-1.42,6.05,.091,.063,2.76)
        for z,r,h in [(6.027,.231,.248),(6.275,.169,.311),(8.611,.138,.111),(8.72,.217,.102)]:
            f.cylinder(VERDIGRIS,x,-1.42,z,r,r*.88,h)
        f.sphere(PEARL,x,-1.42,9.03,.253,n=18)
        f.cylinder(VERDIGRIS,x,-1.42,8.777,.195,.156,.047,16)
    f.b(STONE,0,-.296,9.61,3.854,.415,.743)
    f.b(SHADE,0,-.511,9.59,3.11,.036,.485)
    f.panel(STONE,0,-.543,9.59,3.04,.419)
    _text(f,'MATHEMATICS',0,-.552,9.494,2.67,.211,DARK,8)
    for z,d,h,w,m in [(9.162,.594,.111,3.906,LIGHT),(9.97,.606,.159,4.12,STONE),
                      (10.092,.711,.102,4.312,LIGHT),(11.365,1.352,.197,6.77,SHADE),
                      (11.71,1.332,.529,6.73,STONE),(12.041,1.445,.147,7.037,SHADE),
                      (12.224,1.576,.216,7.22,LIGHT)]:
        f.b(m,0,-d/2,z,w,d,h)
    for x in range(-16,17):
        f.b(LIGHT,x*.2,-1.401,12.01,.116,.181,.185)
    f.panel(DARK,0,-.244,10.718,3.05,1.17)
    for j in range(8):
        x=(j-3.5)*.368
        f.b(BRONZE,x-.184,-.288,10.7,.033,.053,1.126)
        for k in range(3):
            z=10.339+.37*k
            for s in (-1,1):f.stroke(BRONZE,x-.18,z-.18*s,x+.18,z+.18*s,-.319,.025)
            f.sphere(SHADE,x,-.323,z,.041,n=5)
    for s in (-1,1):
        f.b(STONE,s*2.57,-1.276,12.711,.686,.557,.835)
        f.b(LIGHT,s*2.57,-1.276,13.144,.762,.651,.133)
        f.b(STONE,s*2.56,-.742,13.098,.289,1.08,.152)
    for j in range(-5,6):
        for z,h,r1,r2 in [(12.333,.101,.128,.129),(12.434,.179,.059,.14),(12.613,.226,.14,.058),(12.839,.183,.052,.108)]:
            f.cylinder(STONE,j*.397,-1.314,z,r1,r2,h,9)
    f.b(LIGHT,0,-1.31,13.057,4.571,.384,.178)

def build(f):
    # Eleven axes. Two outer bays and a three-part group either side of the entrance.
    for i,(lo,hi) in enumerate([(7.685,10.94),(12.755,16.304),(18.09,21.552),(24.28,27.04)]):
        for j,(u,w) in enumerate([(4.856,1.075),(7.62,1.594),(10.383,1.075),(15.421,1.754),(19.789,1.754)]):
            for s in (-1,1):sash(f,s*u,w,lo,hi,i,j+s)
        if i:sash(f,0,2.11,lo+.46*(i==1),hi,i,1)
    for s in (-1,1):
        for u,w in [(3.464,.918),(12.284,1.168),(22.19,1.034)]:
            for j in range(27):
                f.b(STONE,s*u,-.276,6.05+(j+.5)*.627,w,.252,.597)
            f.b(STONE,s*u,-.233,25.422,w*.802,.181,3.779)
        for x in (4.84,7.61,10.38,15.42,19.79):
            f.b(ASH,s*x,-.216,6.479,1.647,.245,.724)
            f.panel(DARK,s*x,-.354,6.447,1.503,.522)
            for j in range(-5,6):f.panel(BRONZE,s*x+j*.131,-.367,6.447,.023,.531)
        for j in range(12):
            f.b(SHADE,s*(1.96+(j+.5)*1.731),-.196,6.449,1.719,.193,.85)
        # Fit a round stone opening inside the rectangular cutting primitive.
        for j in range(32):
            def p(t,r,d):return (s*7.62+r*cos(t),-d,25.66+r*sin(t))
            def corner(t):
                w=max(abs(cos(t)),abs(sin(t)))
                return s*7.62+1.089*cos(t)/w,-.278,25.66+1.533*sin(t)/w
            a,b=j*tau/32,(j+1)*tau/32
            f.q('BrickRed',p(a,.791,.278),corner(a),corner(b),p(b,.791,.278))
            for ri,ro,y0,y1,mat in [(.809,.929,.292,.31,SHADE),(.731,.815,.39,.31,LIGHT),(.707,.731,.35,.39,STONE),(.707,.707,.171,.35,DARK)]:
                f.q(mat,p(a,ri,y0),p(a,ro,y1),p(b,ro,y1),p(b,ri,y0))
    for z,h,d,m in [(6.998,.315,.39,ASH),(7.28,.237,.442,STONE),(7.526,.251,.596,LIGHT),
                    (23.034,.133,.405,SHADE),(23.317,.446,.454,STONE),(23.612,.154,.621,LIGHT),
                    (27.499,.162,.39,STONE)]:
        if z<9:
            for s in (-1,1):f.b(m,12.35*s,-.5*d,z,20.881,d,h)
        else:f.b(m,0,-.5*d,z,45.587,d,h)
    portal(f)

def refine(scene):
    b=next(b for b in scene['buildings'] if b['name']=='Mathematics')
    e=front(b,Polygon(b['polygon']))
    assert e.s>.99 and abs(e.w-45.50)<.08
    f=Frame(e.x,e.y,0,e.a)
    keep=[]
    for m in scene['meshes']:
        if m['name']==NAME and not m['collision']:
            remove(m,lambda x,y,z:((x-e.x)*e.s-(y-e.y)*e.c>.122)&(abs(y-e.y)<22.61)&(z<27.359)&(z>5.877))
            if not m['indices']:continue
        keep.append(m)
    with _capture() as parts:
        group(NAME)
        build(f)
    assert all(not m['collision'] and m['material'] in scene['materials'] for m in parts.values())
    scene['meshes']=keep+list(parts.values())
    return scene
