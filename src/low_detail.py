"""Rebuild Low's exterior from NYC's 2014 registered aerial survey.

Runs after stonework and section_fit. Keep the existing floor plates, staircase,
portico columns, interior vault and all collision below the roof. Survey datum,
architectural photographs and unresolved discrepancies: output/low-detail/README.md.
"""
from collections import Counter
from itertools import pairwise
from pathlib import Path
from math import atan2, cos, hypot, pi, sin, sqrt, tau
from random import Random
import gzip
import json

import mapbox_earcut as earcut
import numpy as np
from shapely.geometry import Polygon

import geom
from landmarks import (Frame, _lathe, _low_roof, _palmette,
                       LIGHT, SHADE, STONE, ASH, BRONZE, DARK, GLASS)
from stonework import _capture, _weld, _faces, _coping, _framed_arc, HALL

GML = Path(__file__).resolve().parents[1]/'output/survey/campus-2014.json.gz'
ORIGIN = np.array([-.550, .746, -40.50])
DECK = 6.
KEY = '551695'


def _legacy(scene):
    # Reconstruct precisely the exterior after stonework's oculus correction.
    # Replacing by bounding box would also remove the internal vault.
    centre = Frame(0,102,DECK)
    with _capture() as earlier:
        geom.group(HALL)
        _low_roof(centre,19)
        _coping(centre,False)
    with _capture() as closed:
        geom.group(HALL)
        _coping(centre,True)
    masks = {}
    for k,m in earlier.items():
        _weld(m)
        masks[k] = Counter(t.tobytes() for t in _faces(m))
        if k in closed:
            masks[k].subtract(t.tobytes() for t in _faces(closed[k]))
    for m in scene['meshes']:
        key = m['name'],m['material'],m['collision']
        if key not in masks:
            continue
        pending = masks.pop(key)
        keep = np.ones(len(m['indices'])//3,dtype=bool)
        for i,tri in enumerate(_faces(m)):
            q = tri.tobytes()
            if pending[q]:
                pending[q] -= 1
                keep[i] = False
        if any(pending.values()):
            raise ValueError(f'Inconsistent Low geometry in {key}: {pending.total()}')
        m['indices'] = np.array(m['indices']).reshape(-1,3)[keep].ravel().tolist()
        _weld(m)
    assert not masks
    # Re-proportion the upper tablet, preserving the height of the ten columns.
    # Datum is the old upper crown, not the cap on the drum.
    for m in scene['meshes']:
        if m['name']!=HALL or m['collision']:
            continue
        if m['material']==BRONZE:
            faces=_faces(m).reshape(-1,3,3)
            drop=np.all(faces[:,:,1]==71551,axis=1)|np.all(faces[:,:,1]==71261,axis=1)
            assert 6000<drop.sum()<8000
            m['indices']=np.asarray(m['indices']).reshape(-1,3)[~drop].ravel().tolist()
            _weld(m)
        a = np.array(m['vertices']).reshape(-1,3)
        x,y,z = a.T
        region = (abs(x)<17.28)&(y<77.1)&(z>19.75)&(z<25.28)
        z[region] += (z[region]-19.75)*((26.957-19.75)/(25.251-19.75)-1)
        m['vertices'] = a.round(3).ravel().tolist()


def _survey():
    raw = json.loads(gzip.decompress(GML.read_bytes()))[KEY]
    assert raw['DOITT_ID']==int(KEY)
    roofs, walls = [[(np.array(face[0][:-1])+ORIGIN).round(3) for face in raw[section]]
                    for section in ['RoofSurface','WallSurface']]
    assert len(roofs)==62 and len(roofs[49])==18
    return roofs, walls


def _dome_profile(roofs):
    # Fit the axis directly to the base circle. The lower five courses in the
    # survey are represented by horizontal annuli, with two radii at each Z.
    xy = roofs[0][:,:2]
    A = np.column_stack([2*xy,np.ones(len(xy))])
    centre = np.linalg.lstsq(A,np.sum(xy**2,axis=1),rcond=None)[0][:2]
    xyz = np.unique(np.vstack([r for r in roofs if r[:,2].min()>38]),axis=0)
    profile = []
    for z in sorted(set(xyz[:,2])):
        radii = np.linalg.norm(xyz[xyz[:,2]==z,:2]-centre,axis=1)
        rings = np.split(np.sort(radii),np.where(np.diff(np.sort(radii))>.2)[0]+1)
        for band in rings[::-1]:
            assert len(band)>=34
            profile.append((float(np.median(band)),float(z)))
    assert len(profile)==20 and profile[-1][1]==47.187
    return centre,profile


def _facet(vertices,mat='Roof',solid=True):
    i = earcut.triangulate_float64(vertices[:,:2].copy(),
                                  np.array([len(vertices)],dtype='u4'))
    assert len(i)
    geom.emit(mat,vertices,i,solid)


def _hips(roofs,walls):
    """Four hipped wings and the lower rectangle enclosing the north well."""
    hip_ids = [*range(1,27),50,51,52]
    edges = {}
    for j in hip_ids:
        face = roofs[j]
        _facet(face)
        for a,b in pairwise([*face,face[0]]):
            if np.linalg.norm(a-b)<.01:
                continue
            ends=tuple(sorted([tuple(a),tuple(b)]))
            edges[ends] = edges.get(ends,0)+1
    for i in [218,219,220,221,222,225,226]:
        verts = walls[i]
        assert min(verts[:,2])>=25.05
        geom.emit(SHADE,verts,[0,1,2] + ([0,2,3] if len(verts)==4 else []),True)
    for (a,b),count in edges.items():
        # Folded edges around hip seams and the high ridges.
        if count>=2 and max(a[2],b[2])>27.50:
            geom.rod('Metal',a,b,.046,6)
            continue
        if count!=1 or min(a[2],b[2])<26.95 or max(a[2],b[2])>26.96:
            continue
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        if abs(x)<17.53 and 85.14<y<119.70:
            continue
        length = hypot(b[0]-a[0],b[1]-a[1])
        if length<.1:continue
        angle=atan2(b[1]-a[1],b[0]-a[0])
        if (x*cos(angle+pi/2)+(y-102.48)*sin(angle+pi/2))>0:angle+=pi
        f=Frame(x,y,0,angle)
        # Screen behind the front tablet, single return fascia on the wings.
        if y<73 and abs(x)<14.7:
            f.b(SHADE,0,.23,25.968,length,.33,1.935,True)
            continue
        f.b('Limestone',0,.134,25.963,length+.06,.41,1.927,True)
        for z,d,h,mat in [(25.08,.59,.147,'Band'),(25.28,.42,.12,SHADE),
                          (26.21,.19,.095,'Band'),(26.47,.29,.113,STONE),
                          (26.588,.45,.14,SHADE),(26.743,.55,.165,'Ivory'),
                          (26.891,.45,.13,ASH)]:
            f.b(mat,0,-d*.5+.015,z,length+.18,d,h)
        for j in range(1,round(length/1.94)):
            f.panel('Shade',-length*.5+j*1.94,-.079,25.79,.021,.774)
        n=round(length/.43)
        for j in range(n):
            f.b('Band',length*((j+.5)/n-.5),-.235,26.360,.203,.286,.177)


def _drum_window(f):
    """Inset semicircular lights, radial keystones, bronze mesh and deep reveals."""
    r,sill=6.56,27.196
    # Glazing is set into the octagonal wall, not laid over the stone.
    for j in range(54):
        def p(i):return r*cos(i*pi/54),.347,sill+r*sin(i*pi/54)
        f.t(GLASS,(0,.347,sill),p(j),p(j+1),True)
    # Leaded rectangular grid under a secondary diamond screen.
    def half_span(x):
        return sqrt(max(0,r*r-x*x))
    for j in range(-17,18):
        x=r*j/18
        h=half_span(x)
        if j%6==0:
            f.b('Band',x,.111,sill+.5*h,.271,.424,h+.046,True)
            for s in [-1,1]:
                f.b(SHADE,x+.119*s,-.096,sill+.5*h,.043,.092,h)
                f.panel('Ivory',x+.095*s,-.142,sill+.5*h,.027,h-.028)
            for i in range(1,int(h/.806)+1):
                f.panel(ASH,x,-.12,sill+i*.806,.202,.019)
        else:
            f.panel(BRONZE,x,.299,sill+.5*h,.047 if j%3 else .087,h)
            f.panel(ASH,x-.018,.291,sill+.5*h,.013,h)
    for i in range(1,18):
        h=r*i/18
        f.panel(DARK,0,.317,sill+h,2*half_span(h),.052 if i%2 else .077)
        if i%2==0:
            f.panel(ASH,0,.314,sill+h+.021,2*half_span(h+.021),.024)
    for s in [-1,1]:
        for i in range(-8,13):
            k=i*r/9
            u=sqrt(2*r*r-k*k)
            lo=max(-k,(-u-k)/2)
            hi=(u-k)/2
            if hi-lo>.03:
                f.stroke('Shade',s*lo,sill+lo+k,s*hi,sill+hi+k,.331+.003*s,.032)
    # Voussoir joints are radial from the spring point, including the reveal.
    _framed_arc(f,sill,[(6.54,.343),(6.54,.119),(6.61,.063),(6.62,-.09),
                        (6.71,-.144),(6.755,-.088),(6.778,-.102),(7.08,-.102),
                        (7.119,-.18),(7.21,-.175),(7.26,-.062),(7.26,.02)],
                [BRONZE,'Band',SHADE,STONE,SHADE,'Band','Ivory',SHADE,STONE,
                 'Band',SHADE],54)
    for i in range(1,27):
        th=i*pi/27
        def p(a,y,rad):return rad*cos(a),y,sill+rad*sin(a)
        for ra,rb,y in [(6.54,6.742,-.161),(6.742,7.084,-.11),(7.084,7.249,-.19)]:
            f.q(ASH,p(th-.002,y,ra),p(th-.002,y,rb),p(th+.002,y,rb),p(th+.002,y,ra))
    for j in [-1,0,1]:
        z=sill+7.098
        d=-.28 if not j else -.231
        f.b('Band',.373*j,d+.14,z,.364,.36,.99 if not j else .863)
        f.b('Ivory',.373*j,d-.056,z+.307,.308,.083,.107)
        f.b(STONE,.373*j,d-.032,z-.14,.223,.116,.684)
    f.b('Band',0,.061,sill-.104,15.04,.72,.213)
    f.b(STONE,0,-.228,sill-.057,14.91,.276,.14)


def _wall(f,width,window):
    sill = 27.196
    # Upper splayed corners retain the short returns in the survey.
    if window:
        r = 6.56
        for s in [-1,1]:
            f.b(STONE,s*(width/2+r)/2,.147,30.881,width/2-r,.291,8.01,True)
        for j in range(54):
            def a(k):
                return r*cos(pi*k/54),.002,sill+r*sin(pi*k/54)
            p,q=a(j),a(j+1)
            f.q(STONE,q,p,(p[0],.002,34.96),(q[0],.002,34.96),True)
        f.b(SHADE,0,.139,26.962,2*r,.262,.436,True)
        _drum_window(f)
    else:
        f.b('Band',0,.154,30.82,width,.308,8.11,True)
    # Horizontal limestone courses stop at the archivolt.
    for i in range(11):
        z=26.98+i*.714
        def start(height):
            return sqrt(max(0,7.26**2-max(0,height-sill)**2)) if window else 0
        for side in [-1,1]:
            h0=start(z)
            if h0>width*.5:continue
            w=width*.5-h0
            f.panel(ASH,side*(width*.5+h0)*.5,-.012,z,w,.022)
            f.panel('Ivory',side*(width*.5+h0)*.5,-.009,z+.024,w,.016)
            u=width*.5-(.901 if i%2 else 1.896)
            while u>h0+.05:
                f.panel(SHADE,side*u,-.013,z+.355,.019,.647)
                u-=2.111
    # Fluted upper entablature, dentils and open iron rail.
    f.b(STONE,0,.107,35.563,width,.28,1.68,True)
    for z,d,h,col in [(34.620,.221,.16,SHADE),(34.904,.289,.463,STONE),
                      (35.22,.383,.206,'Band'),(35.307,.431,.054,'Ivory'),
                      (35.472,.307,.241,ASH),(35.727,.618,.155,'Band'),
                      (35.921,.567,.225,'Ivory'),(36.09,.37,.149,ASH),
                      (36.236,.439,.20,'Band'),(36.462,.455,.276,STONE),
                      (36.581,.477,.067,DARK)]:
        f.b(col,0,.061-.5*d,z,width+d*.34,d+.122,h)
    count=max(1,round(width/.652))
    for i in range(count):
        x=width*((i+.5)/count-.5)
        f.b('Ivory',x,-.386,35.492,.264,.405,.324)
        f.b('Band',x,-.437,35.378,.231,.252,.098)
        f.b(SHADE,x,-.485,35.34,.194,.108,.044)
        if i%2==0:
            _palmette(f,x,-.476,36.431,.573,STONE,7)
        else:
            f.t(SHADE,(x-.197,-.48,36.51),(x+.197,-.48,36.51),(x,-.532,36.842))
    f.b(BRONZE,0,.115,37.746,width,.046,.037)
    count=max(1,round(width/1.664))
    for i in range(count):
        x=width*(i/count-.5)
        f.b(DARK,x,.115,37.175,.043,.044,1.146)


def _drum(roofs,centre):
    ring=roofs[49]
    # Keep the centre of the drum open over the existing blue interior vault.
    hole = [(centre[0]+8.5*cos(a),centre[1]+8.5*sin(a))
            for a in np.arange(48)*tau/48]
    geom.poly('Band',Polygon(ring[:,:2],[hole]),36.613,0,collision=True)
    edges=[0,1,2,3,4,5,6,7,8,9,10,11,14,15,16,17]
    for i,j in pairwise([*edges,0]):
        a,b=ring[i],ring[j]
        dx,dy=b[:2]-a[:2]
        mid=(a+b)*.5
        f=Frame(*mid[:2],0,atan2(dy,dx))
        _wall(f,hypot(dx,dy),i in (3,7,11,17))


def _granite(centre,profile):
    """Stone crown derived from the outer contours of the survey courses."""
    f=Frame(*centre,0)
    radius,base=profile[0]
    assert 15.55<radius<15.6
    # The 2014 annuli resolve both inner and outer edges of the lower crown.
    # Fit the outer silhouette, then subdivide for visibly staggered ashlar.
    outer=[p for i,p in enumerate(profile) if not i or p[1]>profile[i-1][1]]
    _lathe(f,[(radius,36.595),(radius,base)],SHADE,144,solid=True)
    for z,h,d,m in [(36.684,.067,.109,'Band'),(36.823,.20,.089,STONE),
                    (37.089,.051,.038,ASH),(37.373,.059,.057,STONE),
                    (37.683,.033,.033,ASH),(38.041,.039,.037,ASH),
                    (38.346,.051,.041,'Band'),(38.627,.038,.033,ASH),
                    (38.928,.091,.075,'Band')]:
        rm=radius+d
        _lathe(f,[(radius-.013,z-h*.5),(rm,z-h*.42),(rm,z+h*.32),
                  (radius-.013,z+h*.5)],[ASH,m,STONE],144)
    for j in range(64):
        a=tau*j/64
        for row in range(6):
            t=a+(row%2)*pi/64
            x,y=(radius+.017)*cos(t),(radius+.017)*sin(t)
            f.wall(x,y,37.071+row*.322,t+pi/2).panel(ASH,0,0,.161,.02,.28)
    # Keep the skin of individual stones independent of the supporting
    # shell. Walker treats near-vertical chamfers as walls. The underside
    # is continuous and each segment is constrained just below 45 degrees.
    bearing=[(radius,base-.026)]
    for r,z in outer[1:]:
        prev,height=bearing[-1]
        bearing.append((r,min(z-.026,height+.98*(prev-r))))
    _lathe(f,bearing+[ (outer[-1][0]-.027,outer[-1][1]-.004) ],SHADE,144,solid=True)
    rows=[outer[0]]
    for a,b in pairwise(outer):
        n=max(1,round(hypot(b[0]-a[0],b[1]-a[1])/.543))
        for j in range(1,n+1):
            rows.append(tuple(l+(r-l)*j/n for l,r in zip(a,b)))
    rng=Random(1897)
    # Each outer edge is shared by adjacent blocks. Short local bevels
    # disappear smoothly when a course becomes subpixel in the plaza view.
    n=144
    def polar(r,z,a):
        return r*cos(a),r*sin(a),z
    for k,((r0,z0),(r1,z1)) in enumerate(pairwise(rows)):
        run=r0-r1;rise=z1-z0
        d=hypot(run,rise)
        v,w=.026*run/d,.026*rise/d
        step=(2 if r0>10.3 else 3 if r0>6.95 else 4 if r0>4.4 else 6 if r0>2.7 else 8)
        offset=(k%2)*(step//2)
        for j in range(offset,n+offset,step):
            # Keep the same 144 angular subdivisions on both sides of
            # every row, including where the number of stone blocks changes.
            tint=rng.choice([STONE,'Ivory','Sand','Sand',STONE,'Mortar','Band'])
            def p(i):
                t=tau*(j+i)/n
                return (polar(r0,z0-.014,t),polar(r1,z1-.014,t),
                        polar(r0-v,z0+w,t+(.016/r0 if i==0 else -.016/r0 if i==step else 0)),
                        polar(r1+v,z1-w,t+(.016/r1 if i==0 else -.016/r1 if i==step else 0)))
            aa,bb,cc,dd=p(0)
            f.q(SHADE,aa,cc,dd,bb)
            for i in range(step):
                e,g,h,jj=p(i+1)
                f.q(ASH,aa,e,h,cc)
                f.q(tint,cc,h,jj,dd)
                f.q(SHADE,dd,jj,g,bb)
                aa,bb,cc,dd=e,g,h,jj
            f.q(SHADE,aa,bb,dd,cc)
    r,z=rows[-1]
    _lathe(f,[(r,z-.014),(r-.027,z),(0,z)],['Band','Sand'],144,solid=True)


def refine(scene):
    """Rebuild one landmark from the registered elevation packet."""
    roofs,walls=_survey()
    centre,profile=_dome_profile(roofs)
    _legacy(scene)
    with _capture() as shell:
        geom.group(HALL)
        _hips(roofs,walls)
        _drum(roofs,centre)
        _granite(centre,profile)
        _frieze(Frame(0,77,0))
    for m in shell.values():
        if m['material'] not in scene['materials']:
            raise ValueError(m['material'])
        _weld(m)
        if m['indices']:
            scene['meshes'].append(m)


# Capitals traced as paths so separators, widths and letter weights are
# independent of the fonts present on the machine running the exporter.
def _glyphs():
    arc=[(.42+.42*cos(a),.5+.5*sin(a)) for a in np.linspace(pi*.215,pi*1.785,18)]
    bowl=[(0.,1),(.43,1),(.58,.95),(.65,.84),(.65,.702),(.6,.609),(.45,.53),(0,.53)]
    e=[(.596,1),(0,1),(0,0),(.623,0)]
    letters={
        'A':[[(0,0),(.39,1),(.77,0)],[(.14,.347),(.64,.347)]],
        'B':[[(0,0),*bowl],[(.43,.53),(.609,.48),(.685,.38),(.69,.188),(.599,.068),(.47,0),(0,0)]],
        'C':[arc], 'D':[[(0,0),(0,1),(.331,1),(.531,.954),(.684,.825),(.76,.648),(.77,.39),(.681,.179),(.538,.05),(.34,0),(0,0)]],
        'E':[e,[(0,.501),(.514,.501)]],'F':[e[:3],[(0,.521),(.509,.521)]],
        'G':[[*arc[:15],(.625,.068),(.775,.154),(.775,.445),(.478,.445)]],
        'H':[[(0,0),(0,1)],[(.718,0),(.718,1)],[(0,.508),(.718,.508)]],
        'I':[[(0,0),(0,1)]],'K':[[(0,0),(0,1)],[(.675,1),(0,.339)],[(.234,.57),(.729,0)]],
        'L':[[(0,1),(0,0),(.561,0)]],
        'M':[[(0,0),(.058,1),(.47,.118),(.882,1),(.932,0)]],
        'N':[[(0,0),(0,1),(.729,0),(.729,1)]],
        'O':[[*( (.429+.429*cos(a),.5+.5*sin(a)) for a in np.arange(21)*pi/10)]],
        'P':[[(0,0),*bowl]],'R':[[(0,0),*bowl],[(.304,.53),(.713,0)]],
        'S':[[(.61,.922),(.5,.99),(.305,1),(.122,.937),(.04,.834),(.04,.714),(.137,.598),(.487,.44),(.599,.355),(.647,.237),(.61,.107),(.485,.022),(.301,0),(.117,.03),(0,.114)]],
        'T':[[(0,1),(.736,1)],[(.368,1),(.368,0)]],
        'U':[[(0,1),(0,.328),(.029,.173),(.118,.072),(.229,.013),(.361,0),(.503,.019),(.618,.093),(.713,.205),(.729,.359),(.729,1)]],
        'V':[[(0,1),(.386,0),(.767,1)]],'W':[[(0,1),(.284,0),(.572,.914),(.861,0),(1.157,1)]],
        'X':[[(0,1),(.698,0)],[(0,0),(.698,1)]],'Y':[[(0,1),(.389,.474),(.778,1)],[(.389,.474),(.389,0)]],
        "'":[[(.033,1),(0,.798)]],'-':[[(0,.475),(.698,.475)]]
    }
    return letters


def _type(f):
    from shapely import LineString, union_all
    letters=_glyphs()
    cache={}
    # Triangulate each word once per weight. Centered triangular word dividers
    # are separate chips, not the baseline punctuation of a print typeface.
    def letter(key,bold):
        if key==' ':return .262,[]
        if (key,bold) not in cache:
            width=.047 if bold else .039
            paths=[LineString(path) for path in letters[key]]
            ink=union_all([p.buffer(width,cap_style='flat',join_style='mitre',mitre_limit=1.8) for p in paths])
            ordinates=[np.array(part.coords)[:-1] for part in (ink.exterior,*ink.interiors)]
            pts=np.vstack(ordinates)
            ids=earcut.triangulate_float64(pts,np.cumsum(list(map(len,ordinates)),dtype='u4'))
            cache[key,bold]=ink.bounds[2]-ink.bounds[0],pts[ids].reshape((-1,3,2))
        return cache[key,bold]
    def write(text,x,y,z,w,h,bold=False):
        cuts=[letter(c,bold) for c in text]
        width=w/sum(len_+.245 for len_,_ in cuts)
        start=x-w/2+.14*width
        for j,((len_,shape),c) in enumerate(zip(cuts,text)):
            if c==' ' and '-' not in text[max(j-1,0):j+2]:
                u=start+width*.141
                f.t('Ink' if bold else 'Shade',(u-.083*h,y,z),(u+.073*h,y,z-.071*h),(u+.073*h,y,z+.071*h))
            elif c!=' ':
                for tr in shape:
                    f.t('Ink' if bold else 'Shade',*[(start+a*width,y,z+(b-.5)*h) for a,b in tr])
            start+=(len_+.245)*width
    write('THE LIBRARY OF COLUMBIA UNIVERSITY',0,-5.743,21.461,15.45,.573,True)
    write('MDCCLIV',-12.944,-5.743,21.461,2.025,.333,True)
    write('MDCCCXCVII',12.944,-5.743,21.461,2.318,.333,True)
    for text,z,w,h in [
        ("KING'S COLLEGE FOUNDED IN THE PROVINCE OF NEW YORK",25.583,17.44,.341),
        ("BY ROYAL CHARTER IN THE REIGN OF GEORGE II",25.089,10.85,.249),
        ("PERPETUATED AS COLUMBIA COLLEGE BY THE PEOPLE OF THE STATE OF NEW YORK",24.622,19.28,.269),
        ("WHEN THEY BECAME FREE AND INDEPENDENT - MAINTAINED AND CHERISHED FROM GENERATION TO GENERATION",24.179,23.715,.243),
        ("FOR THE ADVANCEMENT OF THE PUBLIC GOOD AND THE GLORY OF ALMIGHTY GOD",23.762,17.11,.236)]:
        write(text,0,-5.451,z,w,h)


def _frieze(f):
    _type(f)
    # Deep shadow below the egg-and-dart moulding, small incised marks and
    # a projecting cyma undercut at the top of the inscribed attic.
    rng=Random(1754)
    for z,d,w,h,mat in [
        (20.707,5.907,31.211,.06,SHADE),(20.8,5.784,30.93,.051,ASH),
        (21.897,5.863,31.153,.061,ASH),(22.112,5.97,31.354,.086,BRONZE),
        (22.616,6.171,31.81,.074,ASH),(22.752,6.254,31.973,.088,'Band'),
        (22.991,6.217,31.799,.064,'Shade'),(23.22,5.675,30.639,.092,'Band'),
        (25.95,5.531,30.624,.054,'Band'),(26.057,5.64,30.69,.093,ASH),
        (26.361,5.782,30.911,.051,ASH),(26.84,5.557,30.713,.079,'Shade')]:
        f.b(mat,0,-d+.122,z,w,.244,h)
    for i in range(-57,58):
        # Individual ogee leaves, opening down into the cast shadow.
        x=i*.264
        for y,z,scale in [(-5.93,20.674,.092),(-5.956,22.087,.105),(-5.66,26.089,.097)]:
            root=(x,y,z+.074)
            p=(x-.084,y,z+.017)
            tip=(x,y-.012,z-scale)
            q=(x+.084,y,z+.017)
            middle=(x,y-.061,z+.003)
            f.t('Band',p,tip,middle)
            f.t(SHADE,tip,q,middle)
            f.t(STONE,q,root,middle)
            f.t('Band',root,p,middle)
    for i in range(-30,31):
        x=i*.51
        f.b(ASH,x,-6.028,22.334,.103,.108,.215)
        f.b('Band',x,-6.076,22.249,.121,.084,.061)
    for s in [-1,1]:
        for u in [11.243,14.666]:
            x=u*s
            for j in range(23):
                a,b=tau*j/23,tau*(j+.925)/23
                def point(t,r,d):return x+r*cos(t),d,21.472+r*1.233*sin(t)
                v=point(a+.118,.363,-5.929)
                f.t(BRONZE,point(a,.411,-5.917),point(b,.428,-5.904),v)
                f.t('Shade',v,point(b,.428,-5.904),point(b,.318,-5.906))
                f.t('Shade',point(a,.307,-5.9),point(a,.411,-5.917),v)
        for x in [4.58,8.961,11.921]:
            f.panel(SHADE,x*s,-5.444,24.609,.014,2.613)
    # Oxidised runoff along the low edge of the stone line and narrow
    # descending trails at select bed joints, based on the frieze photograph.
    for i in range(245):
        x=rng.uniform(-14,14)
        z=rng.uniform(20.919,21.086)
        w=rng.uniform(.011,.065)
        f.t(rng.choice(['Mortar','Band',SHADE]),(x-w,-5.731,z),(x+w,-5.731,z),
            (x+.011,-5.732,z-rng.uniform(.024,.074)))
    for j in [-7,-5,-3,-2,2,5,6]:
        x=j*2.049
        for offset in [-.071,0,.063]:
            z=25.95
            u=x+offset
            f.t(rng.choice(['Band','Mortar',SHADE]),(u-.034,-5.44,z),
                (u+.034,-5.44,z),(u-.008,-5.44,z-rng.uniform(.181,.476)))

    # The outermost pilasters continue up as squared end returns behind
    # the inscription. They carry the part of each hip outside the tablet.
    for s in [-1,1]:
        x=s*16.182
        f.b(STONE,x,-2.443,22.992,1.998,4.618,7.685)
        f.b('Band',x,-4.617,22.918,1.985,.357,7.792)
        for i in range(10):
            f.panel(SHADE,x,-4.806,19.443+.722*i,1.979,.019)
        for z,d,h,m in [(19.624,5.084,.183,'Ivory'),(19.845,5.164,.172,SHADE),
                        (20.051,5.230,.165,'Ivory'),(21.511,4.844,.072,'Band'),
                        (26.251,5.006,.162,ASH),(26.432,5.173,.148,'Band'),
                        (26.597,5.194,.129,STONE),(26.732,5.233,.083,'Ivory')]:
            f.b(m,x,-d+.202,z,2.154,.404,h)
            f.b(m,s*(17.164+.28*(d-4.9)),-2.68,z,.182,d-.207,h)
        for j in range(3):
            _palmette(f,x+.658*(j-1),-5.081,26.772,.384,STONE,7)
