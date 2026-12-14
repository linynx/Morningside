"""College Walk, looking east from Broadway. Both folios and sphere are
modelled in local stone. Not scans of the figures. Pillar centres inferred
from the high flat returns of the 2017 survey, not the OSM entrances.
"""
from math import pi,sin,cos,tau,hypot
from random import Random
import numpy as np
from geom import box, group, cone, rod, ball
from landscape import lathe
from landmarks import Frame,_drape,_sculpt,_text,_palmette
from stonework import _capture,_weld
from field import remove

GATE='Gate • Broadway'
PINK='Gate granite'
ROSE='Pylon Vermont'
FLECK='Pylon score'
FACE='Carrara'
LIGHT='Sculpture edge'
FOLD='Drapery'
DARK='Gate Iron'
IRON='Gate Bronze'
GOLD='Gate Gilt'
OPAL='Columbia_Opal'
MATS={PINK:'a99180',ROSE:'b9a595',FLECK:'8b786a',FACE:'c2c1bc',LIGHT:'cecdc5',FOLD:'aca69d',
      DARK:'212429', IRON:'393a39',GOLD:'cd9b4e','Plum blossom':'96528d','Petunia':'d98aad',
      'Trailing vine':'95a563','Box leaf':'4d652f','Folio':'bab29d','Pylon relief':'d1b9a5'}
# local right = south. The northern figure cradles a sphere, the southern one a book.
def marble(f,science):
    def bulb(x,y,z,w,d,h,m=FACE,n=10):
        ball(m,*f.p(x,y,z),d,w,h,n)
    def sculpt(path,m=FACE,n=10,folds=0):
        _sculpt(f,path,n,m,folds)
    for side in [-1,1]:
        u=.217*side
        bulb(u,-.106,.075,.108,.251,.072,FOLD)
        bulb(u,-.119,.103,.091,.218,.092)
        for i in range(5):
            bulb(u+(i-2)*.033,-.333+.011*i,.092,.023,.039,.025,FACE,6)
    # Alternating ribs with quiet areas between ridges, then a gathered waist.
    profiles=[(.095,0,.076,.474,.322,.112),(.34,-.006,.068,.446,.302,.096),
              (.86,-.014,.067,.405,.284,.137),(1.34,-.017,.075,.394,.263,.124),
              (1.70,-.028,.062,.379,.275,.105),(1.89,-.012,.056,.383,.276,.092),
              (2.02,.003,.038,.312,.237,.066)]
    _drape(f,profiles,56,FACE,14)
    for i in range(-4,5):
        x=i*.084
        path=[]
        for z,_,v,r,d,_ in profiles:
            t=x*r/.48+.031*sin(z*2+i)
            path.append((t,v-d*(1-(x/.478)**2)**.5-.008,z,.016 if z<.5 else .026,.035))
        sculpt(path,LIGHT,6)
    _drape(f,[(1.84,0,.053,.336,.212,.03),(2.1,.009,.017,.326,.222,.034),
              (2.324,.009,.012,.395,.238,.036),(2.5,-.009,.022,.438,.219,.039),
              (2.595,-.017,.021,.31,.18,.035),(2.66,-.022,-.02,.113,.109,.015)],32,FACE,6)
    for side in (-1,1):
        sculpt([(.40*side,.036,2.527,.123,.14),(.451*side,.047,2.29,.15,.198),
          (.438*side,.045,2.045,.168,.166),(.44*side,.083,1.84,.107,.147),
          (.402*side,.119,1.52,.041,.071)],FOLD,17,7)
    # Neck, jaw and face planes. Separate nose bridge, brows, ears and curls.
    g=f.wall(-.021,-.016,2.56,.15 if science else -.13)
    _drape(g,[(0,0,0,.137,.095,.02),(.16,0,0,.111,.105,.02),(.229,0,-.101,.087,.104,0),
              (.246,0,-.072,.132,.145,.01),(.34,0,-.046,.161,.17,0),(.45,0,-.038,.151,.175,0),
              (.536,.002,-.008,.123,.141,0),(.574,.002,0,.048,.083,0)],18,FACE,6)
    _sculpt(g,[(0,-.202,.42,.017,.019),(0,-.246,.333,.021,.02),
               (0,-.226,.321,.035,.027)],9,LIGHT)
    for side in (-1,1):
        ball(FOLD,*g.p(side*.156,-.02,.347),.037,.024,.059,8)
        for z,v,h,m in [(.399,-.207,.017,LIGHT),(.374,-.202,.011,FOLD)]:
            ball(m,*g.p(side*.063,v,z),.019,.052,h,8)
    ball(FOLD,*g.p(0,-.217,.285),.011,.048,.011,8)
    ball(FOLD,*g.p(0,.007,.473),.189,.18,.141,14)
    rng=Random(1890+science)
    for i in range(36):
        a=i*2.4;r=.156*(i/35)**.44
        ball(FACE,*g.p(r*sin(a),r*cos(a)-.021,.62-.13*(i/35)+.023*sin(7*a)),.051,.049,.036+rng.random()*.016,7)
    for i in range(14):
        a=(i/13-.5)*3.5
        ball(FOLD,*g.p(.145*sin(a),.131*cos(a)+.012,.40+.033*sin(i)),.057,.053,.078,7)
    if science:
        # Raised shoulder fold, a suspended cloth, sphere supported by the other hand.
        for i in range(7):
            k=i*.021
            sculpt([(-.315+.45*k,-.079,2.592,.041,.035),(-.315+k,-.275,2.35,.058,.042),
                (-.22+k,-.292,2.12+k,.053,.039),(.03,-.318,1.98+k,.063,.047),
                (.296,-.245,2.06+k,.036,.034)],FACE if i%2 else LIGHT,9)
        bulb(.222,-.337,2.168,.229,.229,.229,LIGHT,22)
        sculpt([(.344,0,2.489,.112,.13),(.471,-.076,2.26,.136,.15),(.485,-.076,2.005,.092,.104),
                (.405,-.27,1.949,.114,.099),(.252,-.422,1.987,.068,.058),(.158,-.474,2.02,.054,.043)],FACE,14)
        sculpt([(-.394,.02,2.508,.11,.116),(-.503,-.042,2.344,.122,.142),(-.525,-.14,2.069,.123,.12),
                (-.433,-.297,2.23,.112,.109),(-.35,-.323,2.371,.073,.068),(-.304,-.281,2.521,.077,.063)],FACE,14)
        for j in range(4):
            bulb(-.337+.032*j,-.303,2.51+.009*j,.021,.038,.059,LIGHT,7)
            bulb(.19+.02*j,-.499,2.027+.023*j,.092,.027,.014,FACE,7)
    else:
        # The open pages project clear of the robe, with two sloping cover boards.
        for i in range(6):
            k=i*.039
            sculpt([(.23+k*.5,-.14,2.559,.044,.032),(.18+k,-.28,2.32,.052,.043),
               (.162+k,-.289,2.03,.05,.032),(.099+k,-.232,1.836-.28*k,.043,.031)],LIGHT if i%2 else FACE,9)
        for side in [-1,1]:
            a=f.wall(-.182,-.446,2.31,side*.34)
            a.b('Folio',side*.189,.012,0,.38,.065,.432)
            a.b(LIGHT,side*.188,-.032,0,.365,.025,.415)
            for j in range(6):a.b(FACE,side*.195,-.047,.137-j*.044,.268,.004,.006)
        sculpt([(-.385,.028,2.51,.126,.128),(-.475,-.05,2.319,.146,.122),(-.51,-.154,2.037,.118,.11),
                (-.383,-.34,2.003,.111,.094),(-.154,-.41,2.067,.074,.064),(.013,-.41,2.127,.047,.036)],FACE,15)
        sculpt([(.371,0,2.515,.145,.16),(.472,-.092,2.288,.146,.133),(.487,-.188,2.137,.104,.093),
                (.329,-.35,2.317,.105,.092),(.245,-.389,2.485,.071,.067),(.138,-.372,2.516,.048,.042)],FACE,15)
        for i in range(4):
            bulb(.148+i*.021,-.391,2.542-i*.032,.071,.024,.019,LIGHT,7)
            bulb(-.116,-.475,2.063+.024*i,.082,.027,.016,FACE,7)

def pylon(x,y,science):
    h=6.14 if science else 6.45
    f=Frame(x,y,0,-pi/2)
    f.b(PINK,0,0,.274,1.876,1.87,.706,True)
    for z,w,t,m in [(.62,1.793,.117,'Pylon relief'),(.704,1.732,.096,PINK),(.761,1.653,.057,FLECK),
                 (.803,1.619,.081,ROSE),(h-.29,1.626,.082,FLECK),(h-.23,1.684,.054,'Pylon relief'),
                 (h-.101,1.743,.132,ROSE),(h,1.831,.065,'Pylon relief'),(h+.076,1.89,.092,PINK),
                 (h+.179,1.993,.132,'Pylon relief'),(h+.269,2.078,.073,ROSE)]:
        f.b(m,0,0,z,w,w,t)
    f.b(FLECK,0,0,(h+.51)/2,1.505,1.505,h-1.119,True)
    for i in range(5):
        rise=(h-1.12)/5
        f.b(ROSE,0,0,.811+rise*(i+.5),1.551,1.551,rise-.012)
    for s in range(4):
        g=f.wall(0,0,0,pi*.5*s)
        for u in (-.66,.66):
            g.b(PINK,u,-.787,(h+.50)/2,.163,.056,h-1.13)
            g.b('Pylon relief',u-.069,-.817,(h+.50)/2,.021,.02,h-1.145)
        for i in range(13):
            g.b('Pylon relief',.14*(i-6),-.917,h+.124,.074,.081,.094)
        for j in range(7):
            _palmette(g,.207*(j-3),-.792,h-.515,.076,'Pylon relief',5)
    # Plinth and pedestal extend toward the avenue.
    f.b(PINK,0,-1.25,.246,1.65,1.041,.585,True)
    for z,w,t,d,m in [(.526,1.528,.122,1.04,ROSE),(.627,1.438,.088,.998,'Pylon relief'),
            (.683,1.387,.042,.96,FLECK),(1.214,1.351,1.065,.912,ROSE),(1.77,1.404,.211,.981,PINK),
            (1.954,1.29,.16,.904,FACE)]:
        f.b(m,0,-1.188,z,w,d,t,z>1)
    if science:_text(f,'SCIENTIA',0,-1.647,1.228,.78,.081,FLECK)
    else:
        _text(f,'HIC LABOR',0,-1.647,1.291,.803,.062,FLECK)
        _text(f,'HAEC QVIES',0,-1.647,1.164,.84,.062,FLECK)
    marble(f.wall(0,-1.072,2.021),science)
    # Cup, foot, gadrooning, lip and opposed scroll handles.
    lathe(x,y,h,[(r,z,m) for r,z,m in [(.41,.307,PINK),(.437,.378,ROSE),(.277,.463,PINK),
          (.297,.527,ROSE),(.417,.606,PINK),(.526,.753,ROSE),(.54,1.009,'Pylon relief'),
          (.502,1.22,ROSE),(.539,1.38,ROSE),(.626,1.53,PINK),(.705,1.602,'Pylon relief'),
          (.695,1.664,FLECK),(.625,1.661,FLECK),(.488,1.4,FLECK),(.001,1.285,FLECK)]],32)
    for j in range(26):
        a=tau*j/26
        g=f.wall(0,0,h,a)
        _sculpt(g,[(0,-.32,.57,.012,.011),(0,-.48,.704,.047,.038),
                   (0,-.545,.86,.051,.042),(0,-.538,1,.022,.027)],7,'Pylon relief')
    for s in [-1,1]:
        _sculpt(f,[(s*.482,0,h+.721,.062,.062),(s*.67,0,h+.944,.077,.063),
           (s*.671,0,h+1.184,.073,.068),(s*.535,0,h+1.193,.057,.054)],11,ROSE)

def scroll(f,u,v,z,sign,r,m=IRON):
    last=None
    for j in range(18):
        phi=j*.422-1.74
        a=r*(1.-j*.045)
        q=f.p(u+sign*a*cos(phi),v,z+a*sin(phi))
        if last:rod(m,last,q,.013 if m==GOLD else .017,5)
        last=q

def badge(x,y,h):
    f=Frame(x,y,h,-pi/2)
    f.b(IRON,0,0,.055,.282,.27,.096)
    cone(GOLD,x,y,h+.089,.113,.145,.064,10)
    lathe(x,y,h,[(.145,.147,GOLD),(.15,.167,GOLD),(.127,.179,GOLD)],10)
    for i in range(5):
        a=tau*i/5
        g=f.wall(0,0,0,a)
        _sculpt(g,[(0,-.11,.143,.014,.018),(0,-.155,.227,.021,.019),
                   (0,-.123,.27,.026,.022),(0,0,.31,.015,.014)],6,GOLD)
        ball(GOLD,*g.p(0,-.146,.274),.025,.026,.029,6)
    cone(GOLD,x,y,h+.302,.019,.013,.077,6)
    f.b(GOLD,0,0,.361,.072,.017,.017)

def lantern(x,y,h):
    lathe(x,y,h,[(.23,0,IRON),(.224,.086,DARK),(.148,.178,DARK),(.161,.244,IRON),
        (.112,.326,DARK),(.134,.409,IRON),(.23,.482,DARK),(.248,.544,OPAL),(.276,.923,OPAL),
        (.31,1.04,IRON),(.362,1.089,DARK),(.338,1.132,IRON),(.213,1.208,IRON),(.102,1.26,DARK),
        (.114,1.288,IRON),(.06,1.34,IRON),(.009,1.482,DARK)],8)
    for i in range(8):
        a=i*pi/4
        def at(r,k):return (x+cos(a)*r,y+sin(a)*r,h+k)
        rod(DARK,at(.233,.477),at(.323,1.092),.023,6)
        rod(IRON,at(.316,1.075),at(.311,1.22),.018,5)
        ball(IRON,*at(.311,1.22),.039,.039,.048,6)

def pier(x,y,h,lamp=False):
    f=Frame(x,y,0,-pi/2)
    w=.414 if lamp else .249
    f.b(DARK,0,0,h*.5,w*.752,w*.752,h,True)
    for s in (-1,1):
        for k in (-1,1):f.b(IRON,s*w*.421,k*w*.421,h*.51,.038,.038,h*.977)
    for z,d,t in [(.11,1.25,.193),(.274,1.18,.065),(.363,1.04,.079),(.814,1.05,.034),
          (h-.621,1.079,.063),(h-.576,1.027,.02),(h-.087,1.066,.057),(h-.034,1.26,.069)]:
        f.b(IRON,0,0,z,w*d,w*d,t)
    for s in (-1,1):
        scroll(f,.046*s,-w*.407,h-.321,s,.069,GOLD)
    if lamp:
        lantern(x,y,h)
        for s in (-1,1):
            for j in range(4):
                scroll(f,.246*s,-.038,h-.49-.226*j,s,.132)
    else:badge(x,y,h)

def rail(f,width,h,foot=False):
    if foot:
        f.b(ROSE,0,0,.165,width,.476,.347,True)
        f.b(PINK,0,0,.358,width,.507,.074)
    z=.388 if foot else .105
    # The entire shaft of each picket blocks a jump from the planters.
    f.b(DARK,0,0,1.066,width,.057,.061,True)
    for u in [z+.08,h-.695,h-.556,h-.339]:f.b(IRON,0,0,u,width,.106,.061)
    n=round(width/.163)
    for i in range(n):
        x=width*((i+.5)/n-.5)
        f.b(DARK,x,0,(h+z-.18)/2,.048,.053,h-z-.16,True)
        for k in (z+.148,h-.482,h-.287):f.b(IRON,x,0,k,.076,.08,.072)
        px,py,_=f.p(x,0,0)
        cone(IRON,px,py,h-.284,.041,.064,.096,5)
        cone(DARK,px,py,h-.188,.063,.003,.23,5)
        if i%2==0:
            scroll(f,x+.078,-.015,h-.782,1,.092)
            scroll(f,x-.078,-.015,h-.782,-1,.092)
    for u in [-1,1]:f.b(IRON,u*(width/2-.035),0,(h-.275+z)/2,.064,.1,h-.22-z)

def tub(x,y,seed):
    rng=Random(seed)
    box(DARK,x,y,.477,1.016,1.402,.867,collision=True)
    for z in [.124,.78,.872]:box(IRON,x,y,z,1.069,1.463,.051)
    for i in range(10):box(IRON,x-.518,y+i*.145-.657,.476,.029,.018,.651)
    group('Garden • Walk containers')
    for j in range(22):
        a=tau*j/22;u,v=.42*cos(a),.62*sin(a)
        ball('Box leaf',x+u,y+v,1.034,.214,.218,.241,6)
        for i in range(11):
            w=rng.random()
            m=rng.choice(['Trailing vine','Box leaf','Trailing vine','Plum blossom','Petunia'])
            r=.039+rng.random()*.052
            ball(m,x+u*1.33+rng.uniform(-.139,.139),y+v*1.29+rng.uniform(-.141,.141),
                 1.2-.502*w*w,r,r*.77,r*1.11,5)
    for i in range(49):
        a=i*2.4;r=(i/49)**.5
        ball('Box leaf' if i%6 else 'Trailing vine',x+.414*r*sin(a),y+.595*r*cos(a),1.75-.512*r*r,.223,.236,.27,7)

    group(GATE)

def refine(scene):
    scene['materials'].update({key:list(bytes.fromhex(col)) for key,col in MATS.items()})
    # Exact bounds of landscape.campus's square temporary gate posts.
    for m in scene['meshes']:
        if m['name']!='Ground • Terraces':continue
        k=m['material']
        if k in ('Granite','CutStone','Ivory','Glow','Black'):
            if k=='Black':
                remove(m,lambda x,y,z:(abs(x+120)<.079)&(y>-15.12)&(y<10.99)&(z<2.766))
            elif m['collision'] or k!='Granite':
                remove(m,lambda x,y,z:(abs(x+120)<.929)&(abs(abs(y+2)-5.7)<1.03)&(z<5.36))
    scene['meshes']=[m for m in scene['meshes'] if m['indices']]
    with _capture() as bins:
        group(GATE)
        for sign,px,y in [(-1,-116.142,-11.878),(1,-116.328,5.719)]:
            pylon(px,y,sign==1)
            line=-117.26
            m=-2.02+sign*3.97
            end=y-sign*.864
            pier(line,m,4.02,True)
            rail(Frame(line,(m+end)/2,0,-pi/2),abs(end-m),3.576,True)
            # Open hinges face into College Walk. Keep both sidewalks open.
            rail(Frame(line+1.854,m-sign*.012,0),3.64,3.557)
            pier(line,y+sign*1.06,3.374)
            edge=9.645 if sign==1 else -17.137
            pier(line,edge,3.526,True)
            rail(Frame(line+1.25,y+sign*1.06,0),2.46,3.288)
            fend=-120
            rail(Frame((fend+line)/2,edge,0),abs(fend-line),3.14,True)
            if sign==1:rail(Frame(-120,10.33,0,pi/2),1.31,3.14,True)
            for j in range(2 if sign<0 else 0):
                tub(-118.027,y-sign*(1.759+1.517*j),150+j+sign*3)
        # An off-axis granite bollard at either hinge. The avenue vista stays open.
        for y in (-5.48,1.47):
            cone(DARK,-118.2,y,.011,.147,.129,.813,12,True)
            cone('Pylon relief',-118.2,y,.694,.134,.139,.066,12)
            ball(IRON,-118.2,y,.839,.134,.136,.059,10)
    for item in bins.values():_weld(item,sharp=True)
    scene['meshes'].extend(bins.values())
    return scene
