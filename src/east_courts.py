"""Public footways of the 116th to 118th St terrace block.

Three open-air levels share one collision mesh, draped on the same
triangles as the terrain used by cars. Streets and decks remain distinct.
"""
from pathlib import Path
from functools import lru_cache
from math import pi,cos,sin,hypot,ceil,tau
from random import Random
from itertools import pairwise
import json,numpy as np,shapely as sh
from shapely import Polygon,box as rect
import geom
from geom import group,box,rod,poly,cone,ball,quad
from field import seat,sprigs,hedge,post
from stonework import _capture
from landmarks import Frame, _text, BRONZE,DARK,STONE,LIGHT
import landform
from east_grade import ground
PLAZA="Ground • Wien Courtyard"
METAL="Dark steel"
RANGES=[(144,-80,288,-14),(144,10,288,156),(146,170,286,236)]
# The glazed ramp and the upper walk have sharply different cross sections.
LANDINGS=[(247.85,73.66,279.55,79.63)]
PLANT=[(219.73,12.4,231.88,24.15),(222.71,24.15,232.5,38.85),
       (222.64,45.4,232.51,61.98),(220.66,46.5,222.64,62.12),
       (219.84,25.08,222.7,34.05),(210.62,22.8,212.23,39.7),
       (210.62,46.8,212.23,63.57),(251,13,264,35),(249.42,35,258.1,43.98)]
GATE=214.09
@lru_cache(None)
def terrain():return np.load('output/relief/grade.npy')
def floor(x,y):
    z=terrain()
    i=(x-144)*.5;j=(y-10)*.5
    a=int(np.floor(i));b=int(np.floor(j));u=i-a;v=j-b
    a+=np.searchsorted(landform.XS,144);b+=np.searchsorted(landform.YS,10)
    return float(z[b,a]*(1-u-v)+z[b,a+1]*u+z[b+1,a]*v if u+v<=1 else
                z[b+1,a+1]*(u+v-1)+z[b,a+1]*(1-v)+z[b+1,a]*(1-u))
def setbacks(scene):
    """One rear storey at Warren and three distinct observed Greenhouse roofs.

    On the south sidewalk of W 116th, uppercity's earlier relative ground
    would force two floors into a 3.76 m podium. Put the rear setback above
    the entrance instead. Keep the surveyed upper cap and stair head.
    """
    import gzip, uppercity
    from stonework import _capture
    rules = {
        uppercity.WC: ('Band', [(2, 5.96, None), (9, 26.20, 26.20), (11, 34.75, 34.75)]),
        'The Greenhouse': ('BrickRed', [(2, 10.83, None), (3, 13.76, 13.65)]),
    }
    records = json.loads(gzip.decompress(Path('output/survey/campus-2014.json.gz').read_bytes()))
    replacements = {}
    state = uppercity.arch.rnd.getstate()
    try:
        with _capture() as blocks:
            for b in scene['buildings']:
                if b['name'] not in rules:
                    continue
                g = round(floor(*b['door'][:2]) + .047, 3)
                k = b['levels'].index(b['entry']) + 1
                b['z'][:k] = [round(g + v - b['ground'], 3) for v in b['z'][:k]]
                b['ground'] = b['door'][2] = g
                b.pop('aperture_scale', None)
                uppercity.arch.rnd.seed(b['city_id'])
                for s in uppercity.step_mass(b, records[str(b['city_id'])], rules[b['name']]):
                    replacements[s['name']] = s
                if b['name'] == uppercity.WC:
                    # Compact screened rooftop mass visible in 2017, above
                    # the stair enclosure in the 2014 surface inventory.
                    group(b['name']+' • Roof')
                    uppercity.shed(rect(232.57,-36.22,237.78,-30.43),34.75,44.19)
                    uppercity.shed(rect(234.29,-34.44,235.79,-32.41),44.19,44.89)
    finally:
        uppercity.arch.rnd.setstate(state)
    assert len(replacements) == 14 == sum(s['name'] in replacements for s in scene['spawns'])
    assert all(m['material'] in scene['materials'] for m in blocks.values())
    scene['spawns'] = [replacements.get(s['name'], s) for s in scene['spawns']]
    scene['meshes'] = [m for m in scene['meshes'] if m['name'].partition(' • ')[0] not in rules]
    scene['meshes'].extend(blocks.values())
    return rules

def clean(scene):
    stepped = setbacks(scene)
    kept=[]
    for m in scene['meshes']:
        tag=m['name']
        if tag=='Ancel Plaza • Wien Courtyard':continue
        if tag in ('Ground • Terraces','Ground • Lawns and walks'):
            v=np.array(m['vertices']).reshape(-1,3)
            f=np.array(m['indices']).reshape(-1,3)
            t=v[f];x,y,h=t.mean(1).T
            remove=(x>143.65)&(y>=-80.01)&(y<=236.01)
            if tag.endswith('Terraces') and m['material'] in ('Granite','Band'):
                remove|=(t[:,:,0].max(1)>148.6)&(x>120.5)&(y>31)&(y<87)
                remove|=(x>120.7)&(x<149)&(y>31)&(y<87)&(t[:,:,0].min(1)>=120.79)
            if remove.all():continue
            if remove.any():
                ids,j=np.unique(f[~remove],return_inverse=True)
                m.update(vertices=v[ids].ravel().tolist(),indices=j.ravel().tolist())
        kept.append(m)
    scene['meshes']=kept
    # Full width of each street has returned to grade. Set the buildings
    # on the opposite sidewalks at the door sill, independently retaining
    # the roof datum. Remap floor plates, spawns and aperture edges together.
    prev={b['name']:b for b in json.loads(Path('output/terrace/laser.json').read_text())['buildings']}
    for b in scene['buildings']:
        if b['name'] in stepped or not b.get('door'):continue
        x,y,h=b['door'][:3]
        if not (146<x<286 and (-18.9<y<-16 or 171<y<173)):continue
        old=b['ground'];dz=floor(x,y)-old+.047
        top=b['z'][-1];shift=-prev[b['name']]['bias']
        ratio=(top+shift-old-dz)/(top-old)
        b['aperture_scale']=round(ratio,7)
        def move(z):return np.round(old+dz+(z-old)*ratio,3)
        b.update(ground=float(move(old)),z=move(np.array(b['z'])).tolist())
        b['door'][2]=float(move(h))
        for m in scene['meshes']:
            if m['name'].partition(' • ')[0]!=b['name']:continue
            m['vertices'][2::3]=move(np.array(m['vertices'][2::3])).tolist()
        for s in scene['spawns']:
            if s['building']==b['name']:s['z']=float(move(s['z']))
        assert min(np.diff(b['z']))>2.38,b['name']
    for s in scene['spawns']:
        if s['name']=='Revson Plaza' and not s.get('building'):
            s.update(x=125.4,y=60,z=8.14,yaw=91)
def building_outline(b):
    if b.get('surface_cut'):return Polygon(b['surface_cut']).buffer(0)
    p=b['level_polygons'][b['levels'].index(b['entry'])] if b.get('level_polygons') else b['polygon']
    return Polygon(p).buffer(0)
def patch(material,region,dz=0.,solid=False):
    # Intersect the exact projected source triangles instead of lifting broad
    # faces at their four corners. Every cut stays on its parent plane.
    if region.is_empty:return
    a,b,c,d=region.bounds
    i,j=np.meshgrid(np.arange(2*np.floor(a/2),c,2),np.arange(2*np.floor(b/2),d,2))
    q=np.stack([i.ravel(),j.ravel()],axis=1)
    t=q[:,None,None,:]+np.array([[[0,0],[2,0],[0,2]],[[2,2],[0,2],[2,0]]])
    t=t.reshape(-1,3,2)
    cells=sh.polygons(t)
    sh.prepare(region)
    inside=sh.contains(region,cells)
    edge=sh.intersects(region,cells)&~inside
    z=terrain()
    if inside.any():
        xy=t[inside].reshape(-1,2)
        h=z[np.searchsorted(landform.YS,xy[:,1]),np.searchsorted(landform.XS,xy[:,0])]+dz
        verts=np.column_stack((xy,h))
        geom.emit(material,verts,range(len(verts)),solid)
    for p in sh.intersection(cells[edge],region):
        if p.area<.0001:continue
        key=geom.active,material,solid
        start=len(geom.meshes.get(key,{}).get('vertices',[]))
        poly(material,p,0.,0.,solid)
        m=geom.meshes.get(key)
        if m:
            v=m['vertices']
            for k in range(start,len(v),3):v[k+2]=round(floor(v[k],v[k+1])+dz,3)
def surface(scene):
    group(PLAZA)
    prop=[building_outline(b).buffer(-.27,join_style=2) for b in scene['buildings'] if b['style']!='below']
    paved=sh.union_all([rect(*v) for v in RANGES])
    lightwell=rect(253.8,48.0,257.65,65.)
    cut=sh.union_all(prop+[rect(*q) for q in LANDINGS]+[lightwell])
    poly('Sidewalk',lightwell,2.05,0.,True)
    yard=rect(208.87,11.82,249.61,79.92).difference(cut)
    patch('Sidewalk',paved.difference(cut).difference(yard),solid=True)
    garden=sh.union_all([rect(*v) for v in PLANT])
    strip=rect(222.68,38.85,232.61,45.40)
    patch('Wien graphite',yard.difference(garden).difference(strip),solid=True)
    patch('Pavers',yard.intersection(strip),.017,True)
    patch('Grass2',garden.intersection(paved).difference(cut),.033,True)
    # The president's garden is west of the house. Small service patches
    # on its west edge are on the same podium as the Wien lawns.
    for a,b,c,d in [(209.12,11.97,209.48,73.7),(218.7,12.1,219.02,37.9),
                     (219.65,45.4,220.,62.5),(222.7,38.85,232.5,39.1),(222.7,45.18,232.5,45.42)]:
        patch('Granite',rect(a,b,c,d),.044)
    # Stone kerb and transverse scoring on the longer concrete flags.
    for x in [144.22,147.16,284.36,287.42]:
        patch('Band',rect(x,10,x+.115,156).difference(cut),.012)
    for j in range(13,156,3):
        for xx,dx in [(144.23,3.2),(284.36,3.2)]:
            patch('Shade',rect(xx,j,xx+dx,j+.026).difference(cut),.014)
    for x in range(147,285,3):
        for y,d in [(10,1.93),(153.67,2.33)]:
            patch('Shade',rect(x,y,x+.028,y+d).difference(cut),.012)
    for x in (197,229,265):
        for y in (11.,154.5):
            h=floor(x,y)
            cone('Metal',x,y,h+.002,.38,.38,.018,20)
            cone(DARK,x,y,h+.021,.33,.33,.009,20)
            for k in range(-3,4):box('Metal',x,y+k*.076,h+.033,.55-abs(k)*.046,.022,.009)


def balustrade(p,q,r=.027,height=1.03,material=METAL):
    a,b,z=p;c,d,h=q
    n=max(1,ceil(hypot(c-a,d-b)/1.58))
    for i in range(n+1):
        t=i/n;x=a+(c-a)*t;y=b+(d-b)*t;g=z+(h-z)*t
        rod(material,(x,y,g-.05),(x,y,g+height),r,8)
        cone(material,x,y,g,.074,.067,.056,10)
    for u in (.46*height,height):
        rod(material,(a,b,z+u),(c,d,h+u),r*1.17,8,True)
def faculty_access():
    group("East • Faculty House walk")
    # Lower accessible walk and upper shortcut meet at the six risers.
    # The small gap at the bottom of the upper steps is a drainage slot.
    a,b,c,d=LANDINGS[0];k=265.37;end=267.63
    v=75.26;w=75.56
    def deck(x0,x1,y0,y1,h0,h1,mat='CutStone',solid=True):
        quad(mat,(x0,y0,h0),(x1,y0,h1),(x1,y1,h1),(x0,y1,h0),solid)
    for x0,x1 in pairwise([a,249.2,252.,255.,258.,261.,264.,k]):
        h0=3.13-(x0-a)*.005;h1=3.13-(x1-a)*.005
        g0=3.14-(x0-a)*.0582;g1=3.14-(x1-a)*.0582
        deck(x0,x1,w,d,h0,h1)
        deck(x0,x1,b,w,g0,g1)
        for y,lo,hi in [(v,g0,g1),(w,h0,h1)]:
            quad('BrickRed',(x0,y,lo-.09),(x1,y,hi-.09),(x1,y,h1+.16),(x0,y,h0+.16),True)
        deck(x0,x1,v-.025,w+.025,h0+.16,h1+.16,'Granite',True)
        balustrade((x0,v+.1,h0+.16),(x1,v+.1,h1+.16),.027,.9)
        # Both ends of the change in grade stay open. The steel handrail
        # prevents cutting diagonally between the ramp and the upper walk.
        rod(METAL,(x0,v+.1,h0+.61),(x1,v+.1,h1+.61),.025,7,True)
        for y,lo,hi in [(b+.035,g0,g1),(d-.04,h0,h1)]:
            deck(x1-.018,x1,y,y+.03,lo,hi,'Shade',False)
    for i in range(6):
        span=(end-k)/6;x=k+i*span;h=2.12+(5-i)*.154
        box('CutStone',x+span/2,(w+d)/2,h-.15,span+.001,d-w,.30,collision=True)
        box('Granite',x+span-.03,(w+d)/2,h-.0005,.044,d-w,.008)
        box('Shade',x+span+.005,(w+d)/2,h-.037,.014,d-w,.019)
    for y in [w+.055,d-.12]:
        balustrade((k,y,3.04),(end,y,2.12))
    deck(k,end,b,w,2.12,2.12)
    deck(end,c,b,d,2.12,2.12)
    for y in [75.01,76.83,78.75]:
        deck(end,c,y,y+.016,2.126,2.126,'Shade',False)
    for t in np.linspace(end,c,9):
        deck(t-.018,t,b,d,2.126,2.126,'Shade',False)
    # Fill exposed edges against the continuous terrain grid.
    for x in np.arange(a,c,.2):
        for y,h in [(d,3.13-(x-a)*.005 if x<=k else 2.12+max(0,int((end-x)/.378))*.154),
                    (b,max(2.12,3.14-(x-a)*.0582))]:
            low=floor(x,y)
            quad('Band',(x,y,low-.05),(x+.202,y,floor(x+.202,y)-.05),(x+.202,y,h+.001),(x,y,h+.001))
    for x,y in [(252.,77.69),(259.,77.69)]:
        z=3.13-(x-a)*.005
        cone(METAL,x,y,z,.19,.112,.76,12,collision=True)
        cone(METAL,x,y,z+.74,.64,.64,.064,32)
        for j in range(4):
            u=j*pi/2+.7854;dx,dy=cos(u),sin(u)
            a1=(x+dx*1.1,y+dy*1.1,z+.3)
            rod(METAL,(x,y,z+.25),a1,.055)
            rod(METAL,a1,(a1[0],a1[1],z+.46),.075)
            cone(METAL,a1[0],a1[1],z+.45,.285,.285,.064,18)
            cone('Shade',a1[0],a1[1],z+.516,.248,.247,.004,20)
    # Campus map and directional tablet at the stair pier.
    f=Frame(247.98,79.34,3.13)
    f.b('Band',0,.13,1.68,.82,.72,3.48,True)
    f.b(DARK,0,-.247,1.53,.78,.066,.97)
    for j,label in enumerate(['COLUMBIA','EAST CAMPUS','HEYMAN CENTER','FACULTY HOUSE']):
        _text(f,label,0,-.284,1.82-.165*j,.607,.066 if j else .088,LIGHT)
def fence(a,b,c,d,tall=False):
    length=hypot(c-a,d-b);u=(c-a)/length;v=(d-b)/length
    n=int(length/(.16 if tall else .207));h=2.05 if tall else .32
    for j in range(n+1):
        x=a+u*length*j/n;y=b+v*length*j/n;z=floor(x,y)
        thick=.031 if tall else .017
        if j%10==0:thick*=1.5
        box(METAL,x,y,z+h*.5,thick,thick,h+.124)
        if tall and j%2==0:cone(METAL,x,y,z+h+.057,.035,0,.114,5)
    for e in (.13,h-.11):
        for j in range(0,n,7):
            x=a+u*length*j/n;y=b+v*length*j/n
            p=a+u*length*min(j+7,n)/n;q=b+v*length*min(j+7,n)/n
            rod(METAL,(x,y,floor(x,y)+e),(p,q,floor(p,q)+e),.028 if tall else .017,6,tall)
def garden_gate():
    group('East • Gates and walls')
    for x in [209.31,211.11,217.04,220.84,226.1,231.57]:
        z=floor(x,12.02)
        for mat,w,h,l in [('Granite',.81,.44,-.10),('BrickClaret',.651,2.37,.34),('Band',.749,.132,2.71),
                            ('Sand',.819,.117,2.84),('CutStone',.67,.095,2.96)]:
            box(mat,x,12.02,z+l+h/2,w,w,h,collision=l<1)
        if x in (211.11,217.04):
            box(METAL,x,11.657,z+1.64,.541,.078,.8)
            _text(Frame(x,11.61,z),'WIEN',0,-.002,1.66,.411,.119,LIGHT)
            cone(METAL,x,12.02,z+3.07,.16,.095,.1,8)
            ball('Glow',x,12.02,z+3.38,.23,.23,.28,10)
    for x,l in [(209.31,211.11),(217.04,231.64),(248.2,265.2),(283.74,283.74)]:
        if l>x:fence(x,12.015,l,12.015,True)
    fence(283.82,12.46,283.82,20.22,True)
    fence(283.82,28.2,283.82,73.82,True)
    for px in [211.18,217.03]:fence(px,12.08,px,14.87,True)
    for x,y,w in [(220.24,11.66,1.65),(213.21,76.41,1.50)]:
        z=floor(x,y);f=Frame(x,y,z)
        for s in [-1,1]:f.b(METAL,s*w*.39,0,.959,.056,.066,2.08)
        f.b('Engineering blue',0,0,1.61,w,.087,1.004)
        for i,name in enumerate(['COLUMBIA UNIVERSITY','WIEN HALL','FACULTY HOUSE','JEROME GREENE ANNEX']):
            _text(f,name,0,-.048,1.94-i*.215,w*.876,.123 if i==0 else .079,LIGHT)
def gardens(scene):
    group('East • Wien Garden')
    rng=Random(11617)
    for a,b,c,d in [(219.81,12.4,231.8,24.13),(222.77,24.13,232.3,38.77),
                     (222.70,45.48,232.36,61.92),(220.71,46.64,222.6,61.86),(219.9,25.12,222.59,33.98)]:
        fence(a,b,a,d)
        for y in [b,d]:fence(a,y,c,y)
    for x,a,b in [(231.28,25.2,38.51),(231.28,45.62,60.95),(210.85,23.2,39.7),(210.85,46.9,63.18)]:
        for y in np.arange(a,b-.2,1.35):
            z=floor(x,y+.45)
            hedge(x,y+.64,1.37,.97,rng.uniform(.68,1.03),z-.049,rng)
            for i in range(3):sprigs(x+(1 if x<216 else -1)*rng.uniform(.54,1.04),y+i*.425,z,.332,.438,rng,True)
    for y in [38.47,45.8]:
        hedge(227.76,y,9.69,.55,.51,floor(227.76,y)+.023,rng,True)
    for x,y in [(226.93,39.43),(226.93,44.98)]:
        seat(x,y,floor(x,y)+.015,1)
    for x,y in [(222.33,38.87),(222.32,46.12),(222.32,47.07),(222.32,48.04),(220.2,64.62)]:
        z=floor(x,y);cone(DARK,x,y,z,.323,.36,.845,14,collision=True)
        cone(METAL,x,y,z+.837,.389,.389,.11,20)
        cone('Ink',x,y,z+.949,.264,.264,.01,20)
        for j in range(16):
            v=j*tau/16;dx=.349*cos(v);dy=.349*sin(v)
            rod('Black',(x+dx*.94,y+dy*.94,z+.09),(x+dx,y+dy,z+.83),.015,5)
    for x,y in [(221.98,33.85),(220.01,59.5),(210.78,17.08),(210.6,52.23),(219.2,69.23),(251.8,38.46)]:
        post(x,y,floor(x,y),3.94)
    # Benches follow the west border of the main beds.
    for x,y,a in [(222.14,35.67,pi/2),(220.2,53.17,pi/2),(220.2,56.44,pi/2),(211.81,33.16,-pi/2),(211.82,56.91,-pi/2)]:
        f=Frame(x,y,floor(x,y),-a)
        for dx in [-.81,.81]:
            for dy in [-.24,.24]:f.b(METAL,dx,dy,.204,.07,.085,.46)
            f.b(METAL,dx,.23,.694,.08,.067,.658)
            f.b(METAL,dx,0,.421,.107,.63,.08)
        for i in range(6):f.b('Oak',0,-.26+i*.095,.482,2.225,.081,.058,i==3)
        for i in range(4):f.b('Oak',0,.237+i*.018,.661+i*.101,2.225,.072,.089)
    for x,y in [(222.8,29.5),(226.9,36.8),(226.44,48.12),(226.47,53.3),(224.11,58.9),(219.47,22),(252,35.1),(262,19.47),(257.61,30.2)]:
        z=floor(x,y)
        for i in range(17):
            a=tau*rng.random();r=rng.uniform(.68,1.55)
            sprigs(x+r*cos(a),y+r*sin(a),z+.057,.33,rng.uniform(.22,.56),rng,True)


def foliage(scene):
    from canopy_field import _sample,TRUNKS
    from planting import CROWNS
    rows=[(222.38,18.21,11.2,4.88),(227.53,27.14,12,4.25),
          (223.31,35.39,13.89,5.16),(223.24,48.76,12.8,4.61),
          (224.2,57.37,14.34,4.87),(219.84,62.34,13.38,5.17),
          (229.6,36.25,4.33,2.03),(229.62,48.69,4.98,2.08),
          (223.72,16.66,5.71,2.03),(254.6,17.5,11.4,4.72),
          (260.2,29.16,15.72,4.1),(251.8,33.18,12.36,3.55),
          (255.72,39.65,8.31,3.78)]
    walls=sh.union_all([building_outline(b) for b in scene['buildings'] if b['name'] in ("President's House","Wien Hall","Faculty House")])
    with _capture() as trees:
        for x,y,h,r in rows:
            _sample(dict(x=x,y=y,z=floor(x,y)+.03,h=h,r=r,source='Uris landscape' if h<5 else 'Walk'),walls)
    old={(m['name'],m['material'],m['collision']):m for m in scene['meshes']}
    stem=old[TRUNKS,'Bark',True]
    for k,m in trees.items():
        if k not in old:scene['meshes'].append(m);continue
        dst=old[k]
        offset=len(dst['vertices'])//3
        dst['vertices'].extend(m['vertices'])
        dst['indices'].extend(offset+i for i in m['indices'])
        if 'trees' in m:
            first=len(stem['anchors'])
            for item in m['trees']:item['first']+=first
            stem['trees'].extend(m['trees']);stem['anchors'].extend(m['anchors'])
    assert sum(r['count'] for r in stem['trees'])==len(stem['anchors'])

def refine(scene):
    import east_campus,revson_court,wien_court,ancel_court
    clean(scene)
    for part in (east_campus,wien_court,revson_court,ancel_court):part.refine(scene)
    with _capture() as patches:
        surface(scene);faculty_access();gardens(scene);garden_gate()
    for m in patches.values():
        v=np.reshape(m['vertices'],(-1,3));f=np.reshape(m['indices'],(-1,3))
        a,b,c=v[f].transpose(1,0,2)
        m['indices']=f[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-9].ravel().tolist()
        if m['indices']:scene['meshes'].append(m)
    foliage(scene)
    return scene
