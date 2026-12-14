"""Lower East Campus. World XY, elevations relative to NAVD88 40.50 m.
The Ancel and Revson decks have their own solids above this surface.
"""
import numpy as np
from pathlib import Path
from functools import lru_cache

D=Path('output/east')
def mix(a,b,q):return a+(b-a)*np.clip(q,0,1)
def line(x,*pairs):return np.interp(x,*zip(*pairs))
def avenue(y):
    # Street under Revson has no aerial ground returns. Continue grade
    # across the 55m gap, preserving a minimum of 4.7m below the girders.
    return line(y,(-30,1.55),(-14,2.02),(-2,2.29),(14,2.39),(31,2.43),(55,2.42),(76,2.20),(90,1.94),(120,.64),(150,-.74),(162,-1.28),(178,-1.98),(200,-2.97))
def west116(x):
    return line(x,(122,2.17),(130,2.32),(140,2.22),(151,2.29),(165,2.45),(189,2.67),(210,2.79),(220,2.86),(230,2.62),(250,1.83),(272,.92),(290,.25),(302,.08))
def west118(x):
    return line(x,(130,-1.28),(145,-1.23),(152,-1.13),(165,-.56),(188,.62),(203,1.44),(220,2.32),(225,2.44),(230,2.35),(255,.88),(279,-.44),(292,-1.05),(302,-1.16))
def drive(y):
    return line(y,(-27,-.29),(-10,-.04),(9,.24),(22,.4),(57,.25),(85,.07),(112,-.34),(154,-1.),(194,-1.75))
def surface(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float))
    # The two cross streets climb to the spine at the Wien entrance.
    south=west116(x)+line(y,(-20,-.04),(-9,-.07),(-3,0),(5,.03),(12,.09))
    north=west118(x)+line(y,(144,.55),(152,.24),(156,.095),(160,0),(166,0),(172,.07),(178,.01))
    mid=avenue(y)+line(x,(122,.05),(130,0),(136,0),(144,-.16),(148,-.12))
    mid=mix(mid,2.67+np.zeros_like(x),(x-151)/28)
    mid=mix(mid,np.maximum(2.67,west116(x)+.27),(x-197)/15)
    mid=mix(mid,drive(y)+.16,(x-221)/65)
    h=mix(south,mid,(y-10)/22)
    h=mix(h,north,(y-122)/30)
    h=mix(h,drive(y),(x-282)/10)
    h=mix(h,avenue(y)+.07*np.clip((131-x)/7,0,1),(144-x)/8)
    h=mix(h,mid,(x-136)/8*np.clip(np.minimum(y-13,151-y)/13,0,1)*np.clip((158-x)/14,0,1))
    # Under the plaza and through the open lightwell.
    h=mix(h,2.675,np.minimum.reduce([(x-169)/9,(211-x)/10,(y-80)/13,(134-y)/15]))
    h=mix(h,1.15+.049*(x-189.09)-.047*(y-147.2),
         np.minimum.reduce([(x-151)/12,(223-x)/12,(y-131)/12,(157-y)/5]))
    # Separate lower courtyard profiles, ramp and rear yards behind Wien.
    garden=line(y,(9,2.89),(14,3.02),(22,3.02),(35,3.11),(42,3.165),(51,3.27),(56,3.315),(61,3.47),(69,3.78),(74,3.88),(79,3.895))
    garden+=line(x,(209,-.045),(219,0),(227,.045),(233,.09))*np.clip((72-y)/11,0,1)
    garden=mix(garden,line(y,(10,2.28),(15,3.04),(32,3.24),(51,3.30),(61,3.46),(69,3.75),(75,3.89),(79,3.89)),(x-224)/8)
    garden=mix(garden,line(x,(222,3.89),(228,3.88),(233,3.76),(241,3.63),(245,3.39),(247.25,3.13),(250,3.13),(258,3.1),(265,3.04),(267,2.16),(274,2.08),(280,2.11),(284,.55)),(y-64)/10)
    garden=mix(garden,2.04+.003*(y-15),np.clip((x-240)/10,0,1)*np.clip((75-y)/10,0,1))
    garden=mix(garden,drive(y)+.1,np.clip((x-249)/31,0,1)*np.clip((74-y)/8,0,1))
    h=mix(h,garden,np.minimum.reduce([(x-197)/12,(y-9)/6,(92-y)/9,(287-x)/5]))
    h=mix(h,.47+(24.61-y)*.004,np.minimum.reduce([(x-275)/6,(287-x)/4,(40-y)/8,(y-10)/9]))
    # Faculty ramp, running parallel to the upper walkway.
    h=mix(h,line(x,(246,3.34),(249,3.10),(264.5,2.33),(268,2.12),(279,2.12)),np.minimum.reduce([(x-243)/6,(y-67)/6,(76.5-y)/2.2,(285-x)/6]))
    h=mix(h,2.12,np.minimum.reduce([(x-265)/3,(y-69)/4,(82-y)/6,(282-x)/4]))
    # Public path between the Amsterdam sidewalk and Casa Italiana.
    h=mix(h,1.10-(y-107.02)*.044,np.minimum.reduce([(x-142)/5,(156-x)/6,(y-89)/10,(128-y)/9]))
    return h
def holdout(x,y):
    # Reserved lower-surface bins for the automatic interpolation only.
    return ((np.floor(x/2).astype(int)*17+np.floor(y/2).astype(int)*31)%7)==0
@lru_cache(None)
def model():
    if not (D/'las.npy').exists():
        import runpy
        runpy.run_path(str(D/'land.py'))
    p=np.load(D/'las.npy')
    X,Y=np.meshgrid(np.arange(114,323,2),np.arange(-34,209,2))
    Z=surface(X,Y)
    x,y,z=p[p[:,3]==2,:3].T
    # Fit local residuals away from roofs, steps and breaklines. Reject
    # park returns east of the curb and the discontinuity at Faculty House.
    mask=(x>123)&(x<302)&(y>-17)&(y<173)&~holdout(x,y)
    x,y,z=x[mask],y[mask],z[mask]
    dz=z-surface(x,y)
    keep=(abs(dz)<.34)&~((x>244)&(x<286)&(y>65)&(y<92))
    x=x[keep];y=y[keep];dz=dz[keep]
    a=np.zeros_like(Z);b=np.zeros_like(Z)
    for di in [-1,0,1]:
        for dj in [-1,0,1]:
            i=np.rint((x-114)/2).astype(int)+di
            j=np.rint((y+34)/2).astype(int)+dj
            w=np.exp(-((X[j,i]-x)**2+(Y[j,i]-y)**2)/2.8)
            np.add.at(a,(j,i),w*dz)
            np.add.at(b,(j,i),w)
    Z+=a/(b+1.55)
    for cx,cy,cz,r in [(189.09,147.2,1.15,3),(147.94,107.016,1.10,2.3),(226.75,73.59,3.92,2),
                       (247.25,81.32,3.13,2.7),(175.65,12.34,2.60,3),(232.61,42.23,3.26,3),
                       (270.2,73.88,2.12,3),(282.78,24.61,.47,3),(214.05,73.4,3.88,2.8)]:
        Z=mix(Z,cz,(r+2-np.hypot(X-cx,Y-cy))/2.5)
    # Courtyard pavers and their own collision plane sit at z=2.68.
    Z[(X>=180)&(X<=198)&(Y>=100)&(Y<=114)]=2.60
    return Z.round(2)
def ground(x,y):
    z=model()
    u,v=(x-114)*.5,(y+34)*.5
    i=int(u);j=int(v);u-=i;v-=j
    return float(z[j,i]*(1-u-v)+z[j,i+1]*u+z[j+1,i]*v if u+v<=1 else
                z[j+1,i+1]*(u+v-1)+z[j,i+1]*(1-v)+z[j+1,i]*(1-u))
def road_grid(z):
    from landform import XS,YS
    xx=np.flatnonzero((XS>=122)&(XS<=322));yy=np.flatnonzero((YS>=-34)&(YS<=208))
    x,y=np.meshgrid(XS[xx].astype(float),YS[yy].astype(float))
    old=z[np.ix_(yy,xx)]
    h=model()[:,4:].copy()
    # Retain the original contact with College Walk and the next street blocks.
    v=np.minimum.reduce([(x-121)/6,(319-x)/18,(y+34)/19,(197-y)/24])
    v=np.where((y>10)&(y<160)&(x<130),np.maximum(v,(x-120)/4),v)
    h=mix(old,h,v)
    # Match the existing adjacent foundation at both corner returns.
    h=mix(h,old,np.clip((150-x)/6,0,1)*np.clip((y-168)/5,0,1))
    z[np.ix_(yy,xx)]=h.round(2)
    return z
