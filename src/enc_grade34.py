"""West 113th Street. Recess only the terrain nodes immediately beneath
the broad approach to the north transept. Coordinates in campus metres.
See output/enclave34/README.md for fitting and sampling caveats.
"""
import numpy as np

# The walkway follows the falling street all the way to the stair.
def apron(x):
    return -2.064 - .0435 * (x-268.0)


def grade(x,y,z):
    """Return a new metre grid. The edit is idempotent and lowering only."""
    x,y,z=np.broadcast_arrays(x,y,z)
    # The 2m grid interpolates across the convex break between paving and
    # first tread. Leave extra clearance under that break. Mesh takes over
    # from the DEM before the cut and hands back on the upper landing.
    ahead=np.maximum(apron(x),.195-.344*(y+273))
    recess=np.interp(y,[-274,-272,-270,-268,-266,-264,-262],
                         [.025,.147,.150,.248,.306,.123,0.])
    cap=np.minimum(ahead,.236)-recess
    # Clamp side nodes within the building footprints at a shallower depth.
    # The one-cell interpolation that follows softens the outside edges.
    cap=np.where((x<=256)|(x>=280),cap+.105,cap)
    cap=np.where((x<258.1)&(y>=-264),z,cap)
    zone=(x>=256)&(x<=280)&(y>=-274)&(y<=-264)
    return np.where(zone,np.minimum(cap,z),z)
