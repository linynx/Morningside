"""The north quadrangle. Terrain knots, lawns and hardscape in local metres."""
from pathlib import Path
from random import Random
from math import pi, tau, sin, cos, hypot
import json
import numpy as np
import math_north
from axis import split
from stonework import _capture
from geom import box, group, cone, rod, quad, ball, emit, poly
from field import post,sprigs
from shapely.geometry import Point, box as rect

# Ground-class points, using path centres rather than tops of shrubs/retaining walls.
# The rigid thresholds at Low and Uris meet independent steps. There is a low
# crown under the sculpture and a fall in both directions along the crosswalk.
X=np.array([-50,-46,-41,-39,-35,-31,-29.8,-25,-20,-17,-14,-9,-5,0,5,9,14,17,20,25,29.8,31,35,39,41,45,50,53,55.28,58,63.65,68.9])
Y=np.array([74,82,89,96,102,108,115,120,124,128,132.5,134,138,141,143,145,149,155,160,162,165,166.45,171,176,184])
# West walk, east walk and the side of the library. Shoulder relief is added
# via the grass and border geometry, so do not include the curb height here.
lanes=np.array([
 #       -46  -41   -35   -31     31    35    41    45    50
 [74,    6,   6,    6,    6,      6,    6,    6,    6,    6],
 [82, 5.72,5.61, 5.76, 5.88,   5.89, 5.81, 5.73, 5.69, 5.76],
 [90, 5.70,5.66, 5.79, 5.87,   5.91, 5.80, 5.73, 5.70, 5.71],
 [102,5.85,5.74, 5.77, 5.91,   5.92, 5.78, 5.74, 5.66, 5.65],
 [115,5.74,5.70, 5.82, 5.92,   5.94, 5.80, 5.66, 5.59, 5.62],
 [124,5.75,5.61, 5.64, 5.71,   5.72, 5.62, 5.59, 5.64, 5.69],
 [130,5.73,5.58, 5.82, 5.85,   5.84, 5.78, 5.59, 5.66, 5.68],
 [135,5.70,5.56, 5.82, 5.84,   5.83, 5.78, 5.57, 5.59, 5.70],
 [140,5.62,5.54, 5.56, 5.57,   5.56, 5.52, 5.53, 5.55, 5.72],
 [143,5.58,5.53, 5.53, 5.55,   5.54, 5.52, 5.56, 5.58, 5.72],
 [150,5.60,5.56, 5.69, 5.74,   5.72, 5.69, 5.67, 5.72, 5.74],
 [155,5.64,5.62, 5.73, 5.79,   5.76, 5.73, 5.72, 5.74, 5.73],
 [161,5.69,5.66, 5.78, 5.82,   5.80, 5.77, 5.74, 5.74, 5.72],
 [165,5.64,5.63, 5.74, 5.83,   5.85, 5.80, 5.76, 5.75, 5.76],
 [170,5.69,5.72, 5.89, 5.96,   5.97, 5.86, 5.80, 5.75, 5.72],
 [176,5.77,5.79, 5.96, 6.00,   6.00, 5.96, 5.84, 5.77, 5.76],
 [184,6,6,6,6,6,6,6,6,6]])
middle=np.array([
 # y    0    5    9   14   17   20   25
 [120, 6,6,6,6,6,6,5.88],
 [124, 6,6,6,6,6,5.90,5.69],
 [128, 6,6,6,6,6,5.79,5.64],
 [132.5,6,6,6,6,6,5.78,5.62],
 [134,5.96,5.89,5.82,5.76,5.74,5.73,5.60],
 [138,5.96,5.86,5.80,5.65,5.60,5.60,5.57],
 [143,5.92,5.81,5.73,5.62,5.59,5.58,5.55],
 [145,5.93,5.86,5.80,5.71,5.61,5.58,5.57],
 [149,5.96,5.91,5.87,5.80,5.69,5.66,5.66],
 [155,6.02,5.97,5.90,5.83,5.78,5.75,5.75],
 [160,6.01,5.99,5.95,5.86,5.85,5.83,5.83],
 [162,5.96,5.94,5.93,5.89,5.87,5.86,5.84],
 [165,5.95,5.95,5.94,5.93,5.92,5.92,5.89],
 [166.45,5.95,5.95,5.95,5.95,5.95,5.95,5.95],
 [171,6,6,6,6,6,6,6]])
def row(y):
    w1,w2,w3,w4,e4,e3,e2,e1,e0=[np.interp(y,lanes[:,0],col) for col in lanes.T[1:]]
    m=[np.interp(y,middle[:,0],col) for col in middle.T[1:]] if y>=120 else [6.]*7
    edge=6+float(math_north.level(-50.,y))
    right=np.clip(min((y-89)/7,(115-y)/7),0,1)
    # West portico terrace. The approach rises slightly towards the steps.
    end=6-.35*right
    e0=end if 89<=y<=115 else e0
    east=[end+(6-end)*(t-50)*.13/(.35*13.65) for t in (53,55.28,58,63.65)] if right>0 else [e0*.56+2.64,6.,6.,6.]
    outer=[edge,w1,w2,w2+.12*(w3-w2),w3,w4,6. if 82<=y<=120 else w4]
    inner=m[:0:-1]+m
    if 123<y<164:
        inner[0]+=.02;inner[1]+=.018;inner[2]+=.01
        inner[-2]-=.01
    if y in (74,184):return [6.]*len(X)
    return outer+inner+[6. if 82<=y<=120 else e4,e4,e3,e2+.15*(e3-e2),e2,e1,e0]+east+[6.]
Y=np.unique(np.r_[Y,math_north.Y])
H=np.array([row(y) for y in Y])-6.
def delta(x,y):
    x,y=np.broadcast_arrays(x,y)
    i=np.clip(X.searchsorted(x)-1,0,len(X)-2)
    j=np.clip(Y.searchsorted(y)-1,0,len(Y)-2)
    u=np.clip((x-X[i])/(X[i+1]-X[i]),0,1)
    v=np.clip((y-Y[j])/(Y[j+1]-Y[j]),0,1)
    a=(H[j,i]*(1-u)+H[j,i+1]*u)*(1-v)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*v
    return np.where(x< -50,math_north.level(x,y),a)
def z(x,y):
    return 6+float(delta(x,y))

def refine_knots(arr,step):
    return [round(b,4) for a,c in zip(arr,arr[1:]) for b in np.linspace(a,c,int(np.ceil((c-a)/step)),endpoint=False)]+[arr[-1]]
XS=np.array(refine_knots(np.unique(np.r_[math_north.X,X]),1.65))
YS=np.array(refine_knots(np.unique(np.r_[math_north.Y,Y]),1.57))
def split_grid(points,dim,knots):
    if not len(knots):yield points;return
    pos=[q[dim] for q in points]
    lo,hi=min(pos),max(pos)
    if hi-lo<.18:yield points;return
    left,right=knots.searchsorted([lo+.0001,hi-.0001])
    if left>=right:yield points;return
    k=(left+right)//2
    a,b=split(points,dim,knots[k])
    if len(a)>2:yield from split_grid(a,dim,knots[left:k])
    if len(b)>2:yield from split_grid(b,dim,knots[k+1:right])
def reshape(m):
    v=np.asarray(m['vertices'],dtype=float).reshape(-1,3)
    f=np.array(m['indices']).reshape(-1,3)
    t=v[f];lo=t.min(1);hi=t.max(1)
    use=(hi[:,0]>XS[0])&(lo[:,0]<XS[-1])&(hi[:,1]>YS[0])&(lo[:,1]<YS[-1])
    if not use.any():return
    changed=use&((hi[:,0]-lo[:,0]>1.28)|(hi[:,1]-lo[:,1]>1.28))
    nodes=[];idx=[]
    # Split both skins of the deck at identical knots. Never close holes cut
    # for the buildings or replace a path by a non-colliding texture.
    for tri in t[changed]:
        for band in split_grid(tri.tolist(),0,XS):
            edge=sum(p[0] for p in band)/len(band)
            if not XS[0]<edge<XS[-1]:parts=[band]
            else:parts=split_grid(band,1,YS)
            for ring in parts:
                i=len(v)+len(nodes)
                nodes.extend(ring);idx.extend((i,i+j-1,i+j) for j in range(2,len(ring)))
    if nodes:
        v=np.vstack([v,nodes]);f=np.vstack([f[~changed],idx])
    v[:,2]+=delta(v[:,0],v[:,1])
    v=np.round(v,3)
    a,b,c=v[f].transpose(1,0,2)
    f=f[(np.cross(b-a,c-a)**2).sum(1)>1.e-16]
    use,idx=np.unique(f.ravel(),return_inverse=True)
    m['vertices']=v[use].ravel().tolist();m['indices']=idx.tolist()


# Two low crowns adjacent to taller trees. Heights from the inner/dripline
# returns, positions inferred from symmetric beds rather than surveyed trunks.
MAPLES=[dict(x=x,y=y,z=6.,h=h,r=r,source='Uris landscape') for x,y,h,r in
        [(-20.15,153.75,5.87,4.46),(20.12,153.36,5.92,4.67)]]
def plantings(lawn):
    for t in MAPLES:
        x,y=t['x'],t['y']
        bed=rect(x-3.08,y-5.57,x+3.08,y+5.57).buffer(.49,quad_segs=4)
        lawn('Uris maple '+('west' if x<0 else 'east'),bed,6,'Grass2',.22,.125)
    for s in [-1,1]:
        x=s*12.75
        lawn('Low north '+('west' if s<0 else 'east'),rect(x-6,134.6,x+6,139.97).buffer(.19),6,'Grass2',.13,.14)
        x=s*26.1
        lawn('Low corner '+str(s),rect(x-3.38,120.24,x+3.38,122.75).buffer(.2),6,'Grass2',.13,.14)

def curl():
    # Approximate centreline from the south view and first-return sample,
    # smooth half twists in a chamfered square section. Each transverse ring
    # has a continuous outward normal field on the four broad faces.
    group('Court • Uris lawn')
    box('Columbia_Granite',.22,154.92,6.133,5.25,2.62,.18)
    box('Jura edge',.22,154.92,6.226,5.306,2.676,.072)
    # xyz and roll of the square section (campus north is positive y).
    controls=np.array([[-3.82,153.25,8.31,-.43],[-3.22,153.61,7.92,-.39],[-2.12,154.03,7.18,-.25],
          [-1.51,154.27,6.921,-.08],[-.98,154.46,7.03,.1],[-.74,154.86,7.61,.36],
          [-.56,155.15,8.36,.51],[-.23,155.42,8.76,.69],[.29,155.55,8.91,.81],
          [.71,155.44,8.67,1.01],[.93,155.07,8.08,1.20],[1.12,154.73,7.42,1.31],
          [1.49,154.50,6.98,1.47],[1.97,154.38,6.921,1.57],[2.62,154.21,7.06,1.68],
          [3.44,153.87,7.54,1.85],[4.03,153.53,7.96,2.11]])
    c=np.vstack([2*controls[0]-controls[1],controls,2*controls[-1]-controls[-2]])
    spine=[]
    for p,q,r,s in zip(c,c[1:],c[2:],c[3:]):
        for t in np.arange(8)/8:
            spine.append(q+(r-p)*(.5*t)+(2*p-5*q+4*r-s)*(.5*t*t)+(-p+3*q-3*r+s)*(.5*t**3))
    spine=np.asarray(spine+[controls[-1]])
    def unit(a):return a/np.linalg.norm(a)
    n=np.array([0.,1.,0.])
    last=None
    for i,pt in enumerate(spine):
        u=unit((spine[min(len(spine)-1,i+1)]-spine[max(i-1,0)])[:3])
        # Stay near the photographic cross-section through the two returns.
        n=unit(np.array([0.,1.,0.])-u*u[1])
        v=np.cross(u,n)
        a=n*cos(pt[3])+v*sin(pt[3])
        b=-n*sin(pt[3])+v*cos(pt[3])
        r=.613;d=r-.021
        ring=[pt[:3]+a*e+b*f for e,f in ((r,d),(d,r),(-d,r),(-r,d),(-r,-d),(-d,-r),(d,-r),(r,-d))]
        if last is not None:
            for j in range(8):
                # Slight variation at the rounded corners catches the sky.
                mat='Graphite Steel' if j%2==0 else 'Steel edge'
                quad(mat,last[j-1],last[j],ring[j],ring[j-1],True)
        if i==0 or i==len(spine)-1:
            for j in range(8):
                tri=(pt[:3],ring[j-1],ring[j])
                emit('Graphite Steel',tri,(0,1,2) if i else (0,2,1),True)
        last=ring
    box('Plaque Bronze',-.04,153.536,6.208,.591,.297,.047,.016)
    for i in range(5):box('Brass',-.043,153.458+i*.035,6.234,.407-.058*(i%3),.012,.006)
    for x in (-1.45,1.88):
        box('Graphite Steel',x,154.32,6.304,.84,.74,.13)

def borders():
    group('Garden • North planting')
    rng=Random(1702)
    for s in [-1,1]:
        # Low clipped shrubs are interrupted by the two granite bench walls.
        x=s*13.48-.35
        for i in range(43):
            y=145.75+.365*i
            ht=rng.uniform(.32,.405)
            ball(rng.choice(['Box-leaf','Box-shade','Yew green']),x,y,6.147+ht*.38,.44,.373,ht*.79,7)
            sprigs(x,y,6.122+ht*.84,.406,.211,rng,False,11)
        for v in [149.29,155.03]:
            box('Garden shadow',s*14.83,v,6.263,.56,5.691,.42)
            for j in range(6):
                y=v+(j-2.5)*.948
                box('Garden ashlar',s*14.83,y,6.281,.604,.934,.429)
                box('Jura edge',s*14.83,y,6.526,.727,.94,.097)
        # The separate island beneath the small canopy leaves an unbroken
        # brick passage beside each long tree bed.
        for t in MAPLES:
            if t['x']*s<0:continue
            u=t['x'];v=t['y']
            poly('Plant soil',Point(u,v).buffer(1.24,quad_segs=11),6.133,0)
            for j in range(59):
                a=rng.random()*tau;r=rng.uniform(.62,1.3)
                sprigs(u+cos(a)*r,v+sin(a)*r,6.143,.125,.10,rng,False,4)
        for y in [132.18,138.45,147.33,152.89,158.32]:
            xx=27.58*s
            box('Garden ashlar',xx,y,6.246,.55,3.63,.423)
            for j in (-1,0,1):
                box('Jura edge',xx,y+j*1.21,6.485,.691,1.197,.111)
        # North elevation of Low, with an edge below its stone base.
        x=s*12.78
        for j in range(30):
            u=x+(j-14.5)*.387
            y=139.64+rng.uniform(-.055,.055)
            ht=rng.uniform(.525,.88)
            ball(rng.choice(['Box-leaf','Yew dark','Yew green']),u,y,6.108+ht*.39,.445,.45,ht*.69,7)
            sprigs(u,y,6.153+.81*ht,.38,.19,rng,False,8)
        for j in range(8):
            u=x+(j-3.5)*1.37
            for k in range(2):
                ht=rng.uniform(.90,1.74)
                for i in range(4):
                    h=i*.235;rad=1.08-.131*i
                    ball(rng.choice(['Yew green','Yew dark','Box-shade']),u+.24*sin(j+i),135.62+1.31*k,6.149+ht*h,rad,rad,ht*.417,7)
        for i in range(14):
            box('Garden ashlar',x+(i-6.5)*.886,140.152,6.27,.87,.402,.47)
            box('Jura edge',x+(i-6.5)*.886,140.152,6.512,.875,.54,.071)
        # Brick bond edging and narrow drains below the east and west walks.
        for y in (128.11,142.87,164.58):
            x=s*40.92
            box('Drain iron',x,y,6.023,.57,.77,.025)
            for j in range(10):box('Dark steel',x,y+(j-4.5)*.071,6.039,.523,.036,.016)
        for y in (141.12,144.43):
            for i in range(12):
                box('Stony rose',s*(1.69+i*3.38),y,6.016,3.36,.122,.019)
        for i in range(30):
            box('Granite',s*(.47+i*.94),166.146,6.017,.925,.214,.022)

def lighting():
    group('Court • Uris lawn')
    for s in [-1,1]:
        for x,y,h in ((13.95,160.58,5.09),(13.84,146.22,4.83),(38.4,141.5,4.75),(26.75,129.11,4.45)):
            x=x*s-.25
            post(x,y,z(x,y)+.106,h)

def refine(scene):
    import canopy_garden, garden
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in
        [('Graphite Steel','212634'),('Steel edge','434859')]})
    with _capture() as groups:borders()
    scene['meshes'].extend(groups.values())
    for m in scene['meshes']:
        if m['name'].startswith(('Ground •','Garden •')) and m['name'] not in ('Garden • Crowns','Garden • Trunks'):
            reshape(m)
    math_north.shift(scene,delta)
    with _capture() as groups:
        lighting()
        curl()
    scene['meshes'].extend(groups.values())
    for stop in scene['spawns']:
        if not stop['building'] and stop['z']==6.:
            stop['z']=round(z(stop['x'],stop['y']),3)
    from engineering_plaza import root_delta
    canopy_garden.shift_grade(scene,lambda a,b:garden.level(a,b)+float(delta(a,b))+root_delta(a,b))
    return scene


def publish(dist):
    arrays=[[a.tolist(),b.tolist(),(c.round(5)).tolist()] for a,b,c in
        [(math_north.X,math_north.Y,math_north._Z),(X,Y,H)]]
    js="// Generated from src/north.py. Campus coordinates in metres.\nconst strips="+json.dumps(arrays,separators=(',',':'))+";\n"
    js+="""function slot(t,q){
  let i=0,j=t.length-1;
  while(j>i+1){const k=(i+j)>>1;if(t[k]>q)j=k;else i=k}
  return i;
}
export function northGrade(x,y){
  if(x<=-108||x>=68.9||y<=74||y>=184)return 0;
  const [u,v,h]=strips[+(x>=-50)];
  if(y<=v[0]||y>=v.at(-1))return 0;
  const i=slot(u,x),j=slot(v,y),a=(x-u[i])/(u[i+1]-u[i]),b=(y-v[j])/(v[j+1]-v[j]);
  return (1-b)*((1-a)*h[j][i]+a*h[j][i+1])+b*((1-a)*h[j+1][i]+a*h[j+1][i+1]);
}
"""
    (Path(dist)/'north-height.js').write_text(js)
if __name__=='__main__':
    import sys
    publish(sys.argv[1])
