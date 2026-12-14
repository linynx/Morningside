"""Amsterdam Avenue approach and St John the Divine.

Build after applying cat_grade34.grade to the terrain packet. Reuse the V32
carving study. See output/cathedral34/README.md for profile and sources.
"""
from itertools import pairwise
from math import atan2, cos, hypot, sin, pi
from random import Random
import numpy as np

from geom import group, cone, quad, rod, box
from cathedral32 import (GOTHIC, WEST, GREY, RIM, IVORY, CAP, FACET, OX, ASH,
                         IRON, BRASS, TRIM, COPPER, west, towers, nave, dome,
                         apse, grounds, _capture, GLASS, PANE, STONE, INK, EAVE,
                         BLUE, BRONZE, TARNISH, GOLD, DEEP, DARK, WASH, RED,
                         GILT, WINE)

# Campus metre coordinates. Flight endpoints are the first and last
# risers, not the end of a ceremonial landing. The first flight disappears
# into the rolling sidewalk, so fewer nosings are exposed at the north end.
CENTER=-329.08
SOUTH,NORTH=-355.662,-301.141
RUNS=((148.41,153.35,15,-4.082,-1.867),
      (154.85,156.95,7,-1.867,-.832),
      (160.63,162.48,6,-.813,.067))
SKEW=.004
LANDINGS=((153.35,154.85,-1.867,-1.867),(156.95,160.63,-.832,-.813),
          (162.48,165.86,.067,.097))
MORTAR='Close granite mortar'
WORN='Close edge granite'
JOINT='Close beds'
RAIL='Close patinated Metal'


def edges():
    for (a,b,n,z0,z1),(l,r,h,k) in zip(RUNS,LANDINGS):
        for i in range(n):
            x=round(a+(b-a)*i/(n-1),3)
            y=round(a+(b-a)*(i+1)/(n-1),3) if i+1<n else r
            low=round(z0+(z1-z0)*i/n,3)
            high=round(z0+(z1-z0)*(i+1)/n,3)
            yield x,y,low,high,k if i+1==n else high


def foot(y):
    return float(np.interp(y,[-356,-352,-346,-342,-336,-329,-322,-315,-302],
                          [-4.019,-3.897,-3.737,-3.646,-3.481,-3.335,-3.216,-3.17,-3.129]))


def point(x,y,z):
    return (x+SKEW*(y-CENTER),y,z)


def apron():
    from park_height29 import ground
    # Slabs have one common walking surface, clipped naturally by the
    # staircase. Match the triangulated sidewalk where the work starts.
    stations=sorted(set([SOUTH,NORTH,*range(-355,-301)]))
    for l,r in pairwise(stations):
        def row(y):
            return [(146.,y,ground(146.,y)+.006),
                    (148.,y,foot(y)-.014),(150.85,y,foot(y)+.026)]
        for (a,b),(u,v) in zip(pairwise(row(l)),pairwise(row(r))):
            quad('Sidewalk',a,b,v,u,True)
        if l%2==0:
            for (x,y,z),(u,v,w) in pairwise(row(l)):
                quad(MORTAR,(x,y-.005,z+.004),(u,v-.005,w+.004),
                     (u,v+.005,w+.004),(x,y+.005,z+.004))


def courses():
    rng=Random(342)
    p=point
    for a,b,lo,z,h in edges():
        # Single continuous collision strip. Both endpoints are shared
        # to millimetre precision at either extreme of the 54.5 m width.
        quad(MORTAR,p(a,SOUTH,z),p(b,SOUTH,h),p(b,NORTH,h),p(a,NORTH,z),True)
        quad(MORTAR,p(a,NORTH,z),p(a,NORTH,lo),p(a,SOUTH,lo),p(a,SOUTH,z),True)
        for y in (NORTH,SOUTH):
            pts=(p(a,y,z),p(b,y,h),p(b,y,-4.23),p(a,y,-4.23))
            quad(GREY,*(pts if y==NORTH else pts[::-1]),True)
        # Split the long horizontal stones at irregular full-depth joints.
        # On the landings the bands follow the small drainage pitch.
        cols=max(1,round((b-a)/.69))
        for j in range(cols):
            x=a+(b-a)*j/cols+.003
            u=a+(b-a)*(j+1)/cols-.003
            left=z+.005+(x-a)*(h-z)/(b-a)
            right=z+.005+(u-a)*(h-z)/(b-a)
            y=SOUTH
            while y<NORTH-.002:
                v=min(y+rng.uniform(1.39,2.55),NORTH)
                if v+.49>NORTH: v=NORTH
                m=rng.choice((GREY,FACET,GREY,GREY,'Columbia_Granite',CAP))
                l,r=y+.004,v-.004
                q=a+.024 if j==0 else x
                quad(m,p(q,l,left),p(u,l,right),p(u,r,right),p(q,r,left))
                if not j:
                    # The exposed edge catches a narrow strip of sunlight.
                    # Its underside returns to the recessed, darker riser.
                    t=-.008
                    strip=[(a+.024,z+.005),(a-.005,z+.003),(a-.013,z-.007),
                           (a-.013,z-.036),(a-.006,z-.042),(a-.003,lo+.01)]
                    for i,((cx,cz),(dx,dz)) in enumerate(pairwise(strip)):
                        mat=(WORN,CAP,m,JOINT,GREY)[i]
                        quad(mat,p(cx,r,cz),p(dx,r,dz),p(dx,l,dz),p(cx,l,cz))
                y=v


def rails():
    for y in (SOUTH+.264,CENTER-20.887,CENTER-7.514,CENTER+7.514,CENTER+21.147,NORTH-.264):
        side=y in (SOUTH+.264,NORTH-.264)
        inner=abs(y-CENTER)<10
        pts=[]
        for run,landing in zip(RUNS,LANDINGS):
            a,b,n,u,v=run
            if inner and a>160:
                pts.append((159.67,-.817))
                break
            start=1
            if a<150:
                start=max(1,min(n-1,round((foot(y)-u)*n/(v-u))+1))
            count=max(1,round((n-start)*.355/1.35))
            for i in range(count+1):
                k=round(start+(n-start)*i/count)
                x=round(a+(b-a)*(k-1)/(n-1),3)
                z=round(u+(v-u)*k/n,3)
                pts.append((x+.055,z))
            if v<0:
                pts.append((landing[1]-.086,landing[3]))
        if side:
            for (a,v),(b,w) in pairwise(pts):
                for sign in (-1,1):
                    k=y+sign*.26
                    p=(point(a,k,v+.252),point(b,k,w+.252),point(b,k,-4.237),point(a,k,-4.237))
                    quad(GREY,*(p if sign>0 else p[::-1]),True)
                quad(CAP,point(a,y-.26,v+.252),point(b,y-.26,w+.252),
                     point(b,y+.26,w+.252),point(a,y+.26,v+.252),True)
        # Curved returns, small flanges and patinated metal uprights.
        for j,(a,z) in enumerate(pts):
            if j and pts[j-1][0]>a-.28:continue
            x,_,_=point(a,y,z)
            cone(RAIL,x,y,z-.089,.029,.027,1.007,9,True)
            cone(TRIM,x,y,z+.006,.083,.063,.037,10)
            cone(RAIL,x,y,z+.035,.059,.038,.064,10)
            cone(OX,x,y,z+.868,.038,.036,.041,9)
        for (a,v),(b,w) in pairwise(pts):
            for h,r in ((.505,.016),(.919,.031)):
                rod(RAIL,point(a,y,v+h),point(b,y,w+h),r,9,True)
        for j,sign in ((0,-1),(-1,1)):
            a,z=pts[j]
            p=point(a,y,z+.919)
            for s in range(9):
                q=.125*pi*s
                t=point(a+sign*(.184+.109*sin(q)),y,z+.81+.109*cos(q))
                rod(RAIL,p,t,.031,8,True)
                p=t
            rod(RAIL,p,point(a,y,z+.701),.031,8,True)


def stairs():
    group(GOTHIC+'Amsterdam steps')
    apron()
    courses()
    rails()


def footings():
    # The top flight now ends nearer the doors. Continue the flared jamb
    # blocks down through the steps, avoiding unsupported decorative bases.
    group(GOTHIC+'West front')
    f=WEST
    for x,r,d in ((0,6.306,3.504),(-21.443,5.681,3.28),(21.443,5.681,3.28),
                  (-11.277,2.637,2.681),(11.277,2.637,2.681)):
        inner=r*(.706 if abs(x)>15 else .684)
        L=hypot(d,r-inner)
        for s in (-1,1):
            u=x+s*(inner+.5*(r-inner)-.081)
            g=f.wall(u,-.291-d*.5,0,-s*atan2(d,r-inner))
            g.b(GREY,0,.028,-.39,L+.009,.576,.96,True)
            g.b(CAP,0,.024,.042,L+.019,.619,.097)
        f.b(GREY,x,-.293,.021,inner*2,.631,.143,True)

def cheeks():
    # Slim sloping cheeks where the four main piers meet the second
    # stair run. LiDAR picks up four low noses at campus x≈156 m.
    group(GOTHIC+'Step nosings')
    for cy in (-343.728,-336.58,-321.561,-313.552):
        xz=[(154.79,-1.61),(156.041,-.901),(156.489,-.858),(157.7,-.477),
            (159.671,-.462),(160.88,-.293)]
        for i,((x,z),(u,v)) in enumerate(pairwise(xz)):
            w=.536
            for s in (-1,1):
                y=cy+w*s
                a=(x,y,z);b=(u,y,v)
                c=(u,y,v-.622);d=(x,y,z-.622)
                quad(RIM,*((a,b,c,d) if s>0 else (a,d,c,b)),True)
                # A stained drip line just below the cap.
                y=cy+(w+.004)*s
                poly=((x,y,z-.098),(u,y,v-.098),(u,y,v-.131),(x,y,z-.131))
                quad(ASH,*(poly if s>0 else poly[::-1]))
            for k in range(2):
                a=.5*k+.002;b=.5*(k+1)-.002
                def pt(t,s):return x+t*(u-x),cy+w*s,z+t*(v-z)
                quad(CAP if (k+i)%2 else IVORY,pt(a,-1),pt(b,-1),pt(b,1),pt(a,1),True)
        for i in (0,-1):
            a,h=xz[i]
            box(RIM,a,cy,h-.251,.061,w*2,.511,collision=True)


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in [
        (MORTAR,"615e59"),(WORN,"c3beb4"),(JOINT,"514c45"),(RAIL,"47716d"),(IVORY,'d8cdbc'),(ASH,'897f78'),(WASH,'625953'),(DEEP,'433d3b'),(DARK,'283139'),
        (WINE,'291e1c'),(GOLD,'8d664b'),(OX,'55554a'),(RED,'955b4a'),(BLUE,'4d6976'),(GILT,'af895d'),
        (PANE,'2e3941'),(INK,'242428'),(COPPER,'514b4b'),(BRONZE,'3b2d28'),('Amber Bronze','6e5547'),('Close teak','533c30'),
        (IRON,'303332'),(BRASS,'574437'),(EAVE,'595f62'),(TARNISH,'635f5b'),
        ('Transept zinc','85898b'),('Transept glass','42505b'),
        *zip(GLASS,('354352','38414a','45505c','553439','7c6549'))]})
    with _capture() as parts:
        west()
        footings()
        towers()
        nave()
        dome()
        apse()
        stairs()
        cheeks()
        grounds()
    # Sphere pole wedges and bevels can collapse under millimetre packing.
    # Remove those triangles before passing the mesh to the web normal pass.
    for m in parts.values():
        v=np.asarray(m['vertices']).reshape(-1,3)
        t=np.asarray(m['indices']).reshape(-1,3)
        a,b,c=v[t].transpose(1,0,2)
        good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9
        if not good.all():
            idx,inv=np.unique(t[good].ravel(),return_inverse=True)
            m.update(vertices=v[idx].ravel().tolist(),indices=inv.ravel().tolist())
        scene['meshes'].append(m)
    return scene
