"""Refine the Butler stacks and north front in the campus axis.

Input after walk_fronts.  Heights are relative to NAVD88 40.50 m.  Roof
returns from 2017 and 2014 CityGML 913176 constrain the exterior.  The
undocumented stack intervals and upper landing remain model assumptions.
See output/axis-butler/README.md for comparisons and assumptions.
"""
from math import pi, sin, cos, tau
from shapely.geometry import box as rect
import numpy as np
from stonework import _capture, _weld
from geom import group, box, poly, cone, rod
from landmarks import Frame, STONE, LIGHT, DARK, SHADE, ASH, BRONZE, GILT, VERDIGRIS, INK
from butler_exterior import SCREEN, SHELL

NAME = "Butler Library"
DECK = 30.91
TOP = 36.18
# A reduced stack and the taller L-section immediately behind it.
PENT = rect(-7.78, -141.02, 6.89, -133.42).union(rect(6.89,-137.83,11.77,-133.42))
NORTH = rect(-5.92, -133.61, 5.63, -126.06)
CORE = PENT.union(NORTH)
NEW_Z = [20., 22.73, 25.46, 28.18, DECK, TOP]


def _skin(mesh):
    """Keep the original castings and first setback. Remove the old top box."""
    v=np.asarray(mesh['vertices']).reshape(-1,3)
    f=np.asarray(mesh['indices']).reshape(-1,3)
    t=v[f]
    mat=mesh['material']
    low=t[:,:,2].min(axis=1)
    outer=t[:,:,:2].mean(axis=1)
    x,y=outer.T
    # The metal screen has four long faces and returns. The stone cornice
    # occupies a separate ring either side of it and stays in the model.
    remove=(low>=32.42)&(abs(x)<24.05)&(y<-116.45)&(y>-149.65)
    if mat=='Roof':
        remove=low>=32.42
    if mat in ('Steel','Metal'):
        remove=low>=32.42
    if mat not in ('Steel','Metal','Roof','CopperDark',VERDIGRIS,SHADE):
        remove=np.zeros(len(f),dtype=bool)
    f=f[~remove]
    if not len(f):
        return False
    keep,remap=np.unique(f.ravel(),return_inverse=True)
    v=v[keep]
    # Absolute returns at the front landing read 26.05 m, the principal
    # deck 30.91 m and the edge coping 32.45 m. Drop the assembly without
    # compressing its upper sashes, dentils and row of copper palmettes.
    aft=(v[:,1]<-114.74)&(v[:,1]>-118.09)&(v[:,2]>26.6)
    if mesh['collision'] and mat==STONE:
        # Translate the lower edge as well, otherwise the front backing
        # wall would slope through the upper sash glazing.
        aft |= (np.abs(v[:,1]+115.839)<.003) & (np.abs(v[:,2]-21.253)<.003)
        aft |= (np.abs(v[:,1]+116.919)<.003) & (np.abs(v[:,2]-21.253)<.003)
    v[aft,1]=np.round(v[aft,1]-.795,3)
    v[:,2]=np.round(np.interp(v[:,2],[0.,21.25,24.95,26.398,28.52,34.72],
                                        [0.,21.25,24.95,26.05,26.81,33.01]),3)
    mesh['vertices']=v.ravel().tolist()
    mesh['indices']=remap.ravel().tolist()
    return True


def _revise(scene,b):
    old=b['z'].copy()
    assert old[-6:]==[20.,23.42,26.84,30.26,33.68,37.1]
    b['z'][-6:]=NEW_Z
    def ring(p):
        return [[round(x,3),round(y,3)] for x,y in list(p.exterior.coords)[:-1]]
    dims=[b['polygon'] for i in range(6)]
    dims.extend([ring(rect(-35.08,-157.91,35.08,-108.02)),
                 ring(rect(-35.08,-157.91,35.08,-108.02)),
                 ring(rect(-31.08,-152.36,31.08,-116.635)),
                 ring(rect(-31.08,-152.36,31.08,-116.635)),ring(CORE)])
    b['level_polygons']=dims
    for s in scene['spawns']:
        if s.get('building')!=NAME: continue
        i=b['levels'].index(s['level'])
        if i<6: continue
        s['z']=b['z'][i]
        if s['level']=='11':
            s.update(x=0.,y=-130.12)
    out=[]
    for m in scene['meshes']:
        name=m['name']
        if name==SCREEN:
            if not _skin(m):continue
        elif name==SHELL and m['collision']:
            xyz=np.asarray(m['vertices']).reshape(-1,3)
            xyz[xyz[:,2]>35,2]=DECK
            m['vertices']=xyz.ravel().tolist()
        elif name in (NAME+" • Roof",NAME+" • Level 11"):
            continue
        elif name.startswith(NAME+" • Level "):
            i=b['levels'].index(name.split()[-1])
            if i>=7:
                xyz=np.asarray(m['vertices']).reshape(-1,3)
                xyz[:,2]=np.round(xyz[:,2]+b['z'][i]-old[i],3)
                m['vertices']=xyz.ravel().tolist()
        out.append(m)
    scene['meshes']=out


def _unit(x,y,w,d,z,top,cap='Shade'):
    """Low folded casing, corner straps, and louvres on the visible ends."""
    h=top-z
    box('Grey',x,y,z+h*.48,w,d,h*.96,collision=True)
    box(cap,x,y,top-.074,w+.085,d+.078,.148)
    for s in (-1,1):
        for e in (-1,1):
            box('Steel',x+s*(w/2-.025),y+e*(d/2-.028),z+h*.49,.12,.119,h*.98)
        if h>1.75:
            box('Metal',x,y+s*d/2,z+.49*h,w*.86,.045,h*.57)
            for i in range(11):
                box('Steel',x,y+s*(d/2+.038),z+h*(.22+i*.054),w*.83,.071,.046)
    for j in range(1,round(d/1.33)):
        box('Band',x,y+d*(j/round(d/1.33)-.5),top+.009,w+.019,.042,.029)


def _deck():
    # The previous synthetic 46 x 32 m upper level obscured both returns.
    # Keep the new upper room enclosed, with a 2.7 m clear height or better.
    group(NAME+' • Level 11')
    poly('Floor',CORE,DECK-.193,.193,True)
    group(NAME+' • Roof')
    poly('Roof',rect(-23.28,-149.23,23.28,-116.76).difference(CORE),DECK-.19,.19,True)
    poly('Band',CORE.difference(CORE.buffer(-.237,join_style=2)),DECK-.001,35.16-DECK,True)
    poly('Roof',NORTH.difference(PENT),34.99,.251,True)
    poly('Shade',PENT,35.095,1.015,True)
    poly('Roof',PENT.buffer(.097,join_style=2),36.11,TOP-36.11,True)
    poly('Roof',NORTH.buffer(.069,join_style=2).difference(PENT),35.231,.096)
    # Secondary deck and the raised outer ring are separate, so their
    # centre remains at the lower observed elevation.
    box('Roof',0,-116.428,25.945,59.51,.739,.208,collision=True)
    outer=rect(-31.113,-152.279,31.113,-116.624)
    rim=rect(-30.01,-150.51,29.107,-117.98)
    inner=rect(-23.28,-149.23,23.28,-116.76)
    poly('Roof',outer.difference(inner),DECK-.073,.105,True)
    poly('Roof',outer.difference(rim),DECK+.033,1.484,True)
    poly('Band',rim.boundary.buffer(.094,join_style=2),32.431,.124)
    # Setback ledges on the two side aisles and the rear return.
    for s in (-1,1):
        box('Roof',s*37.53,-129.39,21.352,4.95,39.48,.337,collision=True)
        box('Roof',s*33.09,-134.91,26.562,3.926,35.85,.442,collision=True)
    box('Roof',0,-154.98,26.801,70.18,5.763,.988,collision=True)
    box('Band',0,-156.87,27.549,70.236,1.86,.602,collision=True)
    for s in (-1,1):
        x0,y0=(25.71,-137.02) if s>0 else (-25.56,-136.15)
        _unit(x0,y0,3.97,9.16,DECK,35.28 if s==1 else 35.48)
        if s<0:_unit(-25.61,-146.35,4.89,5.47,DECK,33.98)
        else:_unit(23.41,-145.99,5.82,4.24,DECK,33.98)
        for j in (-1,1):
            for k in (-1,1):
                x,y=x0+j*.855,y0+k*2.27
                cone('Metal',x,y,35.315 if s==1 else 35.515,.727,.727,.12,18)
                cone('Black',x,y,35.441 if s==1 else 35.641,.632,.632,.013,18)
                for n in range(7):
                    a=tau*n/7
                    rod('Steel',(x,y,35.48 if s==1 else 35.68),
                        (x+.6*cos(a),y+.6*sin(a),35.48 if s==1 else 35.68),.023,6)
    _unit(-14.979,-135.31,1.691,25.821,DECK,33.828)
    _unit(2.83,-121.43,36.37,.783,DECK,32.82)
    _unit(-8.10,-147.99,12.848,1.49,DECK,32.85)
    _unit(.031,-147.145,8.76,3.54,DECK,33.822)
    _unit(20.84,-127.51,.631,12.88,DECK,32.725)
    _unit(14.47,-130.11,15.964,1.674,DECK,32.032)
    _unit(-23.05,-130.98,2.389,1.63,DECK,33.039)
    _unit(-26.325,-129.135,2.084,5.661,DECK,32.85)
    _unit(-21.71,-138.18,8.695,2.04,DECK,32.15)
    _unit(21.44,-133.74,2.484,3.18,DECK,32.881)
    _unit(-10.114,-132.09,8.671,1.72,DECK,33.89)
    _unit(8.002,-132.81,6.295,1.59,DECK,33.818)
    for s in (-1,1):
        _unit(8.411*s,-129.13,4.67,4.05,DECK,32.96)
    _unit(-10.20,-135.58,4.52,6.98,DECK,33.82)
    _unit(-.066,-120.991,8.714,3.342,DECK,33.858)
    _unit(.19,-124.099,1.04,3.09,DECK,32.196)
    for i in range(18):
        box('Band',-5.38+i*.628,-126.022,33.064,.097,.131,3.898)
    for i in range(6):
        box('Shade',0,-125.971,31.35+i*.672,11.44,.103,.064)


def _ring(f,x,y,z,r0,r1,mat,start=0,stop=pi,n=22):
    def pt(r,t):
        return x+r*cos(t),y,z+r*sin(t)
    for j in range(n):
        a=start+(stop-start)*j/n
        b=start+(stop-start)*(j+1)/n
        f.q(mat,pt(r0,a),pt(r1,a),pt(r1,b),pt(r0,b))


def _edged(f,x,y,z,w,h,vertical=False):
    """Deep black sash, a projecting sill and the reflected top edge."""
    for s in (-1,1):
        f.b(INK,x+s*(w*.5-.026),y,z,.068,.091,h+.023)
        f.b(DARK,x,y,z+s*(h*.5-.019),w,.095,.063)
    f.b(ASH,x,y+.03,z-h*.5-.087,w+.31,.245,.096)
    f.panel(LIGHT,x,y-.115,z-h*.5-.061,w+.241,.022)
    f.b(INK,x,y-.018,z+.052,w,.078,.079)
    if vertical:
        f.b(INK,x,y-.011,z,.075,.092,h-.085)


def _bays(f):
    # Keep the view through the existing reading-room openings. The
    # slender iron muntins lie outside the cut planes of the web renderer.
    for j in range(-7,8):
        x=j*3.61
        k=f.wall(x,-.441,0)
        for i in (-1,1):
            k.b(DARK,i*1.379,0,13.66,.086,.101,7.651)
            k.b(INK,i*.465,-.019,13.69,.072,.071,7.46)
            k.b(ASH,i*1.496,-.077,13.613,.066,.219,7.611)
        for i in range(11):
            z=9.97+i*.7453
            k.b(INK,0,-.019,z,2.771,.065,.056)
        # Handles the dark line between the carved sill and the metal base.
        k.b(INK,0,-.111,9.816,2.883,.141,.132)
        if abs(j)>1:
            _edged(f,x,-.494,8.574,.957,1.151,False)
        # The upper band of double-hung sashes has narrower black rails.
        _edged(f,x*3.618/3.61,-.509,22.678,1.34,2.563)
        _edged(f,x*3.744/3.61,8.514,28.689,1.445,1.734,True)
    for s in (-1,1):
        # The six base bays on each side differ in the set of the lower sash.
        for i in range(2,8):
            x=i*3.61*s
            _edged(f,x,-2.575,3.636,1.601,2.889)
            f.b(BRONZE,x,-2.641,3.68,1.561,.043,.053)
            f.b(ASH,x,-2.621,5.159,1.823,.121,.048)
            # Paired carved spandrel tablets. Keep their unconfirmed
            # lettering blank instead of inventing inscriptions.
            for u in (-.481,.481):
                k=f.wall(x+u,-2.621,5.890)
                k.panel(STONE,0,-.031,0,.775,.246)
                k.panel(SHADE,0,-.048,.136,.82,.044)
                k.panel(LIGHT,0,-.067,.167,.815,.025)
                for sign in (-1,1):
                    k.stroke(ASH,0,-.175,.402*sign,-.132,-.055,.046)
        wing=f.wall(34.761*s,0,0)
        _edged(wing,0,-.709,3.457,1.649,2.736)
        for t in (-1,1):
            _edged(wing,.823*t,-.702,17.908,1.128,1.953)
            wing.b(LIGHT,t*1.772,-.836,10.52,.212,.246,5.472)
            wing.b(INK,t*1.362,-.816,10.52,.109,.116,5.373)
            wing.b(ASH,t*1.798,-.861,13.201,.513,.329,.206)
            wing.b(LIGHT,t*1.798,-.865,13.352,.601,.365,.094)
            wing.b(BRONZE,t*.583,-.8,9.167,.078,.15,2.461)
            wing.b(BRONZE,t*.722,-.8,12.115,.075,.14,2.18)
            wing.b(INK,t*.604,-.855,12.115,.071,.091,2.177)
            wing.b(LIGHT,t*2.695,-.718,14.027,.27,.211,.575)
            wing.sphere(STONE,t*2.695,-.777,14.785,.126,.135,.23,n=7)
        # Recessed arch and radial wedge joints, distinct stone keystone.
        for r1,r2,d,m in [(1.742,1.949,.886,STONE),(1.882,1.956,.92,LIGHT),
                           (1.408,1.573,.883,ASH),(1.246,1.391,.882,INK),
                           (1.163,1.213,.90,GILT),(.587,.656,.923,BRONZE)]:
            _ring(wing,0,-d,13.164,r1,r2,m)
        for j in range(15):
            a=(j+.5)*pi/15
            wing.stroke(ASH,1.555*cos(a),13.164+1.555*sin(a),
                        1.907*cos(a),13.164+1.907*sin(a),-.935,.022)
        for j in range(1,6):
            a=j*pi/6
            wing.stroke(INK,.649*cos(a),13.164+.649*sin(a),
                        1.237*cos(a),13.164+1.237*sin(a),-.95,.042)
        wing.b(LIGHT,0,-.911,15.041,.334,.33,.64)
        wing.b(SHADE,0,-.99,14.731,.37,.269,.117)
        wing.b(INK,0,-.818,9.11,2.756,.107,.08)


def _entry(f):
    # The open leaves in the original span stay traversable in native.
    # Add a returned reveal to bring the dark opening closer to the
    # front photograph and set the lamps in a continuous stone field.
    for s in (-1,1):
        f.b(STONE,s*1.874,-2.728,1.627,.694,.135,3.223)
        f.b(BRONZE,s*1.501,-2.717,1.63,.086,.179,3.251)
        f.b(INK,s*1.388,-2.687,1.63,.153,.16,3.251)
        f.b(LIGHT,s*1.689,-2.817,1.694,.089,.129,3.365)
        for x,y,w,m in [(1.977,2.815,.37,STONE),(2.193,2.837,.079,LIGHT),
                         (2.412,2.852,.273,STONE),(2.593,2.839,.041,LIGHT)]:
            f.b(m,s*x,-y,2.617,w,.086,5.123)
        for j in range(9):
            z=.519+j*.548
            _ring(f,s*2.362,-2.939,z,.078,.125,ASH,0,tau,13)
            _ring(f,s*2.362,-2.944,z,.082,.104,LIGHT,0,tau,13)
            f.sphere(LIGHT,s*2.362,-2.948,z,.056,.045,.056,n=6)
        # Outer stanchion, base and paired attachments.
        g=f.wall(s*4.347,-3.331,0)
        for r,h,z in [(.148,.414,1.745),(.233,.15,2.141),(.185,.21,2.282)]:
            g.cylinder(BRONZE,0,0,z,r,r*.92,h,8)
        for sign in (-1,1):
            g.r(DARK,(0,-.242,4.56),(sign*.614,.678,4.331),.022)
            for d in (3.085,4.448):
                g.b(DARK,sign*.186,-.423,d,.289,.08,.074)
    for z,m in ((5.168,INK),(5.219,LIGHT),(5.521,ASH),(5.596,STONE)):
        f.b(m,0,-3.011,z,5.761,.078,.048)
    for j in range(-3,4):
        _ring(f,j*.671,-3.02,5.367,.071,.13,ASH,0,tau,12)
        _ring(f,j*.671,-3.035,5.367,.086,.106,LIGHT,0,tau,12)
        f.sphere(LIGHT,j*.671,-3.016,5.367,.061,.046,.061,n=7)


def refine(scene):
    b=next(v for v in scene['buildings'] if v['name']==NAME)
    _revise(scene,b)
    with _capture() as result:
        _deck()
        group(SCREEN)
        f=Frame(0,-108.,0,pi)
        _bays(f)
        _entry(f)
    for m in result.values():
        assert m['material'] in scene['materials'],m['material']
        if not m['collision']:_weld(m)
        scene['meshes'].append(m)
    return scene
