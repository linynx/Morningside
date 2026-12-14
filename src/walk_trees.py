"""College Walk after the 2025 works. See output/walk-trees/README.md.

Plant before field.gardens, refine after the north terrace, then call shift
once with the College Walk grade correction. Coordinates are in metres.
"""
from math import cos,sin,pi,tau,hypot
from random import Random
import numpy as np
from geom import group,cone,emit,rod,poly,box
from stonework import _capture
from planting import TRUNKS,CROWNS,limb
from canopy_garden import sprays
from shapely import Point,Polygon,union_all

STEM=(TRUNKS,'Bark',True)
# Reconstructed stations. No public post-renovation tree inventory is known.
# The row is just inside the chain, separate from the stone seats and lamps.
STATIONS=(50.30,56.45,62.52,68.58,74.66,80.82,86.93,93.01,99.12,105.25)
# Height to leaf tips, canopy half-width, height to fork and bole radius.
# The southeast replacement was announced on 24 April 2025. The other
# plots were renewed at different times. Do not make four cloned rows.
GROWTH={
    (-1,-1):(5.28,1.74,1.32,.079),
    (-1, 1):(5.12,1.69,1.41,.073),
    ( 1,-1):(5.60,1.93,1.45,.083),
    ( 1, 1):(5.39,1.83,1.39,.077)}
# The older lindens at the ends of the four plots are distinct from the
# young trees inside the avenue. Broadway has the shorter terminal crowns.
LINDEN={
    (-1,-1):(-111.72,-9.26,12.32,3.68,3.18,.206),
    (-1, 1):(-111.59, 5.14,12.12,3.59,3.34,.204),
    ( 1,-1):( 111.75,-9.39,15.87,4.37,3.78,.287),
    ( 1, 1):( 111.81, 5.32,15.12,4.04,3.57,.267)}
GATES=((-116.28,5.8),(-116.10,-11.8),(116.28,5.8),(116.10,-11.8))
BASE=.17

def _spec(t):
    s=-1 if t['x']<0 else 1
    side=1 if t['y']>0 else -1
    if t['species']=='linden':return LINDEN[s,side]
    old=abs(t['x'])
    j=round((old-49)/6)
    assert old==49+6*j
    h,r,fork,girth=GROWTH[s,side]
    rand=Random(t['seed']^32484).uniform
    x=s*(STATIONS[j]+rand(-.087,.087))
    y=(3.523 if side>0 else -7.691)+rand(-.079,.079)
    size=rand(.89,1.11)
    return tuple(round(float(a),3) for a in (x,y,h*size,r*size*rand(.935,1.05),
                                           fork+rand(-.117,.117),girth*size))

def _buds(t,spec,walls):
    """Nine woody scaffolds, each with three lateral tips, plus a leader."""
    x,y,h,r,fork,girth=spec
    large=t['species']=='linden'
    rng=Random(t['seed']^11167)
    u=rng.uniform
    phase=u(0,tau)
    color=(rng.choice([0,1,2]) if large else rng.choice([1,1,2,2,2,3,3,4]))
    # Asymmetric lean and unequal radii. The cherries flare out from a low
    # crotch while the upper third of each linden tapers toward a single tip.
    lean=.09*r
    tips=[]
    for j in range(9):
        a=phase+2.4*j+u(-.26,.26)
        f=j/8
        if large:
            radial=r*(.57+.30*sin(pi*(f+.18))-.084*f)
            tier=.371+.449*f
        else:
            radial=r*(.622+.172*sin(pi*f)-.236*f**4)
            tier=.58+.247*f
        for side in (-1,0,1):
            angle=a+side*u(.36,.69)
            reach=radial*u(.80,1.07)
            dx=reach*cos(angle)+lean*f*cos(phase)
            dy=.917*reach*sin(angle)+lean*f*sin(phase)
            z=BASE+h*(tier+u(-.032,.046)+(.039 if not side else 0))
            width=r*(u(.284,.377) if large else u(.29,.405))
            if large:
                # Keep the upper gate urns and the lower masonry clear.
                for gx,gy in GATES:
                    if z-width*1.55>7.56:continue
                    gap=hypot(x+dx-gx,y+dy-gy)
                    if gap<1.02+width*1.55:
                        dx*=.54;dy*=.54
                width=min(width,(115.64-abs(x+dx))/1.55)
            width=min(width,(z-2.26)/1.55,(walls.distance(Point(x+dx,y+dy))-.08)/1.55)
            assert width>.14
            tint=min(6,max(0,color+(1 if f>.6 and side and rng.random()<.53 else 0)))
            tips.append([round(b,3) for b in (x+dx,y+dy,z,width)]+[tint])
    last=min(.33*r,.137*h)
    tips.append([round(b,3) for b in (x+lean*cos(phase),y+lean*sin(phase),BASE+h-last*.92,last)]+[color])
    return tips,color

def _model(t,walls):
    spec=_spec(t)
    x,y,h,r,fork,girth=spec
    tips,color=_buds(t,spec,walls)
    assert len(tips)==t['count']==28 and t['lod']==2
    rng=Random(t['seed']^9418)
    with _capture() as mesh:
        group(TRUNKS)
        cone('Bark',x,y,-.056,girth*1.19,girth,BASE+fork+.056,10,True)
        for j in range(5):
            a=tau*j/5+rng.uniform(-.16,.16)
            limb((x,y,BASE+3.04*girth),(x+girth*2.34*cos(a),y+girth*2.34*sin(a),BASE+.031),
                 girth*.47,girth*.146,4)
        join=np.array([x,y,BASE+fork-.084])
        lead=np.asarray(tips[-1][:3])
        limb(join,lead,girth*1.07,girth*.157,8)
        for j,ends in enumerate(np.array(tips[:-1])[:,:3].reshape(9,3,3)):
            base=join+(lead-join)*(j/8)*.53
            elbow=base+(ends.mean(axis=0)-base)*rng.uniform(.408,.59)
            elbow[2]+=.021*h
            limb(base,elbow,girth*(.64-.021*j),girth*.284,5)
            for end in ends:
                limb(elbow,end,girth*.31,girth*.045,3)
                mid=elbow+(end-elbow)*.42
                d=end-mid
                lateral=np.array([-d[1],d[0],0])*rng.choice([-.34,.34])
                limb(mid,mid+.69*d+lateral,girth*.153,.008,3)
        for a,b,z,w,tone in tips:sprays((a,b,z),w,tone,2,rng,.076)
    t.update(x=x,y=y,height=h,radius=r,tint=color)
    return mesh,tips

def plant(scene):
    """Rebuild only the 44 plots, preserving all other tree records and order."""
    meshes={(m['name'],m['material'],m['collision']):m for m in scene['meshes']
            if m['name'] in (TRUNKS,CROWNS)}
    table=meshes[STEM]
    spans=table['_canopy_spans']
    walls=union_all([Polygon(b['polygon']).buffer(0) for b in scene['buildings'] if b['style']!='below'])
    models={}
    for i,t in enumerate(table['trees'][:len(spans)]):
        if t['species'] not in ('cherry','linden') or abs(t['y']+2.3)>7.6:continue
        model,tips=_model(t,walls)
        models[i]=model
        a=t['first']
        table['anchors'][a:a+len(tips)]=tips
    assert len(models)==44
    # Stem layouts are also decoded by grove.js. Preserve the native vertex
    # packing and the collision index stream for every branch and trunk.
    for i,model in models.items():
        for name,mat,collision,a,b in spans[i]:
            if name!=TRUNKS:continue
            k=(name,mat,collision)
            new=model[k]['vertices']
            assert len(new)==b-a
            meshes[k]['vertices'][a:b]=new
    # Crown material usage changes. Reindex just the seven foliage batches
    # and preserve spans used by the later courtyard grade adjustments.
    for k,m in meshes.items():
        if k[0]!=CROWNS:continue
        keep=np.ones(len(m['vertices'])//3,bool)
        for i in models:
            for part in spans[i]:
                if tuple(part[:3])==k:keep[part[3]//3:part[4]//3]=False
        if keep.all() and not any(k in r for r in models.values()):continue
        offsets=np.r_[0,keep.cumsum()]
        v=np.array(m['vertices']).reshape(-1,3)
        f=np.array(m['indices']).reshape(-1,3)
        assert np.all(keep[f].any(1)==keep[f].all(1))
        m['vertices']=v[keep].ravel().tolist()
        m['indices']=offsets[f[keep[f[:,0]]]].ravel().tolist()
        for i,parts in enumerate(spans):
            if i not in models:
                for j,p in enumerate(parts):
                    if tuple(p[:3])==k:
                        parts[j]=(*k,int(3*offsets[p[3]//3]),int(3*offsets[p[4]//3]))
                continue
            parts[:]=[p for p in parts if tuple(p[:3])!=k]
            if k not in models[i]:continue
            new=models[i][k]
            start=len(m['vertices'])
            m['vertices'].extend(new['vertices'])
            m['indices'].extend((np.array(new['indices'])+start//3).tolist())
            parts.append((*k,start,len(m['vertices'])))
    table['_walk_spans']={i:spans[i] for i in models}
    return scene

def shift(scene,delta):
    """Translate entire trees by the single measured correction at each root."""
    meshes={(m['name'],m['material'],m['collision']):m for m in scene['meshes']
            if m['name'] in (TRUNKS,CROWNS)}
    table=meshes[STEM]
    for i,parts in table.pop('_walk_spans').items():
        t=table['trees'][i]
        dz=round(float(delta(t['x'],t['y'])),3)
        if not dz:continue
        t['z']=round(t['z']+dz,3)
        for a in table['anchors'][t['first']:t['first']+t['count']]:
            a[2]=round(a[2]+dz,3)
        for name,mat,c,start,end in parts:
            pos=meshes[name,mat,c]['vertices']
            assert end<=len(pos)
            for j in range(start+2,end,3):pos[j]=round(pos[j]+dz,3)
    return scene

def refine(scene):
    """Mulched collars, seasonal insets, and the low border by Lerner."""
    import axis
    tables=next(m for m in scene['meshes'] if 'trees' in m)
    rng=Random(1924)
    with _capture() as parts:
        group('Garden • Walk collars')
        for i in tables['_walk_spans']:
            t=tables['trees'][i]
            _collar(t,rng)
        group('Garden • Walk beds')
        _beds(rng)
        group('Garden • Walk privet')
        for s in (-1,1):
            _privet(12.4*s,-11.81,10.72,.903,.463,rng)
            _privet(29.58*s,-11.81,18.37,.903,.507,rng)
    for m in parts.values():
        if m['name']=='Garden • Walk privet':
            # Existing middle terrace. Apply the same function as axis.shift.
            v=np.array(m['vertices']).reshape(-1,3)
            v[:,2]+=axis.lift(v[:,0],v[:,1])
            m['vertices']=v.round(3).ravel().tolist()
        assert not m['collision'] and m['material'] in scene['materials']
    scene['meshes'].extend(parts.values())
    return scene

def _cover(x,y,z,rng,h=.172,r=.125,flower=None):
    """Fine folded blades with a ridged midrib and short, overlapping tips."""
    a=rng.random()*tau
    for j in range(3):
        a+=2.41
        c,s=cos(a),sin(a)
        w=rng.uniform(.018,.056)
        t=h*rng.uniform(.55,1.)
        m=rng.choice(['Box-leaf','Box-light','Yew green','Autumn sedge'])
        def v(d,f,q):return (x+d*r*c-w*s*f,y+d*r*s+w*c*f,z+q*t)
        emit(m,[v(0,0,0),v(.56,1,.79),v(.67,0,.95),v(.56,-1,.72),v(1,0,.91)],
             (0,3,2,0,2,1,2,3,4,1,2,4))
    if flower:
        x+=r*.7*c;y+=r*.7*s;z+=.93*t
        # Small, low bedding flowers, with warm central discs.
        for i in range(5):
            a=tau*i/5
            def p(d,f,l):return (x+d*cos(a)-f*sin(a),y+d*sin(a)+f*cos(a),z+l)
            emit(flower,[p(0,0,0),p(.027,-.018,.012),p(.048,0,.026),p(.027,.018,.011)],(0,1,2,2,3,0))
        emit('Petal straw',[(x-.011,y-.011,z+.01),(x+.011,y-.011,z+.01),(x,y+.016,z+.018)],(0,1,2))

def _collar(t,rng):
    x,y=t['x'],t['y']
    r=.981 if t['species']=='linden' else rng.uniform(.495,.667)
    # Shallow irregular bark mulch without a stone kerb. Low flares mark the
    # root crown, the low ring stays entirely inside the raised beds.
    n=19
    soil=[(x,y,.223)]
    for j in range(n):
        angle=tau*j/n
        d=r*rng.uniform(.926,1.04)
        soil.append((x+d*cos(angle),y+d*sin(angle),rng.uniform(.186,.199)))
    emit('Plant soil',soil,[k for j in range(n) for k in (0,j+1,(j+1)%n+1)])
    for j in range(39):
        a=rng.random()*tau
        d=r*rng.uniform(.19,.955)
        xx=x+cos(a)*d;yy=y+sin(a)*d
        zz=.235-.028*d/r
        angle=rng.uniform(0,tau)
        u=.061*cos(angle);v=.061*sin(angle)
        mat=rng.choice(['Bark','Plant soil','Oak','Plant soil','BrickBrown'])
        emit(mat,[(xx-u,yy-v,zz-.008),(xx+.33*v,yy-.33*u,zz),
                  (xx+u,yy+v,zz+.007),(xx-.31*v,yy+.31*u,zz-.005)],(0,1,2,0,2,3))
    for j in range(13):
        a=rng.random()*tau
        _cover(x+cos(a)*r,y+sin(a)*r,.172,rng,.09,.088)
    # Removable hydration bags, visible on the fall planting photographs.
    # Show a handful on the most recently renewed north bed.
    if y>0 and t['species']=='cherry' and int(abs(x)) in (56,62,80,99):
        _bag(x,y,rng)

def _bag(x,y,rng):
    rows=[(.183,.242),(.216,.274),(.304,.308),(.513,.279),(.777,.173),(.839,.138),(.872,.121)]
    n=18
    tilt=rng.uniform(.014,.053)
    verts=[];faces=[]
    for row,(z,r) in enumerate(rows):
        for j in range(n):
            a=j*tau/n
            d=r*(.95+.056*cos(a*5)+rng.uniform(-.04,.04))
            verts.append((x+d*cos(a)+tilt*(.9-z),y+d*sin(a),z+.011*cos(3*a)))
            if row:
                p=(row-1)*n+j;q=(row-1)*n+(j+1)%n
                faces.extend((p,q,p+n,q,q+n,p+n))
    emit('Field patina',verts,faces)
    for j in range(len(rows)-1):
        rod('Black',verts[n*j],verts[n*(j+1)],.008,4)
    for s in (-1,1):
        rod('Field patina',(x+s*.092,y-.083,.834),(x+s*.138,y,.97),.017,4)
        rod('Field patina',(x+s*.138,y,.97),(x+s*.084,y+.076,.844),.017,4)

def _beds(rng):
    # Additional thin beds set behind the existing lamp mounds. Leave the
    # outlets, stone seat notches, post shafts and broad carpet of turf open.
    for s in (-1,1):
        for sign,edge in ((-1,-12.54),(1,7.97)):
            for lamp in (52,64,76,88,100,108):
                x=s*lamp
                y=edge-sign*.994
                for j in range(21):
                    a=tau*j/21
                    _cover(x+.78*cos(a),y+.77*sin(a),.184,rng,.216,.143)
            # A bed sits at the end of each seat bay, with a few bright
            # blossoms concentrated together rather than evenly sprinkled.
            for u in (57.8,69.8,81.8,93.8,105.85):
                for q in (-1,1):
                    if q>0 and u>101:continue
                    color=rng.choice(['Petal white','Petal straw','Petal claret'])
                    x=s*(u+q*2.62);y=edge-sign*.972
                    for j in range(18):
                        a=tau*j*.38197
                        r=.48*(j/18)**.5
                        _cover(x+r*cos(a),y+.67*r*sin(a),.17,rng,
                               rng.uniform(.251,.385),.155,color if j%3==1 else None)
                    # Thin planted strip on the back edge of the inset.
                    for i in range(11):
                        xx=s*(u+q*(i+.15)*.16)
                        _cover(xx,edge-sign*(1.473+rng.uniform(-.071,.074)),.172,
                               rng,.149,.131)
            for i in range(212):
                x=s*(48.95+i*.312)
                y=edge-sign*rng.uniform(1.74,2.68)
                if min(abs(abs(x)-u) for u in (57.8,69.8,81.8,93.8,105.85))<2.07:continue
                _cover(x,y,.17,rng,.072,.115)

def _privet(x,y,length,width,height,rng):
    n=round(length/.349)
    w=width*.5
    profiles=[(-.72,.01),(-.97,.26),(-.974,.79),(-.86,.947),
              (-.48,.98),(0,1.),(.48,.98),(.86,.947),(.974,.79),(.97,.26),(.72,.01)]
    pts=[]
    for i in range(n+1):
        xx=x+length*(i/n-.5)
        row=[]
        scale=.773 if i in (0,n) else 1.
        for a,h in profiles:
            row.append((xx,y+a*w*scale+rng.uniform(-.015,.015),
                        .075+height*h*scale+rng.uniform(-.012,.016)))
        pts.append(row)
        if i==0:continue
        for j in range(1,len(row)):
            mat='Yew dark' if j in (1,10) else 'Yew green' if j in (2,9) else 'Hedge'
            emit(mat,[pts[-2][j-1],row[j-1],row[j],pts[-2][j]],(0,1,2,0,2,3))
        for j in range(10):
            v=rng.uniform(-1,1)
            _cover(xx-rng.random()*.329,y+v*w*scale,.049+height*scale*(.954-.23*abs(v)**5),
                   rng,.089,.088)
    for i in (0,n):
        emit('Yew dark',pts[i],[k for j in range(1,len(profiles)-1)
                               for k in ((0,j,j+1) if i==0 else (0,j+1,j))])
