# Blender 5.3. Geometry is in centimetres. All colours, curves, tread and
# stitching are drawn procedurally here with no external textures or meshes.
import bpy, math, struct, sys, json, random, pathlib, os
from mathutils import Vector as V
from math import sin, cos, sqrt, pi, exp
here=pathlib.Path(__file__).resolve().parent
tau=2*pi
random.seed(42)
bpy.ops.wm.read_factory_settings(use_empty=True)
pos=[];faces=[];colors=[]
def col(value,fac=1.0):
    if isinstance(value,str): value=bytes.fromhex(value.strip('#'))
    return tuple(round(max(0,min(255,j*fac))) for j in value)
def pt(p,color):
    pos.append(tuple(p)); colors.append(col(color)); return len(pos)-1
def tri(a,b,c,flip=False):
    if flip:b,c=c,b
    if (V(pos[b])-V(pos[a])).cross(V(pos[c])-V(pos[a])).length_squared>1e-13: faces.append((a,b,c))
def join(rows,flip=False,closed=False,caps=False):
    for low,high in zip(rows,rows[1:]):
        for i in range(len(low) if closed else len(low)-1):
            j=(i+1)%len(low);tri(low[i],low[j],high[j],flip);tri(low[i],high[j],high[i],flip)
    if caps:
        for ring,rev in [(rows[0],True),(rows[-1],False)]:
            center=pt(sum((V(pos[k]) for k in ring),V())/len(ring),colors[ring[0]])
            for j,k in enumerate(ring):tri(k,ring[(j+1)%len(ring)],center,rev!=flip)
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def fit(xs,ys,x):
    if x<=xs[0]:return ys[0]
    if x>=xs[-1]:return ys[-1]
    k=next(i for i in range(len(xs)-1) if x<=xs[i+1])
    def d(i):return (ys[i+1]-ys[i])/(xs[i+1]-xs[i])
    def m(i):
        if i==0:return d(0)
        if i==len(xs)-1:return d(i-1)
        a,b=d(i-1),d(i)
        return 2*a*b/(a+b) if a*b>0 else 0
    h=xs[k+1]-xs[k];t=(x-xs[k])/h
    return lerp(ys[k],ys[k+1],t*t*(3-2*t))+h*t*(1-t)*((1-t)*m(k)-t*m(k+1))
def path(points,n):
    p=[V(q) for q in points];o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for j in range(n):
            t=j/n;o.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))
    return o+[p[-1]]
def tube(curve,r,color,n=6,flat=1,up=(0,0,1),end=True):
    rows=[];base=V(up)
    for j,p in enumerate(curve):
        p=V(p);t=(V(curve[min(j+1,len(curve)-1)])-V(curve[max(0,j-1)])).normalized()
        base-=t.dot(base)*t
        if base.length<.0001:base=t.orthogonal()
        base.normalize();y=t.cross(base)
        width=r(j/(len(curve)-1)) if callable(r) else r
        ring=[]
        for k in range(n):
            a=k*tau/n
            ring.append(pt(p+width*(base*flat*cos(a)+y*sin(a)),col(color,.95+.05*cos(a))))
        rows.append(ring)
    join(rows,closed=True,caps=end)
def torus(center,a,b,r,w,c,n=14,m=5):
    # tube on a closed curve
    tube([center+r*(a*cos(tau*j/n)+b*sin(tau*j/n)) for j in range(n+1)],w,c,m,up=a.cross(b),end=False)
def disk(center,a,b,r,color,n=10):
    mid=pt(center,col(color,.64))
    edge=[pt(center+r*(a*cos(tau*k/n)+b*sin(tau*k/n)),color) for k in range(n)]
    for i in range(n):tri(mid,edge[i],edge[(i+1)%n])
# Medial arch and oblique toe box. Right foot has +Y lateral and -Y medial.
X=[-6.5,-6.32,-5.88,-5.2,-4.2,-2,0,3,6,9,11,13,15.5,17,18,18.84,19.32,19.5]
Y=[0,1.18,2.33,3.18,3.8,4.25,4.32,4.12,4.22,4.78,5,4.92,4.53,3.92,3.12,2.15,1.25,0]
C=[0,0,0,-.02,-.025,-.03,.01,.18,.36,.28,.09,-.16,-.47,-.68,-.83,-.95,-1,-1]
def cross(x):
    w=fit(X,Y,x)
    if x< -6.32:w=1.18*sqrt(max(0,(x+6.5)/.18))
    elif x>19.32:w=1.25*sqrt(max(0,(19.5-x)/.18))
    return w,fit(X,C,x)
def rise(x):return .51*smooth(-3,-6.5,x)+1.43*smooth(13.5,20.3,x)**1.34
def sole(x):return 2.91-.98*smooth(-.5,13,x)+.89*rise(x)+.27*smooth(17,19.5,x)
def outline(a,shrink=0):
    x=6.5+13*cos(a);w,c=cross(x)
    return x-shrink*cos(a),c+(1 if a<pi else -1)*w*(1-shrink*.225)
NAVY='233748';INK='1b2831';BLUE='557886';ICE='9cb9ba';MOSS='a9b4ac';SAND='bdb6a8';LINEN='e3dfd1';MESH='d7d6cc';SNOW='f7f4e9';CLAY='bf683d';GOLD='dca866';GRIP='413b35'
# Chamfered outsole flange, heel crash pad and stepped dual-density foam.
rows=[]
for h,shrink,color in [(.31,.43,GRIP),(.33,.20,GRIP),(.42,.09,'3e3c35'),(.69,.06,'4d4840'),(.73,.07,INK),(.77,.18,INK),(.80,.07,'bcb39f'),(.89,.02,LINEN),(1.07,0,'f5f2e9'),(1.18,.045,'cac7bc'),(1.23,.11,'b8b6ae'),(1.26,.12,LINEN),(1.34,.07,'eeeae0'),(1.53,.1,'f4f0e6'),(1.66,.12,'e5e1d2'),(1.73,.17,'d0ccbe'),(1.79,.23,'958b7d'),(1.82,.34,'888478')]:
    ring=[]
    for i in range(88):
        a=i*tau/88;x,y=outline(a,shrink)
        z=rise(x)+h if h<.78 else lerp(rise(x)+.77,sole(x),(h-.77)/1.05)
        ring.append(pt((x,y,z),col(color,.985+.023*random.random())))
    rows.append(ring)
join(rows,closed=True)
# Bottom cap split across width so flex follows the rocker.
top=rows[-1]
for j in range(44):
    tri(top[j],top[j+1],top[(-j-1)%88]);tri(top[j],top[(-j-1)%88],top[-j])
bottom=rows[0]
for j in range(44):
    tri(bottom[j],bottom[j+1],bottom[(-j-1)%88],True);tri(bottom[j],bottom[(-j-1)%88],bottom[-j],True)
# Stepped rubber traction blocks with drainage gap through the centre.
for j in range(15):
    for s in [-1,1]:
        mid=-5.45+j*1.705;layers=[]
        for z,pad,c in [(0,.81,GRIP),(.069,.94,'5d5547'),(.21,1,'534a3e'),(.415,1,'2e2c27')]:
            ring=[]
            for dx,v in [(-.7,.17),(-.55,.056),(.57,.056),(.75,.17),(.75,.83),(.58,.95),(-.56,.95),(-.71,.82)]:
                x=mid+dx*pad-.28*(v-.52);w,off=cross(x)
                y=off+s*w*(.5+(v-.5)*pad)
                ring.append(pt((x,y,z+rise(x)),c))
            layers.append(ring)
        join(layers,flip=s<0,closed=True,caps=True)
# The last is a variable superellipse through 18 fitted stations.
hx=[-6.24,-5.99,-5.54,-4.69,-3.45,-1.3,.9,2.89,3.95,5.5,7.6,10,12.4,14.7,16.7,17.8,18.6,19,19.19]
hz=[3.39,6.32,9.25,10.27,10.35,9.52,9.59,10.08,10.21,9.32,7.98,6.63,5.89,5.49,5.13,4.88,4.54,4.07,3.74]
def shoe(x,u,s,lift=0):
    # u goes from the welt over either side to the centre line.
    a=u*pi/2
    w,c=cross(x);w=max(.01,w-.29)
    y=w*(max(0,cos(a))**.69)*(1-.156*sin(a)**2+.032*sin(2*a))
    y-=.56*smooth(.1,.7,u)*cos(a)*exp(-((x-5.6)/3.2)**2)*(1 if s<0 else .36)
    z=lerp(sole(x)-.29,fit(hx,hz,x),max(0,sin(a))**.95)
    return V((x,c+s*(y+lift*cos(a)),z+lift*sin(a)))
def normal(x,u,s):
    v=(shoe(x,u+.002,s)-shoe(x,u-.002,s)).cross(shoe(x+.006,u,s)-shoe(x-.006,u,s))
    return v.normalized()*s
def patch(s,stations,color,lift,div=4,noise=0):
    rows=[]
    for x,a,b in stations:
        b=min(1,b)
        row=[]
        for j in range(div+1):
            u=lerp(a,b,j/div);d=lift+.028*sin(pi*j/div)
            factor=(.82 if j==0 else .91 if j==div else 1.)+noise*(random.random()-.5)
            row.append(pt(shoe(x,u,s,d),col(color,factor)))
        rows.append(row)
    join(rows,s<0)
def ribbon(s,knots,colr,d=.095,n=4,div=4):
    line=path(knots,n)
    patch(s,line,colr,d,div,.06)
    return line
for s in [-1,1]:
    rows=[]
    xx=sorted(set(hx+[round(-5.72+.34*i,3) for i in range(73)]))
    for x in xx:
        ring=[]
        for j in range(18):
            u=j/17
            k=.89+.08*sin(pi*u)+.095*(random.random()-.5)
            if x<2:k*=.93
            if 4<x<13:k*=1-.145*smooth(.59,.85,u)
            ring.append(pt(shoe(x,u,s),col(MESH,k)))
        rows.append(ring)
    join(rows,s<0)
    # Lateral suede foxing and heel counter.
    heel=ribbon(s,[(-6.20,0,.93),(-5.93,.03,.79),(-5,.03,.63),(-3,.03,.49),(-1,.03,.38),(2.5,.02,.27),(5,.022,.125),(7,.035,.06)],SAND,.114)
    cap=ribbon(s,[(-6.18,.15,.98),(-5.82,.28,.95),(-4.75,.4,.91),(-3.55,.45,.81),(-2.04,.5,.669),(-1,.555,.59)],NAVY,.176)
    toe=ribbon(s,[(9.4,.04,.07),(12,.035,.22),(14.5,.05,.34),(16,.075,.45),(17.3,.078,.60),(17.88,.06,.784),(18.09,.055,.903),(18.17,.052,1),(18.70,.052,1),(19.188,.052,1)],SAND,.116)
    # Curved quarter-panel sweeps anchored into the eyestay.
    wing=ribbon(s,[(-1.5,.11,.123),(.4,.145,.26),(3,.23,.475),(4.21,.387,.517),(4.86,.481,.51)],BLUE,.178)
    for x in [7.35,9.05]:
        ribbon(s,[(x-4,.067,.079),(x-2.4,.09,.225),(x-1.2,.26,.52),(x-.38,.486,.65),(x,.63,.654)],ICE,.152)
    trim=ribbon(s,[(-4.4,.19,.219),(-2.5,.18,.253),(.36,.125,.2),(2.7,.064,.137),(4.7,.045,.069)],CLAY,.165)
    # Raised foxing and quarter-panel thread.
    for line,tint in [(toe,LINEN),(wing,'bfc7bb')]:
        seam=[shoe(x,b-.025,s,.214 if line is wing else .167) for x,a,b in line if b-a>.11 and (line is wing or x<18.12)]
        tube(seam,.024,tint,4)
    # Tongue and suede eyestay
    stay=ribbon(s,[(2.9,.51,.658),(3.85,.434,.732),(5.42,.456,.783),(8.2,.493,.8),(10.27,.499,.822),(12.4,.52,.845),(13.52,.69,.814)],'aaa99e',.256,4)
    tube([shoe(x,a+.026,s,.309) for x,a,b in stay],.026,LINEN,4)
    tongue=ribbon(s,[(2.78,.714,1),(3.35,.681,1),(4.5,.664,1),(7,.69,1),(10,.706,1),(12.55,.735,1),(13.54,.761,1)],LINEN,.145,4)
    for x in [4.22,5.83,7.49,9.15,10.82,12.39]:
        u=.646+.008*(x-4)
        p=shoe(x,u,s,.32)
        a=(shoe(x+.07,u,s)-shoe(x-.07,u,s)).normalized();b=normal(x,u,s).cross(a).normalized()
        disk(p,a,b,.237,INK,12)
        torus(p,a,b,.231,.049,NAVY if x<5 else '8d8a7f',11,5)
    # Vent holes pressed into forefoot mesh, grouped along the last.
    for j in range(5):
        for k in range(5):
            x=13.5+.71*j+.08*k;u=.957-.081*k
            p=shoe(x,u,s,.062);a=(shoe(x+.07,u,s)-shoe(x-.07,u,s)).normalized()
            b=normal(x,u,s).cross(a).normalized()
            disk(p,a,b,.084,'817e76',7)
    for j in range(4):
        for k in range(3):
            x=9.4+j*.768+k*.042;u=.32+.071*k
            p=shoe(x,u,s,.054);a=(shoe(x+.07,u,s)-shoe(x-.07,u,s)).normalized()
            b=normal(x,u,s).cross(a).normalized()
            disk(p,a,b,.068,'8b9087',6)
# Curved end caps close the last beneath both foxing patches.
for x,dir in [(-6.24,-1),(19.19,1)]:
    ring=[]
    for s in (1,-1):
        for j in (range(18) if s==1 else range(16,-1,-1)):
            ring.append(shoe(x,j/17,s,0))
    edge=[];xshift=.171*dir
    anchor=shoe(x,1,1);anchor.z=.55*anchor.z+.45*shoe(x,0,1).z
    for a in (0, .3, .66, .89):
        row=[]
        for p in ring:
            q=p.lerp(anchor,a);q.x+=xshift*sin(a*pi*.5)
            row.append(pt(q,col(SAND if dir==1 else NAVY,.92+.06*a)))
        edge.append(row)
    join(edge,flip=dir<0,closed=True,caps=False)
    center=pt(anchor+V((xshift,0,0)),SAND if dir==1 else NAVY)
    for j,k in enumerate(edge[-1]):tri(k,edge[-1][(j+1)%len(ring)],center,dir<0)
# Flat waxed laces with alternating crossings.
holes=[4.22,5.83,7.49,9.15,10.82,12.39]
for j,x in enumerate(holes):
    for s in ([1,-1] if j+1<len(holes) else [1]):
        rope=[]
        for i in range(19):
            t=i/18;v=lerp(x,holes[min(j+1,5)],t);u=.646+.008*(v-4)
            if j==5:v+=.37*sin(t*pi)
            f=s if t<=.5 else -s
            p=shoe(v,1.-abs(1.-2*t)*(1.-u),f,.324)
            p.z+=(.13+(.215 if s==1 else .018))*sin(pi*t)
            rope.append(p)
        tube(rope,lambda t:.172+.051*sin(pi*t),SNOW,7,.435)
# Tongue woven tab and contrasting bar tacks.
for s in [-1,1]:
    patch(s,[(x,.853,1) for x in [3.03,3.21,3.48,3.77,4.04]],NAVY,.268,4)
    for x in [3.27,3.56]:patch(s,[(x,.921,1),(x+.094,.921,1)],GOLD,.325,2)
# Tied bow, lace tails and dipped aglets.
for s in [-1,1]:
    q=1. if s<0 else -.4
    bow=[(4.7,0,10.43),(4.83,s*1.16,10.68),(4.53+.54*q,3.06*s,10.38),(4.15+.7*q,3.97*s,9.94),(3.83+.66*q,4.04*s,9.84),(3.75+.61*q,3.41*s,10.13),(4.04,1.82*s,10.52),(4.64,.24*s,10.56)]
    tube(path(bow,4),.176,LINEN,7,.46)
    tube(path([(4.22,2.34*s,9.18),(4.3,1.8*s,10.06),(4.68,.32*s,10.59)],5),.148,SNOW,7,.56)
    tail=path([(4.64,.16*s,10.76),(5.5,1.6*s,10.32),(6.18+q*.3,3.12*s,9.06),(6.87+.23*q,3.72*s,7.98),(7.13+.38*q,4.2*s,6.87)],5)
    tube(tail,.14,LINEN,7,.534)
    tube(tail[-4:],.104,CLAY,6)
tube([(4.3,0,10.54),(4.54,0,10.64),(4.88,0,10.62),(5.02,0,10.51)],.307,LINEN,9)
# Layered roll at ankle opening. Ribbed athletic sock, short cuff with twin
# woven stripes. Seat buried under facing so it stays continuous during roll.
rows=[]
for rx,ry,h,c in [(4.29,3.27,5.65,'677874'),(4.51,3.74,6.59,'899c98'),(4.68,3.94,7.21,'aab0a7'),(4.85,3.998,7.49,'c3c2b9'),(4.68,3.97,8.21,MOSS),(4.55,3.88,8.55,'c8c8bf'),(4.39,3.79,8.71,'e5e0d7'),(4.22,3.70,8.76,LINEN),(3.97,3.50,8.68,'a19e96'),(3.8,3.39,8.5,NAVY),(3.59,3.23,8.11,INK)]:
    ring=[]
    for i in range(60):
        a=tau*i/60
        ring.append(pt((-.44+rx*cos(a),ry*sin(a),h+1.19*cos(a)**2+.35*max(0,-cos(a))),c))
    rows.append(ring)
join(rows,closed=True)
rows=[]
for z,rx,ry,c in [(7.1,4,3.48,'8b887c'),(8.55,4.18,3.67,'a9a499'),(9.83,4.08,3.58,'c8c3b5'),(10.6,4,3.53,'e8e7de'),(11,4.16,3.64,LINEN),(11.22,4.07,3.56,SNOW),(11.71,4.14,3.57,LINEN),(11.84,4.18,3.62,SNOW),(11.88,4.19,3.63,BLUE),(12.29,4.21,3.66,BLUE),(12.33,4.21,3.66,LINEN),(12.6,4.25,3.71,LINEN),(12.64,4.25,3.71,NAVY),(12.84,4.27,3.72,NAVY),(12.88,4.29,3.74,LINEN),(13.32,4.34,3.79,SNOW),(13.53,4.34,3.77,LINEN),(13.65,4.19,3.67,'cac7bd'),(13.64,3.74,3.24,'8a8a83'),(13.31,3.14,2.64,'3e4442')]:
    ring=[]
    for i in range(96):
        a=i*tau/96;q=.038*(-1)**i
        twist=.13*sin(a*3+z*.17)+.04*cos(a*6+z*.4)
        ring.append(pt((-.15+(rx+q)*cos(a),(ry+q)*sin(a),z+twist),col(c,.956+.938*q+.013*random.random())))
    rows.append(ring)
join(rows,closed=True)
# Exterior heel webbing closes the counter join behind the pull tab.
strap=[]
for h,x,w in [(2.89,-6.21,1.14),(3.56,-6.46,1.48),(4.43,-6.42,1.56),(5.31,-6.31,1.55),(6.23,-6.16,1.49),(7.27,-6.03,1.34),(8.7,-5.69,1.27),(9.58,-5.45,1.17),(10.21,-4.91,1.)]:
    strap.append([pt((x+.47*(i/5)**2,w*i/5,h),col(NAVY,1.09-.084*abs(i)/5)) for i in range(-5,6)])
join(strap,True)
# Woven heel grab and contrast keeper over the rear counter.
for x,w,c in [(-5.58,.68,NAVY),(-5.747,.135,CLAY)]:
    grab=[(x-.44,0,5.),(x-.25,0,7.28),(x,0,9.34),(x-.11,0,10.51),(x+.02,0,10.94),(x+.31,0,10.85),(x+.6,0,10.3),(x+1.06,0,9.63)]
    tube(path(grab,4),w,c,8,.19 if c==NAVY else .36,up=(1,0,0))
# Remove unused vertices and store topology as indexed triangles.
active=sorted(set(v for face in faces for v in face))
reindex={j:i for i,j in enumerate(active)}
faces=[tuple(reindex[k] for k in f) for f in faces]
pos=[pos[i] for i in active];colors=[colors[i] for i in active]
mesh=bpy.data.meshes.new('Court | right foot, centimetre last')
mesh.from_pydata(pos,[],faces);mesh.update()
for face in mesh.polygons:face.use_smooth=True
attr=mesh.color_attributes.new(name='Textiles',type='BYTE_COLOR',domain='POINT')
for p,c in zip(attr.data,colors):p.color_srgb=tuple(k/255 for k in c)+(1,)
left=bpy.data.objects.new('Court 42 | medial',mesh);bpy.context.collection.objects.link(left)
left.scale=(1,-1,1);left.location.y=-6.5
right=bpy.data.objects.new('Court 42 | lateral',mesh);bpy.context.collection.objects.link(right)
right.location.y=6.5
def material(name,color):
    m=bpy.data.materials.new(name);m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.72
    if color:b.inputs['Base Color'].default_value=tuple(color)+(1,)
    else:
        k=m.node_tree.nodes.new('ShaderNodeVertexColor');k.layer_name='Textiles'
        m.node_tree.links.new(k.outputs['Color'],b.inputs['Base Color'])
    return m
mesh.materials.append(material('Cotton, suede and rubber | vertex dye',None))
data=bytearray(struct.pack('<4sII',b'HS42',len(pos),3*len(faces)))
for v,c in zip(mesh.vertices,colors):
    assert .998<v.normal.length<1.002, (v.index,tuple(v.co),v.normal.length)
    data.extend(struct.pack('<6f4B',*v.co,*v.normal,*c,255))
for a,b,c in faces:data.extend(struct.pack('<III',a,c,b)) # clockwise face in Unreal
(here/'HeroShoes.bin').write_bytes(data)
stats=dict(vertices=len(pos),triangles=len(faces),min=[min(p) for p in zip(*pos)],max=[max(p) for p in zip(*pos)],bytes=len(data))
print('Shoe',stats,flush=True)
(here/'shoe.json').write_text(json.dumps(stats,indent=2))
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=.01
sc.render.engine='CYCLES';sc.cycles.samples=15;sc.cycles.use_denoising=True
sc.render.resolution_x=1330;sc.render.resolution_y=850;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Softbox');sc.world.color=(.43,.49,.58)
sc.view_settings.view_transform='AgX'
def face(obj,target):obj.rotation_euler=(V(target)-obj.location).to_track_quat('-Z','Y').to_euler()
for i,(p,power,size,colour) in enumerate([((17,20,44),27400,23,(1,.92,.86)),((-20,-20,29),17600,21,(.96,.98,1)),((38,-10,16),12600,30,(.83,.9,1))]):
    bpy.ops.object.light_add(type='AREA',location=p)
    lamp=bpy.context.object;lamp.data.energy=power;lamp.data.shape='DISK';lamp.data.size=size;lamp.data.color=colour;face(lamp,(6,0,4))
bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.03))
bpy.context.object.data.materials.append(material('Slate',(.078,.095,.121)))
bpy.ops.object.camera_add(location=(45,53,32));cam=bpy.context.object;cam.data.lens=55;sc.camera=cam;face(cam,(6,0,5.2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here/'Court42.blend'),compress=True)
def render(name):
    sc.render.filepath=str(here/(name+'.png'));bpy.ops.render.render(write_still=True)
render('pair')
left.hide_render=True
cam.location=(-12,56,22);face(cam,(6,6.5,6.32))
render('profile')
cam.location=(-29,30,24);face(cam,(5,6,6.5))
render('rear')
