"""South Field grounds. See output/south-grove/README.md."""
from pathlib import Path
from random import Random
from math import sin,cos,hypot,pi,tau
import json
import numpy as np
from shapely import union_all,Polygon,Point
from geom import group,poly,emit,box,cone,rod
from stonework import _capture
from planting import TRUNKS,CROWNS
from canopy_garden import survey_tree,sprays
from walk_trees import STEM,_cover
from field import sprigs

DATA=Path('output/south-grove/crowns.json')
# Estimated stems where the 2017 returns have distinct low crowns.
# Order: east of Butler south to north, Furnald plaza north to south.
EXTRA=[dict(x=x,y=y,z=0.,h=h,r=r,source='South Field') for x,y,h,r in (
    (52.54,-130.64,7.46,4.22),(52.33,-121.32,5.66,3.95),
    (-86.18,-54.39,5.43,3.00),(-86.41,-77.16,8.89,3.44))]

def _model(t,fit,walls):
    """Retain stem tessellation for the browser. Native and web foliage
    share a common list of branch tips and per-specimen autumn tones."""
    row=dict(x=fit['x'],y=fit['y'],h=fit['h'],z=0.,r=fit['r'],source='South Field')
    with _capture() as model:survey_tree(row,fit,walls)
    record=model[STEM]['trees'][0]
    tips=model[STEM]['anchors']
    assert len(tips)==t['count'] and t['lod']==record['lod']
    t.update(record,first=t['first'])
    i=fit['i']
    tint={21:5,22:4,24:1,25:1,26:3,27:2,90:2,135:2,136:3,137:5,138:3}.get(i)
    if tint is not None:
        t.update(tint=tint)
        if i in (21,22):t['species']='red maple'
        elif i in (137,138):t['species']='ornamental'
        rng=Random(t['seed']^74111)
        with _capture() as foliage:
            for tip in tips:
                tip[-1]=tint if rng.random()<.72 else rng.choice((max(0,tint-1),min(6,tint+1)))
                sprays(tip[:3],tip[3],tip[4],t['lod'],rng,0.)
        model={k:v for k,v in model.items() if k[0]!=CROWNS}
        model.update(foliage)
    return model,tips

def plant(scene):
    """Run just after walk_trees.plant and before field.gardens plots wells."""
    meshes={(m['name'],m['material'],m['collision']):m for m in scene['meshes']
            if m['name'] in (TRUNKS,CROWNS)}
    table=meshes[STEM]
    spans=table['_canopy_spans']
    walls=union_all([Polygon(b['polygon']).buffer(0) for b in scene['buildings'] if b['style']!='below'])
    models={}
    for fit in json.loads(DATA.read_bytes()):
        i=fit['i']
        t=table['trees'][i]
        if i!=90:assert (fit['x'],fit['y'])==(t['x'],t['y'])
        models[i],tips=_model(t,fit,walls)
        a=t['first']
        table['anchors'][a:a+len(tips)]=tips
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
    table['_south_spans']={i:spans[i] for i in models}
    return scene

def shift(scene,delta):
    """Translate entire trees by the single measured correction at each root."""
    meshes={(m['name'],m['material'],m['collision']):m for m in scene['meshes']
            if m['name'] in (TRUNKS,CROWNS)}
    table=meshes[STEM]
    parts_by_tree=table.pop('_south_spans')
    region=[table['trees'][i] for i in parts_by_tree]
    dzs=np.asarray(delta(np.array([t['x'] for t in region]),np.array([t['y'] for t in region])))
    assert len(dzs)==len(region) and np.isfinite(dzs).all()
    for (i,parts),d in zip(parts_by_tree.items(),dzs):
        t=table['trees'][i]
        dz=round(float(d),3)
        if not dz:continue
        t['z']=round(t['z']+dz,3)
        for a in table['anchors'][t['first']:t['first']+t['count']]:
            a[2]=round(a[2]+dz,3)
        for name,mat,c,start,end in parts:
            pos=meshes[name,mat,c]['vertices']
            assert end<=len(pos)
            for j in range(start+2,end,3):pos[j]=round(pos[j]+dz,3)
    return scene


# Margins follow the stepped lawn plans in the OSM data, with gaps to
# preserve paths across the two fields and around the Sundial. Dimensions
# of the clipped foliage and stone seats are estimates from the photos.
def borders():
    for a,b in ((-85.70,-64.4),(-61.1,-46.92)):
        yield (-52.43,a,-52.12,b,.81,.95)
        yield (-70.05,a,-69.71,b,.82,1.03)
    yield (-69.65,-47.03,-52.45,-47.08,.81,.92)
    yield (-70.16,-85.54,-52.6,-85.60,.82,.93)
    # Hamilton Lawn, top opening inside the return in front of Hamilton.
    for x0,x1 in ((51.26,57.08),(59.4,73.97)):
        yield (x0,-49.93,x1,-49.93,.78,.79)
    for s in (-1,1):
        upper=42.33 if s<0 else 40.97
        outer=43.48 if s<0 else 43.32
        mid=40.92 if s<0 else 41.55
        yield (38.37*s,-25.61,upper*s,-25.61,.88,.71)
        yield (upper*s,-25.99,upper*s,-mid,.85,.74)
        yield (upper*s,-mid,outer*s,-mid,.81,.72)
        for a,b in ((-mid,-61.48),(-64.05,-86),(-90.19,-98.21)):
            yield (outer*s,a,outer*s,b,.87,.77)
        # Butler approach. Broken shrubs continue toward the dark yews.
        yield (s*8.98,-90.70,s*9.12,-97.92,.84,.74)
        yield (s*9.09,-98.37,s*11.96,-98.42,.79,.73)
    for lo,hi in ((58.75,64.12),(66.78,72.40)):
        yield (lo,-112.94,hi,-112.94,.73,.68)
        yield (lo,-122.15,hi,-122.15,.74,.66)

def _edge(x,y,u,v,width,h,rng):
    d=hypot(u-x,v-y);c=(u-x)/d;s=(v-y)/d
    n=round(d/.361)
    section=((-.68,.01),(-.98,.31),(-.94,.80),(-.79,.932),(-.39,.978),
             (0.,1.),(.39,.978),(.79,.932),(.94,.80),(.98,.31),(.68,.01))
    for i in range(n+1):
        a=x+(u-x)*i/n;b=y+(v-y)*i/n
        scale=.88 if i in (0,n) else 1.
        def tip(t,z):
            p=t*scale*width*.5+rng.uniform(-.019,.019)
            return (a-s*p,b+c*p,.081+scale*z*h+rng.uniform(-.019,.019))
        row=[tip(t,z) for t,z in section]
        if i==0 or i==n:
            for j in range(1,len(row)-1):
                emit('Yew green',(row[0],row[j],row[j+1]),(0,1,2) if i else (0,2,1))
        if i:
            for j in range(10):
                m='Yew dark' if j in (0,9) else 'Yew green' if j in (1,8) else 'Hedge'
                emit(m,(prior[j],row[j],row[j+1],prior[j+1]),(0,1,2,0,2,3))
            for j in range(4):
                t=rng.uniform(-.86,.86) if j<2 else rng.choice((-1.,1.))
                f=rng.uniform(.10,.90)
                ex,ey,z=tip(t,.91 if j<2 else rng.uniform(.31,.72))
                _cover(ex-c*d/n*f,ey-s*d/n*f,z,rng,rng.uniform(.095,.146),.102)
        prior=row

def _clump(x,y,r,h,rng,dark=False):
    # Offset five-sided rosettes on a shadowed, irregular shoulder. Folded
    # leaflets break the outline without separate meshes per bush.
    n=7;phase=rng.random()*tau
    colors=['Yew dark','Yew green','Hedge' if dark else 'Box-leaf']
    for k,(span,height) in enumerate(((.75,.01),(.99,.36),(.84,.78),(.18,.98))):
        row=[]
        for j in range(n):
            a=j*tau/n+phase+.15*k
            d=r*span*rng.uniform(.91,1.09)
            row.append((x+d*cos(a),y+d*sin(a),.097+h*(height+rng.uniform(-.06,.04))))
        if k:
            for j in range(n):
                emit(colors[k-1],(prior[j-1],prior[j],row[j],row[j-1]),(0,1,2,0,2,3))
        prior=row
    emit(colors[-1],row,tuple(c for j in range(1,n-1) for c in (0,j,j+1)))
    sprigs(x,y,.091+.63*h,r*.94,h*.39,rng,False,9)
    for j in range(2):
        a=phase+j*2.31
        _cover(x+r*.69*cos(a),y+r*.69*sin(a),.1+.72*h,rng,.33*h,.41*r)

def _maple(x,y,rng):
    """Low branching habit visible at the ends of the Furnald island."""
    from planting import limb
    for j in range(5):
        a=j*tau/5+.91
        d=rng.uniform(.73,1.18)
        p=(x,y,.16)
        base=(x+.27*d*cos(a),y+.27*d*sin(a),.92)
        q=(x+.73*d*cos(a-.13),y+.73*d*sin(a-.13),1.59)
        limb(p,base,.051,.043,6)
        limb(base,q,.044,.033,5)
        for k in (-1,1):
            b=a+k*.36
            w=(x+1.25*d*cos(b),y+1.16*d*sin(b),2.13+rng.uniform(-.27,.27))
            tip=(x+1.59*d*cos(b+.13),y+1.47*d*sin(b+.13),2.82)
            limb(q,w,.028,.021,5)
            limb(w,tip,.018,.005,4)
            for l in range(3):
                angle=b+.62*(l-1)
                v=(w[0]+.449*cos(angle),w[1]+.383*sin(angle),w[2]+.356+rng.uniform(-.23,.29))
                limb(w,v,.011,.003,3)
                # A small texture of hanging, folded reddish leaflets.
                for m in range(12):
                    f=rng.random();az=m*2.4+angle
                    u=v[0]+f*.309*cos(az);e=v[1]+f*.261*sin(az)
                    z=v[2]+rng.uniform(-.17,.17)-.18*f
                    c,s=cos(az),sin(az)
                    col=rng.choice(('Leaf5','Leaf5','Leaf4','Leaf1'))
                    emit(col,[(u-.071*c,e-.071*s,z+.04),(u+.052*s,e-.052*c,z),
                              (u+.09*c,e+.09*s,z-.018),(u-.045*s,e+.045*c,z+.023)],
                         (0,1,2,2,3,0))

def _island(rng):
    # Darker groundcover with a continuous border and a turf interior.
    # The long edge rotates slightly between the two ends in plan.
    group('Garden • South understory')
    for j in range(47):
        y=-79.90+.59*j;mid=-86.15+.009*(y+80)
        for s in (-1,1):
            d=3.26+rng.uniform(-.08,.1)-.5*(j in (0,46))
            if s==1:d-=.34  # walking clearance at the east kerb
            _clump(mid+s*d,y,rng.uniform(.40,.55),rng.uniform(.312,.584),rng,True)
        if j in (0,1,2,43,44,45,46):
            for i in range(9):
                x=mid-2.68+i*.64+rng.uniform(-.12,.12)
                _clump(x,y+rng.uniform(-.11,.11),rng.uniform(.44,.58),rng.uniform(.32,.56),rng,True)
                if j in (1,45):
                    for k in range(4):_cover(x+rng.uniform(-.33,.33),y+.13*k,.469,rng,.14,.17)
    # Variegated drifts behind the low evergreen border. Individual
    # folded leaflets soften the visible hard edge against the kerb.
    for y0 in (-78.42,-53.35):
        for j in range(260):
            u=rng.uniform(-3.1,3.1)
            x=-86.17+u
            y=y0+rng.uniform(-.85,.86)
            h=.38+.13*sin(u*2.1)+rng.uniform(-.051,.079)
            _cover(x,y,h,rng,.128,.133)
    _maple(-86.18,-54.39,rng)
    _maple(-86.41,-77.16,rng)
    group('Garden • South rails')
    # Small interlocking hoops visible in the photograph facing Furnald.
    for j in range(82):
        x=-90.13+.003*j
        y=-79.93+j*.334
        arc=[(x,y,.09),(x,y,.31)]
        for k in range(1,7):
            a=pi*k/6
            arc.append((x,y+.201*(1-cos(a)),.31+.174*sin(a)))
        arc.append((x,y+.402,.09))
        for a,b in zip(arc,arc[1:]):rod('Dark steel',a,b,.011,4)

def _slopes():
    # Two turf slopes beside the stone seats. Keep the paved cut between
    # them, the tree wells and the brick lanes toward Lerner and Furnald.
    group('Garden • Front lawns')
    for edge,a,b in ((-70.72,-81.92,-65.31),(-70.58,-61.53,-46.66)):
        strip=Polygon([(-75.32,a),(edge,a),(edge,b),(-75.31,b)])
        strip=strip.difference(Point(-73.271,-48.515).buffer(.77,quad_segs=8))
        poly('Granite',strip.buffer(.064,join_style=2),.026,.05)
        poly('Grass',strip,.066,.036)

def _seat(x,y,z):
    for dy in (-.99,.99):
        for key,w,l,q,h in [('Band',.60,.38,.061,.118),('Shade',.51,.32,.131,.032),
                            ('CutStone',.48,.30,.222,.153),('Sand',.57,.39,.334,.077)]:
            box(key,x,y+dy,z+q,w,l,h)
    box('Band',x,y,z+.396,.66,2.92,.065)
    box('Columbia_IndianaLimestone',x,y,z+.468,.707,3.04,.083,collision=True)
    box('Sand',x,y,z+.527,.716,3.049,.036)

def _forecourt(rng):
    group('Garden • South evergreen')
    for s in (-1,1):
        # Conical evergreens either side of the Butler stacks. Low spray
        # planting at the wing base is interrupted at the doors.
        x=s*33.26;y=-106.07
        cone('Bark',x,y,.021,.124,.069,1.38,8)
        for k in range(9):
            r=1.17*(1.-(k/9)**1.9)
            z=.154+.319*k
            cone('Yew dark',x,y,z,r,r*.61,.72,11)
            for j in range(8):
                a=(j+.613*k)*tau/8
                xx=x+cos(a)*r*.74;yy=y+sin(a)*r*.74
                cone('Yew green' if rng.random()<.43 else 'Box-shade',
                     xx,yy,z+rng.uniform(-.07,.15),r*.385,r*.198,.61,6)
                sprigs(xx,yy,z+.32,r*.371,.30,rng,False,8)
        for i in range(16):
            if 5<=i<8:continue
            _clump(s*(26.3+i*.81),-106.26,.61,rng.uniform(.66,1.18),rng,True)
        for y in (-30.93,-42.63,-54.76,-68.02,-80.2):
            _seat(8.022*s,y,.042)
        for y in (-38.73,-49.78,-60.92,-74.56,-85.75):
            for i in range(6):_clump(s*8.167,y+.546*i,.284,.39,rng)
        # Dark wire edging set behind the lower shrubs.
        group('Garden • South rails')
        for lo,hi in ((-86.51,-64.),(-61.51,-26.42)):
            n=round((hi-lo)/2.54)
            for j in range(n+1):
                y=lo+(hi-lo)*j/n
                cone('Black',s*9.58,y,.091,.023,.021,1.08,5)
                if j:
                    for z in (.74,1.132):
                        rod('Dark steel',(s*9.58,y-(hi-lo)/n,z),(s*9.58,y,z),.012,4)
        group('Garden • South evergreen')
    for y in (-51.64,-56.38,-60.97,-65.69,-70.25,-74.76,-79.34):_seat(-76.12,y,.027)

def refine(scene):
    """All layers use the common substrate, subsequently graded by
    axis, garden and south_grade. Rigid tree shifts are kept separate."""
    rng=Random(824114)
    with _capture() as parts:
        group('Garden • South borders')
        for p in borders():_edge(*p,rng)
        _island(rng)
        _slopes()
        _forecourt(rng)
    for key,m in parts.items():
        if m['name']=='Garden • Front lawns':
            # Keep a single meadow surface for the browser grass shader.
            target=next(k for k in scene['meshes'] if (k['name'],k['material'],k['collision'])==key)
            index=len(target['vertices'])//3
            target['vertices']+=m['vertices']
            target['indices'].extend(index+i for i in m['indices'])
        else:scene['meshes'].append(m)
    print('South Field planting',sum(len(m['indices'])//3 for m in parts.values()),'triangles')
    return scene
