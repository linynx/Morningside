"""Enclave at the Cathedral. West 113th Street, NYC DoITT 1283940, 1283939.

The roof traces step away from the cathedral on both sides of its north
transept. The two street fronts fold in vertical section, independent of
the four stepped end faces. See output/enclave29 for the 2017 profiles and
the architectural and entrance references used to interpret these forms.
"""
from itertools import pairwise
from math import cos,sin,pi,tau,atan2,hypot
from random import Random

import numpy as np
from geom import group, box, quad, tri, poly, rod, cone, ball
from landmarks import Frame
from stonework import _capture, _weld
from field import sprigs
from park_height29 import ground

# Millimetre survey positions. Close the roofs on the north with the
# inboard glazing plane. The rib noses extend to the planimetric trace.
WEST=[(165.211,-262.007),(165.189,-271.366),(168.323,-271.373),
      (168.311,-276.604),(171.955,-276.613),(171.943,-281.437),
      (240.110,-281.602),(243.550,-281.610),(243.556,-278.854),
      (250.131,-278.870),(250.147,-272.127),(257.311,-272.144),
      (257.336,-262.229)]
EAST=[(278.534,-262.280),(278.510,-272.195),(285.825,-272.213),
      (285.809,-278.956),(292.312,-278.971),(292.305,-281.728),
      (309.484,-281.769),(309.530,-262.355)]
# Dominant returns along the fin line; the Amsterdam-end bays are wider.
RIBS=[(165.47,168.63,172.03,175.73,179.55,183.54,186.99,190.31,
       193.75,197.07,200.32,203.72,207.14,210.52,213.88,217.26,
       220.59,223.89,227.17,230.54,233.98,237.31,240.67,244.0,
       247.27,250.59,253.90,257.065),
      (278.84,282.15,285.61,289.06,292.40,295.82,299.07,302.54,305.85,309.23)]

CAST='Enclave chalk'
RETURN='Enclave flank'
SILVER='Enclave aluminum Metal'
CARBON='Enclave charcoal Steel'
SHALE='Enclave chamfer'
SHADOW='Enclave seal'
GLAZE=['Enclave Glass '+str(i) for i in range(5)]
PALETTE={CAST:'c8c5ba',RETURN:'a6a59f',SHALE:'9a9893',SILVER:'727373',CARBON:'343739',
         SHADOW:'222627',**dict(zip(GLAZE,['465b64','4e626b','536970','647982','566568']))}
# The 113th Street probes provide a street-specific reflection for dark glass.
LOBBY=['Enclave smoked Glass '+str(j) for j in range(5)]
PALETTE.update(dict(zip(LOBBY,['313d3f','384744','424e4e','494f4d','4c514c'])))
ADDRESS=248.806
MID=267.9
STAIR=257.52,278.28


def _wall(x):
    return -262.007-(x-165.211)*.00241


def _inset(z,east):
    """Larger recesses at the crown and a widened garden at the foot."""
    return float(np.interp(z,(-6,-2,4.37,28.3,31.3,34.3,37.3,40.3,43.1),
                           (2.57,2.21,1.43,1.43,1.48,1.99,2.73,3.43,4.04)
                           if not east else
                           (2.75,2.21,1.48,1.48,1.96,2.62,3.36,4.04,4.65)))


def _ribs(which):
    xs=RIBS[which]
    levels=[-5.99,-1.54,1.3,*[4.3+3*j for j in range(13)],43.07]
    for k,x in enumerate(xs):
        def section(j):
            z=levels[j]
            depth=_inset(z,which)
            taper=float(np.interp(z,(-6,-1.54,4.3,28.3,31.3,34.3,37.3,40.3,43.1),
                                  (2.12,1.61,.12,.12,.21,.87,1.57,2.29,2.93)))
            reach=.179*(.5+.5*sin(k*.47))
            h=(j+1)%2
            # The flared concrete base, paired chamfer planes and the upper
            # free-standing fins all share the surveyed horizontal spacing.
            a=float(np.interp(z,(-6,1.3,7.3,34.3,43.1),(.429,.429,.353,.345,.288)))
            skew=.064 if h else -.064
            y=_wall(x)
            fore=y-taper-reach+.117*h
            gap=float(np.interp(z,(31.3,34.3,37.3,40.3,43.1),(-.081,-.055,.193,.39,.48)))
            aft=y-depth+gap
            left=x-a+skew;right=x+a+skew
            return [(left,aft,z),(right,aft,z),
                    (right,fore-.306*h-.065,z),(x+skew*2.217,fore,z),
                    (left,fore-.306*(1-h)-.065,z)]
        for j in range(len(levels)-1):
            low,high=section(j),section(j+1)
            for i,m in enumerate((RETURN,RETURN,CAST,CAST,RETURN)):
                n=(i+1)%5
                quad(m,low[i],low[n],high[n],high[i],j<=1)
            # Fine cast lift line and a shadow under the drip edge.
            if j>0:
                for i in (1,2,3,4):
                    n=(i+1)%5
                    def edge(t):
                        u,v=low[t],high[t]
                        return (u[0]+(v[0]-u[0])*.006+(-.005 if i==4 else .005 if i==1 else 0),
                                u[1]+(v[1]-u[1])*.006+(.005 if i in (2,3) else 0),u[2]+.019)
                    def foot(t):
                        u=low[t]
                        return (u[0]+(-.005 if i==4 else .005 if i==1 else 0),u[1]+(.005 if i in (2,3) else 0),u[2])
                    quad(SHALE,foot(i),foot(n),edge(n),edge(i))
            if j==len(levels)-2:
                for i in range(1,4):tri(CAST,high[0],high[i],high[i+1])


def _north(which,levels):
    xs=RIBS[which]
    rng=Random(113+which)
    for k,(a,b) in enumerate(pairwise(xs)):
        for j,(lo,hi) in enumerate(pairwise(levels)):
            def at(u,z,t=0.):
                depth=np.interp(z,[lo,hi],[_inset(lo,which),_inset(hi,which)])
                return (u,_wall(u)-depth+t,z)
            def sheet(m,l,r,z,h,d):
                quad(m,at(r,z,d),at(l,z,d),at(l,h,d),at(r,h,d))
            if not which and k in (23,24,25) and -1.54<=lo<4.29:continue
            m=rng.choice(GLAZE if hi>4.3 else LOBBY)
            if hi<=-1.54 and not which:m='Granite'
            sheet(m,a,b,lo,hi,.021)
            # Projecting, dark bronze spandrel with a bevelled soffit.
            # Leave a visible gap between the curtain and the rib at its tip.
            lip=.282 if hi<31.3 else .115
            sheet(CARBON,a,b,hi-.313,hi-.028,lip)
            sheet(SILVER,a,b,hi-.039,hi-.011,lip+.011)
            sheet(SHADOW,a,b,hi-.018,hi,.068)
            quad(SHADOW,at(b,hi-.011,lip+.011),at(a,hi-.011,lip+.011),at(a,hi,.021),at(b,hi,.021))
            quad(RETURN,at(a,hi-.314,lip),at(b,hi-.314,lip),at(b,hi-.43,.105),at(a,hi-.43,.105))
            quad(SHADOW,at(a,hi-.43,.105),at(b,hi-.43,.105),at(b,hi-.43,.018),at(a,hi-.43,.018))
            # Vertical jambs inset behind the fins and a small operable sash.
            for l,r in ((a,a+.096),(b-.096,b)):
                sheet(SHADOW,l,r,lo,hi-.316,.075)
            u=a+.666*(b-a)
            sheet(CARBON,u-.035,u+.035,lo,hi-.316,.077)
            for x in (u-.034,u+.034):
                quad(SHADOW,at(x,lo,.012),at(x,lo,.077),at(x,hi-.318,.077),at(x,hi-.318,.012))
            sheet(CARBON,u,b,lo+.585,lo+.658,.079)
            sheet(SILVER,u,b,lo+.637,lo+.65,.087)
            sheet(SHADOW,a,b,lo,lo+.073,.055)
    _ribs(which)



def _terminal(which,index,f,length,levels):
    """Photographs at both street ends show two very different faces.
    The western flank is almost all striated precast with the corner cut
    back. Morningside Drive has a single deep centre pier, not four bays.
    Each end follows the taper of the floor beyond, including the crown.
    """
    west=not which and index in range(5)
    east=which and index==6
    if not (west or east):return False
    rng=Random(668+index)
    a,b=-length/2,length/2
    def cast(left,right,lo,hi,seed):
        if right-left<.28:return
        f.panel('Granite',(left+right)/2,-.039,(lo+hi)/2,right-left,hi-lo)
        n=max(1,round((right-left)/.122));w=(right-left)/n
        for j in range(n):
            u=left+j*w
            d=-rng.uniform(.05,.078);r=rng.uniform(.056,.088)
            # An uneven crest catches raking light on the cast panels.
            m=RETURN if (seed+j)%3 else SHALE
            f.q(m,(u,-.04,lo),(u+w*.36,d,lo),(u+w*r*5,d,hi),(u,-.04,hi))
            f.q(CAST,(u+w*.36,d,lo),(u+w,-.04,lo),(u+w,-.04,hi),(u+w*r*5,d,hi))
    def frame(left,right,lo,hi,divs,k):
        width=(right-left)/divs
        for i in range(divs):
            u=left+width*i
            m=rng.choice(GLAZE if hi>1.3 else LOBBY)
            f.panel(m,u+width*.5,-.027,(hi+lo)/2,width,hi-lo)
            f.b(CARBON,u,-.077,(hi+lo)/2,.047,.098,hi-lo)
            if (i+k*3)%5==1:
                f.b(CARBON,u+width*.5,-.079,lo+.563,width,.092,.057)
        f.b(CARBON,right,-.077,(hi+lo)/2,.053,.094,hi-lo)
        f.b(SHADOW,(left+right)/2,-.071,hi-.051,right-left,.121,.106)
        f.b(SILVER,(left+right)/2,-.076,lo+.035,right-left,.123,.074)
    for j,(lo,hi) in enumerate(pairwise(levels)):
        if hi<=-4.5 or west and hi<=-1.54:
            f.panel(RETURN,0,-.039,(lo+hi)*.5,length,hi-lo)
            continue
        setback=_inset((hi+lo)/2,which)
        left=a+(setback if west and index==0 else 0)
        right=b-(setback if east else 0)
        rear=hi-.482
        if west:
            split=.78
            if index==0:
                frame(left+.069,split,lo,rear,4,j)
                cast(split+.059,right-.103,lo,rear,j)
                f.b(CAST,split,-.094,(rear+lo)*.5,.145,.202,rear-lo)
            else:
                cast(left+.115,right-.115,lo,rear,j)
            f.b(CAST,right-.075,-.102,(hi+lo)*.5,.152,.217,hi-lo)
            f.b(CAST,(left+right)/2,-.142,hi-.242,right-left,.276,.484)
        else:
            # The exposed lower level at the east is about 3.5 m tall,
            # with the start of the north taper at the corner.
            if lo== -4.5:rear=-.995
            if lo== -1.54:lo=-.496
            shift=-.681
            frame(left+.199,shift-.177,lo,rear,8,j)
            frame(shift+.177,right-.194,lo,rear,7 if hi<34 else 6,j)
            for x,width in ((left+.178,.364),(shift,.425),(right-.178,.364)):
                f.b(CAST,x,-.144,(rear+lo)*.5,width,.302,rear-lo)
                f.b(RETURN,x,-.295,rear-.01,width,.017,.018)
            f.b(CAST,(left+right)/2,-.139,rear+.242,right-left,.312,.484)
            f.b(RETURN,(left+right)/2,-.166,rear-.018,right-left,.27,.035)
        if index==0 or east:
            front=right if east else left
            for end,d0,d1,t in ((lo,_inset(lo,which),setback,-1),(hi,setback,_inset(hi,which),1)):
                # Thin diagonal reveal at the junction with the angled fin.
                base=(a+d0,a+d1) if west else (b-d0,b-d1)
                f.t(CAST,(base[0],-.138,end),(base[1],-.138,end),(front,-.138,end-t*(hi-lo)*.5))
    return True


def _endfaces(plan,which,levels):
    """Differentiate roughened, nearly blank western returns from the
    slender square grid along Morningside Drive and the two stair sides."""
    rng=Random(404+which)
    for index,((x,y),(u,v)) in enumerate(pairwise(plan)):
        length=hypot(u-x,v-y)
        f=Frame((x+u)*.5,(y+v)*.5,0,atan2(v-y,u-x))
        if _terminal(which,index,f,length,levels):continue
        west=not which and index<5
        terminal=(which and index==6) or west
        n=max(1,round(length/(4.85 if terminal else 3.6)))
        def panel(m,l,r,a,b,d):
            f.q(m,(l,d,a),(r,d,a),(r,d,b),(l,d,b))
        for j,(lo,hi) in enumerate(pairwise(levels)):
            cut=0.
            if index==0 or index==len(plan)-2:
                cut=_inset(hi,which)
            left=-length*.5+(cut if index==0 else 0.)
            right=length*.5-(cut if index!=0 else 0.)
            if right-left<.1:continue
            opaque=west and index!=0
            if which and index in (1,3,4):opaque=True
            if not which and index in (6,7,8):opaque=True
            if j==0 and not which:opaque=True
            if west and index==0:
                # Fluted back half and solid jamb on Amsterdam.
                panel('Granite',.06,right,lo,hi,-.015)
                right=.06
            if opaque:
                panel('Granite',left,right,lo,hi,-.024)
                count=round((right-left)/.181)
                for i in range(count):
                    a=left+i*.181
                    panel(RETURN,a,a+.024,lo,hi,-.032)
            else:
                bays=1 if west else n
                w=(right-left)/bays
                for i in range(bays):
                    a=left+i*w;b=a+w
                    panel(rng.choice(GLAZE if hi>4.3 else LOBBY),a,b,lo,hi,-.034)
                    for div in (1,2):
                        h=a+div*w/3
                        panel(CARBON,h-.027,h+.027,lo,hi,-.087)
                    panel(CARBON,a,b,lo+.16,lo+.235,-.054)
            # Irregular floor edges, cast horizontal beams, and vertical piers.
            if not west or index==0:
                shift=(1 if index==0 else -1)*cut/2
                f.b(CAST,shift,-.073,hi-.212,length-cut,.214,.424)
            else:panel(CAST,-length/2,length/2,hi-.136,hi,-.058)
        # Keep the topmost ribs discontinuous over the glass corners.
        for i in range(n+1):
            if index==0 and i==0 or index==len(plan)-2 and i==n:continue
            w=.286 if not terminal else .358
            if west and index==0 and i==1:continue
            f.b(CAST,-length/2+i*length/n,-.097,17.04,w,.235,46.52)


def _mass(which):
    outline=WEST if not which else EAST
    group('Enclave • '+('Amsterdam' if not which else 'Morningside'))
    # 15 levels across the sloping site. A lower glazed storey emerges
    # toward the park. Most of the highest east level is behind a screen.
    levels=[-9.8,-4.5,-1.54,1.3,*[4.3+3*j for j in range(13)]]
    def ring(z):
        a,b=outline[0],outline[-1]
        return [(a[0],a[1]-_inset(z,which)),*outline[1:-1],
                (b[0],b[1]-_inset(z,which))]
    # A sealed extrusion behind the curtain wall, also the collision shell.
    for lo,hi in pairwise(levels):
        low,high=ring(lo),ring(hi)
        for i in range(len(low)):
            j=(i+1)%len(low)
            if not which and i==len(low)-1 and -1.54<=lo<4.29:
                # Cut the double-height entrance straight out of the collision
                # envelope. The glazed screens and drum seal the aperture.
                for x0,x1 in ((low[i][0],253.90),(244.,low[j][0])):
                    def corner(x,z):return x,_wall(x)-_inset(z,which),z
                    quad(SHADOW,corner(x0,lo),corner(x1,lo),corner(x1,hi),corner(x0,hi),True)
            else:
                quad(SHADOW,(*low[i],lo),(*low[j],lo),(*high[j],hi),(*high[i],hi),True)
    poly('Roof',ring(40.30),40.253,.055,True)
    _north(which,levels)
    _endfaces(outline,which,levels)
    # Tall screens as read in the 2017 cloud, with no fabricated public roof.
    for i,((x,y),(a,b)) in enumerate(pairwise(ring(43.05))):
        w=hypot(a-x,b-y)
        f=Frame((a+x)/2,(b+y)/2,0,atan2(b-y,a-x))
        f.b(CAST,0,0,41.672,w,.256,2.763)
        f.b(RETURN,0,-.134,41.674,w-.288,.061,2.458)
        for j in range(10):
            f.b(SHALE,0,-.165,40.56+j*.24,w-.309,.034,.036)
    l,r=RIBS[which][0],RIBS[which][-1]
    x=(l+r)/2
    box(RETURN,x,-266.14,41.686,r-l-.38,.27,2.761)
    for i in range(12):box(CARBON,x,-265.999,40.39+i*.205,r-l-.443,.038,.042)
    for a,b,y,d in ([(185.26,193.54,-272.6,7.56),(200.4,216.6,-272.3,7.61),
                      (231.08,241.36,-273.12,8.45)] if not which else
                    [(287.05,304.96,-271.48,7.66)]):
        box(RETURN,(a+b)/2,y,41.68,b-a,d,2.78)
        box('Roof',(a+b)/2,y,43.07,b-a+.14,d+.13,.145)
        for x in np.arange(a+1.22,b-.81,2.32):
            box(SILVER,x,y,43.39,1.59,1.91,.57)
            cone(CARBON,x,y,43.65,.63,.63,.046,10)


# The 113th Street entrance is glazed over two storey heights. Its visible
# display depth is capped inside the existing building footprint. All of
# the panels remain collision boundaries even with transparent rendering.
LOBBY_GLASS='Enclave • Entry glass'
JAMB='Enclave • 400 West 113th'
NICKEL='Enclave satin Metal'
TEAK='Enclave lobby walnut'
LINEN='Enclave pale wall'
RUG='Enclave rust wool'
PALETTE.update({NICKEL:'b9b6ac',TEAK:'7c4e31',LINEN:'aca594',RUG:'a34f37',
                'Enclave suede':'7f4333','Enclave terrazzo':'39393b',
                'Enclave grain':'71442e','Enclave fringe':'e4b278',
                'Enclave leaf':'48613a','Enclave leaf tip':'698447'})


def _pane(f,p,q,r,s,wall=False):
    group(LOBBY_GLASS)
    f.q(LOBBY[3],p,q,r,s,wall)
    group(JAMB)


def _number(f):
    # Free-standing metal numerals on top of the narrow awning blade.
    # Oval zeros use an open through-hole and a chamfered arris.
    f.b(CARBON,0,-1.793,3.037,.669,.058,.029)
    for x in (-.214,0,.214):f.b(SHADOW,x,-1.793,3.08,.017,.019,.087)
    g=f.wall(-.227,-1.794,3.117)
    for x0,z0,x1,z1 in ((.036,-.004,.036,.227),(-.087,.061,.089,.061),(-.082,.063,.032,.222)):
        l=hypot(x1-x0,z1-z0)
        u,v=.0135*(z1-z0)/l,-.0135*(x1-x0)/l
        face=[(x0+u,z0+v),(x1+u,z1+v),(x1-u,z1-v),(x0-u,z0-v)]
        for y in (-.019,.019):
            g.q(CARBON,*[(a,y,b) for a,b in face])
        for (a,b),(c,d) in pairwise(face+[face[0]]):
            g.q(SILVER,(a,-.019,b),(c,-.019,d),(c,.019,d),(a,.019,b))
    for x in (.002,.226):
        for j in range(22):
            def arc(k,y,off):
                return x+(.089-off)*cos(k*tau/22),-1.793+y,3.229+(.116-off)*sin(k*tau/22)
            for y in (-.019,.019):
                f.q(CARBON,arc(j,y,0),arc(j+1,y,0),arc(j+1,y,.028),arc(j,y,.028))
            for t in (0,.028):
                f.q(SILVER,arc(j,-.019,t),arc(j+1,-.019,t),arc(j+1,.019,t),arc(j,.019,t))


def _vestibule(f):
    # Visible below the canopy, a drum with a three-leaf star, two curved
    # stationary sections, an overhead circular rail and solid threshold.
    center=.735
    for h,t,r,m in ((.046,.066,1.181,CARBON),(.112,.021,1.176,NICKEL),
                    (.134,.011,1.131,SHADOW),(.145,.014,1.102,CARBON),
                    (2.635,.018,1.132,SILVER),(2.654,.115,1.161,CARBON),
                    (2.769,.019,1.167,NICKEL),(2.789,.056,1.163,SHADOW)):
        f.cylinder(m,0,center,h,r,r,t,48,False)
    for i in range(-10,11):
        width=2*(1.087**2-(i*.095)**2)**.5
        f.b(SHADOW,0,center+i*.095,.161,width,.021,.01)
    for h,t,r in ((.164,2.461,.039),(.164,.09,.08),(2.526,.095,.076)):
        f.cylinder(NICKEL,0,center,h,r,r,t,12)
    for i in range(3):
        g=f.wall(0,center,0,tau*i/3-.474)
        _pane(g,(.038,0,.199),(1.07,0,.199),(1.07,0,2.609),(.038,0,2.609))
        g.b(SILVER,1.067,0,1.399,.036,.042,2.456)
        g.b(SHADOW,1.091,0,1.399,.015,.029,2.456)
        for h in (.202,2.598):
            g.b(CARBON,.551,0,h,1.049,.053,.067)
        for h in (.994,1.378):
            g.r(NICKEL,(.213,-.055,h),(.942,-.055,h),.017,8)
            for a in (.213,.942):g.r(NICKEL,(a,-.055,h),(a,.012,h),.013,8)
    for i in range(48):
        a,b=i*tau/48,(i+1)*tau/48
        def p(u,h,r=1.114):return r*cos(u),center+r*sin(u),h
        # The closed glass surface prevents crossing into the private vestibule.
        _pane(f,p(a,.169),p(b,.169),p(b,2.644),p(a,2.644),True)
        if abs(cos((a+b)/2))>.66:
            for h,w in ((.207,.077),(1.151,.026),(2.623,.032)):
                f.q(NICKEL,p(a,h-w/2,1.127),p(b,h-w/2,1.127),
                    p(b,h+w/2,1.127),p(a,h+w/2,1.127))
        if i in (0,6,18,24,30,42):
            f.r(NICKEL,p(a,.162),p(a,2.663),.024,8)
            if i in (30,42):
                f.r(NICKEL,p(a,.565,1.199),p(a,2.37,1.199),.017,8)
                for h in (.571,2.366):f.r(NICKEL,p(a,h),p(a,h,1.199),.014,7)
    for s in (-1,1):
        u=1.19*s
        f.b(CARBON,u,.369,1.478,.081,.108,2.759,True)
        f.b(SILVER,u,.311,1.479,.034,.014,2.764)
        g=f.wall(0,0,0)
        _pane(g,(u,.383,.09),(1.268*s,1.842,.09),(1.268*s,1.842,2.769),(u,.383,2.769),True)
        for h in (.141,2.737):
            f.r(CARBON,(u,.383,h),(1.268*s,1.842,h),.035,6)
        f.b(SHADOW,s*1.284,1.85,1.486,.071,.116,2.757)


def _display(f):
    # The brochure's walnut screen and tall metal lanterns set the palette.
    # A sealed shallow relief behind the street glass, not a navigable lobby.
    rng=Random(440)
    for s in (-1,1):
        f.b(LINEN,4.824*s,3.456,2.87,.12,3.102,5.77)
    f.b(LINEN,0,5.015,2.892,9.686,.154,5.794)
    f.b(LINEN,0,3.342,5.543,9.719,3.435,.125)
    f.b('Enclave terrazzo',0,1.97,.06,9.55,.36,.128)
    f.q('Enclave terrazzo',(-4.803,2.102,.126),(4.803,2.102,.126),
        (4.803,4.972,.671),(-4.803,4.972,.671))
    for i in range(19):
        x=-3.865+i*.267
        f.b(TEAK if rng.random()>.21 else 'Enclave grain',x,4.853,2.807,.266,.142,5.34)
        f.b('Enclave grain',x+.133,4.779,2.874,.009,.009,5.25)
    for k in range(4):
        for j in range(4):
            f.b(LINEN,1.462+.932*k,4.877,.786+1.32*j,.927,.179,1.31)
    # A narrow visible seating silhouette with contrasting panels.
    for i in range(4):
        x=-2.831+i*.798
        f.b('Enclave suede',x,3.967,.568,.781,.889,.474)
        f.b(RUG,x,3.933,.836,.799,.952,.155)
        for j in (-1,1):f.b('Enclave fringe',x+j*.292,3.452,.769,.014,.021,.186)
    for i,x in enumerate((-2.991,-1.846,1.855)):
        y=3.069+.351*i
        h=2.131+i*.261
        for dx in (-.226,.226):
            for dy in (-.226,.226):f.b(CARBON,x+dx,y+dy,h+.644,.019,.019,1.266)
            for z in (h,h+1.283):
                f.b(CARBON,x+dx,y,z,.024,.473,.027)
                f.b(CARBON,x,y+dx,z,.451,.027,.026)
        f.cylinder(CARBON,x,y,h+1.263,.01,.01,5.508-h-1.263,5)
        for dx,dy,dh in ((-.108,.057,.0),(.103,.076,.159),(.045,-.119,.298)):
            f.cylinder(SILVER,x+dx,y+dy,h+.476+dh,.022,.022,.799-dh,6)
            f.cylinder('Lamp',x+dx,y+dy,h+.089+dh,.037,.037,.387,7)
    for x in (3.543,-4.146):
        f.cylinder(CARBON,x,3.24,.165,.293,.371,.62,15)
        f.cylinder(SILVER,x,3.24,.761,.376,.371,.034,15)
        for i in range(40):
            a=rng.random()*tau
            l=rng.uniform(.41,.996);d=rng.uniform(.078,.35)
            points=[]
            for t in (0,.41,.83,1):
                r=d*(.76+t*t*.93)
                w=.031*(1-t*t)
                points.append([(x+r*cos(a)+s*w*sin(a),3.24+r*sin(a)-s*w*cos(a),.759+l*t) for s in (-1,1)])
            for u,v in pairwise(points):
                f.q('Enclave leaf' if i%3 else 'Enclave leaf tip',u[0],u[1],v[1],v[0])


def _entrance():
    group(JAMB)
    f=Frame(ADDRESS,-262.322,ground(ADDRESS,-262.322),pi)
    # Project the very thin canopy out to a point. Its underside has two
    # inclined soffit planes, folded fascia and a recessed circular light.
    for s in (-1,1):
        corner=(1.478*s,.262,2.876)
        for m,z in ((CARBON,3.037),(SHADOW,2.964)):
            drop=z-3.037
            f.q(m,(0,-1.902,z),(corner[0],corner[1],corner[2]+drop),
                (1.478*s,1.856,corner[2]+drop),(0,1.856,z))
        f.q(CARBON,(0,-1.902,2.964),(corner[0],corner[1],2.797),corner,(0,-1.902,3.037))
        f.r(SILVER,(0,-1.911,3.031),corner,.009,6)
        f.q(SHADOW,(corner[0],corner[1],2.797),(1.478*s,1.856,2.797),
            (1.478*s,1.856,2.876),corner)
        f.b(CARBON,s*1.103,1.051,2.78,.114,1.656,.144)
    f.cylinder(CARBON,0,-.53,2.885,.113,.123,.09,18)
    f.cylinder('Lamp',0,-.53,2.879,.081,.081,.013,18)
    _number(f)
    _vestibule(f)
    _display(f)
    # Glazed transom above a pair of flanking, full-height door bays.
    for i,(a,b) in enumerate(zip(RIBS[0][23:26],RIBS[0][24:27])):
        l=ADDRESS-b;r=ADDRESS-a
        for z in (.067,2.994,5.502):
            f.b(CARBON,(l+r)/2,1.837,z,r-l,.147,.084 if z<5 else .206)
        for u in (l+.261,r-.261):
            f.b(CARBON,u,1.884,2.754,.056,.139,5.48)
        _pane(f,(l,1.87,2.983),(r,1.87,2.983),(r,1.87,5.471),(l,1.87,5.471),True)
        if i!=1:
            door=i==0
            hinges=([l,l+.939,r] if door else [l,r])
            for u,v in pairwise(hinges):
                _pane(f,(u,1.853,.096),(v,1.853,.096),(v,1.853,2.976),(u,1.853,2.976),True)
            f.b(SHADOW,(l+r)*.5,1.856,.104,r-l,.07,.079,True)
            if door:
                for a in (l+.937,l+1.942):
                    f.b(CARBON,a,1.813,1.473,.06,.091,2.91)
                f.b(SILVER,l+1.440,1.752,.151,1.025,.067,.083)
                a=l+1.782
                f.r(NICKEL,(a,1.713,.669),(a,1.713,2.186),.019,9)
                for h in (.671,2.186):
                    f.r(NICKEL,(a,1.713,h),(a,1.882,h),.021,8)
                f.b(CARBON,l+1.462,1.758,2.897,.822,.039,.071)
        # The upper return projects to the base of the first apartment window.
        f.b(CARBON,(l+r)/2,1.551,5.696,r-l,.732,.317)
        f.b(SILVER,(l+r)/2,1.179,5.776,r-l,.03,.043)
    # Deep side reveals close the display behind the two outer piers.
    for k in (23,26):
        u=ADDRESS-RIBS[0][k]
        f.b(RETURN,u,1.811,2.84,.166,.99,5.72,True)
    f.b('Granite',0,1.057,.022,2.534,2.18,.133,True)



def _grand_stair():
    group('Enclave • Transept steps')
    # The broad stair spans the shared gallery. At the bottom, grade out
    # the crossfall of W 113th. All walkable surfaces are closed to the DEM.
    start=-265.79
    run=.463
    n=15
    rise=.133
    top=.291
    base=top-rise*n
    end=start-n*run
    left,right=STAIR
    ys=[-261,-262,-263,-264,-265,start]
    def landing(x,y):
        h=ground(x,y)
        t=max(0,(y+263)/(start+263))
        return .038+(1-t)*h+t*(base-.038)
    for x in np.linspace(left,right,23)[:-1]:
        b=x+(right-left)/22
        for c,d in pairwise(ys):
            quad('Sidewalk',*((u,v,landing(u,v)) for u,v in ((x,d),(b,d),(b,c),(x,c))),True)
    for i in range(n):
        y=start-(i+.5)*run
        z=base+(i+1)*rise
        box('CutStone',MID,y,z-.14,right-left,run,.28,collision=True)
        box('Band',MID,y+run/2,z-.039,right-left,.013,.023)
        box(CAST,MID,y+run/2,z-.01,right-left,.027,.019)
        for j in range(-5,6):
            box(RETURN,MID+j*1.84+(i%2)*.46,y,z+.002,.012,run,.005)
    for a,b in ((left-.07,left+.162),(right-.162,right+.07)):
        for i in range(2):
            x=(a,b)[i]
            face=[(x,start,base-.816),(x,start,base+.276),
                  (x,end,top+.276),(x,end,top-.816)]
            quad('Granite',*(face if i else face[::-1]),True)
        quad('Ivory',(a,start,base+.276),(a,end,top+.276),
             (b,end,top+.276),(b,start,base+.276),True)
        box('CutStone',(a+b)/2,start,base-.273,b-a,.065,1.097,collision=True)
    for x in (left+.419,MID-.517,MID+.517,right-.419):
        rod(SILVER,(x,start,base+1.031),(x,end,top+1.031),.035,8,True)
        for i in range(6):
            y=start-(start-end)*i/5
            z=base+(top-base)*i/5
            cone(CARBON,x,y,z,.026,.026,1.031,7,True)
            cone(SILVER,x,y,z+.091,.072,.068,.048,7)
        for a,b,d in ((start,base,.386),(end,top,-.386)):
            rod(SILVER,(x,a,b+1.03),(x,a+d,b+1.03),.035,7)
            rod(SILVER,(x,a+d,b+1.03),(x,a+d,b+.72),.033,7)
    box('Sidewalk',MID,(end-277.63)*.5,top-.126,right-left,end+277.63,.252,collision=True)
    for x in np.arange(258.72,278,1.84):box(RETURN,x,(end-277.63)*.5,top+.002,.014,end+277.63,.003)
    for y in (-274.286,-276.01):box(RETURN,MID,y,top+.002,right-left,.013,.003)


PALETTE.update({'Enclave cedar core':'273621','Enclave cedar':'384c29',
                'Enclave olive':'647038','Enclave dark leaf':'394e28',
                'Enclave stone sill':'bbb9ae','Enclave bark':'6a5649',
                'Enclave terra':'bb7637','Enclave ochre':'c49740'})
CORE,NEEDLE,OLIVE,LEAF='Enclave cedar core','Enclave cedar','Enclave olive','Enclave dark leaf'


def _topiary(x,y,z,r,h,rng):
    """Irregular tapered profiles and clusters of bright terminal shoots."""
    rows=[]
    for i,(t,q) in enumerate(((.048,.48),(.24,.934),(.554,1.),(.838,.63),(.984,.197))):
        ring=[]
        for j in range(9):
            a=tau*(j+.28*(i%2))/9
            w=r*q*rng.uniform(.838,1.12)
            ring.append((x+w*cos(a),y+w*sin(a)*.94,z+h*(t+rng.uniform(-.033,.033))))
        rows.append(ring)
    for i,(lower,upper) in enumerate(pairwise(rows)):
        for j in range(9):
            a,b=lower[j-1],lower[j]
            c,d=upper[j],upper[j-1]
            m=rng.choice((NEEDLE,LEAF,NEEDLE,LEAF,CORE)) if i>0 else CORE
            quad(m,a,b,c,d)
            if i==0:continue
            # A curled chevron just beyond the mass.
            az=tau*(j-.33)/9
            tx=(a[0]+b[0]+c[0]+d[0])/4
            ty=(a[1]+b[1]+c[1]+d[1])/4
            tz=(a[2]+b[2]+c[2]+d[2])/4
            w=rng.uniform(.046,.089)
            ca,sa=cos(az),sin(az)
            tip=(tx+.066*ca,ty+.066*sa,tz+.118)
            heel=(tx-.012*ca,ty-.012*sa,tz-.044)
            tri(rng.choice([LEAF,NEEDLE,OLIVE] if i>=2 else [LEAF,NEEDLE]),
                (tx-.036*sa+.047*ca,ty+.036*ca+.047*sa,tz+.014),tip,heel)
            tri(NEEDLE,heel,tip,(tx+w*sa+.043*ca,ty-w*ca+.043*sa,tz+.04))
    for j in range(9):tri(OLIVE,rows[-1][j-1],rows[-1][j],(x,y,z+h))


def _grille(x0,y0,x1,y1,z,h,barrier=False):
    width=hypot(x1-x0,y1-y0)
    f=Frame(x0,y0,z,atan2(y1-y0,x1-x0))
    n=max(1,round(width/.131))
    for i in range(n+1):
        u=width*i/n
        if i==0 or i==n or i%13==0:
            f.b(CARBON,u,0,h*.5,.049,.057,h)
            f.b(SILVER,u,0,h+.008,.054,.063,.016)
        else:
            f.panel(SHADOW,u,-.013,h*.5,.021,h)
            f.q(CARBON,(u,-.013,0),(u,.014,0),(u,.014,h),(u,-.013,h))
    for a in (.083,h-.154,h-.021):
        f.b(CARBON,width*.5,0,a,width,.041,.036,barrier)
    if barrier:f.b(CARBON,width*.5,0,h*.502,width,.041,.029,True)


def _turf(x,y,w,d,seed,screen=True):
    rng=Random(seed)
    count=max(1,round(w/2.8));width=w/count
    for i in range(count):
        a=x-w*.5+width*(i+.5)
        corners=[ground(a+u*width/2,y+v*d/2) for u in (-1,1) for v in (-1,1)]
        bottom=min(corners)-.27
        top=max(corners)+.382
        box('Enclave stone sill',a,y,(bottom+top)/2,width,d,top-bottom,collision=True)
        box('Plant soil',a,y,top+.012,width-.074,d-.178,.024)
        for s in (-1,1):
            box(CAST,a,y+s*(d*.5-.044),top+.015,width-.005,.092,.063)
        box(SHALE,a-width/2,y+d/2+.003,(bottom+top)*.5,.012,.01,top-bottom)
        if screen:
            n=max(1,round(width/.746))
            for j in range(n):
                _topiary(a+width*((j+.5)/n-.5),y+.078,top+.015,
                         rng.uniform(.306,.393),rng.uniform(.729,1.028),rng)
            _grille(a-width/2,y-d/2+.106,a+width/2,y-d/2+.106,top,1.452)
        for _ in range(7):
            u=a+rng.uniform(-.437,.437)*width
            v=y+d*rng.uniform(-.383,.383)
            sprigs(u,v,top+.024,.174,rng.uniform(.12,.29),rng,n=8)
        if not screen:
            for _ in range(18):
                u=a+rng.uniform(-.412,.412)*width
                v=y+d*rng.uniform(-.37,.37)
                sprigs(u,v,top+.024,.242,rng.uniform(.24,.5),rng,n=11)


def _sapling(x,y,z,h,seed):
    rng=Random(seed)
    cone('Enclave bark',x,y,z,.071,.041,h*.639,8)
    for i in range(10):
        a=i*2.4
        d=h*rng.uniform(.083,.226)
        l=h*(.414+i*.019)
        u=x+d*cos(a);v=y+d*sin(a);w=z+h*(.528+i*.052)
        mid=(x+d*cos(a)*.585,y+d*sin(a)*.585,z+l+.272)
        rod('Enclave bark',(x,y,z+l),mid,.028,5)
        rod('Enclave bark',mid,(u,v,w),.017,5)
        for _ in range(3):
            tx=u+rng.uniform(-.211,.211);ty=v+rng.uniform(-.211,.211);tz=w+rng.uniform(-.24,.24)
            ball(rng.choice(['Enclave terra','Enclave ochre',OLIVE]),tx,ty,tz,.32,.37,.411,6)
            for k in range(22):
                az=rng.random()*tau
                r=rng.uniform(.184,.462)
                tc,ts=cos(az),sin(az)
                y0=ty+ts*r; x0=tx+tc*r;z0=tz+rng.uniform(-.307,.365)
                quad(rng.choice(['Enclave terra','Enclave ochre',OLIVE]),
                     (x0-tc*.074,y0-ts*.074,z0-.081),(x0-ts*.089,y0+tc*.089,z0),
                     (x0+tc*.162,y0+ts*.162,z0+.109),(x0+ts*.103,y0-tc*.103,z0))


def _paving():
    # Follow the two underlying ground triangles. Use concrete with small
    # recessed butt joints rather than floating pavers on the steep crossfall.
    for x0,x1 in ((164.58,257.41),(278.37,309.72)):
        q=np.linspace(x0,x1,round((x1-x0)/1.375)+1)
        for a,b in pairwise(q):
            for c,d in pairwise(np.linspace(-264.69,-257.96,6)):
                def pt(x,y):
                    return x,y,ground(x,y)+.046
                for l,r in pairwise([a+.007,(a+b)/2,b-.007]):
                    for u,v in pairwise([c+.007,(c+d)/2,d-.007]):
                        quad('Sidewalk',pt(l,u),pt(r,u),pt(r,v),pt(l,v))


def _east_apron():
    # Low retaining wall and raised eastern court at the surveyed grade.
    z=-4.561
    box('Sidewalk',315.415,-273.42,z-1.796,11.85,16.158,3.592,collision=True)
    for i in range(8):
        box(RETURN,310.437+1.398*i,-273.423,z+.004,.015,16.156,.006)
    for i in range(11):
        box(RETURN,315.416,-280.362+i*1.407,z+.006,11.835,.014,.006)
    for i in range(7):
        y=-280.145+2.353*i
        box('Enclave stone sill',321.508,y,z-.655,.398,2.351,3.017,collision=True)
        box(CAST,321.514,y,z+.864,.435,2.346,.047)
        box(SHALE,321.706,y-1.172,z+.29,.017,.011,1.086)
    for y in (-281.636,-264.847):
        box(RETURN,315.56,y,z-.605,12.262,.337,2.945,collision=True)
        box(CAST,315.56,y,z+.889,12.312,.366,.059)
    for k,y in enumerate((-278.64,-274.976,-270.25)):
        _turf(312.114,y,1.376,1.514,909+k,False)
        _sapling(312.114,y,z+.437,4.07+.12*k,883+k)
    _turf(317.82,-266.267,5.939,1.701,916)
    for i in range(3):
        x=316.62+i*1.824
        _turf(x,-279.375,1.777,1.56,502+i,False)
        _topiary(x,-279.375,z+.486,.483,1.02,Random(893+i))


def _landscape():
    group('Enclave • Stone garden')
    _paving()
    for k,(x,w) in enumerate(((175.59,18.21),(195.52,17.23),(213.77,16.77),
                            (232.18,17.94),(255.067,4.006),(283.07,6.03),
                            (292.01,7.42),(302.05,8.762))):
        _turf(x,-261.64,w,1.52,675+k)
    # The only interruption in the clipped hedge here is the gate onto
    # the side walk just west of the stone entrance pier.
    _grille(241.06,-260.95,243.29,-260.95,ground(242.14,-260.95),1.91,True)
    _grille(243.29,-260.95,243.29,-263.595,ground(243.29,-261.7),1.91,True)
    _grille(253.056,-261.09,253.056,-263.19,ground(253.056,-261.99),1.89,True)
    for x in (255.24,280.56):
        _turf(x,-275.97,4.394,1.413,463)
    # Setback plaza and the two paths recorded on each side of its island.
    for y in (-264.7,-267.1,-269.5,-271.9,-274.3,-276.7,-279.1,-281.5):
        _turf(162.86,y,2.755,2.37,int(-y*71),False)
    for j in range(8):
        y=-281.5+j*2.4
        z=ground(161.72,y)+.618
        # Recessed, vertical metal screens outside the chiseled wall.
        f=Frame(161.72,y,z,pi*.5)
        f.b(SILVER,0,0,.602,2.348,.062,1.239)
        for k in range(12):
            f.panel(SHALE,0,.036,.069+k*.095,2.24,.024)
        for s in (-1,1):f.b(CARBON,s*1.153,0,.565,.074,.096,1.389)
    for i in range(7):
        x=151.9+1.338*i
        for j in range(21):
            y=-257.89-j*1.36
            def p(a,b):return a,b,ground(a,b)+.048
            quad('Sidewalk',p(x,y-1.34),p(x+1.32,y-1.34),p(x+1.32,y),p(x,y))
    for i,y in enumerate((-262.717,-268.36,-274.614,-280.78)):
        _turf(156.177,y,2.249,2.38,int(-y*71),False)
        _sapling(156.179,y,ground(156.177,y)+.62,4.234+.358*(i%2),7841+i)
    for y in (-263.92,-270.05,-276.68):
        x=160.626
        h=ground(x,y)
        for s in (-1,1):box(CARBON,x,y+s*.771,h+.112,.579,.104,.684,collision=True)
        for j in range(6):box('Oak',x-.32+j*.129,y,h+.475,.112,2.28,.055,collision=True)
    _east_apron()


def refine(scene):
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in PALETTE.items()})
    with _capture() as parts:
        for which in range(2):_mass(which)
        _entrance()
        _grand_stair()
        _landscape()
    for mesh in parts.values():_weld(mesh,sharp=True)
    scene['meshes'].extend(parts.values())
    return scene
