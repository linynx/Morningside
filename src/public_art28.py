"""Four outdoor bronzes. Original studies after Columbia News' sculpture walk,
Greg Wyatt's portfolio and the NYC 2017 return envelopes. Local units in m.
The reverse sides, plaques and small anatomical details are interpretations.
"""
from math import sin, cos, tau, pi
from random import Random
import numpy as np
import geom
from landmarks import Frame, _sculpt, _text
from stonework import _capture, _weld

LION = (-48.35, 162.52)
MOORE = (-68.1, 159.59)
RODIN = (86.38, 62.03)
PAN = (-54.46, 71.19)  # low, isolated cluster on the 2017 lawn
TAN, DARK, GILT = 'Lion Bronze', 'Recess Bronze', 'Worn Bronze'
JET, SEA, RUSSET = 'Rodin Bronze', 'Moss Bronze', 'Moore Bronze'


class Casting:
    """Smooth unions of tapered sections, with shared vertices at the centres
    of straddling cells. A single surface joins each muscle to its neighbours.
    """
    def __init__(self, bounds, step):
        self.step = step
        self.lo = np.array(bounds[:3])
        self.field = np.full(np.ceil((bounds[3:]-self.lo)/step).astype(int), 4., dtype='f')

    def add(self, lower, upper, distance, k, cut=False):
        a = np.maximum(0, np.floor((lower-self.lo-k)/self.step).astype(int)-1)
        b = np.minimum(self.field.shape, np.ceil((upper-self.lo+k)/self.step).astype(int)+2)
        if (b<=a).any():
            return
        window = tuple(map(slice, a, b))
        slab = self.field[window]
        pos = [v*self.step+p for v,p in zip(np.ogrid[window],self.lo)]
        d = distance(*pos)
        sign = -1 if cut else 1
        old = sign * slab
        slab[:] = sign * (np.minimum(old,d)-np.maximum(k-abs(old-d),0)**2/(4*k))

    def oval(self,x,y,z,u,v,w,k=.04,p=2,cut=False):
        xyz=np.array([x,y,z])
        r=np.array([u,v,w])
        def sdf(a,b,c):
            return ((abs((a-x)/u)**p+abs((b-y)/v)**p+abs((c-z)/w)**p)**(1/p)-1)*min(r)
        self.add(xyz-r,xyz+r,sdf,k,cut)

    def line(self,*points,k=.04):
        for i,j in zip(points,points[1:]):
            start=np.array(i[:3])
            end=np.array(j[:3])
            v=end-start
            def sdf(x,y,z):
                q=(x-i[0],y-i[1],z-i[2])
                t=np.clip(sum(a*b for a,b in zip(q,v))/np.dot(v,v),0.,1.)
                return sum((a-t*b)**2 for a,b in zip(q,v))**.5 - i[3]-t*(j[3]-i[3])
            self.add(np.minimum(start-i[3],end-j[3]),np.maximum(start+i[3],end+j[3]),sdf,k)

    def finish(self,f,mat,rough=.001):
        d=self.field
        # Each sign-changing edge contributes one quad and four samples.
        tris=[]
        samples=[]
        square=np.array([[0,0,0],[0,-1,0],[0,-1,-1],[0,0,-1]])
        for j in range(3):
            tail=np.roll(d,-1,axis=j)
            edges=np.nonzero((d<0)!=(tail<0))
            origins=np.array(edges).T
            assert np.all(origins>0) and np.all(origins<np.array(d.shape)-1)
            cells=origins[:,None,:]+np.roll(square,j,axis=1)
            quads=np.ravel_multi_index(cells.transpose(2,0,1),d.shape)
            backward=d[edges]>0
            quads[backward]=quads[backward,::-1]
            tris.append(quads)
            q=origins.astype(float)
            q[:,j]+=d[edges]/(d[edges]-tail[edges])
            samples.append(q)
        ids,idx,n=np.unique(np.vstack(tris),return_inverse=True,return_counts=True)
        faces=idx.reshape(-1,4)
        pos=np.vstack(samples)
        v=np.array([np.bincount(idx.ravel(),weights=np.repeat(p,4))/n for p in pos.T]).T
        v=self.lo+v*self.step
        v+=np.random.default_rng(1875).uniform(-rough,rough,size=v.shape)
        v[:,:2]=v[:,:2]@[[f.c,f.s],[-f.s,f.c]]
        v+=[f.x,f.y,f.z]
        geom.emit(mat,v,faces[:,[0,1,2,0,2,3]].ravel())


def lock(f,mat,*path,n=6):
    _sculpt(f,[(x,y,z,r,.8*r) for x,y,z,r in path],n,mat,3)


def plaque(f,name,artist,wide=.56):
    f.b(DARK,0,0,0,wide,.024,.176)
    f.panel(GILT,0,-.014,0,wide-.012,.164)
    f.panel('Plaque Bronze',0,-.016,0,wide-.023,.153)
    for x in [-wide*.5+.024,wide*.5-.024]:
        for z in [-.061,.061]:
            f.sphere(GILT,x,-.019,z,.005,n=5)
    _text(f,name,0,-.019,.028,wide*.81,.032,GILT,6)
    _text(f,artist,0,-.019,-.032,wide*.65,.021,GILT,8)


def lion():
    geom.group("Art • Scholars' Lion")
    root=Frame(*LION,5.69)
    root.b('Garden shadow',0,0,.018,3.09,1.76,.16,True)
    root.b('Stony rose',0,0,.558,2.96,1.60,1.015,True)
    root.b('Granite',0,0,1.078,2.97,1.608,.048)
    root.b('Garden ashlar',0,0,1.154,2.853,1.508,.119)
    plaque(root.wall(1.49,0,.63,pi/2),"SCHOLARS' LION","GREG WYATT")
    f=root.wall(0,0,1.203,pi/2)
    # Long axis east, weight forward. Rear hocks fold backwards.
    s=Casting((-.79,-1.88,-.19,.79,1.87,2.1),.044)
    o,l=s.oval,s.line
    o(0,.165,.897,.31,.918,.327,.083)
    o(0,-.182,.88,.353,.568,.385,.108)
    o(0,.702,.96,.30,.334,.309,.107)
    l((0,.71,1.17,.091),(0,.12,1.177,.128),(0,-.55,1.234,.239),k=.061)
    o(0,-.547,1.115,.387,.435,.526,.109)
    for i in (-1,1):
        y=-.568+.082*i
        x=.224*i
        o(x,-.416,.917,.148,.249,.336,.062)
        l((x,-.41,.918,.146),(x,y+.139,.542,.098),(x*1.145,y,.21,.075),
          (x*1.17,y-.039,.106,.075),k=.035)
        o(x,.736,.843,.148,.251,.345,.056)
        t=.84-.076*i
        l((x,.71,.793,.154),(x,.569,.623,.123),(x,t,.345,.086),
          (x,t-.049,.156,.065),(x*1.067,t-.081,.08,.069),k=.038)
        for a,b in [(x*1.17,y-.104),(x*1.067,t-.149)]:
            o(a,b,.061,.118,.16,.069,.021,p=2.5)
            for j in [-1,0,1]:
                o(a+.068*j,b-.113,.051,.044,.079,.052,.008)
    # Skull, brow, muzzle, muzzle cleft, parted lips and swept ears.
    o(0,-.857,1.326,.405,.379,.407,.076)
    o(0,-1.114,1.427,.272,.229,.241,.061)
    o(0,-1.273,1.375,.117,.204,.121)
    o(0,-1.322,1.151,.164,.14,.079)
    o(0,-1.167,1.167,.187,.16,.144)
    for i in (-1,1):
        o(.199*i,-1.11,1.34,.108,.167,.153)
        o(.091*i,-1.378,1.304,.096,.137,.076,.013)
        o(.273*i,-.969,1.586,.106,.062,.092,.016)
        l((i*.053,-1.32,1.519,.033),(i*.133,-1.306,1.551,.039),
          (i*.197,-1.253,1.524,.027),k=.018)
        o(i*.123,-1.33,1.473,.058,.051,.038,k=.018,cut=True)
    # Large clumps are fused into the neck. Swept locks catch side light.
    rng=Random(2004)
    for j in range(19):
        a=(j+rng.uniform(-.21,.21))*tau/19
        u,v=cos(a),sin(a)
        x=.351*u
        z=1.299+.418*v+rng.uniform(-.045,.045)
        o(x,-.851,z,.106,.158,.118,.027)
        lock(f,rng.choice([TAN,TAN,'Lion Bronze ridge']),
             (.263*u,-1.101,1.386+.277*v,.032),(.363*u,-1.042,z+.054,rng.uniform(.056,.079)),
             (x*1.243-.04*v,-.852,z+.079,.074),(x*1.228,-.616,z-.049,.061),
             (x*1.132+.029*v,rng.uniform(-.584,-.383),z-rng.uniform(.125,.244),.004))
        if v<.72:
            lock(f,TAN,(.194*u,-1.199,1.37+.157*v,.029),
                 (.34*u,-1.137,1.269+.247*v,.063),(.369*u,-1.016,1.147+.299*v,.05),
                 (x+rng.uniform(-.046,.046),rng.uniform(-1.012,-.948),rng.uniform(.967,1.096)+.304*v,.003))
    for i in (-1,1):
        for j in range(6):
            y=-.88+.095*j+rng.uniform(-.028,.028)
            lock(f,TAN,(.367*i,y,1.301,.054),(rng.uniform(.406,.443)*i,y+.063,1.172,rng.uniform(.04,.068)),
                 (.397*i,y+.053,.989,.062),(.346*i,y+rng.uniform(-.016,.176),rng.uniform(.781,.931)+.037*j,.006))
        f.sphere(DARK,i*.126,-1.291,1.474,.029,.022,.015,n=8)
        f.sphere(GILT,i*.119,-1.313,1.48,.007,n=5)
        lock(f,'Lion Bronze ridge',(.032*i,-1.486,1.347,.014),(.089*i,-1.473,1.363,.026),
             (.184*i,-1.375,1.322,.013))
        f.cylinder('Lion Bronze ridge',i*.113,-1.42,1.195,.004,.02,.071,7)
        # Ears folded out behind tufts at either temple. Incised
        # lines break up the mane, particularly below the jaw.
        lock(f,TAN,(.227*i,-1.126,1.555,.069),(.309*i,-1.094,1.607,.058),
             (.364*i,-1.098,1.637,.032),(.327*i,-1.122,1.674,.005))
        f.sphere('Lion Bronze ridge',.313*i,-1.128,1.624,.046,.023,.026,8)
        for j in range(11):
            a=j*.167
            x=.357*sin(a)*i
            z=1.315-.298*cos(a)
            lock(f,rng.choice((TAN,TAN,'Lion Bronze ridge')),
                 (.797*x,-1.207,z+.063,.018),(x,-1.161,z,.025),
                 (1.08*x+.031*i,-1.127,z-.057,.021),
                 (1.06*x,-1.047,z-.118,.016),
                 (1.12*x+.017*i,-1.017,z-rng.uniform(.147,.216),.002))
        for j in range(12):
            t=rng.uniform(-1.07,-.488)
            h=rng.uniform(1.262,1.485)
            lock(f,TAN,(.373*i,t,h,.021),(.437*i,t+.048,h-.056,.029),
                 (.441*i,t+.103,h-.121,.033),(.407*i,t+.159,h-.22,.019),
                 (.395*i,t+.224,h-.26,.002))
        lock(f,TAN,(.051*i,-1.346,1.435,.012),(.103*i,-1.323,1.452,.013),
             (.149*i,-1.306,1.447,.009),(.191*i,-1.26,1.445,.002))
        lock(f,TAN,(.059*i,-1.317,1.489,.019),(.114*i,-1.328,1.5,.014),
             (.143*i,-1.318,1.506,.019),(.21*i,-1.262,1.517,.005))
        lock(f,TAN,(.001*i,-1.457,1.156,.022),(.119*i,-1.425,1.179,.022),
             (.161*i,-1.383,1.201,.022),(.208*i,-1.304,1.271,.006))
        for j in range(4):
            lock(f,'Lion Bronze ridge',(.061*i,-1.466,1.332-.019*j,.006),
                 (.141*i,-1.481+.007*j,1.359-.022*j,.009),
                 (.172*i,-1.423,1.351-.021*j,.003))
    s.finish(f,TAN,.0058)
    f.sphere(DARK,0,-1.474,1.36,.078,.036,.039,12)
    f.sphere(DARK,0,-1.342,1.22,.119,.067,.04,9)
    lock(f,TAN,(0,.962,1.067,.059),(-.034,1.159,.981,.046),(-.072,1.282,.752,.031),
         (-.128,1.304,.48,.028),(-.12,1.217,.272,.024),(-.073,1.091,.169,.046),
         (-.026,1.06,.081,.045),(-.041,1.107,.031,.005),n=9)
    # Wyatt's small Aesop motif, tucked into the mane.
    f.sphere('Lion Bronze ridge',-.457,-.69,1.208,.031,.045,.028)
    f.sphere(TAN,-.465,-.73,1.226,.027,.03,.023)
    f.sphere(DARK,-.483,-.74,1.23,.005,n=5)
    f.sphere('Lion Bronze ridge',-.484,-.72,1.246,.008,.012,.012)
    lock(f,'Lion Bronze ridge',(-.469,-.653,1.201,.006),(-.46,-.622,1.182,.005),
         (-.456,-.642,1.154,.004),(-.448,-.631,1.136,.002))


def reclining(scene):
    geom.group('Art • Reclining Figure')
    # Localise the clipped privet to the rear of the sculpture. It previously
    # crossed the right knee. Transition gradually to the unaltered hedge.
    for m in scene['meshes']:
        if m['name']!='Garden • Math landscape' or m['material'] not in (
                'Hedge','Box-leaf','Box-light','Box-shade','Autumn sedge'):
            continue
        v=np.array(m['vertices'],dtype=float).reshape(-1,3)
        x,y,z=v.T
        mask=(abs(x-MOORE[0])<3.45)&(y>159.25)&(y<161.4)
        if mask.any():
            strength=np.clip((3.45-abs(x[mask]-MOORE[0]))/1.26,0,1)
            y[mask]+=strength*(161.11-y[mask])*.81
            m['vertices']=v.round(3).ravel().tolist()
    f=Frame(*MOORE,5.705)
    f.b('Plant soil',0,0,-.054,4.06,2.013,.258)
    f.b('Columbia_Granite',0,0,.066,3.64,1.675,.246,True)
    f.b('CutStone',0,0,.179,3.658,1.689,.067)
    # Angled marker at the ground and arching blades of liriope.
    f.b('Garden ashlar',0,-1.066,.088,.537,.259,.266)
    # Rotate a true lettered plate and its frame back toward the viewer.
    with _capture() as mark:
        plaque(Frame(0,0,0),'RECLINING FIGURE','HENRY MOORE',.515)
    for (g,mat,c),m in mark.items():
        x,y,z=np.reshape(m['vertices'],(-1,3)).T
        geom.emit(mat,np.column_stack((x+f.x,f.y-1.067+.555*y+.832*z,f.z+.226-.832*y+.555*z)),m['indices'])
    rng=Random(2016)
    for side in [-1,1]:
        for x,y in ([(i*.13,side*.918) for i in range(-14,15) if side>0 or abs(i)>2]+
                    [(side*1.934,i*.13) for i in range(-7,8)]):
            for j in range(7):
                a=rng.random()*tau
                d=rng.uniform(.134,.252)
                h=rng.uniform(.171,.302)
                def p(t,b,w=0):
                    return x+t*d*cos(a)-w*sin(a),y+t*d*sin(a)+w*cos(a),b
                mat=rng.choice(['Box-leaf','Box-light','Autumn sedge','Box-shade'])
                f.q(mat,p(0,.049,-.011),p(0,.049,.011),p(.41,h,.014),p(.41,h,-.014))
                f.t(mat,p(.41,h,-.014),p(.41,h,.014),p(1,h-.101))
    # Continuous saddle, undercuts and the different planes of the two knees.
    s=Casting((-1.98,-1.31,-.36,1.98,1.31,2.48),.051)
    o,l=s.oval,s.line
    o(-.304,-.035,.44,.493,.454,.482,.11,p=2.68)
    l((-.56,-.008,.576,.279),(-.865,.047,.871,.187),(-1.219,.052,.898,.261),k=.171)
    o(-1.226,.022,.898,.24,.461,.358,.096,p=2.37)
    l((-1.17,-.309,.721,.191),(-1.204,-.363,.384,.119),(-1.189,-.34,.024,.076),k=.116)
    l((-1.197,.067,1.105,.205),(-1.179,.033,1.498,.138),(-1.145,.024,2.014,.059),k=.122)
    l((-1.148,.071,1.15,.173),(-.957,.063,1.183,.147),(-.761,.044,1.354,.033),k=.101)
    l((-.258,.004,.47,.331),(.022,.034,.861,.321),(.306,.137,.96,.251),k=.175)
    o(.047,-.202,.966,.244,.228,.178,.133,p=2.8)
    o(.564,.209,1.109,.459,.344,.208,.147)
    for j in [-1,1]:
        a=.937+.244*j
        b=.416*j
        l((.416,.119,.923,.282),(a-.105,b*.91,.918,.256),(a,b,.818,.221),k=.139)
        o(a+.123,b,.844,.3,.231,.23,.127,p=3.54)
        l((a+.094,b,.737,.218),(a+.074,b,.446,.18),(a+.037,b,-.036,.156),k=.133)
    # A flat underside sits flush on the granite slab.
    floor=np.arange(s.field.shape[2])*s.step+s.lo[2]
    s.field=np.maximum(s.field,-floor)
    s.finish(f.wall(0,0,.208),RUSSET)


def thinker():
    geom.group('Art • The Thinker')
    root=Frame(*RODIN,6.105,-1.034)
    root.b('Granite',0,0,.006,1.213,1.54,.276,True)
    root.b('Columbia_Granite',0,0,.485,1.077,1.411,.753,True)
    root.b('Granite',0,0,.873,1.081,1.42,.088)
    _text(root,'LE',0,-.709,.613,.091,.055,DARK)
    _text(root,'PENSEUR',0,-.709,.506,.424,.067,DARK)
    _text(root,'A. RODIN',0,-.709,.356,.287,.033,DARK)
    f=root.wall(0,0,.91)
    s=Casting((-.814,-1.16,-.224,.814,1.07,2.08),.032)
    o,l=s.oval,s.line
    # Rough stone seat and splayed support for the two feet.
    o(0,.085,.08,.478,.578,.091,.041,p=4)
    o(0,.268,.402,.392,.32,.38,.126,p=3.3)
    o(0,.087,.165,.39,.249,.113,.094,p=3.1)
    rng=Random(1931)
    for j in range(44):
        a=j*tau/44
        h=rng.uniform(.123,.617)
        o(.351*sin(a),.272+.287*cos(a),h,.066,.069,rng.uniform(.048,.16),.046)
    # The feet are drawn back from the knee line. Deltoids twist toward
    # the left knee where the right elbow rests.
    o(0,.172,.903,.309,.289,.216,.085)
    l((0,.183,.947,.184),(.014,.116,1.16,.198),(.068,-.059,1.379,.219),
      (.046,-.199,1.477,.171),k=.066)
    o(.059,.008,1.346,.281,.218,.233,.092)
    for i in [-1,1]:
        a=.17*i
        y=-.499-.037*i
        b=.254*i
        l((a,.173,.94,.175),(a,-.186,.926,.143),(a,y,.874,.112),k=.059)
        l((a,y,.867,.106),(b,y+.198,.65,.104),(b,-.077+.031*i,.361,.069),
          (b,-.092+.041*i,.279,.072),k=.042)
        l((b,-.04+.037*i,.269,.084),(b,-.216+.04*i,.223,.072),k=.023)
        for j in range(5):
            x=b+(j-2)*.033
            o(x,-.258+.041*i+.008*j*i,.191,.021,.053,.036,.008)
        x=.048+i*.272
        t=-.187+.077*i
        o(x,t,1.487,.118,.141,.133,.033)
        l((x,t,1.492,.081),(.063,-.185,1.537,.13),k=.064)
        o(.127*i+.067,-.213+.056*i,1.336,.123,.084,.121,.029)
    l((-.218,-.264,1.489,.102),(-.075,-.326,1.259,.097),
      (.108,-.389,1.038,.079),(.035,-.516,1.155,.089),(-.026,-.642,1.325,.052),k=.027)
    o(-.018,-.611,1.369,.096,.077,.059,.024)
    for j in range(4):
        x=-.074+j*.037
        o(x,-.651,1.399-.005*j,.021,.049,.047,.006)
    l((.329,-.103,1.481,.112),(.383,-.133,1.252,.092),(.366,-.229,1.114,.075),
      (.32,-.393,1.012,.087),(.255,-.597,.918,.059),k=.033)
    o(.242,-.62,.882,.075,.063,.076,.018)
    for j in range(4):
        x=.194+.033*j
        lock(f,JET,(x,-.648,.873,.024),(x+.008,-.665,.811,.021),
             (x+.02,-.642,.759+.007*j,.017),(x+.015,-.622,.741+.008*j,.009))
    # Bent neck, weighted brow, cheekbones and strong chin.
    l((.028,-.192,1.507,.117),(.009,-.412,1.588,.114),k=.046)
    o(-.012,-.537,1.64,.146,.174,.149,.026)
    o(-.015,-.585,1.536,.125,.14,.106,.033)
    o(-.02,-.571,1.45,.082,.082,.066,.017)
    o(-.022,-.696,1.521,.032,.047,.048,.014)
    for i in [-1,1]:
        o(-.014+.141*i,-.521,1.559,.023,.044,.049,.013)
        o(-.014+.064*i,-.676,1.595,.054,.031,.022,.013)
        o(-.014+.067*i,-.692,1.559,.041,.031,.019,.008,cut=True)
    # Subtle hollows under the brow and the cheek. The raised wrist
    # flattens into four separate knuckles immediately under the chin.
    for i in (-1,1):
        lock(f,JET,(.109*i,-.632,1.578,.017),(.077*i,-.693,1.588,.017),
             (.021*i,-.713,1.586,.011))
        lock(f,DARK,(.097*i,-.651,1.56,.007),(.067*i,-.682,1.559,.009),
             (.038*i,-.696,1.562,.005))
        lock(f,JET,(.101*i,-.647,1.545,.006),(.066*i,-.687,1.543,.009),
             (.031*i,-.696,1.526,.005))
        f.sphere(JET,.138*i-.011,-.516,1.563,.027,.028,.051,n=9)
    for j in range(4):
        x=-.084+.037*j
        lock(f,JET,(x,-.667,1.345,.014),(x,-.693,1.39,.021),
             (x+.01,-.674,1.422,.017),(x+.021,-.631,1.427,.009))
    for i in range(22):
        a=(i+rng.uniform(-.27,.27))*tau/22
        d=.151*sin(a)
        t=.174*cos(a)
        lock(f,JET,(-.015,-.546,1.782,.025),(d*.55-.021,-.541+t*.68,rng.uniform(1.744,1.766),.031),
             (d-.011,-.531+t,rng.uniform(1.67,1.719),.021),(d-.034,-.527+t,rng.uniform(1.592,1.644)-.044*cos(a),.006))
    for j in range(41):
        a=j*tau/41
        h=rng.uniform(.062,.545)
        x=.358*sin(a)
        y=.28+.247*cos(a)
        lock(f,JET,(x*.86,y,h+.112,.036),(x+.021,y,h+.073,.045),
             (x-.027,y+.01,h-.011,.029),(x,y,h-.039,.014))
    s.finish(f,JET,.0045)
    # Drop the forehead over the right hand. Fade the deformation at
    # the neck so the collar and knuckles stay fixed.
    for m in geom.meshes.values():
        if m['name']!='Art • The Thinker' or m['collision']:
            continue
        v=np.array(m['vertices']).reshape(-1,3)
        u,w,h=(v-[f.x,f.y,f.z]).T
        y=w*f.c-u*f.s
        blend=np.clip((-y-.302)/.185,0,1)*np.clip((h-1.424)/.134,0,1)
        dy=blend*(.093*(h-1.623)-.009*(y+.53))
        dz=blend*(.169*(y+.53)+.002-.017*(h-1.556))
        v[:,0]-=f.s*dy
        v[:,1]+=f.c*dy
        v[:,2]+=dz
        m['vertices']=v.round(3).ravel().tolist()


def pan():
    geom.group('Art • The Great God Pan')
    f=Frame(*PAN,6.105,-pi/2)
    f.b('Granite',0,0,.027,2.49,1.133,.312,True)
    f.b('Pan granite',0,0,.394,2.391,1.091,.723,True)
    f.b('Pan granite',0,0,.74,2.363,1.067,.053)
    f.b('Moss Bronze',0,0,.805,2.301,1.035,.093)
    plaque(f.wall(1.205,0,.362,pi/2),'THE GREAT GOD PAN','GEORGE GREY BARNARD',.709)
    # Relics of the earlier fountain. Three lion-head spouts under a
    # rolled wave band. The rest of the earlier basin is absent today.
    for u in [-.763,0,.763]:
        for j in range(10):
            a=tau*j/10
            f.sphere(SEA,u+.067*cos(a),-.561,.463+.075*sin(a),.031,.038,.042,n=6)
        f.sphere(SEA,u,-.577,.478,.064,.048,.077,n=8)
        for j in [-1,1]:
            f.sphere(DARK,u+.032*j,-.621,.496,.013,.009,.012,n=6)
            f.sphere('Pan Bronze edge',u+.021*j,-.613,.453,.024,.023,.024,n=6)
        f.sphere(DARK,u,-.612,.424,.021,.028,.021,n=7)
    for k in range(23):
        for j in range(6):
            a=(j-.5)*tau/6
            b=(j+.5)*tau/6
            def wave(t):
                r=.018+.002*t
                return (k-11)*.098+r*sin(t),-.517,.799+r*cos(t)
            f.r('Pan Bronze edge',wave(a),wave(b),.006,4)
    g=f.wall(0,0,.851)
    s=Casting((-1.82,-1.05,-.693,1.61,1.07,1.52),.038)
    o,l=s.oval,s.line
    rng=Random(1899)
    # The knobbly rock supports a raised left shoulder and reclining flank.
    o(0,0,.092,1.128,.497,.108,.047,p=4)
    o(.662,.062,.198,.437,.352,.171,.051,p=2.7)
    for j in range(64):
        x=rng.uniform(-.951,.951)
        y=rng.uniform(-.419,.419)
        z=rng.uniform(.051,.135)+.064*(x>.356)
        o(x,y,z,rng.uniform(.063,.191),rng.uniform(.058,.142),rng.uniform(.055,.129),.024)
    o(-.228,.021,.368,.299,.296,.243,.066)
    l((-.279,.023,.357,.181),(.092,.108,.458,.226),(.329,.085,.58,.249),
      (.477,.038,.644,.241),k=.077)
    o(.476,-.036,.665,.281,.238,.182,.053)
    # Folded far leg. The long nearer leg drapes beyond the end of the plinth.
    l((-.196,.203,.444,.159),(-.428,.276,.666,.174),(-.679,.201,.819,.121),
      (-.639,.28,.582,.103),(-.443,.343,.262,.067),k=.036)
    l((-.179,-.119,.335,.147),(-.541,-.239,.389,.153),(-.904,-.235,.487,.091),
      (-1.101,-.247,.275,.078),(-1.307,-.287,-.117,.049),k=.033)
    for i in [-1,1]:
        lock(g,SEA,(-1.282,-.284,-.07,.057),(-1.316,-.289+.031*i,-.171,.05),
             (-1.298,-.303+.046*i,-.254,.037),(-1.25,-.315+.052*i,-.377,.022))
        lock(g,SEA,(-.456,.35,.274,.06),(-.486,.382+.033*i,.228,.052),
             (-.616,.334+.051*i,.176,.025))
    # Two arms, bent out and back to the horizontal pipes.
    l((.367,-.168,.688,.118),(.144,-.336,.739,.083),(-.038,-.398,.686,.077),
      (.104,-.439,.681,.077),(.311,-.465,.643,.048),k=.029)
    l((.631,.057,.614,.098),(.832,.012,.433,.096),(1.048,-.002,.374,.069),
      (.993,-.176,.561,.084),(.911,-.275,.67,.054),k=.031)
    o(.372,-.456,.637,.093,.06,.061,.019)
    o(.849,-.314,.677,.092,.079,.067,.023)
    for i in range(4):
        x=.369+.024*i
        lock(g,SEA,(x-.027,-.465,.684,.017),(x,-.486,.639,.019),
             (x+.028,-.471,.586+i*.005,.015),(x+.021,-.443,.572+i*.005,.008))
        lock(g,SEA,(.836+.023*i,-.347,.68,.018),(.811+.022*i,-.391,.642,.016),
             (.798+.022*i,-.39,.607,.009))
    # Pointed ears and beard curls over the reed ends.
    l((.503,-.101,.702,.131),(.603,-.139,.828,.103),k=.028)
    o(.617,-.175,.9,.146,.153,.155,.028)
    o(.595,-.263,.829,.124,.114,.116,.032)
    o(.571,-.369,.852,.039,.064,.045,.011)
    o(.558,-.291,.692,.126,.08,.127,.022)
    for i in [-1,1]:
        o(.578+i*.062,-.353,.922,.054,.027,.024,.012)
        o(.578+i*.062,-.346,.885,.037,.027,.021,.008,cut=True)
        lock(g,SEA,(.627+.104*i,-.172,.922,.046),(.643+.167*i,-.143,.973,.043),
             (.659+.191*i,-.118,1.056,.007))
    for j in range(18):
        a=j*tau/18
        x=.621+.144*cos(a)
        y=-.184+.134*sin(a)
        h=rng.uniform(.94,1.031)
        lock(g,SEA,(.624,-.173,1.022,.039),(x,y,h+.033,.041),
             (x+.031,y-.025,h-.002,.036),(x-.019,y-.02,h-.046,.013))
    for j in range(13):
        x=.565+.021*(j-6)
        h=.366+.075*abs(j-6)/6
        lock(g,'Pan Bronze edge' if j%4==0 else SEA,(x,-.327,.779,.029),
             (x+.022,-.374,.646,.036),(x-.038,-.405,h+.141,.025),
             (x-.028,-.414,h+.072,.028),(x-.091,-.395,h,.007))
    for i in [-1,1]:
        x=.581+.062*i
        lock(g,SEA,(x-.041,-.355,.932,.013),(x,-.374,.922,.024),(x+.048,-.346,.917,.013))
        g.sphere(DARK,x,-.36,.889,.027,.01,.012,n=6)
        lock(g,SEA,(x-.031,-.364,.872,.007),(x,-.362,.873,.012),(x+.04,-.344,.893,.012))
    for i in range(43):
        x=rng.uniform(-.982,.982)
        y=rng.uniform(-.45,-.32)
        h=rng.uniform(.118,.189)
        lock(g,SEA,(x-.073,y,h-.077,.033),(x,y,h,.053),
             (x+.045,y-.018,h-.032,.041),(x+.066,y,h-.017,.012))
    for j in range(4):
        x=.363+.024*j
        lock(g,SEA,(x-.048,-.468,.697,.019),(x-.019,-.517,.703,.02),
             (x+.022,-.537,.633,.016),(x+.038,-.516,.609,.013),
             (x+.045,-.478,.603,.009))
    s.finish(g,SEA,.0051)
    for i in range(9):
        v=.759-i*.022
        g.r('Pan Bronze edge',(.297,-.518,v),(.837-i*.025,-.377,v),.012,8)
        g.sphere(DARK,.297,-.52,v,.007,n=5)
    for i in range(2):
        x=.463+i*.163
        g.r(SEA,(x,-.494+i*.04,.565),(x,-.494+i*.04,.78),.016)


def lewisohn_garden():
    # Dense linear low returns directly behind Pan. Alternate the tops
    # of the shrubs and leave a gap at either crosswalk.
    from field import hedge,sprigs
    rng=Random(71)
    geom.group('Art • Lewisohn border')
    for i in range(9):
        y=62.24+2.44*i
        h=rng.uniform(1.02,1.23)
        hedge(-50.53,y,2.44,1.46,h,6.04,rng)
        for j in range(11):
            v=y+rng.uniform(-1.18,1.18)
            geom.ball('Box-leaf',-50.49+rng.uniform(-.36,.36),v,5.96+h,.42,.42,rng.uniform(.18,.42),6)
            sprigs(-51.29,v,6.087,.17,.72,rng,n=7)
    for i in range(60):
        v=rng.uniform(69.33,73.26)
        sprigs(-53.52,v,6.108,.17,.19,rng,n=5)

def refine(scene):
    palette={
        TAN:'80735b','Lion Bronze ridge':'918264',DARK:'25282a',GILT:'c19d5a',
        JET:'52605b',SEA:'3c5850','Pan Bronze edge':'50625a',
        RUSSET:'6a5341','Pan granite':'92734f'
    }
    scene['materials'].update({k:list(bytes.fromhex(c)) for k,c in palette.items()})
    with _capture() as parts:
        lion()
        reclining(scene)
        thinker()
        pan()
        lewisohn_garden()
    for (_,mat,_),m in parts.items():
        if 'Bronze' in mat:
            _weld(m)
        scene['meshes'].append(m)
