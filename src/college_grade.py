"""One continuous section through both portals and the 116th Street crossing.

Elevations are in the common NAVD88 - 40.50 m frame. The rows are a
smoothed profile of class-2 points on paths. Garden returns between the
centre walk and the side paving are excluded from that profile.
"""
import json, gzip, struct, sys
from pathlib import Path
import numpy as np
from axis import lift
from north import split_grid,refine_knots
from landform import XS as ROAD_X,YS as ROAD_Y

# Coordinates along the walk. Entries on the side aprons blend to the
# street dataset. Interior knots preserve the grade of the axial crossing.
X=np.array([-130,-126,-124,-122,-120,-118,-116,-113,-106,-95,-84,-75,-65,-55,-47.5,-45,-43,-41,-39.5,
             39.5,41,43,45,47.5,55,65,75,85,95,105,112,116,118,120,122,124,128,134,140,144,148,156,162,168])
Y=np.array([-44,-36,-30,-27,-24,-22,-19.2,-18,-16,-14,-9,-6,-2,2,6,9,10,11.14,14,17.49,18,24,31,38])
center=np.array([-.81,-.93,-.94,-.84,-.749,-.709,-.695,-.624,-.45,-.252,-.043,.141,.351,.563,.701,.737,.762,.782,.799,
               1.451,1.464,1.483,1.50,1.517,1.586,1.674,1.763,1.846,1.948,2.047,2.127,2.166,2.163,2.148,2.116,2.061,2.163,2.27,2.232,2.217,2.22,2.215,2.208,2.2])
south=np.array([-1.12,-1.16,-1.15,-1.09,-.963,-.84,-.766,-.699,-.47,-.256,.062,.228,.486,.717,.818,.845,.866,.88,.885,
               1.553,1.558,1.56,1.57,1.59,1.632,1.704,1.791,1.86,1.941,2.018,2.084,2.084,2.055,1.975,1.895,1.819,1.924,2.048,1.92,1.88,2.058,2.13,2.17,2.2])
north=np.array([-.6,-.68,-.69,-.65,-.597,-.559,-.548,-.538,-.41,-.20,.046,.235,.475,.68,.819,.847,.861,.866,.864,
               1.516,1.521,1.532,1.54,1.566,1.67,1.811,1.884,1.964,2.048,2.118,2.207,2.27,2.264,2.239,2.197,2.158,2.293,2.407,2.289,2.233,2.203,2.2,2.2,2.2])
def clip(x):return np.clip(x,0,1)
def designed(x,y):
    return np.interp(x,X,center)+np.interp(x,X,south-center)*clip((-y-3)/11)+np.interp(x,X,north-center)*clip((y+1)/10)
def difference(x,y):
    # No second application of the axial rise. Across the transverse
    # flights, return the extra rise to zero at the top landing.
    h=designed(x,y)
    w=clip((abs(x)-39.5)/3.5)
    gate=clip((y+30)/12)*clip((17.49-y)/6.35)
    # Sidewalk ramp on Amsterdam at the far end of the underpass. Match
    # the far approach but retain all neighbouring threshold heights.
    east=clip((x-122)/4)
    road=clip((y+44)/30)*clip((38-y)/29)
    apron=clip((x-140)/4)
    side=(1-apron)*road+apron*clip((y+29)/15)*clip((24-y)/14)
    mix=(1-east)*gate+east*side
    return (h-lift(x,np.clip(y,-18,10)))*w*mix*clip((168-x)/24)*clip((x+130)/8)

# Piecewise bilinear table, used identically by Python, film and WebGL.
H=np.round(difference(*np.meshgrid(X,Y)),4)
def delta(x,y):
    x,y=np.asarray(x),np.asarray(y)
    i=np.searchsorted(X,x,side='right').clip(1,len(X)-1)-1
    j=np.searchsorted(Y,y,side='right').clip(1,len(Y)-1)-1
    u=clip((x-X[i])/(X[i+1]-X[i]));v=clip((y-Y[j])/(Y[j+1]-Y[j]))
    return (H[j,i]*(1-v)+H[j+1,i]*v)*(1-u)+(H[j,i+1]*(1-v)+H[j+1,i+1]*v)*u

def road_grid(z):
    # The two normalised decks meet the original gridded avenue at x=±122.
    # Keep the nearest Broadway subway stair lip on its own grade.
    x,y=np.meshgrid(ROAD_X,ROAD_Y)
    u=delta(x,y)
    exterior=(x<=-122)|(x>=122)
    p=np.where(x< -122,clip((x+130)/8)*(designed(x,y)-z)*clip((y+30)/12)*clip((12-y)/5),u)
    p=np.where((x>=-126)&(x<=-122)&(y>10),p*clip((14-y)/4),p)
    return np.where(exterior,np.round(z+p,2),z)

XX=np.array(refine_knots(X,2.0))
YY=np.array(refine_knots(Y,1.5))
def reshape(m):
    v=np.asarray(m['vertices'],float).reshape(-1,3)
    f=np.asarray(m['indices']).reshape(-1,3)
    tri=v[f];lo=tri.min(1);hi=tri.max(1)
    use=(hi[:,0]>-122.01)&(lo[:,0]<168)&((hi[:,0]>39.5)|(lo[:,0]<-39.5))&(hi[:,1]>-30)&(lo[:,1]<17.49)&(lo[:,2]<6)
    if not use.any():return
    bulky=(m['name'] in ('Ground • Terraces','Ground • Granite flights','Garden • Front lawns','Ground • Lawns and walks'))
    if bulky:
        change=use&((hi[:,0]-lo[:,0]>1.17)|(hi[:,1]-lo[:,1]>1.14))
        nodes=[];idx=[]
        for face in tri[change]:
            for strip in split_grid(face.tolist(),0,XX):
                e=sum(u[0] for u in strip)/len(strip)
                rings=split_grid(strip,1,YY) if abs(e)>=39.499 and -122.0001<=e<168 else [strip]
                for ring in rings:
                    a=len(v)+len(nodes)
                    nodes.extend(ring)
                    idx.extend((a,a+j-1,a+j) for j in range(2,len(ring)))
        if nodes:v=np.vstack([v,nodes]);f=np.vstack([f[~change],idx])
    x,y,z=v.T
    h=delta(x,y)
    if m['name']=='Ground • Terraces':
        # Preserve the skyline above the retaining wall, including the upper
        # terrace. Only warp its buried footing where the sidewalk changes.
        h*=np.where((y>=9.98)&(abs(x)>52.97),clip((5.98-z)/4.72),1)
    if m['name']=='Ground • College Walk masonry':
        h*=clip((5.80-z)/5.17)
    if m['name'].startswith('Gate • '):
        # From a common plinth to its finial the upright stays plumb.
        # Top of jamb is unaffected by the treatment of the terrace.
        h=delta(x,y)
    v[:,2]+=h;v=np.round(v,3)
    a,b,c=v[f].transpose(1,0,2)
    f=f[(np.cross(b-a,c-a)**2).sum(1)>1.e-16]
    ids,i=np.unique(f.ravel(),return_inverse=True)
    m.update(vertices=v[ids].ravel().tolist(),indices=i.ravel().tolist())

def refine(scene):
    import walk_trees
    walk_trees.shift(scene,delta)
    for m in scene['meshes']:
        name=m['name']
        if name=='438 West 116th Street • Facade' and not m['collision'] and m['material'] in (
            'Ivory','Band','Ink','Glass0','Glass1','Glass2','Glass3','Steel'):
            # This NW corner has full-height first-floor openings on the old
            # flat block. Step the sills in bays to clear the rising sidewalk.
            # Do not touch the door, floor slabs, upper lights or lintels.
            a=np.array(m['vertices']).reshape(-1,3)
            x,y,z=a.T
            dz=np.select([(x<156)&(y> -21.45),(x<159.4)&(y> -21.4),(x<149)&(y> -23.9)],[.714,.417,.312],default=0.)
            a[:,2]+=dz*clip((2.833-z)/1.979)*(z>=.625)
            m['vertices']=a.round(3).ravel().tolist()
        if name in ('Ground • Terraces','Ground • College Walk masonry','Ground • Granite flights','Garden • College Walk',
                    'Garden • Front lawns','Garden • Fallen leaves','Garden • Chains','Ground • Lawns and walks') or name.startswith(('Gate • ','Garden • Walk')):
            reshape(m)
    for spot in scene['spawns']:
        if not spot['building'] and spot['z']<3:
            spot['z']=round(float(spot['z']+delta(spot['x'],spot['y'])),3)
    return scene

def publish(dist):
    text="""// Generated by src/college_grade.py in metres above the previous deck.
const [X,Y,H]=@TABLE@;
export function collegeGrade(x,y){
 if(x<=X[0]||x>=X.at(-1)||y<=Y[0]||y>=Y.at(-1)||Math.abs(x)<=39.5)return 0;
 const i=X.findIndex(s=>s>x)-1,j=Y.findIndex(s=>s>y)-1;
 const u=(x-X[i])/(X[i+1]-X[i]),v=(y-Y[j])/(Y[j+1]-Y[j]);
 return (1-u)*((1-v)*H[j][i]+v*H[j+1][i])+u*((1-v)*H[j][i+1]+v*H[j+1][i+1]);
}
"""
    (Path(dist)/'college-grade.js').write_text(text.replace('@TABLE@',json.dumps([X.tolist(),Y.tolist(),H.tolist()],separators=(',',':'))))
if __name__=='__main__':publish(sys.argv[1])
