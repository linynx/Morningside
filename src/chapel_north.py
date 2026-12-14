"""St Paul's west portico. The plan includes the colonnade, not just the nave.

Dimensions are in the same local frame as landmarks.chapel. The stair, landing,
recessed door, clerestory and sloping roofs are shared by all three exports.
See output/chapel-north/README.md for photographs and scan comparisons.
"""
from math import sin, cos, pi, tau
import numpy as np
from landmarks import (Frame, _lathe, _arch, STONE, SHADE, LIGHT, ASH, GILT, BRONZE,
                       VERDIGRIS, BRICK, CLAY, WOOD, DARK, GRN, CERAMIC)
from stonework import _weld

ENTRY = (69.93, 101.43, 6.32)
NAME = "St. Paul's Chapel"
SANCTUARY = "Chapel • Sanctuary"
SHAFT = (-5.23, -1.75, 1.75, 5.23)


def frame():
    return Frame(*ENTRY, -pi/2)


def relocate(scene):
    """Separate the porch from the west wall. Leave the footprint and levels intact."""
    b = next(b for b in scene["buildings"] if b["name"] == NAME)
    assert b["door"] == [65.5, 102., 6.]
    b["door"] = list(ENTRY)
    for m in scene["meshes"]:
        name = m["name"]
        if not (name == SANCTUARY or name.startswith(NAME + ' • ')):
            continue
        v = np.asarray(m["vertices"], dtype=float).reshape(-1, 3)
        x,y,z = v.T
        if name == SANCTUARY:
            west = x < 65.7
            if not np.any(west):
                continue
            # The photograph shows smooth marble drums. Replace the default
            # fluted shafts, keeping the capitals, bases and collision cores.
            if m["material"] == STONE and not m["collision"]:
                i = np.asarray(m["indices"]).reshape(-1, 3)
                shaft = (x > 61.69) & (x < 62.73) & (z >= 6.469) & (z <= 13.571)
                remove = shaft[i].all(1) & (z[i].max(1)>6.52) & (z[i].min(1)<13.5)
                m["indices"] = i[~remove].reshape(-1).tolist()
            # The old gable ran into the crossing. A narrower tiled roof is
            # built separately. Retain all nave and vault surfaces behind it.
            if m["material"] == CERAMIC:
                i = np.asarray(m["indices"]).reshape(-1, 3)
                m["indices"] = i[~west[i].any(1)].reshape(-1).tolist()
                if m["indices"]: _weld(m)
                continue
            v[west] += [4.43, -.57, .32]
            dress(v,west)
            doorway(v,west,m["material"])
        elif name in (NAME+' • Facade', NAME+' • Level 2', NAME+' • Roof'):
            # Pin the jambs, stretch only the two side walls adjoining them.
            if name.endswith("Facade"):
                moved = 4.43*np.clip((77-x)/(77-65.5),0,1)
                moved[x<65.67] = 4.43
                jamb = (x<65.7)&(np.abs(y-102)<5)
                y[jamb] -= .57
                lip=jamb & (z>=5.99)&(z<=9.51)
                z[lip] = 6.32 + (z[lip]-6.) * 1.135
                y[y>110] += moved[y>110]*.4/14.9
                x += moved
            else:
                x[x<65.6] = ENTRY[0]
                y[y==111.] += .4*4.43/14.9
            # The lower aisle roof abuts the elevated clerestory. The ceilings
            # and side mouldings follow the same profile to hide no openings.
            d = np.where(y>103,80.4,77.0)
            h = np.where(x<80.4,16.77+(20-16.77)*np.clip((x-69.93)/(d-69.93),0,1),
                         np.interp(x,[94.9,96,102.7],[20,19.98,19.35]))
            # Keep the back of the ambulatory at its own cornice.
            h[x>102.7] = 19.35
            if name.endswith("Level 2"):
                h[:] = 20
            z -= (20-h)*np.clip((z-10.6)/9.4,0,1)
        else:
            continue
        m["vertices"] = np.round(v,5).reshape(-1).tolist()
    scene["meshes"]=[m for m in scene["meshes"] if m["indices"]]


def doorway(v,sel,material):
    # Reserve a full clear field for the inscription on the lintel. Lift the
    # head and narrow the frame to the proportions in the entrance photo.
    x,y,z=v.T
    near = sel & (x>69.06) & (abs(y-ENTRY[1])<2.42) & (z>=6.4) & (z<11.20)
    if material==BRONZE:
        text=near & (z>10.16)&(z<10.56)
        y[text] = ENTRY[1]+.802*(y[text]-ENTRY[1])
    y[near] = ENTRY[1]+.823*(y[near]-ENTRY[1])
    z[near] = ENTRY[2]+1.135*(z[near]-ENTRY[2])
    # The shaft of each jamb reaches the landing.
    feet=sel & (x>69.06) & (abs(y-ENTRY[1])<2.42) & (z>=6.24) & (z<6.4)
    y[feet] = ENTRY[1]+.823*(y[feet]-ENTRY[1])


def dress(v,sel):
    """Fit the upper screened parapet, and set the gable behind the balustrade."""
    x,y,z=v.T
    high = sel & (z>14.17) & (x>69.115)
    u = y[high]-ENTRY[1]
    y[high] = ENTRY[1] + np.sign(u)*np.interp(np.abs(u),[0,3.1,5.17,9.14,10],[0,3.1,4.1,6.41,7.03])
    z[high] += .91
    low = sel & (x<67.24) & (z>16.57)
    z[low] += .465*np.clip((z[low]-16.57)/.91,0,1)


def steps(f):
    # Treads split at 63.65, 64.10, 64.55 and 65 m. The landing meets the
    # plaza's 5.78 m grade at the first riser and is wide enough for both lamps.
    for j in range(4):
        x=63.65+j*.45-ENTRY[0]
        z=(j-3)*.135
        d=.45 if j<3 else ENTRY[0]-65
        w=11.896 if j<3 else 18.23
        f.b(SHADE,0,x+d*.5,(z-.723)*.5,w,d,.723+z,True)
        f.b(STONE,0,x+.036,z-.031,w+.026,.105,.059)
        f.b('Chapel ash',0,x-.001,z-.082,w,.012,.012)
        for i in range(-5,6):
            u=i*1.08
            f.b(ASH,u+.533,x+.227,z+.002,.008,.412,.005)
    for sign in [-1,1]:
        u=sign*7.431
        f.b(SHADE,u,-5.592,-.394,2.976,1.327,.718,True)
        f.b(STONE,u,-5.62,-.018,2.969,1.392,.083)
        f.b(LIGHT,u,-6.297,-.079,2.98,.068,.041)
        f.b(ASH,u,-6.284,-.153,2.923,.029,.051)
        f.b(STONE,u,-5.355,.099,1.619,1.411,.179)
        # Projecting cap beneath each lamp, and two thin dressed stone courses.
        for i in range(3):
            f.b(STONE,u,-6.16+i*.169,.061+i*.056,1.43,.15,.139)
        for h in (.83,1.066):
            f.b(STONE,sign*9.018,-1.934,h,.059,3.84,.047)
        # Dressed stone socle returns on the short side walls.
        for i in range(5):
            f.b(STONE,sign*9.021,-3.57+i*.783,.284,.139,.775,.573)
        f.b(LIGHT,sign*9.061,-1.923,.635,.169,4.01,.104)
    f.b(STONE,0,-2.0,8.265,10.89,3.97,.126,True)
    # Terminal surfaces stop the camera grazing the jambs at an oblique angle.
    for sign in [-1,1]:
        f.b(BRICK,sign*3.662,-.11,4.1,4.134,.19,8.2,True)
        f.b(STONE,sign*1.929,-.45,2.31,.502,.543,4.39,True)
    for u in SHAFT:
        g=f.wall(u,-3.29,0)
        # Slight entasis, hairline mortar joints, shallow fillets at the neck.
        def radius(h):
            t=(h-.45)/7.1
            return .482*(1-.103*t+.023*sin(pi*t))
        profile=[(.488,.456),(.49,.492)]
        materials=[STONE]
        for j in range(1,8):
            h=.504+j*.996
            r=radius(h)
            profile.extend([(r,h-.0065),(r-.005,h),(r,h+.0065)])
            materials.extend([LIGHT,SHADE,STONE])
        profile.extend([(.444,7.548),(.462,7.581)])
        _lathe(g,profile,['Chapel marble' if m==LIGHT else m for m in materials+[LIGHT,STONE]],56)
        g.b(STONE,0,0,.077,1.252,1.252,.148,True)


def door(f):
    # Six tiers of four recessed oak panels. The entrance photograph also
    # shows a pair of dark ring pulls and a metal grille in the transom.
    oak,heart,brown = 'Chapel oak','Chapel heartwood','Chapel plum'
    f.b(heart,0,-.115,1.737,3.213,.214,3.495,True)
    for sign in [-1,1]:
        f.b(WOOD,sign*1.53,-.285,1.721,.144,.189,3.433)
        f.b(heart,sign*1.427,-.279,1.697,.079,.142,3.414)
        f.b(oak,sign*.702,-.266,1.333,1.39,.095,2.611)
        f.b(brown,sign*.022,-.325,1.334,.043,.051,2.605)
    for h in (.108,2.663,2.77,3.399):
        f.b(heart,0,-.287,h,2.96,.164,.097)
        f.b(WOOD,0,-.374,h+.043,2.96,.04,.029)
    # Three offset borders for shadowed mitres and a projecting centre boss.
    for i in range(4):
        u=(i-1.5)*.681
        for j in range(6):
            z=.353+j*.414
            for a,b,w,d,m in [(.325,.201,.044,-.314,heart),(.281,.157,.025,-.348,oak),
                              (.256,.132,.051,-.381,brown),(.205,.081,.017,-.338,oak)]:
                for k in (0,1,2,3):
                    def p(n,r,h,v):
                        return u+(r if n%4 in (1,2) else -r),v,z+(h if n%4 in (2,3) else -h)
                    depth=d+(.043 if m==brown else -.033)
                    f.q(m,p(k,a,b,d),p(k+1,a,b,d),p(k+1,a-w,b-w,depth),p(k,a-w,b-w,depth))
            f.panel(WOOD,u,-.358,z,.38,.134)
            f.panel(heart,u,-.361,z,.246,.117)
            f.panel(WOOD,u,-.364,z,.211,.098)
    for u in [-.341,.341]:
        f.sphere(BRONZE,u,-.391,.815,.083,.045,.076,8)
        for i in range(20):
            def p(j):
                return u+.094*sin(tau*j/20),-.437,.713+.097*cos(tau*j/20)
            f.r(DARK,p(i),p(i+1),.014,5)
        f.sphere(GILT,u,-.399,1.17,.049,.018,.045,8)
    f.panel('Chapel tablet',0,-.277,3.065,2.787,.573)
    for sign in [-1,1]:
        for j in range(-20,21):
            u=j*.085
            a=max(-.267,-1.392-u)
            b=min(.267,1.392-u)
            if b>a:f.stroke(BRONZE,u+a,3.074+a*sign,u+b,3.074+b*sign,-.31,.031)
    for j in range(4):
        f.b(SHADE if j%2 else STONE,0,-.44,3.515+j*.049,3.34,.722,.036)
    # Short framed notice boards at the back wall, kept empty of inferred text.
    for sign in (-1,1):
        g=f.wall(sign*3.648,-.58,.043)
        for u in (-.247,.247):
            g.b(DARK,u,0,.164,.047,.084,.312)
            g.b(BRONZE,u,0,.013,.088,.479,.027)
        g.b(DARK,0,0,.864,.704,.107,1.25,True)
        g.b(BRONZE,0,-.021,1.452,.768,.128,.055)
        g.t(DARK,(-.378,-.067,1.478),(.378,-.067,1.478),(0,-.067,1.571))
        g.panel('Chapel glazed',0,-.059,.895,.593,.987)
        g.panel('Chapel marble',0,-.065,.832,.525,.754)
        for j in range(9):
            g.panel(SHADE,0,-.07,1.13-j*.041,.413 if j%4 else .329,.011 if j else .026)
        g.panel(GILT,0,-.069,1.288,.358,.022)


def aisles(f):
    # Flat leaded gutters behind the pierced balustrade, with two falling
    # sides along the nave and a raised strip below the gable.
    for sign in (-1,1):
        p = [(0,-3.61,10.52),(5.48,-3.61,10.436),(5.48,-.122,10.636),(0,-.122,11.064)]
        q = [(u*sign,v,z) for u,v,z in p]
        f.q('Chapel tile shadow', *(q if sign>0 else q[::-1]))
        f.b('Chapel celadon',sign*7.292,.29,10.32,3.611,7.68,.165)
        g=f.wall(sign*5.64,-.25,0)
        for z,w,h,m in [(13.85,1.29,.203,SHADE),(13.958,1.388,.083,STONE),(14.057,1.518,.107,LIGHT)]:
            g.b(m,0,-.16,z,w,.431,h)
        g.b(STONE,0,-.122,13.699,1.16,.269,.14)
        g.b(BRICK,0,.006,12.279,1.244,.48,2.693)
        for j in range(8):
            u=sign*(6.02+j*.382)
            f.r('Chapel jade',(u,-3.53,10.416),(u,4.09,10.416),.021,4)
        # Side parapet and cornice
        f.b(STONE,sign*8.671,-.077,10.339,.775,7.14,.201)
        f.b(SHADE,sign*8.839,-.186,11.531,.51,7.51,.136)
        f.b(LIGHT,sign*8.839,-.186,11.644,.55,7.51,.091)
        for j in range(4):
            f.b(STONE,sign*8.85,-3.446+j*2.211,10.961,.44,.593,1.143)
        for j in range(17):
            f.cylinder(STONE,sign*8.85,-3.376+j*.406,10.31,.089,.12,1.229,7)
        # Windowed clerestory, partially concealed behind the western parapet.
        for end,depth in [(70.045,8.774),(94.61,8.35)]:
            g=Frame(end if sign>0 else end+depth,101.48-sign*6.272,0,0 if sign>0 else pi)
            g.b(BRICK,depth/2,.107,18.938,depth,.243,5.103)
            for z,w,h,m in [(17.38,.18,.23,SHADE),(17.634,.25,.11,STONE),
                            (20.48,.22,.13,CLAY),(20.764,.501,.27,SHADE),(20.974,.593,.18,STONE)]:
                g.b(m,depth/2,.01,z,depth,w,h)
            for i in range(3):
                u=(i+.5)*depth/3
                g.panel('Chapel glass',u,-.023,18.842,1.671,2.303)
                _arch(g,u,-.04,19.463,.853,.133,'Chapel glass',CLAY,16)
                for k in [-1,1]:
                    g.b(CLAY,u+k*.911,-.026,18.636,.126,.147,1.77)
                    g.panel('Chapel glazed',u+k*.403,-.055,18.668,.729,1.756)
                    g.b(SHADE,u+k*.937,-.058,19.449,.219,.187,.098)
                for z in (18.004,18.721,19.444):g.b(BRONZE,u,-.061,z,1.633,.071,.074)
                g.b(BRONZE,u,-.062,18.97,.084,.07,2.542)
