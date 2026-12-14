"""Enclave at the Cathedral, surveyed courses and West 113th Street.

Section through the two wings is different. Dimensions use the campus local
metre grid. The published entrance photo guides the paired garage bays and
the sign bracket. The dark, shallow returns end at a closed game boundary.
See output/enclave36/README.md for the point selection and measured errors.
"""
from itertools import pairwise
from math import cos, sin, pi, tau, atan2, hypot
from random import Random

import numpy as np
from geom import group, box, quad, tri, poly, rod, cone
from landmarks import Frame, _text
from stonework import _capture, _weld
from park_height29 import ground
from field import sprigs
from enclave32 import (
    WEST, EAST, RIBS, CAST, RETURN, SILVER, CARBON, GLAZE, LOBBY, SHADOW,
    SHALE, ADDRESS, JAMB, LOBBY_GLASS, NICKEL, MID, STAIR, CORE, NEEDLE, OLIVE,
    LEAF, _wall, _number, _vestibule, _display, _pane, _east_apron, _grille,
    _sapling, PALETTE
)
from enclave34 import _grand_stair, TONE
# Heights at the inner edges of the weathering trim. Only the measured
# interval repeats, not the podium, roof, or top terrace.
LEVELS = (
    (-9.80,-4.50,-1.54,1.27,4.134,6.894,9.652,12.430,15.192,17.961,
     20.713,23.481,26.243,29.011,31.86,34.61,37.35,40.30),
    (-9.80,-4.50,-.415,3.143,6.016,8.882,11.718,14.564,17.402,
     20.292,23.142,26.004,28.863,31.781,34.669,37.639,40.30),
)
EDGE='Enclave arris'
STONE='Enclave pale cast'
LIFT='Enclave lower lift'
DARK='Enclave damper'
DRIVE='Enclave broom finish'
WASH='Enclave rain mark'
BLUE='Enclave parking blue'
RUBBER='Enclave frost'
SMOKE='Enclave slot'
COLOURS={**PALETTE,**TONE,CAST:'c7c4ba',RETURN:'afaca1',SHALE:'a19f96',
         EDGE:'d3cdbf',STONE:'c4c1b8',LIFT:'b7b3a7',DARK:'433f3b',DRIVE:'999b9e',
         WASH:'979286',BLUE:'254f81',RUBBER:'ccd2cd',SMOKE:'131518',
         'Enclave terminal':'bebbb6','Enclave rain':'756e61','Enclave insulator':'272728',
         'Enclave warm paint':'c59642','Enclave leaf highlight':'798142','Enclave shaded':'485730'}

def _inset(z,east):
    """Inboard plane of curtain. The roof screens sit behind the last pane."""
    if east:
        return float(np.interp(z,(-6,-4.5,-.415,3.143,28.863,31.781,34.669,37.639,40.3,43.1),
                                  (2.84,2.66,1.98,1.47,1.47,2.18,3.03,4.01,4.36,4.95)))
    return float(np.interp(z,(-6,-2,1.27,4.134,29.011,31.86,34.61,37.35,40.3,43.1),
                              (2.51,2.26,1.824,1.48,1.48,1.858,2.64,3.48,3.91,4.57)))


def _ribs(which):
    # The corner crease travels diagonally across alternate courses. Build
    # planar triangles on the nose, casting beds and the underside separately.
    levels=[*LEVELS[which][1:],43.07]
    for k,x in enumerate(RIBS[which]):
        def section(j):
            z=levels[j]
            h=(j+1)%2
            if which:
                taper=np.interp(z,(-4.5,-.415,3.143,28.863,31.781,34.669,37.639,40.3,43.07),
                                (2.14,1.34,.306,.306,.71,1.53,2.34,3.12,3.72))
            else:
                taper=np.interp(z,(-4.5,-1.54,1.27,4.134,29.011,31.86,34.61,37.35,40.3,43.07),
                                (1.88,1.57,.792,.316,.316,.43,1.155,1.903,2.674,3.31))
            a=float(np.interp(z,(-4.5,1.3,7.3,34.3,43.1),(.422,.422,.345,.329,.292)))
            y=_wall(x)
            fore=y-taper+.036*cos(k*.415)+.145*h
            gap=float(np.interp(z,(29,31.3,34.3,37.3,40.3,43.1),(-.077,-.048,.1,.228,.38,.514)))
            aft=y-_inset(z,which)+gap
            left=x-a;right=x+a
            side=1 if h else -1
            return [(left,aft,z),(right,aft,z),
                    (right,fore-.054-.368*h,z),(x-side*a*.74,fore,z),
                    (left,fore-.054-.368*(1-h),z)]
        for j in range(len(levels)-1):
            low,high=section(j),section(j+1)
            for i,m in enumerate((RETURN,STONE,CAST,CAST,STONE)):
                n=(i+1)%5
                # Inward compression at the base must not extend the lower
                # seam beyond the folded plane. Keep the vertical joints light.
                if j<2 or i==0:
                    quad(m,low[i],low[n],high[n],high[i],j<2)
                    continue
                def step(v,t):
                    u,w=low[v],high[v]
                    return tuple(a+(b-a)*t for a,b in zip(u,w))
                g=(high[0][2]-low[0][2])
                u,v=step(i,.017/g),step(n,.017/g)
                a,b=step(i,.035/g),step(n,.035/g)
                quad(DARK,low[i],low[n],v,u)
                quad(EDGE,u,v,b,a)
                # Alternate diagonals so both sections have a clean facet.
                if i in (2,3) and j%2:
                    quad(m,b,high[n],high[i],a)
                else:quad(m,a,b,high[n],high[i])
            if 1<j<5:
                # Water discolouration across the short side of each casting.
                rng=Random(4747+j+k*492)
                for i in (2,3):
                    if hypot(low[i][0]-low[i+1][0],low[i][1]-low[i+1][1])<.23:continue
                    for _ in range(4):
                        h=rng.uniform(.039,.242);u=rng.uniform(.2,.76)
                        def pos(t,a):
                            def along(i):
                                return [x+(y-x)*a/g for x,y in zip(low[i],high[i])]
                            p,q=along(i),along(i+1)
                            return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t+.003,p[2])
                        tri(LIFT,pos(u,0),pos(u+.03,0),pos(u+.019,h))
            if j==len(levels)-2:
                for i in range(1,4):tri(CAST,high[0],high[i],high[i+1])


def _north(which,levels):
    rng=Random(113+which)
    for k,(a,b) in enumerate(pairwise(RIBS[which])):
        for j,(lo,hi) in enumerate(pairwise(levels)):
            depth=_inset(hi,which)
            base=_inset(lo,which)
            def at(u,z,t=0.):
                d=base+(depth-base)*max(0,min(1,(z-lo)/(hi-lo)))
                return u,_wall(u)-d+t,z
            def sheet(m,l,r,z,h,d):
                quad(m,at(r,z,d),at(l,z,d),at(l,h,d),at(r,h,d))
            if hi<=-4.5 or (not which and hi<=-1.54):
                continue
            if not which and k in (23,24,25) and lo<4.13:continue
            if not which and k in (2,3,4) and hi<1.30:continue
            m=rng.choice(GLAZE if hi>4.3 else LOBBY)
            sheet(m,a,b,lo,hi,.021)
            # The outer edge projects ~0.7 m ahead of glass. The upper face
            # drains outward. It remains visible from the roof and the street.
            outer=(.71 if hi<30 else
                   ((.7,1.47,2.24,3.08) if which else (.58,1.12,1.88,2.67))[j-(len(levels)-5)])
            if hi<2:outer=1.136
            drop=.215 if hi<31 else .188
            if hi>39:drop=.045
            def strip(mat,a0,h0,b0,h1):
                def p(u,d,h):return u,_wall(u)-d,hi-h
                quad(mat,p(a,a0,h0),p(b,a0,h0),p(b,b0,h1),p(a,b0,h1))
            strip(CARBON,depth,.0,outer+.024,drop)
            strip(SILVER,outer+.024,drop,outer,drop+.02)
            strip(DARK,outer,drop+.02,outer,drop+.23)
            strip(CARBON,outer,drop+.23,outer+.156,drop+.356)
            strip(SHADOW,outer+.156,drop+.356,depth+.18,drop+.356)
            # Pivot sash with a slim bottom rail, as seen from the north.
            u=a+.66*(b-a)
            sheet(CARBON,u-.039,u+.039,lo,hi-drop-.332,.091)
            for x in (u-.038,u+.038):
                quad(SHADOW,at(x,lo,.012),at(x,lo,.09),at(x,hi-drop-.322,.09),at(x,hi-drop-.322,.012))
            sheet(CARBON,u,b,lo+.516,lo+.592,.089)
            sheet(SILVER,u,b,lo+.583,lo+.594,.097)
            sheet(SHADOW,a,b,lo,lo+.072,.057)
            for l,r in ((a+.255,a+.335),(b-.335,b-.255)):
                sheet(CARBON,l,r,lo,hi-.37,.072)
            if hi<10.5:
                sheet(CARBON,u+.054,u+.078,lo+.583,hi-drop-.324,.081)
                sheet(SILVER,a+.317,b-.317,lo+.048,lo+.06,.074)
                sheet(SHADOW,u+.064,b-.327,lo+.619,lo+.64,.086)
                sheet(SHADOW,a+.3,b-.3,hi-drop-.374,hi-drop-.349,.093)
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
            # The exposed lower level at the east has a higher clear span,
            # with the start of the north taper at the corner.
            if lo==-4.5:rear=-.899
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
                cut=_inset(lo,which)
            left=-length*.5+(cut if index==0 else 0.)
            right=length*.5-(cut if index!=0 else 0.)
            if right-left<.1:continue
            opaque=west and index!=0
            if which and index in (1,3,4):opaque=True
            if not which and index in (6,7,8):opaque=True
            if j==0 or (not which and hi<=-1.54):opaque=True
            if west and index==0:
                # Fluted back half and solid jamb on Amsterdam.
                panel('Granite',.06,right,lo,hi,-.015)
                right=.06
            if (index==0 and which or not which and index==len(plan)-2):
                # A broad, uninterrupted end frame faces the transept. A
                # punched-in strip at the base replaces the generic curtain.
                border=.186
                c,d=left+border,right-border
                mid=(c+d)/2
                if hi<=.2:
                    panel(STONE,left,right,lo,hi,-.045)
                elif hi<3.8:
                    panel(STONE,left,right,lo,hi,-.045)
                    l,r=mid-.948,mid+.948
                    panel(LOBBY[3],l,r,hi-2.41,hi-.483,-.076)
                    for x0 in np.linspace(l,r,4):panel(CARBON,x0-.024,x0+.024,hi-2.41,hi-.483,-.09)
                else:
                    m=rng.choice(GLAZE)
                    panel(m,c,d,lo,hi-.434,-.048)
                    count=5 if d-c>6.2 else 4
                    for t in range(1,count):
                        u=c+(d-c)*t/count
                        panel(CARBON,u-.034,u+.034,lo,hi-.412,-.104)
                        if t in [1,count-1]:panel(CARBON,u,u+(d-c)/count,lo+.531,lo+.601,-.11)
                    f.b(CARBON,mid,-.103,lo+.041,d-c,.147,.079)
                    f.b(SHADOW,mid,-.103,hi-.454,d-c,.095,.051)
                for u in (left+border*.5,right-border*.5):
                    f.b(CAST,u,-.106,(hi+lo)/2,border,.231,hi-lo)
                f.b(CAST,mid,-.094,hi-.203,d-c,.242,.413)
                f.b(SHALE,mid,-.197,hi-.406,d-c,.049,.035)
                continue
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
        if which and index==0 or not which and index==len(plan)-2:continue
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
    levels=LEVELS[which]
    def ring(z):
        a,b=outline[0],outline[-1]
        return [(a[0],a[1]-_inset(z,which)),*outline[1:-1],
                (b[0],b[1]-_inset(z,which))]
    # A sealed extrusion behind the curtain wall, also the collision shell.
    for lo,hi in pairwise(levels):
        low,high=ring(lo),ring(hi)
        for i in range(len(low)):
            j=(i+1)%len(low)
            if not which and i==len(low)-1 and -4.5<=lo<4.13:
                # Cut the double-height entrance straight out of the collision
                # envelope. The glazed screens and drum seal the aperture.
                spans=[(low[i][0],253.9)] if lo>=-1.54 else []
                a=244. if lo>=-1.54 else low[i][0]
                if hi<=1.27:
                    spans.extend(((a,179.55),(172.03,low[j][0])))
                    quad(SMOKE,(172.03,-265.86,lo),(179.55,-265.86,lo),
                         (179.55,-265.86,hi),(172.03,-265.86,hi),True)
                else:spans.append((a,low[j][0]))
                for x0,x1 in spans:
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
        if i==5:
            # Discontinuous service parapet to the south.
            f.b(CAST,0,0,40.762,w,.205,.925)
            f.b(SILVER,0,0,41.244,w,.262,.05)
            continue
        f.b(CAST,0,0,41.672,w,.256,2.763)
        f.b(RETURN,0,-.134,41.674,w-.288,.061,2.458)
        for j in range(10):
            f.b(SHALE,0,-.165,40.56+j*.24,w-.309,.034,.036)
    l,r=RIBS[which][0],RIBS[which][-1]
    x=(l+r)/2
    line=_wall(x)-_inset(43.07,which)
    box(RETURN,x,line,41.686,r-l-.38,.27,2.761)
    for i in range(12):box(CARBON,x,line+.14,40.39+i*.205,r-l-.443,.038,.042)
    # Compact housings and recessed rear service terraces, inferred from
    # the tops of the 2017 returns, not contemporary mechanical layouts.
    for a,b,y,d,h in ([(185.16,191.36,-270.64,3.15,43.09),
                        (184.92,186.34,-274.13,4.03,43.08),
                        (208.7,219.64,-270.11,5.18,41.31),
                        (227.21,237.33,-274.07,10.46,43.09),
                        (237.35,244.32,-270.62,3.56,43.01)] if not which else
                      [(281.31,287.59,-269.76,3.35,41.84),
                       (288.52,293.22,-274.51,7.6,41.93),
                       (296.02,303.22,-277.92,7.39,43.05),
                       (295.97,302.75,-271.32,5.16,42.39)]):
        box(RETURN,(a+b)/2,y,(h+40.31)/2,b-a,d,h-40.31)
        box('Roof',(a+b)/2,y,h-.042,b-a+.14,d+.13,.098)
        for j in range(7):
            box(SHALE,(a+b)/2,y+d/2+.016,40.51+j*.158,b-a-.36,.053,.036)
        for t in np.arange(a+.16,b,.89):
            box(EDGE,t,y+d/2+.054,(h+40.31)/2,.068,.069,h-40.31)
    for a,b,y in ([(175,182,-270.34),(196.81,201.66,-271.42),
                    (204,212,-276.22),(242.06,247.85,-275.13)] if not which else
                  [(304.66,308.5,-273.22)]):
        for t in np.arange(a+1.02,b-.78,2.14):
            box(SILVER,t,y,40.78,1.42,1.827,.956)
            cone(CARBON,t,y,41.25,.544,.544,.041,12)
            cone(SHALE,t,y,41.286,.116,.116,.06,9)
            for j in range(6):
                u,v=.538*cos(j*pi/6),.538*sin(j*pi/6)
                rod(SILVER,(t-u,y-v,41.31),(t+u,y+v,41.31),.014,4)
    if not which:
        # West deck, perimeter upstands and the low stripes of planting.
        for a,b in ((174.14,184.41),(192.01,207.13),(218.97,226.81)):
            x=(a+b)*.5
            for y in (-267.26,-278.92):
                box(SHALE,x,y,40.638,b-a,1.307,.653)
                box(NEEDLE,x,y,41.033,b-a-.17,1.14,.156)
                for t in np.arange(a+.855,b-.74,1.64):
                    cone(LEAF,t,y,41.098,.5,.42,.245,7)
                    cone(OLIVE,t,y,41.34,.43,.07,.219,7)
            for j in range(12):
                box('Oak',x,-276.31+j*.558,40.382,b-a,.545,.135)



def _parking():
    """Two real rib bays adjacent to the west-end landscaping. The display
    terminates 1.6 metres in, with a stationary shallow gate on the inside."""
    group('Enclave • Amsterdam')
    # Estimated service door next to the paired openings.
    f=Frame(181.545,-263.524,-2.217,pi)
    f.b(RETURN,0,.179,1.541,3.94,.372,3.83)
    f.b(DARK,0,-.033,1.39,3.31,.14,2.87,True)
    for k in (-1,1):
        f.b('Enclave Insulated Steel',.797*k,-.112,1.338,1.578,.044,2.721)
        for z in (.312,1.432,2.432):
            f.b(SILVER,k*1.554,-.149,z,.05,.032,.18)
        f.r(SILVER,(k*.097,-.189,1.135),(k*.097,-.189,1.41),.014,7)
    for k,(a,b) in enumerate(((172.03,175.73),(175.73,179.55))):
        w=b-a-.601
        x=(a+b)*.5
        z=-2.292
        f=Frame(x,-263.447,z,pi)
        # Back and shutter both block entry into unmodelled space.
        f.q(SMOKE,(-w*.5,2.347,.0),(w*.5,2.347,.0),(w*.5,2.347,2.736),(-w*.5,2.347,2.736))
        f.b(SMOKE,0,2.213,1.253,w,.06,2.557,True)
        f.b(DRIVE,0,1.029,-.017,w,2.318,.172,True)
        for side in (-1,1):
            u=(w/2-.133)*side
            f.b('Enclave terminal',u,1.196,1.328,.269,2.482,2.679,True)
            f.b(SMOKE,u-side*.138,1.267,.235,.021,2.42,.19)
            f.b(DARK,u-side*.148,.039,1.268,.023,.114,2.52)
            f.b(SHALE,u,-.062,1.28,.286,.043,2.61)
        f.b(SMOKE,0,1.894,1.166,w,.531,2.559,True)
        f.b(DARK,0,1.082,2.644,w,2.258,.24)
        f.b(CARBON,0,-.048,2.545,w,.135,.31)
        f.b(DARK,0,.027,2.981,w,.226,.57)
        f.b(CARBON,0,-.131,2.891,w,.251,.266)
        f.b(SILVER,0,-.229,3.032,w,.095,.024)
        f.b('Enclave insulator',0,-.075,2.26,2.053,.096,.29)
        f.b(SHADOW,0,-.136,2.111,2.071,.029,.026)
        _text(f,'PARK',-.37,-.129,2.259,.711,.18,EDGE,5)
        _text(f,'EXIT' if k else 'ENTER',.345,-.129,2.259,.428,.091,EDGE)
        _text(f,'CLEARANCE',0,-.121,2.548,1.299,.098,EDGE,9)
        d=1 if not k else -1
        for t in (-1,1):f.stroke(EDGE,.822,2.248-.061*d,.822+.06*t,2.253,-.128,.014)
        f.stroke(EDGE,.822,2.254-.061*d,.822,2.254+.061*d,-.128,.016)
        # Recessed luminous strips and a compressed shadow gradient.
        for j in range(3):
            y=.446+j*.735
            f.b('Lamp',0,y,2.502,w-.95,.061,.031)
        for j in range(20):
            u=.109*j
            f.panel('Enclave insulator',0,1.603,u+.019,w-.47,.037)
        f.b('Enclave warm paint',0,.69,2.016,1.729,.075,.067)
        for s in (-1,1):
            f.r(SILVER,(s*.739,.69,2.031),(s*.739,.69,2.579),.009,5)
            for j in range(3):f.b(SHADOW,s*(.776-j*.074),.648,2.016,.023,.012,.066)
        for line in range(4):
            f.b('Enclave warm paint',0,-.21-line*.079,.088,w-.532,.036,.008)
        # Thin curb stones heel into the sloping street surface.
        width=b-a-.012
        for i in range(5):
            l=x-width*.5;r=x+width*.5
            v=-263.643+i*1.377
            def pos(u,y):return u,y,ground(u,y)+.073
            for j in range(3):
                u=l+j*width/3;w1=u+width/3-.011
                quad(DRIVE,pos(u,v),pos(w1,v),pos(w1,v+1.365),pos(u,v+1.365))
            t=(a+.24 if k==0 else b-.24)
            box('Enclave terminal',t,v+.675,ground(t,v+.675)+.078,.198,1.346,.202)
    f=Frame(175.73,-262.225,1.782,pi*.5)
    for side in (-1,1):
        s=f.wall(0,0,0,0 if side==1 else pi)
        if side==1:s.b(CARBON,0,0,0,.531,.069,.894)
        _text(s,'P',0,-.045,.137,.324,.422,EDGE)
        for q in (-1,1):s.stroke(EDGE,side*.134,-.231,0,-.231+.102*q,-.045,.039)
        s.stroke(EDGE,-side*.14,-.231,side*.134,-.231,-.045,.034)
        f.r(CARBON,(-.187,0,.316*side),(-.95,0,.316*side),.024,5)
    # Blue fence signs on the east of the garage.
    for i,text in enumerate(('OPEN','MONTHLY')):
        f=Frame(186.145+i*1.345,-260.749,ground(186,-261),pi)
        f.b(BLUE,0,0,1.256,1.295,.043,1.016)
        _text(f,text,0,-.028,1.576,1.01,.194,EDGE,3)
        _text(f,'24' if not i else 'SPACE',0,-.028,1.29,.776,.246,EDGE,1)
        _text(f,'HOURS' if not i else 'AVAILABLE',0,-.028,1.022,.943,.157,EDGE,2)
        _text(f,'PARKING',0,-.028,.832,.845,.084,RUBBER)
    _grille(184.35,-260.834,187.218,-260.834,ground(185,-261),1.862,True)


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
        f.r(SILVER,(0,-1.911,3.031),corner,.012,7)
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
    # Lettering and narrow wrap on the tip remain outside the drum radius.
    f.b(NICKEL,0,-1.811,3.027,.701,.031,.023)
    f.b(SHADOW,0,-.488,2.888,.51,.45,.033)
    for s in (-1,1):
        f.b(SILVER,1.099*s,.834,2.685,.018,1.584,.009)
        f.b(CARBON,1.246*s,1.755,1.462,.036,.052,2.811)
        f.b(SILVER,1.278*s,1.747,1.462,.013,.056,2.826)
    f.b('Granite',0,1.057,.022,2.534,2.18,.133,True)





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
    # Branch tips and overlapping billets catch light at the outer edge
    # of the clipped yews. Fewer solids in the lower shaded third.
    for j in range(28):
        t=rng.uniform(.175,.985)
        d=r*.988*np.interp(t,(.175,.336,.55,.81,.986),(.88,.99,.995,.69,.216))
        a=2.399*j+rng.uniform(-.177,.177)
        u,v=cos(a),sin(a)
        def p(w,l,o):
            return x+u*(d+o)+v*w,y+v*(d+o)-u*w,z+t*h+l
        m=rng.choice((LEAF,OLIVE,NEEDLE,'Enclave shaded','Enclave leaf highlight'))
        tri(m,p(0,-.086,-.019),p(.061,.047,.026),p(-.016,.112,.056))
        tri(NEEDLE,p(0,-.086,-.019),p(-.06,.012,.031),p(-.016,.112,.056))
    for j in range(9):tri(OLIVE,rows[-1][j-1],rows[-1][j],(x,y,z+h))


def _turf(x,y,w,d,seed,screen=True):
    rng=Random(seed)
    count=max(1,round(w/2.8));width=w/count
    for i in range(count):
        a=x-w*.5+width*(i+.5)
        corners=[ground(a+u*width/2,y+v*d/2) for u in (-1,1) for v in (-1,1)]
        bottom=min(corners)-.27
        top=max(corners)+.317
        box('Enclave stone sill',a,y,(bottom+top)/2,width,d,top-bottom,collision=True)
        box('Plant soil',a,y,top+.012,width-.074,d-.178,.024)
        box(SHALE,a,y+d*.5+.005,top-.043,width-.005,.011,.018)
        box(RETURN,a,y+d*.5+.009,top-.297,width-.01,.019,.052)
        for s in (-1,1):
            box(CAST,a,y+s*(d*.5-.044),top+.015,width-.005,.092,.063)
        box(SHALE,a-width/2,y+d/2+.003,(bottom+top)*.5,.012,.01,top-bottom)
        if screen:
            n=max(1,round(width/.746))
            for j in range(n):
                _topiary(a+width*((j+.5)/n-.5),y+.078,top+.015,
                         rng.uniform(.291,.373),rng.uniform(.75,.923),rng)
            _grille(a-width/2,y-d/2+.106,a+width/2,y-d/2+.106,top,1.452)
        for _ in range(6):
            u=a+rng.uniform(-.437,.437)*width
            v=y+d*rng.uniform(-.383,.383)
            sprigs(u,v,top+.024,.174,rng.uniform(.12,.29),rng,n=8)
        if not screen:
            for _ in range(18):
                u=a+rng.uniform(-.412,.412)*width
                v=y+d*rng.uniform(-.37,.37)
                sprigs(u,v,top+.024,.242,rng.uniform(.24,.5),rng,n=11)


def _paving():
    # Follow the two underlying ground triangles. Use concrete with small
    # recessed butt joints rather than floating pavers on the steep crossfall.
    for x0,x1 in ((164.58,257.41),(278.37,309.72)):
        q=np.linspace(x0,x1,round((x1-x0)/1.375)+1)
        for a,b in pairwise(q):
            for c,d in pairwise(np.linspace(-264.69,-256.54,7)):
                def pt(x,y):
                    return x,y,ground(x,y)+.046
                for l,r in pairwise([a+.007,(a+b)/2,b-.007]):
                    for u,v in pairwise([c+.007,(c+d)/2,d-.007]):
                        if not 172.3<(l+r)/2<179.26 or u<-263.64:
                            quad('Sidewalk',pt(l,u),pt(r,u),pt(r,v),pt(l,v))


def _landscape():
    group('Enclave • Stone garden')
    _paving()
    for k,(x,w) in enumerate(((168.53,6.26),(195.52,17.23),(213.77,16.77),
                            (232.18,17.94),(255.067,4.006),(283.07,6.03),
                            (292.01,7.42),(302.05,8.762))):
        _turf(x,-261.64,w,1.52,675+k)
    # The narrow entrance-side grille in the clipped hedge here is the gate onto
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
    # Return the western grille around its exposed end near the driveway.
    _grille(171.535,-260.902,171.535,-263.393,ground(171.5,-261.1),1.802,True)
    _grille(165.422,-260.891,171.535,-260.891,ground(171.5,-261.1),1.802,True)
    for s in (-1,1):
        x=248.806+s*3.991
        y=-261.468;z=ground(x,y)
        box(SHALE,x,y,z+.001,.342,2.166,.073)
        for i in range(21):
            box(CARBON,x,y-.991+i*.097,z+.041,.298,.026,.016)
    # Small bronze trim and dark underframe distinguish individual benches.
    for y in (-263.92,-270.05,-276.68):
        h=ground(160.626,y)
        for u in (-.273,0,.273):
            box(SHADOW,160.626+u,y,h+.423,.074,2.168,.068)
        for s in (-1,1):
            for d in (-1,1):
                x=160.626+d*.314
                box(SILVER,x,y+.886*s,h+.479,.032,.039,.07)
                cone(CARBON,x,y+.886*s,h+.514,.012,.011,.006,6)
    for x in (315.578,319.14):
        _grille(x-1.771,-264.847,x+1.771,-264.847,-3.651,.624)
    _grille(321.483,-281.627,321.483,-264.828,-3.676,.649)




def refine(scene):
    colours={**COLOURS,'Enclave Insulated Steel':'544f4c'}
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in colours.items()})
    with _capture() as parts:
        for which in range(2):_mass(which)
        _parking()
        _entrance()
        _grand_stair()
        _landscape()
    for mesh in parts.values():_weld(mesh,sharp=True)
    scene['meshes'].extend(parts.values())
    return scene
