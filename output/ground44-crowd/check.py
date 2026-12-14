"""Offline read-only UE scene and collision sample for crowd44. Vectors in cm."""
import json
import mmap
from pathlib import Path

import numpy as np

OUTPUT = Path(__file__).resolve().parent.parent
DISTRICT = OUTPUT / 'ue-cathedral36'
SYNC = OUTPUT / 'ue-dusk39' / 'close' / 'sync.json'

with (DISTRICT / 'district.dat').open('rb') as f:
    assert f.read(4) == b'MSD2'
    nx, ny, *_ = np.fromfile(f, '<u4', count=4)
    ew = np.fromfile(f, '<i2', count=nx) * 100.
    ns = np.fromfile(f, '<i2', count=ny) * 100.
    elev = np.fromfile(f, '<i2', count=nx * ny).reshape(ny, nx).astype(float)


def district_height(x, y):
    def at(axis, n):
        i = np.clip(np.searchsorted(axis, n) - 1, 0, len(axis) - 2)
        return i, (n - axis[i]) / (axis[i+1] - axis[i])

    i, u = at(ew, y)
    j, v = at(ns, x)
    return np.where(u + v <= 1,
                    elev[j, i]*(1-u-v) + elev[j, i+1]*u + elev[j+1, i]*v,
                    elev[j+1, i+1]*(u+v-1) + elev[j, i+1]*(1-v) + elev[j+1, i]*(1-u))


def route(k):
    a = np.array(((-65, -10900), (-345, -11100), (-1500, -8700),
                  (-9600, 640), (-9600, -640), (-9600, 4800), (-9600, -4800))[k % 7], float)
    b = np.array(((-65, 10900), (-345, 11100), (-1500, 8700),
                  (-1750, 640), (-1750, -640), (-1750, 4800), (-1750, -4800))[k % 7], float)
    dx, dy = b - a
    lane = np.array([dy, -dx]) / np.hypot(dx, dy) * (42 if k < 7 else -42)
    return a + lane, b + lane


def lens(pt):
    # V43 face-native.log: 1792x1120, UE vertical FOV preserved at 16:9 reference.
    pos = np.array([2897.031, -586.363, 440.484])
    y, p = np.radians([-172., -1.])
    c, s = np.cos(y), np.sin(y)
    f = np.array([c*np.cos(p), s*np.cos(p), np.sin(p)])
    r = np.array([-s, c, 0.])
    u = np.cross(f, r)
    focal = (560*16/9) / np.tan(np.radians(24.5))
    return np.rint(np.array([896., 560.]) + focal/((pt-pos) @ f) *
                   np.array([(pt-pos) @ r, -(pt-pos) @ u])).astype(int).tolist()


def scene(path):
    # Stream the project's compact exporter layout without creating a 421 MB copy.
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
        start = mm.find(b'"meshes":[')
        assert start >= 0
        i = start + len(b'"meshes":[')
        while True:
            end = mm.find(b'},{"name":', i)
            stop = end if end >= 0 else len(mm)-3
            head = mm[i:i+240]
            assert head.startswith(b'{"name":')
            field = b'"Campus slate"' in head or (b'Front lawns"' in head and b'"Grass' in head)
            if b'"collision":true' in head or b'"District glazing"' in head or field:
                m = json.loads(mm[i:stop+1])
                if m['collision'] or (m['material']=='District glazing' and not m['name'].endswith('Entry glass')):
                    yield m
                elif (m['material']=='Campus slate' and m['name']=='Ground • Terraces') or (
                    m['material'] in ('Grass', 'Grass3') and m['name']=='Garden • Front lawns'):
                    # V47 promotes only the walking faces. Test in the original
                    # east/north axes, independent of UE's handedness swap.
                    verts = np.asarray(m['vertices']).reshape(-1,3)
                    faces = np.asarray(m['indices']).reshape(-1,3)
                    a,b,c = verts[faces].transpose(1,0,2)
                    norm = np.cross(b-a,c-a)
                    east,north,_ = ((a+b+c)/3.).T
                    mask = (north < -22.) & (norm[:,2] > .9*np.linalg.norm(norm,axis=1))
                    if m['material']=='Campus slate':
                        mask &= abs(east)<8.35
                    else:
                        mask &= (north>-103.) & (abs(east)<48.)
                    m['indices'] = faces[mask].ravel()
                    yield m
            if end < 0:
                break
            i = end+2


def solids():
    with SYNC.open('rb') as f:
        omit = set(json.loads(f.read(4096).split(b',"materials":')[0] + b'}')['omit'])
    for path in (DISTRICT / 'scene.json', SYNC):
        for m in scene(path):
            if path != SYNC and m['name'] in omit:
                continue
            v = np.array(m['vertices']).reshape(-1, 3)[:, [1, 0, 2]] * 100.
            high, low = [1000, 11300, 300], [-9650, -11300, -160]
            if len(v) and (v.min(axis=0) < high).all() and (v.max(axis=0) > low).all():
                tri = v[np.array(m['indices']).reshape(-1, 3)]
                good = np.all(tri.min(axis=1)<high, axis=1) & np.all(tri.max(axis=1)>low, axis=1)
                if np.any(good):
                    yield m['name'], m['material'], tri[good]


def local_rays(tri, a, b):
    """Select collidable triangles near one walker. Return a vectorized vertical line trace."""
    lo = tri.min(axis=1)
    hi = tri.max(axis=1)
    mask = np.all(hi[:, :2] >= a-62., axis=1) & np.all(lo[:, :2] <= b+62., axis=1)
    t = tri[mask]
    o, v, w = t.transpose(1, 0, 2)
    v, w = v-o, w-o
    n = np.cross(v, w)
    up = np.abs(n[:, 2]) > 1.e-7
    t, o, v, w, n = [z[up] for z in (t, o, v, w, n)]
    along = int(a[0] == b[0])
    lo, hi = np.min(t, axis=1)[:, along], np.max(t, axis=1)[:, along]
    nz = np.abs(n[:, 2]) / np.linalg.norm(n, axis=1)

    def trace(x, y, top, bottom):
        p = (x, y)[along]
        order = np.argsort(p)
        p = p[order]
        hits = np.full(len(x), -np.inf)
        walk = hits.copy()
        for j, (i, k) in enumerate(zip(np.searchsorted(p, lo-1.e-5),
                                       np.searchsorted(p, hi+1.e-5))):
            if i == k:
                continue
            ids = order[i:k]
            dx, dy = x[ids] - o[j, 0], y[ids] - o[j, 1]
            u = (dx*w[j, 1] - dy*w[j, 0]) / n[j, 2]
            q = (dy*v[j, 0] - dx*v[j, 1]) / n[j, 2]
            h = o[j, 2] + u*v[j, 2] + q*w[j, 2]
            keep = ((u >= -1.e-6) & (q >= -1.e-6) & (q+u <= 1.000001)
                    & (h <= top[ids]) & (h >= bottom[ids]))
            ids, h = ids[keep], h[keep]
            hits[ids] = np.maximum(hits[ids], h)
            if nz[j] >= .7:
                walk[ids] = np.maximum(walk[ids], h)
        return np.where(walk == hits, walk, -np.inf)
    return trace
