"""Columbia's north courts. See output/pupin-court/README.md.

The 2017 cloud constrains the roof envelope and prominent wall planes. For
glazing and trim use the visual module counts in Columbia / Moneo photographs.
These are exterior models. Interior rooms and pod heights remain estimates.
"""
from math import atan2, sin, cos, pi, tau
from random import Random
import numpy as np
from geom import group, box, poly
from landmarks import Frame, _text, STONE, SHADE, LIGHT, ASH, DARK, BRONZE, PEARL, BLUE
from stonework import _capture
from campus_roofs import _hip


PUP='Pupin Hall'
NWC='Northwest Corner Building'
BR='BrickBrown'
AL='Ur pale Steel'
GR='Grey'
FE='Steel'
DK='Metal'
ROOF='Roof'
# Return planes for the wings, vestibule and service link. The portal
# visor projects another 1.45 m over the open walk. X increases east.
PX=-62.22
PN=[[-90.38,281.45],[-76.7,281.45],[-76.7,284.49],
    [-48.72,284.49],[-48.72,281.37],[-34.94,281.37],[-34.94,301.32],[-90.38,301.32]]
PE=[*PN[:3],[-66.88,284.49],[-66.88,277.58],[-57.89,277.58],[-57.89,279.62],
    [-51.53,279.62],[-51.53,282.48],[-57.89,282.48],[-57.89,284.49],*PN[3:]]
X0,X1=-117.57,-97.54
Y0,Y1=240.86,300.76
D=(Y1-Y0)/9
W=(X1-X0)/3
DOOR=267.64
NW=[[X0,Y0],[X1,Y0],[X1,Y1],[X0,Y1]]
NE=[*NW[:2],[X1,291.9],[-90.38,291.9],[-90.38,299.48],[X1,299.48],*NW[2:]]
# Outer glass line displaces the lab gallery from the opaque main wall.
EAST_BOX=[[X0,Y0],[X1+.734,Y0],[X1+.734,Y0+D*5],[X1,Y0+D*5]]
NW_BOX=EAST_BOX+NW[2:]
NE_BOX=EAST_BOX+NE[2:]
TINT=('Glass1','Glass2','Glass0','Glass3',BLUE)

def segment(a,b):
    x,y=a;u,v=b
    return Frame((x+u)*.5,(y+v)*.5,0,atan2(v-y,u-x)),abs(complex(x-u,y-v))

def shell(loop,bottom,top,mat):
    for i,a in enumerate(loop):
        f,w=segment(a,loop[(i+1)%len(loop)])
        f.b(mat,0,0,(bottom+top)*.5,w+.017,.32,top-bottom,True)

def pane(f,u,z,w,h,mat):
    # Thickness and offsets used by the shared fenestration pass.
    f.panel('Ink',u,-.175,z,w+.135,h+.135)
    f.panel(mat,u,-.185,z,w,h)

def doors(f,x,z,w,h,n,mat):
    """Closed glazed leaves with double rails and offset pull handles."""
    f.b(mat,x,-.249,z+h*.5,w+.24,.18,h+.12)
    each=w/n
    for i in range(n):
        a=x+(i+.5-n*.5)*each
        f.panel(TINT[i%3],a,-.348,z+h*.5+.056,each-.121,h-.223)
        f.b(mat,a,-.381,z+.084,each-.018,.068,.158)
        f.b(DARK,a+each*.5,-.36,z+h*.5,.017,.035,h)
        t=a+(-1 if i%2 else 1)*(each*.5-.119)
        for j in (.79,1.26):f.b(FE,t,-.406,z+j,.032,.111,.032)
        f.b(AL,t,-.464,z+1.025,.042,.044,.58)

def sash(f,u,a,b,idx,k,ac=False,width=1.414):
    z=(a+b)/2
    pane(f,u,z,width,b-a,TINT[(idx*3+k+int(f.x))%5])
    f.b(DK,u,-.22,z-.025,width+.07,.063,.058)
    f.b(STONE,u,-.237,a-.094,width+.26,.211,.098)
    if k<5:f.b(SHADE,u,-.209,b+.091,width+.306,.203,.192)
    # The long rows have a heterogeneous mix of small box air conditioners,
    # light upper blinds and clear double hung windows.
    if (idx+3*k)%7 in (0,3,5) and not ac:
        f.panel('Band' if idx%3 else GR,u,-.198,b-.194,width-.053,.382)
    if ac:
        side=(idx%3-1)*.239
        f.b(ASH,u+side,-.397,b-.196,.733,.437,.508)
        f.panel(DK,u+side,-.619,b-.193,.657,.392)
        for j in range(4):f.panel(GR,u+side,-.624,b-.33+.086*j,.63,.032)
    if k==6:
        r=width*.5
        for j in range(12):
            def v(t,R,d):return u+R*cos(t*pi/12),-d,b+R*sin(t*pi/12)
            f.t('Glass0',(u,-.193,b),v(j,r,.193),v(j+1,r,.193))
            for m,R,S,d in ((DK,r-.047,r+.063,.216),('BrickClaret',r+.065,r+.262,.204)):
                f.q(m,v(j,R,d),v(j,S,d),v(j+1,S,d),v(j+1,R,d))
        f.q(STONE,(u-.09,-.244,b+r+.04),(u+.09,-.244,b+r+.04),
            (u+.15,-.244,b+r+.475),(u-.15,-.244,b+r+.475))

def college_bays(frame,w,n=4,south=False,court=False,street=False,link=False):
    # A four / nine / four arrangement toward Pupin Plaza. Paired arches
    # sit directly over the five plain sash rows on either side of the hall.
    edge=1.88 if n==4 else 1.19 if n==9 else 1.74
    for i,u in enumerate(np.linspace(edge-w*.5,w*.5-edge,n)):
        u=float(u)
        for k in range(5):
            lo=10.692+3.484*k
            ac=(i+2*k+int(frame.x))%7 in ((0,2,4,6) if south else (0,4))
            sash(frame,u,lo,lo+2.04,i,k,ac)
        for k,(a,b) in enumerate(((28.03,30.36),(31.34,33.13),(35.743,38.03)),5):
            sash(frame,u,a,b,i,k,ac=k!=6 and (2*i+k)%5 in (0,1),width=1.75 if k!=7 else 1.40)
        frame.panel('Band',u,-.188,30.864,1.765,.791)
        for j in (-1,0,1):
            frame.panel(STONE,u,-.208,30.866+j*.295,1.636,.035)
        for j in (-1,1):
            frame.b('BrickClaret',u+j*1.005,-.228,30.461,.19,.157,5.96)
            frame.b(SHADE,u+j*1.005,-.267,33.136,.289,.199,.108)
        if not (court and -67.57<frame.p(u,0,0)[0]<-51.11):
            sash(frame,u,7.142,9.399,i,0,ac=i%4==1,width=1.277)
        if street:
            for j in range(3):
                if link and u>w*.5-9:continue
                sash(frame,u,-3.18+j*3.45,-1.022+j*3.45,i,-2+j,width=1.29)
    for z,h,d,m in ((6.77,.22,.38,SHADE),(10.01,.19,.395,LIGHT),(27.53,.398,.475,STONE),
                    (27.25,.112,.573,SHADE),(34.897,.278,.389,STONE),(38.388,.21,.59,'Band'),
                    (38.65,.29,.79,SHADE),(38.871,.125,.961,STONE),(39.045,.271,.932,'Verdigris3')):
        frame.b(m,0,-d*.5,z,w+.19,d,h)
    if not court:
        for side in [-1,1]:
            x=side*(w*.5-.544)
            for j in range(34):
                frame.b(STONE if j%6 else 'Band',x,-.234,6.47+(j+.5)*.61,1.114,.225,.597)
            for lo,hi in ((27.745,34.794),(35.023,38.274)):
                frame.b(STONE,x,-.229,(lo+hi)*.5,1.147,.224,hi-lo)
                frame.panel(SHADE,x,-.348,(lo+hi)*.5,.747,hi-lo-.467)
                frame.panel(STONE,x,-.354,(lo+hi)*.5,.679,hi-lo-.567)
    # Raised copper crest along the cornice.
    for i in range(round(w/.48)):
        x=(i+.5)*w/round(w/.48)-w/2
        frame.b('Verdigris4',x,-.728,39.242,.311,.169,.202)
        if i%13==6:frame.b('Copper',x,-.758,39.279,.468,.217,.402)

def pupin_entry():
    # The projecting vestibule and the lower visor are separate roofs.
    # The darker brown frames remain visible past the end of the visor.
    f=Frame(PX,277.58,0)
    for i,(a,b) in enumerate(zip(PE[3:10],PE[4:11])):
        fac,w=segment(a,b)
        if w<1.:continue
        count=max(1,round(w/1.93))
        step=w/count
        lo,hi=6.71,9.57
        fac.panel(DARK,0,-.186,8.1,w,3.14)
        for j in range(count):
            u=(j+.5)*step-w*.5
            fac.panel('Glass0' if j%2 else 'Glass3',u,-.196,8.14,step-.06,hi-lo)
            fac.b(BRONZE,u-.5*step,-.258,8.14,.061,.151,2.977)
        for z,h,m in ((6.58,.207,SHADE),(7.65,.095,BRONZE),(8.935,.08,BRONZE),(9.779,.549,ASH)):
            fac.b(m,0,-.236,z,w+.158,.201,h)
    poly(ROOF,PE[3:11],10.02,.046,True)
    doors(f,0,6.44,3.495,2.146,4,BRONZE)
    f.b(BRONZE,0,-.83,8.835,4.103,1.572,.166)
    f.b(ASH,0,-1.65,8.792,4.118,.108,.286)
    _text(f,'PUPIN PHYSICS LABORATORIES',0,-1.713,8.79,3.745,.157,DARK,6)
    for j in range(11):
        f.panel(PEARL,(j-5)*.321,-.38,8.708,.287,.032)
    for u in (-2.21,2.21):
        f.b(FE,u,-.668,6.916,.082,.138,1.066)
        f.b(AL,u,-.688,7.332,.124,.223,.225)
        f.panel(BLUE,u,-.805,7.33,.082,.116)
    f.panel('BrickClaret',-1.331,-.361,7.917,.399,.305)
    for k in range(3):f.panel(PEARL,-1.331,-.365,7.862+k*.054,.243-.043*(k%2),.016)

def dome(x,y,base,spring,r,h,small=False):
    """Rutherfurd Observatory. Segmented patina, metal apron and raised shutter."""
    f=Frame(x,y,0,-.21 if not small else .35)
    skin='Ivory' if small else 'Verdigris2'
    f.cylinder(BR if not small else GR,0,0,base,r*.918,r*.918,spring-base,40,True)
    f.cylinder(AL if small else FE,0,0,spring-.462,r*1.019,r*1.019,.519,48,True)
    for j in range(10):
        def p(t,v):
            radius=r*cos(t*pi/20)
            return radius*cos(v*tau/40),radius*sin(v*tau/40),spring+h*sin(t*pi/20)
        for k in range(40):
            m=skin if small or k%4 else 'Verdigris3'
            if j<9:f.q(m,p(j,k),p(j,k+1),p(j+1,k+1),p(j+1,k),True)
            else:f.t(m,p(j,k),p(j,k+1),p(10,k),True)
            if k%2==0:f.r(ASH if small else 'CopperDark',p(j,k),p(j+1,k),.018,4)
    for j in range(-10,10):
        def shutter(j,u):
            a=j*pi/20
            return u*r*.232,(r+.08)*sin(a),spring+(h+.102)*cos(a)
        f.q(LIGHT if small else 'Verdigris4',shutter(j,-1),shutter(j,1),shutter(j+1,1),shutter(j+1,-1))
        for s in (-1,1):f.r(GR if small else FE,shutter(j,s),shutter(j+1,s),.069,6)

def pupin_roof():
    rng=Random(1273173)
    poly(ROOF,PN,38.93,.18,True)
    for x in (-83.54,-41.83):
        _hip(Frame(x,291.37,39.131,pi/2),10.139,7.11,3.72,2,rng,flat=.82)
    _hip(Frame(-62.72,292.92,39.142),20.949,8.608,3.72,2,rng,flat=1.62)
    # South-facing attic lights and the five windows beneath the dome.
    for x in [-83.5,-74.3,-50.87,-41.9]:
        f=Frame(x,282.49 if (x<-80 or x>-45) else 285.75,39.13)
        f.b('CopperDark',0,1.77,.713,2.215,3.53,1.43)
        f.b('Verdigris3',0,1.73,1.492,2.437,3.712,.14)
        for a in (-.484,.484):f.panel('Glass3',a,-.017,.81,.796,1.042)
    box(BR,-62.322,291.872,40.936,16.284,14.86,3.744,collision=True)
    f=Frame(-62.322,284.441,0)
    for j in range(-2,3):
        x=j*3.092
        f.panel('Ink',x,-.046,40.611,1.253,2.052)
        f.panel(TINT[(j+2)%5],x,-.064,40.613,1.124,1.909)
        f.b(FE,x,-.105,40.612,1.184,.11,.069)
        if j%2:f.b(ASH,x,-.264,41.228,.81,.475,.492)
    for z,h,w,m in [(42.18,.16,.7,'Verdigris4'),(42.36,.27,.603,'Verdigris2'),(42.95,.862,.279,BR),(43.42,.089,.305,'Band')]:
        f.b(m,0,-.061,z,16.52,w,h)
    box(ROOF,-62.32,291.88,42.8,16.3,14.87,.085)
    for x,y,w,d,z in [(-68.49,288.37,3.68,5.56,45.24),(-67.92,292.69,1.595,4.73,44.67),
                      (-55.533,295.078,2.41,7.239,46.152),(-69.95,294.901,1.435,4.72,43.84)]:
        box(BR,x,y,(z+42.664)*.5,w,d,z-42.664,collision=True)
        box('Verdigris3',x,y,z+.048,w+.237,d+.267,.147)
        for u in (-.298,.298):
            box(GR,x+u,y-d/2,43.94,.589,.093,.96)
            box('Glass1',x+u,y-d/2-.058,43.94,.483,.034,.84)
    dome(-62.322,288.993,42.73,46.505,3.965,3.928)
    dome(-56.54,287.026,42.72,44.377,1.678,1.503,True)

def pupin():
    group(PUP+' • Facade')
    shell(PE,-12.94,10.09,BR)
    shell(PN,10.09,39.08,BR)
    for i,(a,b) in enumerate(zip(PN,PN[1:]+[PN[0]])):
        f,w=segment(a,b)
        if w<4.:
            for k in range(34):f.b(STONE,0,-.227,6.49+(k+.5)*.61,w+.034,.214,.59)
            for z in (10.01,27.5,34.899,38.894):f.b(STONE,0,-.175,z,w+.246,.604,.273)
            continue
        n=(4,0,9,0,4,6,17,6)[i]
        college_bays(f,w,n,i in (0,2,4),i==2,i in (5,6,7),i in (5,7))
    pupin_entry()
    group(PUP+' • Roof')
    pupin_roof()


# East elevation from campus, west elevation from Broadway, outside-in order.
# Each char is a full truss bay. H = lab ribbon, X / Y = opposed fin patterns.
EAST=('HHHHHXYGG','GGGGGHHGG','GGGGGHXHH','GGGGGHHYH','GGGGGHHHH',
      'GGGGGYHXH','GGGGGXYHH','GGGGGYXHY','XYXYXYXYX')
WEST=('GGHXHHHHH','GGHXHHHHH','XHHYHHHXH','HHHYHXHHX','HXXHYHHHH',
      'HHHHXHHHH','HHHHXHYHX','XHHXYHHXH','XXYXYXYXX')
NORTH=('GGG','GGG','HHY','XHH','HHY','XHH','XXY','HHX','YXY')
SOUTH=('XYX','YHG','HXG','HXG','XHG','YHG','HXG','HXG','YXY')
SILL=12.635
CAP=64.907
RISE=(CAP-SILL)/9.
GLASS=('Glass1','Glass2',BLUE,'Glass4','Glass2','Glass1')

def louvre(f,x,z,w,h,invert,shade):
    # Closely spaced flat aluminum blades meet the exposed diagonal brace.
    # Keep both triangles in their cell even on the narrower end elevations.
    f.panel(shade,x,-.181,z,w,h)
    r=1 if invert else -1
    def v(u,t):return x+u*w,z+t*h*r
    for k in range(-23,24):
        q=k/24
        a=max(-.5,q-.5);b=min(.5,q+.5)
        A=v(a,a-q);B=v(b,b-q)
        f.stroke(AL if k%4 else GR,*A,*B,-.305,.095)
    f.stroke(AL,*v(-.5,.5),*v(.5,-.5),-.373,.288)

def ribbon(f,x,z,w,h,rng):
    t=z-h*.121
    pane(f,x,t,w-.19,1.42,GLASS[rng.randrange(6)])
    for j in (-1,0,1):
        f.panel(GR,x+j*w*.25,-.209,t,.057,1.51)
    for lo,hi in ((z-h*.5,t-.784),(t+.779,z+h*.5)):
        f.panel(FE,x,-.209,(lo+hi)/2,w,hi-lo)
        n=max(2,round((hi-lo)/.204))
        for j in range(n):
            a=lo+(j+.5)*(hi-lo)/n
            f.panel(GR,x,-.251,a,w,(hi-lo)*.507/n)
            f.q(AL,(x-w/2,-.203,a+.059),(x+w/2,-.203,a+.059),
                (x+w/2,-.345,a-.006),(x-w/2,-.345,a-.006))
        f.b(AL,x,-.329,lo,w,.28,.123)

def grid(f,x,bottom,w,h,n,m,depth,seed):
    rng=Random(seed)
    dx=w/n;dh=h/m
    for j in range(m):
        for i in range(n):
            u=x+(i+.5)*dx-w*.5
            t=bottom+(j+.5)*dh
            g=GLASS[rng.randrange(6)]
            if abs(depth-.185)<.001:
                pane(f,u,t,dx-.123,dh-.125,g)
            else:f.panel(g,u,-depth,t,dx,dh)
        f.b(FE,x,-depth-.049,bottom+j*dh,w+.068,.131,.088)
        f.panel(AL,x,-depth-.121,bottom+j*dh+.021,w,.043)
    for j in range(n+1):
        f.b(AL,x+j*dx-w*.5,-depth-.077,bottom+h/2,.064,.172,h+.053)

def crystal(f):
    # Projecting 5 × 7 bay box. The façade module subdivides every truss
    # panel into four lights by two. Braces are visible through the blue tint.
    rng=Random(1114434)
    length=D*5+.665
    glass=f.wall(0,-.734,0)
    a=SILL+RISE;dy=RISE/2;dx=length/20
    L=-D*4.5-.665
    for j in range(14):
        for i in range(20):
            x=L+(i+.5)*dx;z=a+(j+.5)*dy
            tone=('Lerner_Glazing','Glass1','Glass2',BLUE,'Glass2')[rng.randrange(5)]
            # Opaque spandrels cover the first 56 cm of each module.
            pane(glass,x,z+.254,dx-.123,dy-.634,tone)
            f.panel('NC Glass band',x,-.939,z-dy*.5+.284,dx-.011,.554)
            if rng.random()<.246:
                f.panel('NC Glass shade',x,-.948,z+.894,dx-.016,.938)
            # Fine, unevenly dropped blind rails.
            if rng.random()<.124:
                f.panel(AL,x,-.957,z+.465,dx-.083,.021)
    for j in range(7):
        for i in (0,1,3,4):
            if j>2 and (i+j)%3:continue
            u=L+i*dx*4;z=a+j*RISE
            s=1 if i>1 else -1
            f.stroke('NC Glass shade',u,z+RISE*(s<0),u+dx*4,z+RISE*(s>0),-.963,.178)
    for i in range(21):
        u=L+i*dx
        f.b('Lerner_Steel',u,-1.039,a+dy*7,.117,.238,dy*14)
        f.b(AL,u,-1.172,a+dy*7,.074,.045,dy*14)
        if i%4==0:
            f.b('NC Glass shade',u+.108,-1.244,a+dy*7,.048,.546,dy*14)
    for j in range(15):
        f.b('Lerner_Steel',L+length*.5,-.979,a+dy*j,length,.19,.113)
        f.panel(AL,L+length*.5,-1.081,a+dy*j,length,.048)
    for j in (0,14):
        f.b(AL,L+length*.5,-.31,a+j*dy,length+.19,1.655,.222)
    # End returns of the glass projection.
    for u,s in ((L,-1),(L+length,1)):
        g=f.wall(u,-.397,0,s*pi/2)
        grid(g,0,a,1.122,dy*14,1,14,.007,132+s)

def tower_face(f,pattern,i):
    pitch=D if i<2 else W
    n=len(pattern[0])
    rng=Random(631+i)
    for level,row in enumerate(pattern):
        z=CAP-(level+.5)*RISE
        for k,mode in enumerate(row):
            x=(k+.5-n*.5)*pitch
            if mode in 'XY':
                louvre(f,x,z,pitch-.202,RISE-.221,mode=='X',FE if (k+level)%2 else GR)
            elif mode=='H':
                # The bridges interrupt the strips on two faces. Stop their
                # daylight openings at the wall returns.
                if i==0 and level>=5 and k==8:continue
                if i==0 and level>=5 and k==7:
                    ribbon(f,x-1.3,z,pitch-2.819,RISE-.195,rng)
                elif i==3 and level==5 and k==1:
                    ribbon(f,x-1.942,z,2.56,RISE-.195,rng)
                else:ribbon(f,x,z,pitch-.219,RISE-.195,rng)
            elif i or k>=5:
                grid(f,x,z-RISE*.5,pitch-.201,RISE,3,4,.201,1065+level*5+k)
    # Portal girders and vertical pale aluminum chords.
    for j in range(n+1):
        f.b(AL,(j-n/2)*pitch,-.259,(CAP+SILL)*.5,.264,.408,CAP-SILL+.113)
    for j in range(10):f.b(AL,0,-.221,SILL+j*RISE,n*pitch+.08,.389,.256 if j not in (0,9) else .46)
    if not i:crystal(f)

def campus_edge():
    f=Frame(X1,(Y1+Y0)/2,0,pi*.5)
    # Sloping granite lines on the leftmost solid panel.
    x=-4*D
    f.b(ASH,x,-.206,9.51,D,.131,6.053)
    for j in range(-6,7):
        q=j/7;u=max(-.5,q-.5);v=min(.5,q+.5)
        f.stroke(SHADE,x+u*D,9.51+(u-q)*5.95,x+v*D,9.51+(v-q)*5.95,-.286,.049)
    f.panel(FE,x,-.298,7.678,1.982,2.432)
    for i in range(2):f.panel(AL,x+(i-.5)*.975,-.313,7.698,.929,2.355)
    f.b('Band',0,-.12,6.416,Y1-Y0,.357,.344)
    # Transoms line up above both entries. Avoid placing full-height
    # windowpanes behind closed door leaves.
    x=DOOR-f.y
    h=5.822/3
    grid(f,-D*.5,6.566+2*h,6*D,h,21,1,.185,1152)
    for k,(left,right,n) in enumerate(((-3.5*D,x-2.46,8),(x+2.46,x+7.64,3),
                                        (x+10.3,2.5*D,5))):
        grid(f,(left+right)*.5,6.566,right-left,h*2,n,2,.185,1352+k)
    for center,width,n in ((x,4.92,2),(x+8.97,2.66,1)):
        grid(f,center,9.426,width,6.566+2*h-9.426,n,1,.185,1580)
    f.b(AL,-D*.5,-.331,12.245,6*D,.455,.384)
    for i in (-3,-1,0,2):
        f.b(AL,(i-.5)*D,-.289,9.521,.19,.302,5.875)
    doors(f,x,6.58,4.215,2.664,4,AL)
    doors(f,x+8.97,6.58,2.164,2.664,2,AL)
    f.b(AL,x,-.392,9.345,4.66,.415,.122)
    for u in (-2.378,2.378):f.b(AL,x+u,-.28,7.959,.189,.302,2.786)
    for i in (3,4):
        louvre(f,i*D,9.509,D-.173,5.817,i==4,GR)
    # The two connector corridors over the Chandler gap at different heights.
    for j,z in enumerate((20.082,30.261)):
        x=-104.358
        box(FE,x,238.377,z+1.667,6.817,5.217,3.419,collision=True)
        for side in (-1,1):
            g=Frame(x+side*3.41,238.377,0,side*pi/2)
            grid(g,0,z+.178,5.147,3.051,3,1,.033,37+j)
            for h in (.147,3.28):g.b(AL,0,-.033,z+h,5.247,.193,.249)
            g.stroke(GR,-2.49,z+.2,2.49,z+3.265,-.161,.123)
    # Enclosed volume connecting the north end to Pupin to the east.
    x0=(-90.38+X1)/2
    box(FE,x0,295.69,14.407,-90.38-X1,7.604,39.618,collision=True)
    for sign,y in ((1,291.878),(-1,299.502)):
        g=Frame(x0,y,0,0 if sign==1 else pi)
        grid(g,0,-3.804,-90.38-X1,38.064,5,13,.023,277+sign)
        for j in range(14):g.b(AL,0,-.107,-3.804+j*38.064/13,-90.38-X1,.164,.103)

def street_edge():
    # West face toward Broadway and the tall double-height corner cafe
    # opening onto the 120th Street entrance.
    north=Frame((X0+X1)*.5,Y1,0,pi)
    west=Frame(X0,(Y0+Y1)*.5,0,-pi*.5)
    for f,n in ((west,9),(north,3)):
        span=D*n
        f.b('Granite',0,-.176,3.825,span,.069,17.116)
        for j in range(20):
            f.panel('Shade',0,-.217,-4.091+j*.854,span,.024)
    grid(north,0,-.255,W*3,12.54,9,6,.266,445)
    north.b(AL,0,-.267,-.769,W*3+.48,.774,1.05)
    doors(north,4.436,-4.28,5.02,2.944,4,BRONZE)
    grid(west,-4*D,-.255,D,12.54,3,6,.266,149)
    west.b(AL,-4*D,-.267,-.769,D+.15,.774,1.05)
    grid(west,1.006*D,6.439,D*5,5.975,15,4,.232,350)
    for x in (-2.446*D,4*D):
        west.panel(DARK,x,-.259,9.54,1.02,1.19)
        west.panel('Glass0',x,-.274,9.54,.897,1.079)
    g=Frame((X0+X1)*.5,Y0,0)
    for i in range(3):louvre(g,(i-1)*W,9.38,W-.174,6.15,i==1,GR)

def plant_room():
    poly(ROOF,NW,64.735,.19,True)
    # Set-back aluminum acoustic screen encloses a partially open equipment well.
    for x,y,w,d in [(-114.279,270.746,.951,54.835),(-100.36,270.746,.96,54.835),
                     (-107.32,244.02,13.265,1.23),(-107.32,297.596,13.29,1.03)]:
        box(GR,x,y,66.809,w,d,3.786,collision=True)
        for n in range(14):
            box(FE,x,y,65.06+n*.271,w+.132,d+.133,.062)
        box(AL,x,y,68.727,w+.157,d+.168,.112)
        for i in range(round(max(w,d)/2.8)):
            q=(i+.5)/round(max(w,d)/2.8)-.5
            box(AL,x+q*w*(w>d),y+q*d*(w<d),66.803,w+.19 if w<d else .066,d+.19 if w>d else .066,3.87)
    for x,y,w,d,h in [(-107.36,283.366,13.08,8.267,68.804),(-110.45,249.814,3.77,10.38,68.712),
                         (-107.65,292.28,12.53,8.95,66.907),(-107.315,266.99,10.15,15.76,66.816),
                         (-103.07,253.56,2.271,12.28,66.592),(-106.34,253.58,3.912,2.796,68.927)]:
        box(GR,x,y,(64.821+h)*.5,w,d,h-64.821,collision=True)
        box(ROOF,x,y,h,w+.094,d+.093,.083)
        for i in range(1,round(w/1.61)):
            box(FE,x-w/2+w*i/round(w/1.61),y,h+.051,.052,d,.065)
    for y,z in ((260,66.86),(265,66.86),(270,66.86),(281,68.852),(285,68.852),(290.7,66.95),(294.18,66.95)):
        for x in (-110.92,-107.226,-103.52):
            f=Frame(x,y,z)
            if y>293:
                f.cylinder(AL,0,0,-.037,.563,.723,2.83)
                f.cylinder(DK,0,0,2.81,.685,.682,.035)
                continue
            f.cylinder(FE,0,0,0,1.123,1.093,.145)
            f.cylinder(DK,0,0,.144,1.017,1.019,.026)
            for i in range(8):
                a=f.wall(0,0,.174,i*pi/4)
                a.q(GR,(.16,0,0),(.962,-.132,.005),(.91,.13,.083),(.161,.056,.071))

def northwest():
    group(NWC+' • Facade')
    f=Frame(X1,(Y0+Y1)*.5,0,pi*.5)
    # Recessed wall and projected lab gallery share a two-sided reveal
    # convention. Cut the back wall away so the box can be seen into.
    for i in (0,2,3):
        g,w=segment(NW[i],NW[(i+1)%4])
        g.b(FE,0,0,(CAP-5.466)*.5,w+.017,.32,CAP+5.466,True)
    a=SILL+RISE;b=CAP-RISE
    f.b(FE,0,0,(a-5.466)/2,9*D,.32,a+5.466,True)
    f.b(FE,0,0,(b+CAP)/2,9*D,.32,CAP-b,True)
    f.b(FE,D*2.5,0,(a+b)/2,4*D,.32,b-a,True)
    f.b(FE,-2*D-.3325,-.734,(a+b)/2,D*5+.665,.32,b-a,True)
    for i,(g,pat) in enumerate([(f,EAST),(Frame(X0,f.y,0,-pi*.5),WEST),
                             (Frame((X0+X1)*.5,Y1,0,pi),NORTH),(Frame((X0+X1)*.5,Y0,0),SOUTH)]):
        tower_face(g,pat,i)
    campus_edge()
    street_edge()
    group(NWC+' • Roof')
    plant_room()


def refine(scene):
    """Install the two measured envelopes; retain all level labels and simulations."""
    buildings={b['name']:b for b in scene['buildings'] if b['name'] in (NWC,PUP)}
    assert set(buildings)=={NWC,PUP}
    scene['materials'].update({'NC Glass shade':[146,183,189],'NC Glass band':[67,113,135]})
    # Slabs follow the corrected envelope. Existing internal studies stay
    # behind the cladding, including basement tiers below the campus walk.
    old=[]
    for m in scene['meshes']:
        n,_,part=m['name'].partition(' • ')
        if n not in buildings:
            old.append(m)
            continue
        if not part.startswith('Level ') or m['material'] in ('Floor','Terrazzo'):continue
        v=np.asarray(m['vertices']).reshape(-1,3)
        x,y,z=v.T
        if n==NWC:
            # The previous Chandler bridge envelope stretched to grade.
            y[:]=Y0+.32+(y-235.825)*.91
        else:
            # Mask displaced end partitions below the copper eaves.
            np.minimum(y,301.13,out=y)
        m['vertices']=np.round(v,3).ravel().tolist()
        old.append(m)
    with _capture() as out:
        for name,b in buildings.items():
            # Keep the fixed comparison footprint used by V6–V15 separately.
            b['comparison_polygon']=b['polygon']
            b['polygon']=PE if name==PUP else NE
            b['door']=[PX,277.58,6.44] if name==PUP else [X1,DOOR,6.58]
            b['level_polygons']=[]
            for j,(level,z) in enumerate(zip(b['levels'],b['z'])):
                group(name+' • Level '+level)
                if name==PUP:shp=PE if j<6 else PN
                else:
                    shp=NE if j<9 else NW
                    if 5<=j<=13:shp=NE_BOX if j<9 else NW_BOX
                b['level_polygons'].append(shp)
                poly('Terrazzo' if level==b['entry'] else 'Floor',shp,z-.19,.19,True)
        pupin()
        northwest()
    # Remove zero-area slivers from the lettering after 1 mm rounding.
    for (layer,material,solid),m in out.items():
        if material!=DARK:continue
        v=np.reshape(m['vertices'],(-1,3));ix=np.reshape(m['indices'],(-1,3))
        a,b,c=v[ix].transpose(1,0,2)
        ok=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-10
        m['indices']=ix[ok].ravel().tolist()
    scene['meshes']=old+list(out.values())
    return scene
