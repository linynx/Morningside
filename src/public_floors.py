"""Public circulation reconstructed from Columbia visitor diagrams.

Web build, immediately after section_fit.refine. Storey labels stay in the
source schedule. The stair, balcony and room dimensions are interpretations
of diagrams, not accurate survey measurements. See output/public-floors.
"""
from math import pi, cos, sin
from random import Random

from shapely.geometry import Polygon, box as rect
import numpy as np

import geom
from architecture import spawn
from landmarks import Frame, _text
from stonework import _capture

LERNER = 'Alfred J. Lerner Hall'
AVERY = 'Avery Hall'
DODGE = 'Dodge Hall'
KENT = 'Kent Hall'

PLANS = {
    LERNER: {
        '1': '礼堂、舞台与门厅',
        '2': '东侧咖啡区、中庭与西侧钢琴厅',
        '3': '东侧餐厅、观影区与门厅',
        '4': '公共休息区与内廊',
        '5': '黑匣子剧场、会议区与空中休息厅',
        '6': '西翼公共走廊及电梯厅',
        '7': '西翼公共走廊及电梯厅',
        '8': '西翼前厅与环廊',
    },
    AVERY: {'1': '广场下方的期刊书库', '2': '服务台、藏书区与阅览室', '3': '主阅览厅与夹层书廊'},
    DODGE: {'7': '音乐图书馆、书架与弧形服务区'},
    KENT: {'3': '东亚图书馆主厅与夹层'},
}

SOURCES = {
    LERNER: ('https://lernerhall.columbia.edu/map', '据校方八张分层图重排礼堂、影院、公共厅及西翼公用廊道。保留既有坡道和半层处理，室内比例为推算。'),
    AVERY: ('https://library.columbia.edu/libraries/avery/floorplans.html', '图书馆第 100、200 和 300 层按公开藏书图重建局部。广场下方的藏书区外缘、楼梯、桌椅与夹层尺寸为推算。'),
    DODGE: ('https://library.columbia.edu/libraries/music/directions/floor.html', '七楼音乐图书馆参照校方示意图重建，朝向、比例和设备为推定。'),
    KENT: ('https://library.columbia.edu/content/dam/libraryweb/floorplans/starr_floorplan_300.pdf', '三层东亚图书馆参照旧版藏书图，朝向、书廊尺寸与家具为推定，未核对改造后布局。'),
}


def annotate(records):
    """Add evidence only to the web schedule that includes these interiors."""
    for name, plans in PLANS.items():
        record = records[name]
        link, note = SOURCES[name]
        if link not in record['additional_sources']:
            record['additional_sources'].append(link)
        if note not in record['notes']:
            record['notes'] += '　' + note
        record['plan_levels'] = list(dict.fromkeys(record.get('plan_levels', []) + list(plans)))


def meaning(name, level):
    if level in PLANS.get(name, {}):
        return ('分层导览图' if name == LERNER else '图书馆示意图') + ' · ' + PLANS[name][level]
    return None


PALETTE = {'Bindings00': '6F2C29', 'Bindings01': '45614F', 'Bindings02': '334859',
           'Bindings03': '6D593B', 'Bindings04': '8C6240', 'Bindings05': '4E3440',
           'Bindings06': 'A49473', 'Bindings07': '323332', 'Velour': '763340',
           'Russet': '623722', 'Juniper': '286559', 'Baize': '235455', 'Linen': 'E9DAB9',
           'Stained': '44332A', 'TealSeat': '266171', 'Velvet': '872C25'}


def wall(f,x,y,length,h,along_y=False,wood=False):
    g=f.wall(x,y,0,pi/2 if along_y else 0)
    g.b('BrickBrown' if wood else 'Panel',0,0,h/2,length,.155,h,True)
    g.b('Stained',0,0,.107,length,.195,.214)
    g.b('Oak',0,0,1.016,length,.173,.049)


def lamp(f,x,y,h,length,along_y=False,chain=.29):
    g=f.wall(x,y,h,pi/2 if along_y else 0)
    for k in (-.385,.385):
        g.b('Metal',k*length,0,-chain/2,.025,.025,chain)
    g.b('Stained',0,0,-chain-.039,length,.31,.078)
    g.b('Lamp',0,0,-chain-.106,length-.069,.223,.079)


def banner(f,x,y,z,label,width,angle=0):
    g=f.wall(x,y,z,angle)
    g.b('Baize',0,0,0,width,.09,.47)
    _text(g,label,0,-.052,.003,width*.83,.185,'Linen')


def shelf(f,x,y,w,angle=0,rows=6,back=True):
    """Shallow relief shelves and batched book spines. Collision is one box."""
    d=.586 if back else .34
    h=rows*.326+.17
    g=f.wall(x,y,0,angle)
    g.b('Stained',0,0,h*.5,w,d,h,True)
    g.b('Oak',0,0,h+.016,w+.045,d+.05,.035)
    rng=Random(round(97*x+311*y+417*w))
    n=max(3,round(w/.186))
    for sign in ((-1,1) if back else (-1,)):
        for k in range(rows):
            alt=.087+k*.326
            g.panel('Russet',0,sign*(d*.5+.007),alt,w,.045)
            for j in range(n):
                thickness=(w-.089)/n
                xc=(j-(n-1)*.5)*thickness
                bh=rng.uniform(.212,.295)
                m='Bindings%02d'%rng.randrange(8)
                g.panel(m,xc,sign*(d*.5+.005),alt+.019+bh/2,thickness-.005,bh)
                if rng.random()<.22:
                    g.panel('Band',xc,sign*(d*.5+.009),alt+.123,.065,.024)
        for i in range(round(w/1.06)+1):
            u=(w-.047)*(i/round(w/1.06)-.5)
            g.b('Oak',u,sign*(d*.5+.017),h*.5,.038,.048,h)


def table(f,x,y,w=3,angle=0,study=True,computers=False):
    g=f.wall(x,y,0,angle)
    g.b('Oak',0,0,.756,w,1.25,.105,True)
    for s in [-1,1]:
        g.b('BrickBrown',s*(w*.5-.28),0,.36,.115,1.033,.72)
        for j in range(round(w/1.18)):
            n=round(w/1.18)
            u=((j+.5)/n-.5)*w
            g.b('Stained',u,s*.905,.428,.483,.445,.113)
            g.b('BrickBrown',u,s*1.121,.656,.491,.071,.487)
            for r in [-1,1]:
                g.b('Stained',u+r*.174,s*.905,.193,.063,.382,.386)
            if study:
                g.b('Linen',u-.106,s*.373,.818,.31,.241,.018,False,.17*s)
            if computers:
                g.b('Ink',u,s*.208,1.15,.521,.085,.361)
                g.b('Steel',u,s*.208,.918,.076,.06,.24)
                g.b('Flag',u,s*.257,1.152,.478,.01,.325)
                g.b('Grey',u,s*.478,.829,.364,.145,.036)
    if study and not computers:
        g.b('CopperDark',0,0,.866,w-.4,.109,.117)
        for u in [-.31*w,.31*w]:
            g.b('Metal',u,0,1.097,.042,.05,.403)
        g.b('Juniper',0,0,1.321,w-.43,.252,.104)
        g.b('Lamp',0,0,1.248,w-.48,.227,.05)


def bench(f,x,y,angle=0,width=2.5):
    g=f.wall(x,y,0,angle)
    g.b('Stained',0,0,.20,width,.75,.40,True)
    g.b('TealSeat',0,-.053,.459,width,.75,.174)
    g.b('TealSeat',0,.321,.63,width,.14,.73,True)
    for s in [-1,1]:
        g.b('Oak',s*(width-.116)/2,0,.57,.117,.803,.206)


def rail(f,x,y,w,along_y=False):
    g=f.wall(x,y,0,pi/2 if along_y else 0)
    g.b('Metal',0,0,1.068,w,.064,.055,True)
    g.b('Oak',0,0,1.117,w,.118,.044)
    g.b('Metal',0,0,.186,w,.047,.036)
    n=round(w/.243)
    for i in range(n):g.b('Metal',w*((i+.5)/n-.5),0,.57,.026,.026,.983)


def folding(f,x,y,n,m,angle,material='Velour',rake=0):
    """Rows face local +Y. Rake is rise per row, starting at screen end."""
    g=f.wall(x,y,0,angle)
    width=.56*n
    for i in range(m):
        h=i*rake
        yy=-.86*i
        if h:g.b('Carpet',0,yy,(h-.013)/2,width+.88,.861,h+.013,True)
        g.b('Steel',0,yy,h+.286,width,.076,.081)
        for j in range(n):
            u=.56*(j-(n-1)*.5)
            g.b(material,u,yy,h+.446,.532,.51,.131)
            g.b(material,u,yy-.229,h+.675,.528,.117,.564)
            g.b('Metal',u,yy-.065,h+.192,.099,.25,.384)
        g.b('Metal',0,yy-.229,h+.606,width,.048,.462,True)


# Avery: the library diagrams put east at the top and north on the left.
# The underground extension is kept clear of Fayerweather's lower wall.
LOWER = rect(72.40,149.2,100.63,163.8)
WELL = rect(93.0,150.01,99.14,152.23)


def open_avery_wall(src):
    """Rebuild the buried portion of the east wall, keeping the above-grade
    single box intact so the facade aperture algorithm still sees that wall.
    """
    name=AVERY+' • Facade'
    m,=[m for m in src['meshes'] if m['name']==name and m['material']=='BrickRed' and m['collision']]
    boxes=np.array(m['vertices']).reshape(-1,8,3)
    idx=np.array(m['indices']).reshape(-1,36)
    assert len(boxes)==len(idx)
    east=(boxes[:,:,0].min(axis=1)>72) & (np.ptp(boxes[:,:,1],axis=1)>44)
    assert sum(east)==1
    upper=boxes[east][0]
    base=upper[0,2]
    assert base< -1.5 and upper[-1,2]>20
    boxes[east,:4,2]=5.78
    m['vertices']=boxes.ravel().tolist()
    geom.group(name)
    # Retain the entire closed basement, plus walls each side of the portal.
    geom.box('BrickRed',72.525,142.641,(base-1.51)/2,.32,45.22,-1.51-base,collision=True)
    for ya,yb in ((120.03,149.27),(163.73,165.25)):
        geom.box('BrickRed',72.525,(ya+yb)/2,2.135,.32,yb-ya,7.29,collision=True)


def avery(b,level,f,h):
    if level in ('1','2'):
        for y in (149.23,163.77):wall(f,86.57,y,28.15,h)
        wall(f,100.56,156.5,14.62,h,True)
        for x in (59.2,65.2,71.2,77.2,83.2,89.2,95.2):
            lamp(f,x,162.25,h-.02,3.29)
            if level=='2' or x<93:lamp(f,x,151.26,h-.02,3.29)
        for y in (123,129,135,141,147):
            for x in (60.85,67.4):lamp(f,x,y,h,3.9,True)
    if level=='1':
        # 100 level. The long run of cross stacks changes at the two
        # periodical ranges. A central void is left between the two banks.
        for j in range(22):
            x=58.04+j*1.58+(.962 if j>10 else 0)
            shelf(f,x,156.95,8.28,pi/2)
        for x in (60.30,67.44):
            for y in (124.3,131.6,138.9,145.4):
                table(f,x,y,3.65,pi/2)
        banner(f,100.46,157.4,2.37,'PERIODICALS',3.11,-pi/2)
        # A straight two-way public stair is an approximation. It is clear
        # of the floor above and it joins the two depicted public ranges.
        for i in range(21):
            x=93.11+i*.295
            ht=(i+1)*3.75/21
            f.b('Granite',x,151.12,(ht-.035)/2,.296,2.179,ht+.035,True)
            f.b('Band',x-.105,151.12,ht+.005,.073,2.153,.01)
        for y in (150.086,152.157):
            f.r('Oak',(92.92,y,1.05),(99.39,y,4.82),.046,7,True)
            for i in range(0,21,2):
                f.b('Metal',93.11+i*.295,y,.55+(i+1)*3.75/21,.042,.048,1.06)
        return (57.03,151.32,90)
    if level=='2':
        for y in (150.01,152.23):rail(f,96.205,y,6.41)
        rail(f,93.,151.12,2.22,True)
        # The library's 200-level guide shows north and south ranges,
        # a centre reading zone, a reserve desk and the NE reading room.
        for i in range(10):shelf(f,77.14+i*1.526,157.51,7.26,pi/2)
        table(f,96.173,158.3,4.2,pi/2)
        f.b('BrickBrown',67.11,142.64,.52,1.12,4.45,1.04,True)
        f.b('Oak',67.11,142.64,1.083,1.32,4.65,.085)
        banner(f,66.535,142.64,.739,'RESERVES',2.15,-pi/2)
        for s in (-1,1):
            f.b('Metal',67.07,142.64+s*1.3,1.34,.09,.47,.38)
            f.b('Flag',67.019,142.64+s*1.3,1.34,.023,.426,.34)
        for x in (61.17,69.04):
            for y in (131.82,139.15,146.49):
                f.b('Ivory',x,y,h/2,.31,.31,h,True)
        for y in (122.21,123.86,125.51,127.16,128.81):
            shelf(f,68.48,y,5.56)
        for x in (57.2,58.81,60.42,62.03):shelf(f,x,153.34,5.81,pi/2)
        for x in (57.48,61.54):
            table(f,x,125.24,4.21,pi/2)
        wall(f,64.06,125.51,10.49,h,True)
        wall(f,63.996,154.35,8.29,h,True)
        table(f,67.99,154.97,4.582,pi/2)
        for y in (134.44,143.22):table(f,58.41,y,4.57,pi/2)
        table(f,64.03,161.75,4.14)
        return (63.68,132.39,0)
    # 300 reading room. Tall columns, paired iron-railed galleries,
    # shorter stack fingers and individual brass-and-green reading lamps.
    f.b('Carpet',64.,142.634,.014,2.47,44.33,.022)
    for s in (-1,1):
        wing=f.wall(64.,142.635,0,0 if s>0 else pi)
        for x in (-4.01,4.01):
            for y in (6.69,11.93,17.17,20.79):
                wing.b('Ivory',x,y,h*.5,.417,.417,h,True)
                wing.b('Oak',x,y,.25,.594,.594,.50)
                wing.b('Linen',x,y,h-.319,.618,.618,.638)
                wing.b('Russet',x,y,3.093,.647,.647,.243)
            sign=1 if x>0 else -1
            wing.b('Floor',sign*6.041,13.44,3.065,4.408,14.59,.239,True)
            balcony=wing.wall(0,0,3.184)
            rail(balcony,sign*3.897,13.44,14.62,True)
            for y in (9.31,14.33,19.35):
                table(wing,sign*2.316,y,3.493,pi/2)
                shelf(wing,sign*7.758,y,4.20,pi/2 if sign==1 else -pi/2,7,False)
                shelf(balcony,sign*6.89,y,2.171,0,6)
                lamp(wing,sign*6.2,y,2.94,2.61,True)
                lamp(wing,sign*6.2,y,h,2.61,True)
            # Stairs on either side of the entrance end of each gallery.
            for j in range(18):
                ht=(j+1)*3.184/18
                wing.b('Oak',sign*5.452,1.593+j*.261,ht-.069,1.598,.263,.138,True)
            for xx in (4.674,6.229):
                wing.r('Metal',(sign*xx,1.42,1.1),(sign*xx,6.138,4.256),.044,6,True)
                for j in (0,4,8,12,16):
                    wing.b('Metal',sign*xx,1.593+j*.261,((j+1)*3.184/18)+.518,.053,.056,1.053)
            for xx in (4.245,7.295):
                rail(balcony,sign*xx,6.209,.671 if xx<5 else 1.899)
            rail(balcony,sign*6.04,20.62,4.35)
        for y in (6.69,11.93,17.17,20.79):
            wing.b('Linen',0,y,h-.183,16.4,.307,.366)
            lamp(wing,0,y,h-.37,3.24,False,1.66)
    f.b('BrickBrown',67.48,142.636,.481,1.161,4.671,.962,True)
    f.b('Oak',67.48,142.636,1.01,1.213,4.72,.101)
    banner(f,66.868,142.636,.625,'AVERY LIBRARY',3.125,-pi/2)
    return (64.0,145.46,0)


def kent(f,h):
    # 300-level map. The north doorway sits between the display cases and
    # the two reading wings. The south edge has the service counters.
    f.b('Carpet',86.29,21.89,.012,58.78,5.31,.024)
    for x in (92.01,97.61,103.21,111.22):
        table(f,x,21.89,3.35,pi/2)
    table(f,111.22,25.998,2.95,pi/2)
    table(f,111.22,17.827,2.95,pi/2)
    for x in (68,74.54,80.93):table(f,x,21.89,4.564,0,False,True)
    f.b('BrickBrown',82.93,16.38,.527,7.97,1.31,1.054,True)
    f.b('Oak',82.93,16.38,1.106,8.06,1.48,.104)
    banner(f,82.93,17.08,.651,'C. V. STARR',2.5,pi)
    for s in (-1,1):
        yy=21.882+s*5.41
        for x in (93.4,98.828,107.46,112.86):
            shelf(f,x,yy,4.753,0,6)
        for x in (60.132,66.11,72.088):
            shelf(f,x,yy,4.991,0,6)
        g=f.wall(103.1,21.882+6.061*s,2.584)
        g.b('Floor',0,0,-.109,23.62,3.723,.218,True)
        rail(g,0,-s*1.77,23.62)
        rail(g,11.747,0,3.697,True)
        for x in (-8.56,-3.0,3.0,8.56):
            shelf(g,x,s*1.146,5.0,0 if s>0 else pi,5,False)
        for i in range(15):
            alt=(i+1)*2.584/15
            f.b('Oak',87.35+i*.27,yy,alt-.086,1.37,.281,.172,True,pi/2)
        f.r('Metal',(87.173,yy-.696,1.05),(91.293,yy-.696,3.614),.047,6,True)
        for x in (93.4,99.2,105,110.8,114.51):
            f.b('Russet',x,21.882+s*4.331,h*.5,.224,.224,h,True)
            lamp(f,x,yy,2.357,2.642)
    wall(f,63.78,17.92,8.11,h,True)
    for x in (59.5,66.44,73.38,80.32,87.26,94.20,101.14,108.08,115.02):
        f.b('Ivory',x,21.89,h-.177,.356,15.42,.354)
        lamp(f,x,21.89,h-.354,3.03,True,1.19)
    return (88.341,24.95,90)


def dodge(f,h):
    # 706 x 200 library guide aligned to the long axis. The visitor
    # diagram has ten stacks on one side and eight on the other.
    for i in range(10):shelf(f,-115.8+i*1.508,25.167,6.11,pi/2)
    for i in range(8):shelf(f,-67.94+i*1.472,25.77,5.449,pi/2)
    for x in (-99.6,-96.79,-93.98,-91.17,-70.928):table(f,x,25.6,1.789,pi/2)
    f.b('Carpet',-86.371,21.321,.012,59.578,2.189,.024)
    wall(f,-109.2,19.798,16.388,h)
    wall(f,-67.63,20.65,22.087,h)
    # Curve the public service counter along the bend in the guide.
    for i in range(10):
        a=(i+.5)*.075
        x=-91.24-13.72*sin(a)
        y=9.726+13.72*cos(a)
        f.b('BrickBrown',x,y,.493,1.043,.877,.986,True,a)
        f.b('Oak',x,y,1.042,1.09,.984,.123,False,a)
    wall(f,-87.03,20.614,9.35,h)
    wall(f,-79.071,17.951,6.074,h,True)
    wall(f,-94.322,17.951,5.96,h,True)
    for x in (-89.82,-85.69):
        f.b('Steel',x,20.491,1.19,2.039,.124,2.38)
        f.b('Glow',x,20.415,2.493,.78,.076,.099)
    banner(f,-86.88,20.693,2.611,'MUSIC LIBRARY',3.561,pi)
    for x in (-113,-107,-101,-95,-89,-83,-77,-71,-65,-59):
        for y in (18.21,24.926,28.99):lamp(f,x,y,h,3.837)
    return (-80.416,22.304,-90)


# Lerner hall. Plan left is the campus side, right is Broadway.
# The plan's vertical dimension is compressed to fit the surveyed envelope.
HALL=rect(-98.65,-126.05,-69.47,-110.41)
RAMP=rect(-99.,-106.40,-69.,-93.)
CINEMA=rect(-109.40,-122.91,-100.44,-107.59)


def core(f,x,y,h,sign=1):
    g=f.wall(x,y,0,pi if sign==1 else 0)
    g.b('Granite',0,0,h/2,6.33,2.91,h,True)
    for s in (-1,1):
        g.b('Metal',s*1.33,-1.47,1.239,2.258,.154,2.478)
        for end in (-1,1):
            g.b('Steel',s*1.33+end*.50,-1.56,1.182,.978,.064,2.364)
        g.b('Lamp',s*1.33,-1.47,2.663,.72,.076,.086)
    g.b('Metal',0,-1.489,1.129,.14,.052,.465)


def upper_wing(f,level,h):
    # The upper floors use only the slender west wing. Model the lobby,
    # central service block and circulation bands rather than office fitout.
    core(f,-103.894,-110.49,h)
    wall(f,-108.641,-110.49,3.251,h)
    c={'6':-105.32,'7':-106.79,'8':-105.63}[level]
    halls={'6':[-105.32,-129.614],'7':[-104.06,-130.744],
           '8':[-98.527,-104.84,-116.829,-130.746]}[level]
    for y in halls:wall(f,-107.13,y,11.463,h)
    # Differently sized central bands as seen on each published plan.
    for y1,y2 in ((-129.614,-112.33),(-105.31,-94.71)) if level=='6' else (
                  ((-130.744,-112.33),(-104.06,-94.71)) if level=='7' else
                  ((-130.746,-116.829),(-116.829,-112.33),(-104.84,-98.527))):
        if level=='8' and y1 < -115:y1+=2.036
        for x in (-101.399,-112.861):
            if y2-y1>1.5:wall(f,x,(y1+y2)*.5,y2-y1,h,True)
    wall(f,-115.049,-116.461,42.98,h,True)
    wall(f,-106.97,-133.369,11.246,h)
    for i in range(4):
        lamp(f,-100.106,-101.138-8.056*i,h,3.13,True)
        lamp(f,-113.889,-101.138-8.056*i,h,3.13,True)
    for x in (-104.198,-109.707):lamp(f,x,-107.013,h,3.556)
    if level=='8':
        f.b('BrickBrown',-108.836,-104.905,.544,3.311,1.159,1.088,True)
        f.b('Oak',-108.836,-104.905,1.145,3.436,1.272,.114)
    else:
        bench(f,-109.005,c-.473,pi,2.926)
    banner(f,-103.895,-108.982,3.043,'LEVEL '+level,2.003,pi)
    return (-100.093,-107.173,-90)


def lerner(b,level,f,h):
    if level in '678':return upper_wing(f,level,h)
    if level=='1':
        # Roone Arledge Auditorium with stage to campus side. A clear
        # common section from levels 1 through 4 replaces dummy slabs.
        high=b['z'][b['levels'].index('5')]-f.z-.19
        wall(f,-83.976,-126.058,29.741,high,wood=True)
        wall(f,-69.39,-118.26,15.671,high,True,True)
        for side in [-1,1]:
            wall(f,-84.02+side*10.38,-110.398,8.911,high,wood=True)
        # The balcony rim and slatted upper wall are set behind the aisle.
        wall(f.wall(0,0,3.75),-98.687,-118.226,15.664,high-3.75,True,True)
        f.b('Oak',-71.891,-118.246,.374,4.541,15.17,.748,True)
        f.b('Oak',-74.36,-118.246,.189,.46,14.86,.378,True)
        f.b('Ink',-69.807,-118.23,5.165,.217,13.161,8.85,True)
        f.b('Linen',-70.016,-118.23,5.272,.111,10.947,6.144)
        for s in [-1,1]:
            for i in range(13):
                f.b('Velvet' if i%2==0 else 'Velour',-70.881-(i%2)*.151,-118.23+s*(5.494+i*.127),
                    4.956,.326,.142,8.401,True)
            for x in (-76.7,-82.96,-89.22,-95.48):
                lamp(f,x,-118.23+s*4.019,high,4.383,True,3.083)
            for k in range(2):
                folding(f,-77.71-9.46*k,-118.22+s*3.236,8,9,-pi/2)
        banner(f,-74.169,-118.25,.567,'ROONE ARLEDGE',3.588,-pi/2)
        core(f,-104.07,-106.656,h)
        for x in (-76,-84,-92,-102,-112):lamp(f,x,-101.98,h,4.12)
        for y in (-111.07,-117.82,-124.57):lamp(f,-105.64,y,h,4.314,True)
        f.b('BrickBrown',-111.03,-107.53,.54,4.026,1.127,1.08,True)
        f.b('Oak',-111.03,-107.53,1.146,4.157,1.261,.132)
        return (-97.71,-118.23,90)
    if level in '234':
        # Central auditorium volume. The audience side remains enclosed
        # all the way to the floor of the Black Box Theatre above.
        wall(f,-84.032,-110.391,29.316,h,wood=True)
    if level in '23':
        # Western cinema. A rake connects the chair banks. The higher
        # gallery looks across the opening at the same screen.
        if level=='2':
            f.b('Ink',-100.491,-115.274,3.873,.121,14.851,7.747,True)
            f.b('Linen',-100.59,-115.274,4.008,.035,10.721,5.43)
            for s in (-1,1):
                folding(f,-103.00,-115.22+s*3.21,8,7,-pi/2,'TealSeat',.105)
        else:
            for s in (-1,1):
                folding(f,-110.693,-115.22+s*3.21,8,5,-pi/2,'TealSeat',.122)
            for y in (-122.916,-107.563):rail(f,-104.897,y,9.136)
            for x in (-100.486,-109.373):rail(f,x,-115.264,15.374,True)
        for y in (-123.047,-107.459):wall(f,-107.786,y,15.572,h)
        if level=='3':
            for x in (-103.507,-110.521):lamp(f,x,-115.301,h,10.473,True)
    for x in (-61.627,-72.16,-78.17,-84.18,-90.19,-96.20,-103.213,-111.6):
        lamp(f,x,-108.27,h,3.015)
    for y in (-106.6,-113.61,-120.62,-127.63):
        lamp(f,-60.681,y,h,3.198,True)
    for x in (-73.807,-83.83,-93.853):
        lamp(f,x,-133.093,h,3.81)
    if level=='2':
        f.b('BrickBrown',-63.383,-116.4,.513,1.344,9.91,1.026,True)
        f.b('Oak',-63.383,-116.4,1.079,1.464,10.05,.106)
        for i in range(3):
            f.b('Steel',-63.383,-116.4+i*1.41,1.47,.52,.78,.684)
        for y in (-113.631,-120.021,-126.413):
            table(f,-57.757,y,3.086,pi/2,False)
        for x in (-74.31,-80.212,-86.114,-92.016):
            table(f,x,-101.26,3.103,0,False,True)
        # The flight above the ground floor crosses this span. Keep all
        # high objects outside the ramp undercroft.
        for x in (-113.706,-109.762):bench(f,x,-100.691,pi,3.112)
        # Piano and keyboard with a short bench.
        f.b('Ink',-110.706,-96.501,.896,2.293,1.682,.524,True)
        f.b('Linen',-110.706,-97.392,.903,2.048,.242,.071)
        for i in range(21):
            if i%7 not in (2,6):f.b('Metal',-111.638+i*.093,-97.332,.964,.051,.122,.061)
        for x in (-111.626,-109.786):
            for y in (-96.996,-95.961):f.b('Stained',x,y,.31,.116,.116,.62)
        bench(f,-110.706,-98.486,pi,1.436)
        banner(f,-63.384,-116.4,2.711,'CAFE EAST',2.821,-pi/2)
        for y in (-115.47,-117.33):f.b('Steel',-63.36,y,3.289,.035,.035,1.534)
    elif level in '34':
        for y in (-109.97,-117.31,-124.65):
            for x in (-57.59,-62.214):
                table(f,x,y,4.341,pi/2,level=='4')
        if level=='4':
            for y in (-113.276,-120.615,-127.95):wall(f,-58.79,y,8.14,h)
            for x in (-104.104,-109.42):
                table(f,x,-115.104,4.33,pi/2,False,True)
        for y in (-96.736,-102.09):bench(f,-60.048,y,pi if y<-99 else 0,3.345)
        wall(f,-111.516,-101.418,12.374,h)
        wall(f,-105.152,-97.663,7.495,h,True)
    else:
        # Black Box Theatre and the adjacent conference space.
        for y in (-106.55,-115.477):
            for x in (-74.42,-88.423):wall(f,x,y,10.12,h,wood=True)
        wall(f,-83.246,-110.851,9.242,h,True,True)
        f.b('Ink',-70.14,-110.864,1.569,.361,8.551,3.138,True)
        f.b('Carpet',-76.635,-110.844,.013,13.078,8.841,.026)
        f.b('Oak',-72.596,-110.882,.194,4.06,8.524,.388,True)
        folding(f,-77.046,-110.861,10,6,-pi/2,'Ink',.096)
        table(f,-91.075,-110.838,7.209,0,False)
        for y in (-109.548,-114.461,-119.374,-124.287):
            wall(f,-58.901,y,8.632,h)
            table(f,-58.875,y-2.336,2.947,0,False)
        table(f,-58.91,-99.36,6.84,pi/2,False)
        bench(f,-64.464,-101.651,pi/2)
        for x in (-77.305,-89.537):lamp(f,x,-110.681,h,4.561)
        for x in (-74.2,-83.5,-92.8):lamp(f,x,-101.48,h,4.223)
    for x in (-61.716,-110.716):lamp(f,x,-97.16,h,3.921)
    return { '2':(-66,-97.2,-90),'3':(-65.148,-106.312,169),
             '4':(-65.148,-106.312,169),'5':(-81.693,-107.031,94) }[level]


def refine(src):
    """Replace public floors and their original generic furnishings."""
    buildings={b['name']:b for b in src['buildings']}
    spots={(p.get('building'),p.get('level')):p for p in src['spawns']}
    replace={name+' • Level '+level for name,levels in PLANS.items() for level in levels}
    old={m['name'] for m in src['meshes']}
    assert replace<=old
    src['meshes'][:]=[m for m in src['meshes'] if m['name'] not in replace]
    for name,color in PALETTE.items():
        src['materials'][name]=list(bytes.fromhex(color))
    with _capture() as out:
        open_avery_wall(src)
        for name,levels in PLANS.items():
            b=buildings[name]
            outline=Polygon(b['polygon'])
            if name==LERNER:
                b['level_polygons']=[b['polygon'] for _ in b['levels']]
            for level in levels:
                i=b['levels'].index(level)
                z,ceil=b['z'][i:i+2]
                clear=ceil-z-.19
                plate=outline
                plan=outline
                if level not in b['confirmed_levels']:b['confirmed_levels'].append(level)
                if name==LERNER:
                    if level in ('6','7','8'):
                        plan=outline.intersection(rect(-125,-145,-98,-90))
                        if level!='6':plate=plan
                    if level in ('3','4','5'):plate=plate.difference(RAMP)
                    if level in ('2','3','4'):plate=plate.difference(HALL)
                    if level=='3':plate=plate.difference(CINEMA)
                if name==AVERY and level in ('1','2'):
                    plan=plate=outline.union(LOWER)
                    if level=='2':plate=plate.difference(WELL)
                if b.get('level_polygons') and (name==LERNER or name==AVERY and level in ('1','2')):
                    b['level_polygons'][i]=[[round(x,3),round(y,3)] for x,y in plan.exterior.coords[:-1]]
                geom.group(name+' • Level '+level)
                geom.poly('Terrazzo' if level==b['entry'] else 'Floor',plate,z-.19,.19,True)
                f=Frame(0,0,z)
                if name==LERNER:x,y,yaw=lerner(b,level,f,clear)
                if name==AVERY:x,y,yaw=avery(b,level,f,clear)
                if name==KENT:x,y,yaw=kent(f,clear)
                if name==DODGE:x,y,yaw=dodge(f,clear)
                assert plate.contains(rect(x-.32,y-.32,x+.32,y+.32)),(name,level,x,y)
                spots[name,level].update(spawn(name+' / '+level,x,y,z,yaw,name,level))
    src['meshes'].extend(out.values())
    assert all(m['material'] in src['materials'] for m in out.values())
    return src
