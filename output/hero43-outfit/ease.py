from verify import *
V=v.copy();x,y,z=p0.T
# Fit over Mateo's prominent upper quadriceps, posterior thigh and calf.
# Restrict the ease to each side of the anatomical centre line. The belt
# tucks behind the tee and is independent from the seat and trouser legs.
rear=smooth(1.,-5.,y)
front=smooth(.8,8.,y)
calf=smooth(16.,29.,z)*(1.-smooth(38.,49.,z))
thigh=smooth(42.,57.,z)*(1.-smooth(72.,84.,z))
seat=smooth(61.,73.,z)*(1.-smooth(79.,91.,z))
frontRise=smooth(78.,90.,z)
backRise=smooth(84.,95.,z)
side=smooth(9.,17.,abs(x))*np.sign(x)
V[:,1]+=front*(1.52*thigh-4.92*frontRise)+rear*(-2.34*calf-1.14*thigh-1.54*seat+1.04*backRise)
V[:,0]+=side*(.44*calf+.34*thigh+.86*seat-3.61*frontRise)
V[:,2]-=smooth(12.,5.,z)*.64
_,map=np.unique(np.round(p0,4),axis=0,return_inverse=True)
map=map.flatten()
a,b,c=V[:,:3][f].transpose(1,0,2)
fn=np.cross(c-a,b-a)
acc=np.zeros((n,3))
for k in f.T:np.add.at(acc,map[k],fn)
N=acc[map]
N=N/np.maximum(1e-9,np.linalg.norm(N,axis=1,keepdims=True))
V[:,3:6]=N
assert np.isfinite(V).all() and np.min(np.linalg.norm(N,axis=1))>.98
out=data[:108]+V.astype('<f4').tobytes()+data[108+64*n:]
assert len(out)==len(data)
(HERE/'Denim43-Fit.bin').write_bytes(out)
print('Seat and thigh fit')
dest=bind(HERE.parent/'hero43'/'denim-native.log')
p0[:]=V[:,:3];nor[:]=N
pos=fitted(dest)
measure(pos,'Revised Mateo')
for h in range(10,111,10):
 pts=pos[(abs(pos[:,2]-h)<3.)&(pos[:,0]>0)]
 if len(pts):print(h,pts.min(axis=0).round(1),pts.max(axis=0).round(1))
