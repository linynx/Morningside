"""St Paul's Chapel, west garden and roof, in campus coordinates.

Exterior geometry only. Roof survey and visual sources: output/chapel-garden/.
The revised portico is documented under output/chapel-north/.
"""
from math import sin, cos, pi, tau, sqrt, tan
from random import Random
import numpy as np
import geom
import chapel_north as north
from landmarks import (Frame, _lathe, _arch, STONE, SHADE, LIGHT, ASH, GILT,
                       BRONZE, VERDIGRIS, BRICK, CLAY, WOOD, DARK, GRN)
from stonework import _weld, _capture


SANCTUARY='Chapel • Sanctuary'
# Median of the first returns at the crown / ridge intersection, in local metres.
CX,CY=86.70,101.40
MATS={'Chapel celadon':'547364','Chapel tile shadow':'345347',
      'Chapel jade':'577a68','Chapel slip':'5d8172','Chapel lip':'8eae95',
      'Chapel dormer':'672f22','Chapel glass':'242432','Chapel glazed':'384459',
      'Chapel umber':'683831','Chapel salmon':'a8694d','Chapel wine':'793b32',
      'Chapel field':'976054','Chapel tablet':'d8bc90','Chapel ash':'817067',
      'Chapel marble':'f1e4cc','Chapel lamp':'478679','Chapel vault':'d3a286',
      'Chapel oak':'945e45','Chapel heartwood':'683a28','Chapel plum':'473128'}
GREEN='Chapel celadon'
DEEP='Chapel tile shadow'
GLAZE='Chapel jade'
DIFF='Chapel slip'
RIM='Chapel lip'
SALMON='Chapel salmon'
RUST='Chapel wine'
UMBER='Chapel umber'
GLASS='Chapel glass'
SLATE='Chapel glazed'
CREAM='Chapel marble'
GOLD='Chapel tablet'
CORD='Chapel ash'

def _ring(f,x,v,h,r,w,m,n=32,semicircle=False,blocks=False):
    # Flat archivolts read as separate fired units at eye level.
    for j in range(n):
        def p(i,s):
            a=(pi if semicircle else tau)*i/n
            return x+s*cos(a),v,h+s*sin(a)
        lo,hi=(j+.045,j+.955) if blocks else (j,j+1)
        f.q(m[j%len(m)] if isinstance(m,tuple) else m,p(lo,r+w),p(hi,r+w),p(hi,r),p(lo,r))

def _drum(f):
    # 16-bay polygon. Arch, reveal, recessed leaded glazing and radial keystones.
    for i in range(16):
        g=f.wall(0,0,0,i*pi/8).wall(0,-9.48,0)
        d=9.48*tan(pi/16)
        g.b(BRICK,0,.135,24.91,d*2+.024,.29,9.86)
        g.b(UMBER,0,-.049,24.80,2.75,.109,5.48)
        _arch(g,0,-.105,27.54,1.375,.128,UMBER,RUST,16)
        _ring(g,0,-.18,27.54,1.39,.21,(RUST,'Chapel field',RUST,UMBER),20,True,True)
        _arch(g,0,-.126,27.51,.892,.13,GLASS,BRICK,16)
        g.panel(GLASS,0,-.127,24.87,1.792,5.29)
        for k in (-1,1):
            g.b(BRICK,1.146*k,-.141,24.83,.444,.103,5.39)
            g.b('Chapel field',1.160*k,-.208,24.88,.129,.042,5.23)
            g.b(SHADE,1.40*k,-.207,27.49,.435,.21,.156)
            g.panel(SLATE,.39*k,-.14,24.94,.70,5.08)
        for j in range(1,6):
            g.panel(BRONZE,0,-.165,22.04+j*.915,1.82,.061)
        for k in (-1,0,1):
            g.panel(DARK,.423*k,-.173,25.08,.052,5.87)
        g.b(SHADE,0,-.144,22.23,2.91,.34,.149)
        g.b(BRICK,d,-.084,25.51,.426,.456,8.08,turn=pi/16)
        for z,w,h,t,m in [(22.23,.597,.13,.59,SHADE),(27.50,.59,.118,.61,LIGHT),
                        (29.20,.59,.132,.64,SHADE),(29.36,.69,.123,.712,STONE)]:
            g.b(m,d,-.128,z,w,t,h,turn=pi/16)
        g.b(CLAY,0,-.07,29.57,3.92,.413,.156)
        for j in range(10):
            g.b(UMBER,-1.68+j*.375,-.282,29.77,.19,.219,.252)
        g.b(DEEP,0,-.155,29.99,3.974,.80,.21)
        g.b(DIFF,0,-.26,30.132,3.994,.67,.118)
        g.b(BRICK,0,.646,30.969,3.665,.821,1.766)
        for j in range(2):
            x=(j-.5)*1.55
            g.panel(RUST,x,.221,30.982,1.21,.91)
            g.panel('Chapel field',x,.214,30.951,1.11,.73)
        for h in [30.49,31.49]:
            g.b(CLAY,0,.233,h,3.739,.165,.104)
    _lathe(f,[(9.97,30.13),(9.7,30.32),(9.12,30.44),(9.09,31.77),
               (9.21,31.84),(9.21,31.92),(8.47,32.05)],(GLAZE,DIFF,BRICK,RUST,DEEP,GLAZE),64)

def _dome(f):
    # Fitted envelope, not equal bands. The front eave flares and ends in a drip.
    shape=[(8.63,31.95),(8.57,32.016),(8.25,32.07),(7.75,32.21),
           (7.25,32.42),(6.75,32.68),(6.25,33.07),(5.75,33.49),
           (5.25,33.9),(4.75,34.29),(4.25,34.66),(3.75,34.95),
           (3.25,35.21),(2.75,35.43),(2.25,35.62),(1.75,35.78),(1.19,35.92)]
    for i in range(96):
        a,b=tau*i/96,tau*(i+1)/96
        for j,((r,z),(s,h)) in enumerate(zip(shape,shape[1:])):
            def p(q,t,u):return q*cos(t),q*sin(t),u
            f.q((GLAZE,GREEN,GLAZE,DIFF,GREEN,GREEN)[(i+(i*5+j*7)%5//4)%6],
                p(r,a,z),p(r,b,z),p(s,b,h),p(s,a,h))
            # Triangular half-round tile rolls. Keep small features in one mesh.
            if i%2==0:
                k=.058 if i%6 else .084
                for side,m in ((-1,DEEP),(1,DIFF)):
                    pts=[p(r,a+side*k/r,z-.001),p(r+.025,a,z+k),
                         p(s+.025,a,h+k),p(s,a+side*k/s,h-.001)]
                    f.q(m,*(pts if side<0 else pts[::-1]))
    _lathe(f,[(1.48,35.72),(1.52,35.91),(1.5,36.04),(1.35,36.13),
               (1.25,36.24),(1.25,36.32),(1.36,36.36)],(CLAY,SALMON,GOLD,SHADE,STONE,LIGHT),32)
    for i in range(8):
        l=f.wall(0,0,0,tau*i/8)
        l.cylinder(STONE,0,-1.044,36.32,.144,.12,1.93,10)
        for z,r,h,m in ((36.34,.205,.126,STONE),(36.46,.171,.07,LIGHT),(38.074,.147,.088,SHADE),
                        (38.147,.214,.106,STONE)):
            l.cylinder(m,0,-1.044,z,r,r,h,10)
        l.b(CLAY,0,-1.044,38.34,.407,.418,.216)
        l.b(BRICK,0,-1.043,38.49,.58,.592,.088)
    _lathe(f,[(0,38.47),(1.22,38.47),(1.399,38.60),(1.42,38.71),
               (1.506,38.78),(1.476,38.878),(1.249,39.049),
               (.896,39.235),(.432,39.45),(.179,39.55),(0,39.59)],
           (SHADE,BRICK,CLAY,GOLD,LIGHT,GREEN,GLAZE,GLAZE,DEEP,DEEP),32)
    f.b(VERDIGRIS,0,0,40.076,.161,.161,1.506)
    f.b(VERDIGRIS,0,0,40.393,.923,.161,.152)
    for x in (-.444,.444):f.b(GLAZE,x,0,40.39,.074,.154,.239)

def _gable(g,w,d,h,r,side=False):
    # Each slope is composed of strips plus raised half-round tile caps.
    for s in (-1,1):
        g.t(BRICK,(0,0,h),(s*w,0,h),(0,0,r)) if s==1 else g.t(BRICK,(0,0,h),(0,0,r),(s*w,0,h))
        g.b(SHADE,s*(w-.29),d/2,h-.076,.62,d,.23)
        g.b(DEEP,s*(w-.068),d/2,h+.06,.22,d,.186)
        g.b(DIFF,s*(w-.091),d/2,h+.188,.208,d,.065)
        for j in range(29):
            u=j*w/29;v=(j+1)*w/29
            z=r+(h-r)*u/w;t=r+(h-r)*v/w
            pts=[(s*u,-.136,z),(s*v,-.136,t),(s*v,d,t),(s*u,d,z)]
            g.q((GREEN,GLAZE,GREEN,GLAZE,GREEN,DIFF,GREEN)[j%7],*(pts if s>0 else pts[::-1]))
            g.r(GLAZE if j%3 else DIFF,(s*u,-.144,z),(s*u,d,z),.056,5)
        g.stroke(STONE,0,r-.05,s*w,h-.05,-.16,.265)
        g.stroke(CREAM,0,r+.06,s*(w+.075),h+.024,-.167,.102)
        g.stroke(CORD,0,r-.235,s*(w-.30),h-.119,-.127,.098)
        if side:
            g.stroke(SHADE,0,r-.47,s*3.62,r-2.47,-.09,.13)
            g.panel(STONE,s*3.62,-.092,r-2.94,.14,.958)
    g.r(DIFF,(0,-.193,r),(0,d,r),.138,8)
    if side:
        # Raise the masonry below both gables to close the clerestory.
        g.b(BRICK,0,2.878,20.491,11.895,5.146,1.896)
        for k in (-1,1):
            g.b(SHADE,k*5.724,.308,20.772,.442,.449,1.131)
            g.b(STONE,k*5.67,.296,20.171,.614,.516,.169)
            g.b(BRICK,k*3.13,.288,20.716,.137,.179,1.115)
        g.b(STONE,0,.209,20.129,12.279,.568,.147)
        g.b(STONE,0,.169,21.311,12.327,.711,.159)
        for j in range(-20,21):
            g.b(SHADE,j*.283,.128,21.143,.143,.414,.173)
        g.b(STONE,0,-.092,h+.068,w*2+.17,.357,.17)
    elif g.a>0:
        g.b(BRICK,0,.275,20.095,12.503,.581,2.538)
        for z,m in [(19.914,SHADE),(21.146,SHADE),(21.314,STONE)]:
            g.b(m,0,.009,z,12.655,.35,.17)
    if side:
        _arch(g,0,-.224,h+1.284,.78,.137,GLASS,GOLD,32,True)
        for i in range(8):
            a=i*pi/4
            g.stroke(SHADE,0,h+1.284,.78*cos(a),h+1.284+.78*sin(a),-.25,.055)

def _roofs():
    # The two gables rise behind the lower porch roof.
    _gable(Frame(69.94,101.435,0,-pi/2),6.523,17.33,21.317,23.945)
    g=north.frame()
    for side in (-1,1):
        g.stroke(LIGHT,0,16.58,side*9.14,13.52,-.498,.17)
        g.stroke(SHADE,0,16.43,side*9.14,13.31,-.492,.116)
        g.stroke(STONE,side*2.13,15.56,side*5.17,14.54,-.519,.21)
        g.panel(STONE,side*5.17,-.511,13.14,.226,2.97)
        g.panel(SHADE,side*8.08,-.375,12.19,1.96,.116)
    g.b(LIGHT,0,-.448,16.968,.171,.211,1.072)
    g.b(LIGHT,0,-.448,17.149,.804,.211,.172)
    _gable(Frame(103.225,101.48,0,pi/2),6.532,16.91,21.31,23.97)
    _gable(Frame(86.36,89.12,0),6.31,12.44,21.42,23.94,True)
    _gable(Frame(86.36,114.88,0,pi),6.31,13.56,21.42,23.94,True)
    # Low-pitched half cone over the eastern sanctuary apse.
    g=Frame(102.99,101.48,0)
    for i in range(28):
        a,b=-pi/2+pi*i/28,-pi/2+pi*(i+1)/28
        def rim(t,z):return (6.74*cos(t),6.24*sin(t),z)
        g.t(GREEN if i%3 else GLAZE,(0,0,21.867),rim(a,19.635),rim(b,19.635))
        g.r(DIFF,(0,0,21.867),rim(a,19.635),.055,5)
        g.q(DEEP,rim(a,19.38),rim(b,19.38),rim(b,19.65),rim(a,19.65))
    root=Frame(CX,CY,0,-pi/2)
    _drum(root)
    _dome(root)


def _rosette(f,x,y,z,r,n=8,m=GOLD):
    for i in range(n):
        def p(a,t):
            q=tau*(i+a)/n
            return (x+r*t*cos(q),y,z+r*t*sin(q))
        f.q(m,p(0,.15),p(-.31,.62),p(0,.96),p(.31,.62))
    _ring(f,x,y-.008,z,.055*r,.111*r,SHADE,12)

def _flank(f,s):
    # Masonry recess with scallop, radial red brick voussoirs, and marble inlay.
    x=s*7.17
    f.panel(UMBER,x,-3.961,4.83,2.863,7.042)
    f.panel(BRICK,x,-3.965,4.77,2.72,6.967)
    f.panel(BRICK,x,-3.994,1.137,2.703,.987)
    f.panel(RUST,x,-4.013,2.49,1.79,3.534)
    f.panel(BRICK,x,-4.019,2.492,1.54,3.51)
    _arch(f,x,-4.022,4.23,.847,.05,UMBER,CORD,20)
    _ring(f,x,-4.091,4.23,.917,.191,(UMBER,BRICK,CLAY,RUST),27,True,True)
    for j in range(16):
        a,b=pi*j/16,pi*(j+1)/16
        def pt(u):return x+.831*cos(u),-4.052,4.23+.83*sin(u)
        f.t(CORD if j%2 else UMBER,(x,-4.029,4.244),pt(a),pt(b))
        f.stroke(SHADE,x,4.27,pt(a)[0],pt(a)[2],-4.062,.019)
    for sign in [-1,1]:
        f.b(BRICK,x+sign*1.318,-3.989,4.574,.309,.158,7.768)
        f.b(UMBER,x+sign*1.161,-4.011,4.607,.037,.087,7.304)
        f.b(BRICK,x+sign*.89,-4.011,2.48,.222,.149,3.506)
        f.b(STONE,x+sign*.896,-4.085,.805,.235,.17,.232)
        f.b(CLAY,x+sign*.888,-4.092,4.203,.247,.147,.102)
    for j in range(-6,7):
        f.b((RUST,BRICK,UMBER,BRICK)[j%4],x+j*.182,-4.007,7.914,.175,.156,.414)
    f.b(UMBER,x,-4.039,7.697,2.399,.105,.046)
    for k in [-1,1]:f.b(CREAM,x+1.335*k,-4.019,9.136,.134,.285,.976)
    f.panel('Chapel plum',x,-4.034,9.136,2.367,.936)
    for z in (8.678,9.594):f.panel(SHADE,x,-4.055,z,2.39,.043)
    for j in (-1,0,1):
        u=x+j*.844
        r=.386 if j==0 else .246
        _ring(f,u,-4.056,9.136,r-.054,.052,SHADE,16)
        _rosette(f,u,-4.067,9.136,r-.06,8 if not j else 4,CREAM)
    for j in (-1,1):
        for k in (-1,1):
            u=x+.952*j
            f.q(GOLD,(u-.066,-4.062,9.136+.302*k),(u,-4.062,9.069+.302*k),
                (u+.066,-4.062,9.136+.302*k),(u,-4.062,9.203+.302*k))
    # Patinated lamp volutes, fluted lower collar and carved pedestal cap.
    f.b(STONE,x,-4.612,.71,1.404,1.472,.114)
    f.b(SHADE,x,-4.612,.07,1.49,1.556,.104)
    f.panel(CORD,x,-5.315,.366,.933,.405)
    f.panel(GOLD,x,-5.326,.366,.868,.363)
    lamp=f.wall(x,-4.61,.69)
    for j in range(8):
        t=lamp.wall(0,0,0,j*pi/4)
        t.r('Chapel lamp',(0,-.44,.167),(0,-.189,.627),.061,5)
        t.r(VERDIGRIS,(0,-.302,.361),(0,-.317,.649),.045,5)
        t.sphere('Chapel lamp',0,-.318,.657,.062,.069,.066,6)
        t.r('Chapel lamp',(0,-.115,1.33),(0,-.127,1.945),.028,4)
    for h,r in [(.294,.35),(.673,.219),(1.06,.169),(1.874,.185)]:
        lamp.cylinder('Chapel lamp',0,0,h,r,r+.018,.065,12)

def _portal(f):
    # Guastavino ceiling, non-blocking door jamb relief and a recessed porch floor.
    for i in range(-9,10):
        x=i*.554
        f.b('Chapel vault' if i%3 else SALMON,x,-1.777,8.164,.541,3.347,.04)
    for i in range(14):
        f.b(CLAY,0,-.221-i*.223,8.139,10.60,.018,.016)
    for x in (-1.937,1.937):
        f.b(CREAM,x,-.539,2.381,.593,.256,4.756)
        f.b(STONE,x,-.685,2.31,.432,.104,4.535)
        f.b(GOLD,x,-.744,2.28,.271,.045,4.341)
        f.b(LIGHT,x,-.742,.196,.628,.234,.366)
        f.b(STONE,x,-.721,3.586,.672,.184,.251)
        for k in range(11):
            z=.52+k*.268
            u=x+(-1)**k*.049
            _rosette(f,u,-.783,z,.119,6,CREAM)
            f.stroke(GOLD,u,z+.037,x-(-1)**k*.049,z+.242,-.78,.039)
        for j in (-1,1):f.panel(CREAM,x+j*.162,-.783,2.405,.043,4.204)
    for j in range(-7,8):_rosette(f,j*.215,-.71,4.368,.095,6,STONE)
    for z,w in ((3.519,.102),(3.638,.067),(4.208,.038),(4.48,.071),(4.67,.083)):
        f.b(SHADE if w<.04 else STONE,0,-.698,z,4.468,.192,w)
    # Shallow mosaic paving on the porch landing.
    f.b(STONE,0,-1.842,.015,10.78,3.481,.026)
    for j in range(-4,5):
        for k in range(3):
            u,v=j*1.17,-.72-1.11*k
            f.q(LIGHT,(u-.565,v-.535,.032),(u+.565,v-.535,.032),
                (u+.565,v+.535,.032),(u-.565,v+.535,.032))
            f.q(SHADE,(u-.543,v,.036),(u,v-.522,.036),(u+.543,v,.036),(u,v+.522,.036))
            f.q(STONE,(u-.413,v,.04),(u,v-.402,.04),(u+.413,v,.04),(u,v+.402,.04))
    g=f.wall(0,-1.825,0)
    _lathe(g,[(0,.047),(.957,.047),(1.067,.047),(1.194,.047)],(STONE,GRN,LIGHT),32)
    for i in range(12):
        def p(t,r):
            a=tau*(i+t)/12
            return r*cos(a),r*sin(a),.053
        g.q(BRONZE if i%2 else GRN,p(0,.128),p(-.49,.455),p(0,.963),p(.49,.455))
    for u in (-5.23,-1.75,1.75,5.23):
        f.sphere(STONE,u,-3.97,7.956,.128,.102,.164,8)
        for s in (-1,1):
            for k in range(3):
                f.stroke(LIGHT,u+s*.088,7.999-.069*k,u+s*(.33-.056*k),8.058-.058*k,-3.99,.04)

def _rose(f):
    # Pale wall roundel with marble and terracotta concentric setting.
    x,z=0,13.21
    _ring(f,x,-.573,z,2.32,.308,BRICK,48)
    _ring(f,x,-.586,z,2.28,.218,(SHADE,STONE,SHADE,LIGHT),70,blocks=True)
    _ring(f,x,-.603,z,2.212,.074,SHADE,64)
    _ring(f,x,-.613,z,2.061,.155,(GOLD,STONE,LIGHT,STONE),84,blocks=True)
    _ring(f,x,-.62,z,1.94,.124,CORD,64)
    _ring(f,x,-.621,z,1.828,.119,STONE,64)
    for i in range(64):
        def p(t,r):
            a=tau*(i+t)/64
            return r*cos(a),-.644,z+r*sin(a)
        f.t('Chapel vault' if i%7 else GOLD,(0,-.644,z),p(0,1.848),p(1,1.848))
        if not i%2:f.q(GOLD,p(0,1.64),p(-.33,1.682),p(0,1.77),p(.33,1.682))
    for a,b in ((.41,.074),(1.566,.054),(1.799,.045)):
        _ring(f,x,-.653,z,a,b,SHADE,48)
    for k in range(12):
        a=tau*k/12
        _rosette(f,1.28*cos(a),-.665,z+1.28*sin(a),.178,6,GOLD)
    f.panel(CREAM,0,-.67,z,.139,1.731)
    f.panel(CREAM,0,-.671,z+.259,1.152,.132)

def _privet(x,y,length,width,height,z,rng,across):
    # Superelliptic hedge section with a rounded cut-end, slightly irregular
    # crowns and independent sprays along its top and both vertical edges.
    steps=round(length/.204)
    def profile(t):return (1 if t>=0 else -1)*abs(t)**.43
    def pos(u,v,w):return (x+u,y-v,z+w) if across else (x+v,y+u,z+w)
    def camber(u):return .018*sin(u*5)+.009*cos(u*13)
    for j in range(steps+1):
        u=(j/steps-.5)*length
        row=[]
        for k in range(12):
            a=tau*k/12
            fall=(.851 if j in (0,steps) else 1)*rng.uniform(.976,1.035)
            row.append(pos(u,width*.447*fall*profile(cos(a)),height*(.428+.492*fall*profile(sin(a)))+camber(u)))
        if j:
            for k in range(12):
                m='Hedge' if k in [0,1,2,5,6,7,8,9,10,11] else 'Yew green'
                geom.quad(m,prev[k-1],row[k-1],row[k],prev[k])
        if j in (0,steps):
            for k in range(1,11):geom.tri('Hedge',row[0],row[k if j==0 else k+1],row[k+1 if j==0 else k])
        prev=row
    for i in range(round(length*94)):
        u=rng.uniform(-.49,.49)*length
        up=rng.random()<.45
        side=rng.choice([-1,1])
        v=width*rng.uniform(-.416,.416) if up else side*width*rng.uniform(.397,.449)
        h=height*(rng.uniform(.853,.942) if up else rng.uniform(.024,.795))+camber(u)
        h1=h+rng.uniform(.031,.087)
        b=v+rng.uniform(-.022,.022) if up else v+side*rng.uniform(.023,.068)
        m=rng.choice(('Yew light','Box-leaf','Box-leaf','Yew green') if up else ('Yew green','Yew dark','Box-leaf'))
        geom.quad(m,pos(u-.027,v,h),pos(u-.019,b,h1),pos(u+.033,b,h1+.014),pos(u+.049,v,h-.018))

def _garden():
    rng=Random(1907)
    geom.group('Garden • Chapel walk')
    # Keep the paired clipped edges within the measured, slightly asymmetric turf.
    _privet(50.19,104.46,13.25,1.059,.791,6.065,rng,True)
    _privet(49.37,99.36,11.69,1.036,.746,6.065,rng,True)
    _privet(55.57,98.11,1.78,1.06,.781,6.071,rng,False)
    for s in (-1,1):
        for i in range(10):
            geom.box('Granite',44.131+i*1.385,101.91+s*1.835,6.064,1.367,.143,.029)

def refine(scene):
    if GREEN in scene['materials']:
        raise ValueError('The St Paul exterior pass may run only once.')
    # Cover the previous roof with its measured envelope. Remove obsolete visible
    # lantern and shell trim only. Keep the original inner dome and physical mesh.
    for m in scene['meshes']:
        if m['name']!=SANCTUARY or m['collision']:continue
        v=np.asarray(m['vertices']).reshape(-1,3)
        if v[:,2].max()<27.4:continue
        t=np.asarray(m['indices']).reshape(-1,3)
        m['indices']=t[(v[t,2].min(1)<27.4)].reshape(-1).tolist()
        if m['indices']:_weld(m)
    scene['meshes']=[m for m in scene['meshes'] if m['indices']]
    north.relocate(scene)
    scene['materials'].update({m:list(bytes.fromhex(c)) for m,c in MATS.items()})
    with _capture() as detail:
        geom.group(SANCTUARY)
        _roofs()
        f=north.frame()
        _portal(f)
        for s in (-1,1):_flank(f,s)
        _rose(f)
        # Apply the pediment fit to its stone relief only. Leave the paired
        # wings and the lower aisle balcony in their own survey frame.
        for m in detail.values():
            v=np.array(m['vertices']).reshape(-1,3)
            near=(v[:,0]<69.65)&(v[:,0]>69.02)
            north.dress(v,near)
            m['vertices']=v.reshape(-1).tolist()
        north.door(f)
        for m in detail.values():
            v=np.array(m['vertices']).reshape(-1,3)
            north.doorway(v,v[:,0]<70.002,m['material'])
            m['vertices']=v.reshape(-1).tolist()
        north.aisles(f)
        north.steps(f)
        _garden()
    for m in detail.values():
        assert m['material'] in scene['materials'],m['material']
        _weld(m)
        if m['indices']:scene['meshes'].append(m)
    return scene
