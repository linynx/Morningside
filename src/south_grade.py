"""South Field terraces. Z values in metres above NAVD88 40.50.
The lower courts and street corners are separated by real flights of steps.
Knot coordinates are fitted to the class 2 ground survey and OSM path axes.
"""
from pathlib import Path
import json,sys
import numpy as np
import axis,garden,college_grade
from north import split_grid,refine_knots
from landform import XS,YS
from geom import group,box,rod
from stonework import _capture
clip=lambda a:np.clip(a,0.,1.)
def profile(x,knots):
    a,b=zip(*knots)
    return np.interp(x,a,b)
def ramp(y,a,b):
    return clip((y-a)/(b-a))
def mix(a,b,f):return a+f*(b-a)
def west(y):
    return profile(y,[(-165,-2.85),(-146,-2.85),(-108,-2.92),(-92,-2.84),(-80,-2.60),(-65,-2.25),(-41,-1.76),(-22,-1.31),(-16,-1.16)])
def east(y):
    return profile(y,[(-165,-3.10),(-146,-2.56),(-120,-1.59),(-95,-.70),(-60,.34),(-36,1.10),(-23,1.67),(-16,1.98)])
def avenue(x):
    return profile(x,[(-124,-2.84),(-112,-2.76),(-96,-2.64),(-70,-2.545),(-50,-2.304),(-34,-2.213),(-21,-2.231),(4,-2.36),(42,-2.561),(56,-2.68),(78,-2.781),(102,-2.914),(118,-3.006),(122,-3.04)])
def floor(x,y):
    return axis.lift(x,y)+garden.grade(x,y)+college_grade.delta(x,y)
def design(x,y):
    # West walk descends between Furnald Lawn and the South Lawn.
    eastLawn=profile(y,[(-144,-.399),(-116,-.456),(-90,-.431),(-86,-.33),(-80,-.068),(-67,.276),(-50,.282),(-40,.238),(-24,.33)])
    # The line at Lerner's north elevation is a continuous slope running
    # WEST to Broadway, not the same grade as the lawn at its northern edge.
    passage=profile(x,[(-122,-2.836),(-116,-2.74),(-104,-2.58),(-98,-2.36),(-93,-1.967),(-88,-1.784),(-83,-1.409),(-79,-1.139),(-76,-1.05),(-69,-.465),(-66,-.433),(-54,-.412),(-50,-.45),(-45,-.452),(-39.5,-.366)])
    landing=profile(y,[(-89,-.431),(-83,.056),(-65,.218),(-56,.238),(-48,.213),(-43,.154)])
    low=profile(y,[(-85,-1.134),(-64,-1.088),(-49,-1.04),(-48.03,-1.04),(-44.16,.136),(-42,.155),(-36,.18)])
    court=mix(low,landing,ramp(x,-76,-70.5))
    court=mix(court,eastLawn,ramp(x,-52,-49))
    court=mix(court,passage,ramp(y,-82.2,-88.7))
    court=mix(court,west(y),ramp(x,-98.9,-117.9))
    # Narrow Butler service walks, each with two flights to the 114 St gates.
    carman=profile(y,[(-157,-2.17),(-155.2,-2.156),(-151.7,-1.145),(-141.06,-1.145),(-139.16,-.424),(-106,-.45)])
    wx=mix(court,carman,ramp(y,-96,-106))
    wx=mix(wx,west(y),ramp(x,-55.1,-118.1)*ramp(y,-96,-106))
    # Maintain the top of the Hamilton garden. The open west side of the
    # Van Amringe quad connects to the lower Butler walkway by a short flight.
    byButler=profile(y,[(-157.75,-2.559),(-152.25,-.315),(-144,-.383),(-134,-.386),(-125,-.31),(-108,-.16),(-85,-.18),(-75,-.043),(-61,.156),(-39,.255)])
    yx=mix(byButler,profile(y,[(-158,-2.62),(-152,-.27),(-126,-.306),(-111,-.211),(-97,-.037),(-74,.19),(-40,.174)]),ramp(x,49,51.6))
    side=mix(yx,-1.063,ramp(x,53.25,56.67))
    courtE=mix(yx,garden.grade(x,y),ramp(x,50.1,57))
    ex=mix(courtE,side,ramp(y,-120,-125))
    ex=mix(ex,-1.061,ramp(x,92.98,95.5)*ramp(y,-47,-52))
    ex=mix(ex,east(y),ramp(x,101,117.38))
    # Blend the wings to the old longitudinal grade through the outer
    # sidewalk. At the south perimeter match the street even behind Butler.
    wx=mix(axis.lift(x,y),wx,ramp(x,-39.5,-44.7))
    ex=mix(axis.lift(x,y),ex,ramp(x,39.5,44.7))
    a=np.where(x<0,wx,ex)
    a=mix(a,avenue(x),np.maximum(ramp(y,-157.7,-160),ramp(y,-153,-158)*ramp(abs(x),42,39.6)))
    a=mix(a,np.where(x<0,west(y),east(y)),ramp(abs(x),117.8,121))
    return mix(floor(x,y),a,ramp(y,-22,-38))
X=np.unique(np.r_[-122,-120,-118,-116,-104,-99,-96,-93,-88,-83,-79,-76,-70.5,-66,-55.1,-52,-49,-47.5,-44.7,-42,-39.5,-34,-21,0,4,34,39.5,42,44.7,47.5,49,50.1,51.6,53.25,56.67,57,78,92.98,95.5,96,97.95,101,117.38,118,120,122,garden.X])
Y=np.unique(np.r_[-162,-160,-158,-157.75,-155.2,-153,-152.25,-151.7,-146,-144,-141.06,-139.16,-134,-132,-126,-125,-120,-116,-111,-108,-106,-97,-96,-94,-92,-90,-88.7,-87,-86,-85,-83,-82.2,-80,-75,-74,-67,-65,-61,-55,-50,-49,-48.03,-47,-44.16,-42,-40,-38,-34,-30,-27,-24,-22,garden.Y])
xx,yy=np.meshgrid(X,Y)
H=np.round(design(xx,yy)-floor(xx,yy),4)
def delta(x,y):
    x,y=np.asarray(x),np.asarray(y)
    i=(np.searchsorted(X,x,side='right')-1).clip(0,len(X)-2)
    j=(np.searchsorted(Y,y,side='right')-1).clip(0,len(Y)-2)
    a=clip((x-X[i])/(X[i+1]-X[i]));b=clip((y-Y[j])/(Y[j+1]-Y[j]))
    return ((1-a)*((1-b)*H[j,i]+b*H[j+1,i])+a*((1-b)*H[j,i+1]+b*H[j+1,i+1]))*((y>=-162)&(y<-22)&(abs(x)<=122))
def road_grid(z):
    x,y=np.meshgrid(XS.astype(float),YS.astype(float))
    # The edge of the photographic street tile shares every 2m vertex
    # with the campus deck. Blend the outer sidewalks back into the DEM.
    a=np.clip(x,-122,122);b=np.maximum(y,-162)
    h=floor(a,b)+delta(a,b)
    d=np.maximum(0,np.maximum(abs(x)-122,-162-y))
    edge=mix(h,avenue(x)-.065,ramp(y,-162,-166)*ramp(abs(x),137,122))
    outside=mix(z,edge,ramp(d,22,9)*ramp(y,-21,-32))
    # Hold the two Amsterdam travel lanes near a common crossfall. Let
    # the two sidewalk shelves bridge the rest of the gap to the East
    # Campus deck, and match the actual intersection elevations farther south.
    left=outside[:,np.nonzero(XS==122)[0][0],None]
    right=outside[:,np.nonzero(XS==144)[0][0],None]
    amt=profile(x,[(122,0),(128,.357),(138,.489),(144,1.)])
    outside=np.where((x>122)&(x<144)&(y<=-22),
        mix(outside,mix(left,right,amt),ramp(y,-22,-38)*ramp(y,-178,-162)),outside)
    seam=((abs(x)==122)&(y>=-162))|((y==-162)&(abs(x)<=122))
    return np.round(np.where((y<-22)&seam,h,np.where(d>0,outside,z)),2)


GX=np.array(refine_knots(np.unique(np.r_[X,np.arange(-122,-39,2),np.arange(40,123,2)]),2.))
GY=np.array(refine_knots(np.unique(np.r_[Y,np.arange(-162,-21,2)]),1.65))
def warp(m):
    v=np.asarray(m['vertices'],float).reshape(-1,3)
    t=np.array(m['indices'],dtype=int).reshape(-1,3)
    if not len(t):return
    tri=v[t];lo=tri.min(1);hi=tri.max(1)
    use=(hi[:,0]>-122.001)&(lo[:,0]<122.001)&(lo[:,1]<-22)&(hi[:,1]>-162.001)&((lo[:,0]<-39.5)|(hi[:,0]>39.5)|(lo[:,1]<-153))
    if not use.any():return
    change=use&((hi[:,0]-lo[:,0]>1.15)|(hi[:,1]-lo[:,1]>1.15))
    nodes=[];idx=[]
    if change.any() and m['name'] in ('Ground • Terraces','Ground • Lawns and walks','Ground • Granite flights','Garden • Front lawns','Court • Van Amringe walks'):
        for face in tri[change]:
            for strip in split_grid(face.tolist(),0,GX):
                c=sum(q[0] for q in strip)/len(strip)
                rings=split_grid(strip,1,GY) if abs(c)>=39.499 else split_grid(strip,1,GY[GY<=-153])
                for p in rings:
                    i=len(v)+len(nodes)
                    nodes+=p
                    idx.extend((i,i+j-1,i+j) for j in range(2,len(p)))
        if nodes:v=np.vstack([v,nodes]);t=np.vstack([t[~change],idx])
    # The landform pass already seated vertices outside the old deck.
    v[:,2]+=delta(v[:,0],v[:,1])
    v=v.round(3)
    if m['name']=='Ground • Terraces':
        # Independent clipping from opposite ends of the long diagonal at the
        # Lerner entrance can quantize a shared edge 1 mm apart. Snap XY only,
        # across both the walk surface and its matching collision underlay.
        region=np.flatnonzero((v[:,0]>-123)&(v[:,0]<-76)&(v[:,1]>-103)&(v[:,1]<-84))
        grid=np.rint(v[region,:2]*1000).astype(int)
        canonical={}
        for p in sorted(set(map(tuple,grid))):
            a0,b0=p
            canonical[p]=next((canonical[q] for q in ((a0-1,b0),(a0,b0-1),(a0-1,b0-1),(a0-1,b0+1))
                               if q in canonical and canonical[q]==q),p)
        if len(grid):v[region,:2]=np.asarray([canonical[tuple(p)] for p in grid])/1000
    a,b,c=v[t].transpose(1,0,2)
    t=t[(np.cross(b-a,c-a)**2).sum(1)>1.e-16]
    ids,it=np.unique(t.ravel(),return_inverse=True)
    m.update(vertices=v[ids].ravel().tolist(),indices=it.ravel().tolist())

def flights():
    from landmarks import Frame
    from math import pi
    group('South • Court steps')
    # width, starting point at the low end, finish level, true step count.
    for cx,cy,w,d,z,high,count,angle in [
        (-91.93,-48.03,3.94,3.87,-1.04,.136,7,0),
        (-78.73,-48.03,4.15,3.87,-1.04,.136,7,0),
        (-48.14,-141.06,7.9,1.9,-1.145,-.424,5,0),
        (-48.14,-155.20,8.41,3.50,-2.156,-1.145,7,0),
        (47.80,-157.75,6.25,5.50,-2.56,-.31,14,0),
        (56.67,-124.61,2.93,3.42,-1.06,-.31,5,pi/2)]:
        f=Frame(cx,cy,0,angle)
        run=d/count;rise=(high-z)/count
        for j in range(count):
            h=z+(j+1)*rise+.037;mid=(j+.5)*run
            f.b('CutStone',0,mid,h-.125,w,run+.005,.250,True)
            f.b('Jura edge',0,mid,h+.006,w+.005,run-.009,.012)
            f.b('Shade',0,mid-.5*run-.007,h-.034,w,.012,.021)
            for s in (-1,1):
                f.b('Band',s*w*.23,mid,h+.013,.012,run-.016,.002)
                f.b('Granite',s*(w/2+.068),mid,h-.081,.146,run+.006,.34)
        for s in (-1,1):
            x=s*(w/2+.05)
            for i in range(4):
                l=i/3
                f.r('Dark steel',(x,l*d,z+l*(high-z)+.034),(x,l*d,z+l*(high-z)+1.064),.031,8)
                f.cylinder('Dark steel',x,l*d,z+l*(high-z)+.11,.069,.067,.14,8)
            for head in (.565,1.066):
                f.r('Dark steel',(x,0,z+head),(x,d,high+head),.037,8)
                f.r('Dark steel',(x,-.21,z+head),(x,0,z+head),.037,8)
                f.r('Dark steel',(x,d,high+head),(x,d+.21,high+head),.037,8)
def refine(scene):
    import south_grove
    south_grove.shift(scene,delta)
    for m in scene['meshes']:
        name=m['name']
        if name.startswith(('Ground • ','Garden • ','Court • Van Amringe walks')) and name not in ('Garden • Trunks','Garden • Crowns'):
            warp(m)
    with _capture() as pieces:flights()
    scene['meshes']=[m for m in scene['meshes'] if m['indices']]+list(pieces.values())
    for s in scene['spawns']:
        if not s['building'] and s['z']<3:s['z']=round(float(s['z']+delta(s['x'],s['y'])),3)
    return scene
def publish(dist):
    text="""// Generated by src/south_grade.py. Same bilinear controls as the collision mesh.
const [X,Y,H]=@TABLE@;
export function southGrade(x,y){
 if(x<X[0]||x>X.at(-1)||y<Y[0]||y>=Y.at(-1)||(Math.abs(x)<39.5&&y>=-153))return 0;
 const i=x===122?X.length-2:X.findIndex(t=>t>x)-1,j=Y.findIndex(t=>t>y)-1;
 const u=(x-X[i])/(X[i+1]-X[i]),v=(y-Y[j])/(Y[j+1]-Y[j]);
 return (1-u)*((1-v)*H[j][i]+v*H[j+1][i])+u*((1-v)*H[j][i+1]+v*H[j+1][i+1]);
}
"""
    (Path(dist)/'south-grade.js').write_text(text.replace('@TABLE@',json.dumps([X.tolist(),Y.tolist(),H.tolist()],separators=(',',':'))))
if __name__=='__main__':publish(sys.argv[1])
