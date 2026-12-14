"""Mathematics walk, 2018 reconfiguration. Local z relative to the 6 metre deck."""
import numpy as np

X = np.array([-108,-102,-100,-94,-90,-88,-84,-80,-76,-71,-66,-60,-55,-50],float)
Y = np.array([97,108,117,123,130,135.36,143.75,151.18,156,161,164,170,174,177],float)

# 2017 NOAA ground-class medians, discarding basement returns and interpolating
# the path to Havemeyer after its 2018 conversion to a step-free approach.
_Z = np.array([
    [6.]*14,
    [6.,5.24,5.15,5.10,5.10,5.10,5.14,5.22,5.26,5.43,5.62,5.84,5.89,5.93],
    [6.,5.05,5.01,5.02,5.03,4.98,5.05,5.12,5.23,5.34,5.49,5.64,5.76,5.84],
    [6.,4.99,4.97,4.96,5.01,4.94,5.04,5.10,5.17,5.24,5.41,5.53,5.71,5.80],
    [6.,4.95,4.93,4.93,4.95,4.93,5.02,5.08,5.14,5.18,5.32,5.47,5.62,5.73],
    [6.,4.95,4.94,4.94,4.97,4.94,5.12,5.15,5.17,5.21,5.33,5.52,5.62,5.69],
    [6.,4.96,4.96,4.92,4.92,4.91,5.07,5.15,5.21,5.32,5.44,5.58,5.68,5.67],
    [6.,5.12,5.09,5.06,5.07,5.07,5.11,5.15,5.24,5.38,5.54,5.59,5.58,5.59],
    [6.,5.32,5.31,5.29,5.29,5.29,5.31,5.32,5.36,5.48,5.57,5.62,5.56,5.66],
    [6.,5.55,5.54,5.53,5.53,5.53,5.54,5.53,5.55,5.59,5.67,5.68,5.61,5.73],
    [6.,5.73,5.72,5.72,5.70,5.69,5.72,5.69,5.68,5.73,5.73,5.73,5.76,5.69],
    [6.,5.73,5.73,5.73,5.73,5.73,5.73,5.73,5.73,5.73,5.74,5.74,5.75,5.69],
    [6.,5.76,5.76,5.74,5.73,5.74,5.73,5.74,5.74,5.74,5.75,5.76,5.76,5.76],
    [6.]*14,
])-6.

def level(x,y):
    """Metres relative to the north terrace. East boundary held for blending."""
    i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2)
    j=np.clip(np.searchsorted(Y,y)-1,0,len(Y)-2)
    u=np.clip((x-X[i])/(X[i+1]-X[i]),0.,1.)
    v=np.clip((y-Y[j])/(Y[j+1]-Y[j]),0.,1.)
    return (1-v)*((1-u)*_Z[j,i]+u*_Z[j,i+1])+v*((1-u)*_Z[j+1,i]+u*_Z[j+1,i+1])

from math import cos,sin,pi,tau,hypot
from random import Random
from shapely import box as rect, Point, Polygon, union_all
from geom import box,poly,rod,cone,group,ball
from landscape import bench,lathe
from stonework import _capture
from field import post,sprigs,hedge

SX,SY=-79.309,142.825
R=2.4384
FURNITURE='Court • Mathematics'
WALKS='Garden • Math walks'
EDGE='Garden • Math landscape'

def lawns(lawn):
    # Central island, rather than the pre-2018 through path. The two arms
    # of OSM 666019307 connect to the same station on the N-S brick walk.
    south,north=135.36,151.18
    for y1,y2,tag in [(119.93,142.34,'South'),(145.21,161.35,'North')]:
        p=rect(-86.1,y1,-43.95,y2)
        cut=rect(-87,south-1.072,-69.79,north+1.072)
        lawn('Mathematics '+tag,p.difference(cut),6)
    island=rect(-86.10,south+1.072,-71.97,north-1.072)
    lawn('Mathematics island',island.difference(Point(SX,SY).buffer(R,quad_segs=18)),6)
    for y0,y1 in [(120.21,140.74),(145.72,161.35)]:
        lawn('Mathematics entrance '+str(y0),rect(-98.15,y0,-89.48,y1),6,'Grass2')

def refine(scene):
    scene['meshes']=[m for m in scene['meshes'] if m['name']!=FURNITURE]
    crowns(scene)
    with _capture() as parts:
        surfaces()
        plane()
        landscape()
        fixtures()
        foundation()
    scene['meshes'].extend(parts.values())
    return scene

def shift(scene,delta):
    """Translate complete luminaires and seats by their own support grade."""
    for m in scene['meshes']:
        if m['name']!=FURNITURE:continue
        pos=m['vertices']
        for a,b,x,y in m.pop('_supports'):
            d=delta(x,y)
            for i in range(a+2,b,3):pos[i]=round(float(pos[i]+d),3)
    return scene

def paving():
    # Concrete branch off brick spine, matching the completed 2018 photo.
    return union_all([
        rect(-86.30,134.41,-69.91,136.31),rect(-86.30,150.23,-69.91,152.13),
        rect(-71.85,135.36,-69.91,151.18),rect(-70.90,142.46,-43.95,145.09)])

def surfaces():
    group(WALKS)
    poly('CutStone',paving(),6.032,0)
    # Sawcuts in concrete, with wider margins at the brick crossings.
    for y in (135.36,151.18):
        for x in np.linspace(-86.12,-71.84,9):
            box('Shade',x,y,6.035,.014,1.85,.004)
    for x in np.linspace(-69.91,-44.07,12):
        box('Shade',x,143.775,6.035,.014,2.62,.004)
    for y in np.r_[np.linspace(136.34,142.46,4),np.linspace(145.09,150.2,4)]:
        box('Shade',-70.88,y,6.035,1.92,.014,.004)
    # The through route itself stays on the red herringbone pavement.
    for x in (-89.26,-86.31):
        box('Path',x,140.61,6.024,.148,46.7,.013)
        for y in np.arange(117.39,164,.44):
            box('BrickBrown',x,y,6.032,.15,.013,.005)
    for y in [117.22,163.6]:
        box('Granite',-87.78,y,6.033,3.12,.175,.029)
    for y in (140.95,145.51):
        box('Granite',-94.41,y,6.03,10,.16,.024)
    for x in (-89.34,-86.22):
        for y in np.arange(120,162,1.86):
            if x<-88 and 140.54<y<146 or x>-88 and min(abs(y-135.36),abs(y-151.18))<1.3:continue
            box('Shade',x,y,6.097,.113,.014,.009)
    for y in [135.36,151.18]:
        box('Dark steel',-86.11,y,6.041,.19,1.85,.008)
        for k in range(40):
            box('Metal',-86.11,y+(k-19.5)*.045,6.047,.2,.013,.008)

def plane():
    group(EDGE)
    rng=Random(1754)
    # Columbia Magazine gives an eight-foot radius for the mulched opening.
    ring=Point(SX,SY).buffer(R,quad_segs=18)
    poly('Plant soil',ring,6.109,0)
    for j in range(19):
        a=j*tau/19+rng.random()*.125
        r=rng.uniform(1.34,2.27)
        root=(SX+.282*cos(a),SY+.282*sin(a),6.329)
        elbow=(SX+.49*r*cos(a+.08),SY+.49*r*sin(a+.08),6.158)
        toe=(SX+r*cos(a+.145),SY+r*sin(a+.145),6.103)
        rod('Bark',root,elbow,rng.uniform(.092,.155),7)
        rod('Bark',elbow,toe,rng.uniform(.043,.081),6)
    for i in range(56):
        angle=tau*i/56
        radius=R+.31+rng.uniform(-.056,.049)
        x=SX+radius*cos(angle)
        y=SY+radius*sin(angle)
        ht=rng.uniform(.32,.43)
        ball('Hedge',x,y,6.201,.344,.348,ht*.64,7)
        ball(rng.choice(['Box-shade','Box-leaf']),x,y,6.271,.295,.32,ht*.74,6)
        sprigs(x,y,6.259,.33,ht*.64,rng,n=15)
        sprigs(x,y,6.119,.363,.186,rng,n=8)
    for x,y,r in ((-92.9,130.2,1.36),(-91.8,154.5,1.17)):
        poly('Plant soil',Point(x,y).buffer(r,quad_segs=12),6.12,0)
        for i in range(34):
            a=i*tau/34
            sprigs(x+cos(a)*r,y+sin(a)*r,6.134,.19,.139,rng,n=7)

def rail(x,y,X,Y):
    count=max(1,round(hypot(X-x,Y-y)/1.91))
    last=None
    for u in np.linspace(0,1,count+1):
        a=x+(X-x)*u
        b=y+(Y-y)*u
        cone('Dark steel',a,b,6.082,.026,.022,.67,6)
        cone('Black',a,b,6.721,.034,.03,.037,7)
        if last:
            for h in (6.429,6.733):
                rod('Dark steel',(*last,h),(a,b,h),.021,5)
        last=(a,b)

def landscape():
    group(EDGE)
    rng=Random(1936)
    for x in (-89.58,-85.99):
        spans=([(120.41,137.25),(148.91,161.24)] if x<-87 else
               [(120.3,133.4),(139.96,146.27),(153.31,161.18)])
        for a,b in spans:rail(x,a,x,b)
    for y in (142.24,145.31):
        rail(-69.71,y,-45.57,y)
    for x in (-69.64,-72.10):
        for a,b in [(136.66,142.24),(145.31,149.86)]:
            rail(x,a,x,b)
            for j in range(21):
                sprigs(x,a+j*(b-a)/20,6.123,.238,.245,rng,n=11)
    for y in (134.11,152.44):
        rail(-85.96,y,-69.71,y)
    for y in (161.05,120.29):
        rail(-85.96,y,-44.95,y)
    # Foundation hedge, north walk parterre and low planting before Earl Hall.
    for a,b in [(120.8,140.12),(146.41,161.11)]:
        hedge(-97.27,(a+b)*.5,b-a,1.22,.784,6.083,rng)
    for a,b in [(-97.38,-89.82),(-85.54,-77.44),(-71.19,-61.74),(-57.73,-44.84)]:
        hedge((a+b)/2,160.56,b-a,1.13,.807,6.088,rng,True)
    for a,b in [(-86.0,-74),(-71.39,-44.88)]:
        hedge((a+b)/2,120.78,b-a,1.23,.688,6.074,rng,True)

def balustrade(x,y):
    # Pair of short stone balustrades visible in CUFO's 2018 after photograph.
    for sign in (-1,1):
        u=x+sign*1.61
        box('Band',u,y,6.622,.412,.433,1.142)
        box('Ivory',u,y,6.731,.374,.469,.81)
    for h,w,d,t,mat in ((.112,3.72,.504,.145,'Band'),(.219,3.62,.441,.092,'Ivory'),
                        (.318,3.546,.384,.128,'Sand'),(1.044,3.59,.418,.119,'Sand'),
                        (1.136,3.714,.478,.085,'Band'),(1.215,3.818,.537,.083,'Ivory')):
        box(mat,x,y,6+h,w,d,t)
    for i in range(7):
        lathe(x+(i-3)*.384,y,6.372,
              [(r,h,'Ivory' if j in (0,4,7) else 'Sand') for j,(r,h) in enumerate(
               [( .172,0),(.172,.037),(.111,.077),(.097,.118),(.147,.176),(.154,.228),
                (.112,.298),(.082,.431),(.097,.506),(.149,.571),(.153,.638)])],10)

def fixtures():
    import geom
    group(FURNITURE)
    def place(fn,x,y,*args):
        starts={k:len(m['vertices']) for k,m in geom.meshes.items() if m['name']==FURNITURE}
        fn(x,y,*args)
        for k,m in geom.meshes.items():
            a,b=starts.get(k,0),len(m['vertices'])
            if m['name']==FURNITURE and a!=b:m.setdefault('_supports',[]).append((a,b,x,y))
    for x,y in [(-86.01,120.81),(-86.02,133.8),(-86.01,152.94),(-86.05,162.95),
                (-89.69,140.18),(-89.69,146.10),(-89.61,162.95),(-69.95,142.1),(-69.95,145.44)]:
        place(post,x,y,6.089 if y<162 else 6.025,4.39)
    for y in (138.65,147.64):
        for x in (-90.13,-85.35):
            place(bench,x,y,6.078,pi/2 if x<-88 else -pi/2)
    for x in (-91.89,-83.74):
        place(balustrade,x,163.18)

def foundation():
    group('Court • Math plinth')
    # Continue the plinth below the former flat 6 m deck. Preserve the
    # sealed portal and all structural levels at their existing elevations.
    for j in range(26):
        box('Band',-100.077,120.94+j*1.75,5.371,.227,1.743,1.293)
    box('Granite',-99.978,142.82,5.104,.194,45.48,.257)
    for s in (-1,1):
        box('Band',-99.47,142.82+2.54*s,5.42,1.21,1.208,1.23)
        box('Sand',-99.37,142.82+2.54*s,5.935,1.554,1.288,.173)
        box('Granite',-99.06,142.82+2.90*s,5.405,.684,.658,1.201)
    box('Sand',-99.38,142.82,5.47,1.81,4.134,1.061,collision=True)
    for k in range(6):
        h=5.024+.163*k
        x=-96.383-.381*k
        box('CutStone',x,142.82,(4.81+h)/2,.381,4.069,h-4.81,collision=True)
        box('Ivory',x+.166,142.82,h-.035,.081,4.07,.064)
    for sign in (-1,1):
        y=142.82+sign*1.803
        for i in (0,3,5):
            x=-96.383-.381*i
            rod('Dark steel',(x,y,5.012+.163*i),(x,y,5.958+.163*i),.036,8)
        rod('Dark steel',(-96.371,y,5.958),(-98.731,y,6.973),.041,9)

def crowns(scene):
    """Separate the two low ornamental trees from overlapping high returns."""
    from canopy_garden import survey_tree,DATA,ROOTS
    from planting import TRUNKS,CROWNS
    import json
    meshes={(m['name'],m['material'],m['collision']):m for m in scene['meshes']
            if m['name'] in (TRUNKS,CROWNS)}
    key=(TRUNKS,'Bark',True)
    table=meshes[key]
    walls=union_all([Polygon(b['polygon']).buffer(0) for b in scene['buildings'] if b['style']!='below'])
    inputs=json.loads(ROOTS.read_bytes())
    fitted={t['i']:t for t in json.loads(DATA.read_bytes())}
    # 94th percentile radial extent by 36-degree sector in the lower canopy.
    # Do not treat laser hits on the overhanging sycamore as maple foliage.
    profiles={
        (-92.9,130.2):(6.98,[4.63,2.57,1.96,3.,3.43,4.4,5.40,5.49,5.52,5.33]),
        (-91.8,154.5):(6.77,[3.14,3.48,3.49,3.87,4.59,5.12,5.31,5.44,4.59,3.97])}
    for i,rec in enumerate(inputs):
        xy=rec['x'],rec['y']
        if xy not in profiles and xy!=(SX,SY):continue
        fit=fitted[i]
        tree=table['trees'][i]
        if xy in profiles:
            h,extent=profiles[xy]
            rec['h']=h
            fit['r']=max(extent)
            buds=[]
            for j,r in enumerate(extent):
                a=j*tau/10
                radius=round(min(1.35+.18*cos(a*3+i),(2.064+.23*sin(a*4+i))/1.55),3)
                d=max(.98,r-1.05)
                buds.append([round(xy[0]+d*cos(a),3),round(xy[1]+d*sin(a),3),
                             round(10.44+.23*sin(a*4+i),3),radius])
            for j in range(4):
                a=(j+.25)*pi/2
                buds.append([round(xy[0]+1.58*cos(a)-.44,3),round(xy[1]+1.64*sin(a)-.73,3),11.18,1.44])
            buds.append([xy[0]-.35,xy[1]-.52,round(6+h-1.26,3),1.49])
            # Preserve the low return envelope independently of the upper
            # canopy. See output/walk-trees/math.py for the constrained fit.
            if xy==(-92.9,130.2):buds[4][1]=131.224
            fit['buds']=buds
        else:
            # Preserve the measured upper lobes. The root sits 0.84m lower
            # after grading, so preserve absolute heights above NAVD88.
            dz=round(float(level(*xy)),3)
            rec['h']=round(rec['h']-dz,3)
            for b in fit['buds']:b[2]=round(b[2]-dz,3)
            # 2017 returns above the two short ornamentals belong to the
            # broad lateral limbs, not to the trees directly underneath.
            buds=fit['buds']
            buds[6]=[-91.03,135.08,23.865,3.58]
            buds[7]=[-86.60,132.75,22.704,3.51]
            buds[11]=[-87.77,151.62,22.759,3.76]
            buds[5][3]=3.54
            buds[3][3]=3.49
            # Fill the continuous high central crown instead of leaving
            # two disconnected tiers where the old ownership overlapped.
            buds[10]=[-84.026,143.399,27.789,4.11]
            buds[12]=[-81.034,136.861,27.441,3.88]
            buds[14][3]=3.61
            fit['buds']=buds[6:8]+buds[4:6]+buds[:4]+buds[8:]
            # Refine only plan position and spread. The tall crown and
            # partially obscured ornamental trees share a ground projection.
            for j,x,y,r in [(0,-90.28,135.455,3.42),(1,-86.60,132.75,3.84),
                            (2,-90.483,144.073,3.322),(3,-89.49,140.124,3.70),
                            (4,-68.393,146.102,3.104),(8,-69.572,140.245,2.722),
                            (11,-88.145,151.245,4.09)]:
                fit['buds'][j]=[x,y,fit['buds'][j][2],r]
            tree['species']='plane'
        with _capture() as parts:survey_tree(rec,fit,walls)
        for name,mat,collide,a,b in table['_canopy_spans'][i]:
            part=parts[name,mat,collide]['vertices']
            assert len(part)==b-a
            if xy==(SX,SY) and name==TRUNKS and collide:
                # Long continuous bole, flare at the foot.
                v=np.array(part).reshape(-1,3)
                v[:,:2]=xy+(v[:,:2]-xy)*1.21
                part=v.round(3).ravel().tolist()
            meshes[name,mat,collide]['vertices'][a:b]=part
        tree.update(height=rec['h'],radius=fit['r'])
        start=tree['first']
        tips=parts[key]['anchors']
        assert tree['count']==len(tips)
        if xy in profiles:
            tree['tint']=5
            for b in tips:b[-1]=5
        table['anchors'][start:start+len(tips)]=tips
