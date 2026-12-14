"""Van Amringe Quadrangle and the path around the sycamore. Coordinates in metres."""
from math import sin, cos, pi, tau, sqrt, hypot
from random import Random
from pathlib import Path
import json
import numpy as np
from shapely import box as rect, Point, Polygon
from geom import group, box, cone, rod, ball, quad, poly, emit
from field import hedge, post, remove, sprigs
from landscape import bench, lathe
from landmarks import Frame, _text
from stonework import _capture
from axis import split

# NAVD88 - 40.50 m. Return to the existing building thresholds at the four
# boundaries. The raised temporary objects in the 2017 scan are not the lawn.
X=np.array([49.6,54,58,62,66,70,74,78,82,90,94,96,97.95])
Y=np.array([-130,-127,-116,-108,-99,-92,-89,-86,-82,-65,-51,-48,-45.5])
H=np.array([
 [0]*13,
 [0,-.4,-1.03,-1.04,-1.05,-1.05,-1.07,-1.09,-1.10,-1.10,-1.11,-.97,0],
 [0,-.24,-1.04,-.93,-.86,-.91,-1.05,-1.08,-1.06,-1.09,-1.11,-.98,0],
 [0,-.21,-.58,-.77,-.85,-.94,-1,-1.06,-1.08,-1.08,-1.11,-.94,0],
 [0,-.12,-.22,-.26,-.29,-.57,-.85,-1.06,-1.06,-1.05,-1.08,-.94,0],
 [0,-.29,-.42,-.54,-.66,-.80,-.95,-1.03,-1.029,-1.029,-1.06,-.94,0],
 [0,-.34,-.47,-.61,-.73,-.83,-.96,-1.03,-1.029,-1.029,-1.06,-.94,0],
 [0,-.12,-.16,-.39,-.61,-.75,-.89,-1.034,-1.029,-1.029,-1.055,-.93,0],
 [0,.10,.14,.11,0,-.37,-.81,-1.05,-1.045,-1.05,-1.055,-.91,0],
 [0,.11,.21,.24,.08,-.35,-.75,-1.04,-1.06,-1.05,-1.02,-.89,0],
 [0,.09,.12,.11,0,-.36,-.77,-1.02,-1.06,-1.04,-1.01,-.89,0],
 [0,.07,.07,.07,0,-.23,-.55,-.96,-1,-.99,-.93,-.78,0],
 [0]*13])
CX,CY=86.48,-89.38
Z=-1.017
def grade(x,y):
    i=np.clip(X.searchsorted(x)-1,0,len(X)-2)
    j=np.clip(Y.searchsorted(y)-1,0,len(Y)-2)
    u=(x-X[i])/(X[i+1]-X[i]);v=(y-Y[j])/(Y[j+1]-Y[j])
    d=(1-u)*(H[j,i]*(1-v)+H[j+1,i]*v)+u*(H[j,i+1]*(1-v)+H[j+1,i+1]*v)
    return np.where((x>X[0])&(x<X[-1])&(y>Y[0])&(y<Y[-1]),d,0.)
def level(x,y):
    if not X[0]<x<X[-1] or not Y[0]<y<Y[-1]:return 0.
    return float(grade(x,y))
def cut(faces,axis,v):
    out=[]
    for p in faces:
        if min(q[axis] for q in p)<v-1e-6 and max(q[axis] for q in p)>v+1e-6:out.extend(split(p,axis,v))
        else:out.append(p)
    return out

# Replace only two continuous sheets of the old paving between the buildings.
# Retain every triangle outside the cut, including the underside of the deck.
def deform(m):
    v=np.array(m['vertices']).reshape(-1,3)
    f=np.array(m['indices']).reshape(-1,3)
    t=v[f];lo=t.min(1);hi=t.max(1)
    use=(lo[:,0]<X[-1])&(hi[:,0]>X[0])&(lo[:,1]<Y[-1])&(hi[:,1]>Y[0])
    if not np.any(use):return
    if m['name']=='Ground • Terraces' and m['material'] in ['Ivory','CutStone','Copper','Granite']:
        keep=~np.all(((t[:,:,0]-85.9)**2+(t[:,:,1]+89)**2<3.51**2)&(t[:,:,2]<6.3),axis=1)
        f=f[keep];use=use[keep];t=t[keep];lo=lo[keep];hi=hi[keep]
        if not len(f):
            m['indices']=[];return
    simple=m['name']=='Ground • Terraces' and m['material'] in ['Pavers','Sidewalk']
    changed=use&((hi[:,0]-lo[:,0]>1.7)|(hi[:,1]-lo[:,1]>1.7))
    nodes=[];idx=[]
    for tri in t[changed]:
        pieces=[tri.tolist()]
        for dim,arr in enumerate((X,Y)):
            if simple:
                for q in arr[[0,-1]]:pieces=cut(pieces,dim,q)
            else:
                for q in np.unique(np.r_[arr,np.arange(arr[0],arr[-1],1.4)]):
                    pieces=cut(pieces,dim,q)
        for p in pieces:
            if len(p)<3:continue
            if simple and X[0]<sum(a[0] for a in p)/len(p)<X[-1] and Y[0]<sum(a[1] for a in p)/len(p)<Y[-1]:continue
            k=len(v)+len(nodes)
            nodes+=p;idx.extend((k,k+i-1,k+i) for i in range(2,len(p)))
    if simple:
        changed|=use&(lo[:,0]>=X[0])&(hi[:,0]<=X[-1])&(lo[:,1]>=Y[0])&(hi[:,1]<=Y[-1])
        xs=np.unique(np.round(np.r_[X,np.arange(X[0],X[-1],.83)],3))
        ys=np.unique(np.round(np.r_[Y,np.arange(Y[0],Y[-1],.87)],3))
        width=len(xs)
        for g in ([.012] if m['material']=='Pavers' else [0.,-.06]):
            base=len(v)+len(nodes)
            for j,b in enumerate(ys):
                for i,a in enumerate(xs):
                    c=len(v)+len(nodes);nodes.append((a,b,g))
                    if i and j:
                        ab=[(c-width-1,c-width,c),(c-width-1,c,c-1)]
                        idx.extend(ab if g>=0 else [u[::-1] for u in ab])
    if nodes:
        v=np.concatenate([v,nodes]);f=np.concatenate([f[~changed],np.array(idx).reshape(-1,3)])
    v[:,2]+=grade(v[:,0],v[:,1])
    v=v.round(3)
    a,b,c=v[f].transpose(1,0,2)
    f=f[(np.cross(b-a,c-a)**2).sum(1)>1.e-16]
    used,inv=np.unique(f.ravel(),return_inverse=True)
    m['vertices']=v[used].ravel().tolist();m['indices']=inv.tolist()

def grounds():
    # The rectangular access around the old plane tree is newer than the aerial.
    # OSM 666019307, 1511658686, 1511658687 and 225299250.
    sx,sy=-79.309,142.825
    group('Court • Mathematics')
    disc=Point(sx,sy).buffer(1.70,quad_segs=18)
    poly('Plant soil',disc,6.062,0)
    poly('Granite',disc.buffer(.108).difference(disc),6.026,.049)
    rng=Random(1754)
    for j in range(19):
        a=j*tau/19+rng.random()*.125
        r=rng.uniform(.91,1.56)
        rod('Bark',(sx+.298*cos(a),sy+.298*sin(a),6.168),(sx+r*cos(a+.145),sy+r*sin(a+.145),6.04),rng.uniform(.032,.083),5)
    for i in range(2):
        x1,x2=-86.2,-70.83
        y=135.36+i*15.82
        for z in [y-.875,y+.875]:
            box('Granite',.5*(x1+x2),z,6.027,x2-x1,.152,.047)
        box('Path',.5*(x1+x2),y,6.015,x2-x1,1.60,.028)
    for x in (-71.82,-69.93):
        box('Granite',x,143.38,6.027,.155,17.42,.048)
    for y in (128.55,157.9):
        post(-86.36,y,6.05,4.2)
    for y in (139.18,147.57):
        for x in [-85.42,-72.49]:
            bench(x,y,6.096,pi/2 if x<-80 else -pi/2)
    # Dressed joints and paving around the southern court.
    group('Court • Van Amringe walks')
    for x1,x2,y in [(50.45,76.2,-86.55),(50.45,76.2,-89.96),(51.8,75.05,-107.75),(57.33,75.1,-125.26)]:
        box('Granite',.5*(x1+x2),y,.025,x2-x1,.152,.036)
    for x,lo,hi in [(77.22,-126,-97.3),(80.56,-126,-97.3),(93.04,-126,-97.3),(77.23,-82,-49.45),(80.47,-81,-49.45),(93.06,-81,-49.45)]:
        box('Granite',x,(lo+hi)/2,.026,.153,hi-lo,.032)
    for i in range(8):
        a=i*tau/8
        for j in range(4):
            r=4.55+j*.143
            for k in range(11):
                a0=a+k*tau/88;a1=a0+tau/88-.002
                def at(d,b):return (CX+d*cos(b),CY+d*sin(b),.028)
                quad('Path' if j else 'Band',at(r,a0),at(r+.132,a0),at(r+.132,a1),at(r,a1))
    # Two slabs on the northern edge echo the stone seating visible
    # in the Hartley reference photograph. Retain an opening at the path.
    from field import seat
    for x in [82.38,90.86]:seat(x,-82.60,.018,-1)
    for x,y in [(74.72,-85.66),(74.3,-91.96),(80.36,-96.15),(92.5,-96.38),(80.82,-81.77),(92.55,-81.53),(80.3,-125.35),(92.94,-125.24),(51.1,-83.43),(51.1,-52.55),(74.66,-54.8)]:
        post(x,y,.057,3.93)
    for x in [76.04,96.55]:
        for y in [-61.4,-72.36,-78.31,-99.21,-108.7,-120.65]:
            bench(x,-58.45 if x>90 and y==-61.4 else y,.058,pi/2 if x<90 else -pi/2)
    for x in (56.8,64.2,70.41):
        bench(x,-86.04,.049,0)
    # Shrub bands bounding the quad. Same lists drive the close-up WebGL beds.
    group('Garden • Quadrangle privet')
    for x,y,length,w,h,z,side in EDGES:hedge(x,y,length,w,h,z,rng,side)
EDGES=[(51.12,-66.81,32.8,.75,.77,.086,False),(73.84,-67.17,33.74,.74,.8,.08,False),
       (62.24,-84.77,22.48,.91,.79,.08,True),(62.18,-91.25,22.33,.85,.74,.08,True),
       (62.54,-105.08,22.6,.81,.76,.084,True),(73.84,-98.27,12.9,.7,.73,.084,False),
       (86.43,-95,10.66,.85,.74,.09,True),(86.39,-80.48,10.37,.82,.74,.126,True),
       (81.32,-66.09,28,.69,.73,.114,False),(92.22,-66.09,28,.69,.76,.114,False),
       (86.40,-52.04,10.47,.76,.70,.114,True),
       (81.45,-101.11,11.1,.72,.82,.084,False),(92.45,-101.11,11.1,.76,.82,.084,False),
       (82.47,-117.5,14.81,.74,.68,.088,False),(92.48,-117.5,14.8,.74,.72,.088,False),
       (87.55,-125.5,9.35,.74,.77,.088,True)]


# Schematized bronze portrait after the public outdoor memorial. It is part
# of the static plinth, not an actor. The bust looks north toward Hamilton.
def bust():
    a='Garden Bronze';b='Garden Patina';d='Garden recess';h='Garden Highlight'
    cone('Garden obsidian',CX,CY,Z+.448,.35,.35,.102,32,True)
    cone('Garden obsidian',CX,CY,Z+.55,.277,.269,1.514,32,True)
    lathe(CX,CY,Z,[(.34,.54,b),(.293,.575,d),(.293,.629,a),(.279,.64,a),(.271,2.04,d),
         (.281,2.06,b),(.28,2.1,b),(.221,2.117,h),(.179,2.22,b),(.162,2.264,a),(.258,2.306,a),(.01,2.306,a)],42)
    def part(m,u,v,z,r,t,l):
        ball(m,CX+u,CY+v,Z+z,r,t,l,12)
    def line(m,p,q,r):
        rod(m,(CX+p[0],CY+p[1],Z+p[2]),(CX+q[0],CY+q[1],Z+q[2]),r,7)
    rows=[(2.303,.334,.155),(2.351,.419,.182),(2.6,.43,.172),(2.671,.352,.155),(2.765,.172,.126),(2.825,.131,.12)]
    for (z,r,t),(z1,r1,t1) in zip(rows,rows[1:]):
        n=36
        def pt(i,zz,rr,tt):
            u=tau*i/n
            return (CX+rr*cos(u),CY+tt*sin(u),Z+zz)
        for j in range(n):quad(a,pt(j,z,r,t),pt(j+1,z,r,t),pt(j+1,z1,r1,t1),pt(j,z1,r1,t1))
    part(a,0,0,2.809,.12,.115,.15)
    part(a,0,.01,3.067,.159,.164,.202)
    part(a,0,.052,2.97,.143,.144,.159)
    part(a,0,.104,2.88,.092,.107,.087)
    part(b,0,.197,2.977,.033,.045,.05)
    line(a,(0,.169,3.058),(0,.217,2.97),.023)
    part(d,0,.193,2.925,.074,.014,.016)
    for s in (-1,1):
        part(a,s*.145,0,3.008,.033,.038,.068)
        part(d,s*.064,.161,3.014,.036,.013,.014)
        line(h,(.022*s,.17,3.047),(.111*s,.138,3.056),.015)
        line(a,(.015*s,.213,2.946),(.106*s,.151,2.909),.023)
        part(b,.319*s,.004,2.576,.131,.166,.102)
        line(b,(.16*s,.069,2.783),(-.171*s,.178,2.362),.039 if s==1 else .052)
        for j in range(4):
            line(a,(s*(.22+.038*j),.109,2.67-j*.009),(s*(.28+.036*j),.107,2.352),.013)
        for j in range(8):
            line(b,(s*(.017+.014*j),.176-.005*j,2.968),(.01*s*j,.186-.002*j,2.816+.006*j),.009)
    part(a,0,.154,2.679,.054,.052,.057)

def memorial():
    group('Court • Van Amringe Memorial')
    s='Garden ashlar';l='Garden lip';d='Garden shadow'
    t='Garden slate';u='Garden shingles'
    def disk(m,z,r,r2,h,n=80,solid=False):cone(m,CX,CY,Z+z,r,r2,h,n,solid)
    for i in range(3):
        r=4.49-.464*i;z=.144*i+.008
        disk(s,z-.02,r,r,.164,100,True)
        lathe(CX,CY,Z,[(r+.002,z+.091,d),(r+.002,z+.113,l),(r+.012,z+.136,l),(r-.004,z+.146,l),(r-.068,z+.146,s)],100)
        for j in range(30):
            a=(j+(i%2)*.5)*tau/30
            rod(d,(CX+(r-.465)*cos(a),CY+(r-.465)*sin(a),Z+z+.144),
                (CX+r*cos(a),CY+r*sin(a),Z+z+.144),.006,4)
    disk('Terrazzo',.439,2.70,2.70,.012)
    for j in range(10):
        a=tau*(j+.5)/10
        x=CX+2.865*cos(a);y=CY+2.865*sin(a)
        cone(s,x,y,Z+.45,.287,.235,4.45,18,True)
        lathe(x,y,Z,[(.379,.446,d),(.379,.515,l),(.395,.542,l),(.362,.575,s),(.322,.589,d),
           (.307,.615,l),(.323,.637,l),(.319,.677,s),(.295,.69,s),(.28,1.37,s),(.242,4.58,d),
           (.253,4.60,l),(.267,4.62,d),(.253,4.65,s),(.26,4.736,l),(.325,4.812,l),
           (.332,4.858,d),(.30,4.88,s)],28)
        box(l,x,y,Z+4.914,.746,.749,.105,a)
        box(d,x,y,Z+4.981,.715,.715,.044,a)
    # Concave coffered soffit, bronze fitting, projecting cornice and dentils.
    lathe(CX,CY,Z,[(.008,6.08,d),(.65,6.024,d),(1.23,5.855,s),(1.82,5.596,s),(2.38,5.052,s),(2.446,4.982,d),
      (3.122,4.982,s),(3.14,5.058,l),(3.133,5.10,d),(3.079,5.12,s),(3.079,5.48,l),
      (3.206,5.493,d),(3.228,5.633,s),(3.347,5.665,d),(3.361,5.713,l),
      (3.495,5.784,l),(3.496,5.853,s),(3.401,5.89,t),(2.8,5.89,t)],100)
    for j in range(120):
        a=tau*j/120
        box(l,CX+3.24*cos(a),CY+3.24*sin(a),Z+5.568,.134,.088,.13,a)
    for r,h in [(2.36,5.075),(1.84,5.58),(1.23,5.848),(.653,6.02)]:
        lathe(CX,CY,Z,[(r-.045,h,d),(r,h-.042,l),(r+.04,h-.023,s)],60)
    for j in range(24):
        a=j*tau/24
        for (r,h),(r1,h1) in [((.65,6.02),(1.23,5.848)),((1.23,5.848),(1.84,5.58)),((1.84,5.58),(2.36,5.075))]:
            rod(s,(CX+r*cos(a),CY+r*sin(a),Z+h),(CX+r1*cos(a),CY+r1*sin(a),Z+h1),.022,5)
    disk('Garden Bronze',4.96,.024,.024,1.15,10)
    disk('Garden Bronze',4.88,.261,.082,.125,24)
    ball('Glow',CX,CY,Z+4.873,.235,.235,.124,20)
    # The words follow the radius of the frieze. Unreadable portions are
    # intentionally blank rather than inventing a dedication.
    for center,words in [(pi,'EXAMPLE AND INSPIRATION'),(pi/2,'JOHN HOWARD VAN AMRINGE')]:
        for i,ch in enumerate(words):
            if ch==' ':continue
            a=center+(i-(len(words)-1)/2)*.061
            f=Frame(CX+3.082*cos(a),CY+3.082*sin(a),Z,a+pi*.5)
            _text(f,ch,0,-.004,5.298,.145 if ch not in 'I' else .055,.225,'Garden shadow')
    # Roof section taken at 20 cm intervals. Offset overlapping scale courses.
    R=[0,.28,.4,.7,1.,1.3,1.6,1.9,2.1,2.3,2.5,2.7,2.87]
    Ht=[7.15,6.93,6.74,6.65,6.57,6.45,6.30,6.12,5.93,5.72,5.43,5.10,4.87]
    lathe(CX,CY,0,[(r,z,t) for r,z in zip(R[::-1],Ht[::-1])],96)
    for j in range(14):
        a0=j*1.433/14;a1=(j+1)*1.433/14
        count=max(12,round(56*cos(a0)))
        for i in range(count):
            def pt(p,c):
                a=tau*(i+p+.5*(j%2))/count
                r=2.84*cos(c)
                return CX+(r+.012)*cos(a),CY+(r+.012)*sin(a),float(np.interp(r,R,Ht))+.012+.017*(a1-c)/.103
            A=pt(.04,a0);B=pt(.5,a0-.018);C=pt(.96,a0)
            E=pt(.027,a1+.011);F=pt(.5,a1+.011);G=pt(.973,a1+.011)
            m=u if (i*13+j*7)%5 else s
            quad(m,A,B,F,E);quad(m,B,C,G,F)
    disk(l,7.734,.344,.261,.112,44)
    disk(s,7.843,.237,.137,.123,40)
    ball(l,CX,CY,Z+8.032,.132,.132,.138,20)
    for i in range(36):
        a=tau*i/36
        f=Frame(CX+3.321*cos(a),CY+3.321*sin(a),Z,a+pi*.5)
        for k in [-2,-1,0,1,2]:
            rod(l,f.p(.018*k,0,5.89),f.p(.067*k,-.039,6.154-.033*abs(k)),.028,5)
        ball(s,*f.p(.265,0,5.98),.068,.056,.065,7)
    bust()

def doorsteps():
    group('Court • Residence landings')
    for y in (-67.532,-113.879):
        for i in range(6):
            x=95.52+.402*i
            top=-.865+i*.173
            box('CutStone',x+.194,y,(top-1.09)*.5,.433,3.42,1.09+top,collision=True)
            box('Ivory',x+.18,y,top+.008,.404,3.44,.016)
            box('Shade',x-.025,y,top-.036,.014,3.38,.023)
            for v in (-.89,.619):box('Band',x+.18,y+v,top+.017,.39,.013,.003)
            for v in (-1.9,1.9):
                box('Limestone',x+.202,y+v,(top-.79)*.5,.407,.355,1.43+top,collision=True)
                box('Ivory',x+.199,y+v,top+.349,.44,.436,.074)
        for sign in (-1,1):
            for u in (95.77,96.79,97.81):
                z=(u-95.77)*.427-.854
                rod('Dark steel',(u,y+1.87*sign,z+.25),(u,y+1.87*sign,z+.94),.022,7)
            rod('Dark steel',(95.68,y+1.87*sign,.044),(97.94,y+1.87*sign,1.007),.035,10)

MATERIALS={'Garden ashlar':'c5c0b3','Garden lip':'d6cfbf','Garden shadow':'746d62','Garden shingles':'aba89e',
   'Garden slate':'827d72','Garden Bronze':'463e32','Garden Patina':'4a574a','Garden Highlight':'827459',
   'Garden recess':'292521','Garden obsidian':'282524'}
def refine(scene, defer_trees=False):
    import canopy_garden
    scene['materials'].update({k:list(bytes.fromhex(v)) for k,v in MATERIALS.items()})
    with _capture() as parts:grounds()
    scene['meshes'].extend(parts.values())
    for m in scene['meshes']:
        name=m['name']
        if name.startswith(('Ground •','Garden •','Court • Van Amringe walks')) and name not in ('Garden • Trunks','Garden • Crowns'):
            deform(m)
    scene['meshes']=[m for m in scene['meshes'] if m['indices']]
    with _capture() as parts:
        memorial()
        # Final residence steps are supplied by east_residences at the surveyed doors.
    scene['meshes'].extend(parts.values())
    if not defer_trees:canopy_garden.shift_grade(scene,level)
    print('Van Amringe',len(parts),'materials',sum(len(m['indices'])//3 for m in parts.values()),'triangles')
    return scene

def publish(dist):
    # Runtime hedge placement uses the same controls as the graded, baked surface.
    raw=json.dumps([X.tolist(),Y.tolist(),H.tolist(),EDGES],separators=(',',':'))
    text='// Generated by src/garden.py. Local elevation corrections in metres.\n'
    text+='const [X,Y,H,edges]='+raw+';\n'
    text+="""export {edges};
export function quadGrade(x,y){
 if(x<=X[0]||x>=X.at(-1)||y<=Y[0]||y>=Y.at(-1))return 0;
 const i=X.findIndex(t=>x<t)-1,j=Y.findIndex(t=>y<t)-1;
 const u=(x-X[i])/(X[i+1]-X[i]),v=(y-Y[j])/(Y[j+1]-Y[j]);
 return (1-u)*(H[j][i]*(1-v)+H[j+1][i]*v)+u*(H[j][i+1]*(1-v)+H[j+1][i+1]*v);
}
"""
    (Path(dist)/'quad-grade.js').write_text(text)
if __name__=='__main__':
    import sys
    publish(sys.argv[1])
