"""Measure Low Steps contacts in a UE -Steps45 trace, in world centimetres.

Run once per 30 Hz traversal. The reference comes from the rendered stone,
independent of the character, capsule height, gait targets and collision ramp.
"""
import argparse
import json
import mmap
from pathlib import Path
import re

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
TRACK = re.compile(r"Step45 frame=(\d+) way=(-?1) ground=([01]) pos=(\S+) hip=(\S+) left=(\S+) right=(\S+)")
END = re.compile(r"Steps45 end frames=(\d+) complete=([01]) pauses=(\d+) x=([-+.\d]+)")
PART = re.compile(r'\{"name":"(Low • Granite flights|Ground • Low Plaza|Ground • Terraces)","material":"(Flight granite \d+|Pavers|Sand|Path)"'.encode())
STEPS = (10, 10, 23)
FLAT, MIN_HOLD, SLIP, AIR, DEPTH = .9, 5, 2., 1.5, 1.


def geometry(lane):
    """Read just the relevant parts of the exported compact meshes."""
    patch = OUT / "ue-dusk39/close/sync.json"
    with patch.open("rb") as f:
        omit = set(json.loads(f.read(8192).split(b',"materials":')[0] + b'}')["omit"])
    scene = OUT / "ue-cathedral36/scene.json"
    for path in (scene, patch):
        with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
            for match in PART.finditer(mm, mm.find(b'"meshes":[')):
                name = match[1].decode()
                if path == scene and name in omit:
                    continue
                end = mm.find(b'},{"name":', match.end())
                if end < 0:
                    end = mm.find(b'}', match.end())
                m = json.loads(mm[match.start():end+1])
                # Exporter XYZ (east, north, up) metres -> UE (north, east, up) cm.
                v = np.asarray(m["vertices"]).reshape(-1, 3)[:, [1, 0, 2]] * 100.
                t = v[np.asarray(m["indices"]).reshape(-1, 3)]
                keep = ((t.max(axis=1) >= [3680., lane-70., 220.]) &
                        (t.min(axis=1) <= [7150., lane+70., 925.])).all(axis=1)
                t = t[keep]
                n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
                yield name.startswith("Low"), t[np.abs(n[:, 2]) > 1e-7]


def projected(t, x, y):
    """Topmost render triangles at each XY for the plaza and brick approach."""
    z = np.full(len(x), -np.inf)
    for a, b, c in t:
        u, v = b-a, c-a
        area = u[0]*v[1] - u[1]*v[0]
        f = ((x-a[0])*v[1] - (y-a[1])*v[0])/area
        g = ((y-a[1])*u[0] - (x-a[0])*u[1])/area
        mask = (f >= -1e-8) & (g >= -1e-8) & (f+g <= 1.00000001)
        np.maximum(z, a[2] + u[2]*f + v[2]*g, where=mask, out=z)
    if not np.isfinite(z).all():
        raise ValueError("No visible approach surface under part of the shoe")
    return z


class Stone:
    def __init__(self, lane):
        parts = list(geometry(lane))
        t = np.concatenate([t for stone, t in parts if stone])
        self.ground = np.concatenate([t for stone, t in parts if not stone])
        # The step faces span the lane with constant Z along Y. Use the
        # bearing plane over recessed grout, which a rigid sole bridges.
        strip = t[(t[:, :, 1].min(1) <= lane+35.) & (t[:, :, 1].max(1) > lane-35.)]
        lo, hi = strip.min(1), strip.max(1)
        spans = np.unique(np.round(np.c_[lo[:, 0], hi[:, 0], lo[:, 2], hi[:, 2]], 5), axis=0)
        bevel = spans[(spans[:, 1]-spans[:, 0] < 1.) & (spans[:, 3]-spans[:, 2] > .8)]
        if len(bevel) != sum(STEPS):
            raise ValueError(f"Expected 43 granite nosings, found {len(bevel)} on Y={lane}")
        self.front, self.back, self.lip, self.top = bevel.T
        flat = spans[np.abs(spans[:, 3]-spans[:, 2]) < .001]
        self.end = np.array([flat[(abs(flat[:, 0]-x)<.01) & (abs(flat[:, 3]-z)<.01), 1].max()
                             for x, z in zip(self.back, self.top)])
        first = flat[np.isclose(flat[:, 1], self.front[0])]
        self.apron, self.base = first[0, 0], first[0, 3]
        self.link = flat[np.isclose(flat[:, 0], self.end[19]), 1].max()
        self.ranges = [(self.front[i], self.end[j]) for i, j in ((0,9), (10,19), (20,42))]
        if not np.all((self.end-self.front > 46.) & (self.end-self.front < 47.)):
            raise ValueError("Invalid tread depths")

    def measure(self, xyz, edges, pads):
        x, y, z = xyz.T
        a, b = x.min(), x.max()
        # Each shoe is shorter than a tread. A pose can overlap at most one
        # nosing. The vertical difference is linear within each stone patch.
        # Its minimum is at a shoe vertex OR where a triangle edge crosses
        # either X boundary of the chamfer, including the vertical lip.
        i = int(np.searchsorted(self.front, b, side="right")) - 1
        support = self.base if i < 0 else self.top[i]
        inside = i >= 0 and a >= self.back[i] and b <= self.end[i]
        gap = z - support
        cut = np.inf
        if i >= 0 and a < self.back[i]:
            x0, x1 = self.front[i], self.back[i]
            before = x < x0
            gap[before] = z[before] - (self.top[i-1] if i else self.base)
            bevel = (~before) & (x < x1)
            gap[bevel] += (self.top[i]-self.lip[i]) * (x1-x[bevel]) / (x1-x0)
            ex = x[edges]
            for front, top in ((x0, self.lip[i]), (x1, self.top[i])):
                if not a < front < b:
                    continue
                cross = (ex[:, 0] < front) != (ex[:, 1] < front)
                if cross.any():
                    j, k = edges[cross].T
                    cut = min(cut, (z[j]+(z[k]-z[j])*(front-x[j])/(x[k]-x[j])-top).min())
        if a < self.apron or (b >= self.link and a < self.front[20]):
            mask = (x < self.apron) | ((x >= self.link) & (x < self.front[20]))
            gap[mask] = z[mask] - projected(self.ground, x[mask], y[mask])
        # Both contact patches must bear on the same full tread. Tracking
        # the two patch centres also catches slipping from ankle rotation.
        centres = xyz[pads[0]].mean(0), xyz[pads[1]].mean(0)
        flat = inside and all(abs(c[2]-support) <= FLAT for c in centres)
        return min(cut, gap.min()), (i if flat else -1), np.array(centres)[:, :2], (a, b)


def shoes():
    path = HERE / "Campus/Content/Movement/HeroShoes.bin"
    raw = path.read_bytes()
    n, m = map(int, np.frombuffer(raw, "<u4", 2, 4))
    if raw[:4] != b"HS42" or len(raw) != 12+28*n+4*m:
        raise ValueError("Invalid HS42 mesh")
    v = np.ndarray((n, 3), "<f4", raw, 12, (28, 4)).astype(float)
    tri = np.frombuffer(raw, "<u4", m, 12+28*n).reshape(-1, 3)
    edges = np.stack([tri.ravel(), np.roll(tri, 1, axis=1).ravel()], axis=1)
    edges = np.unique(np.sort(edges, axis=1), axis=0).astype(np.intp)
    # TrackFit.inl defaults. The logged shoe transform carries only the rigid
    # pose. The renderer applies these factors to the source vertices once.
    v = v * [1.19, 1.19, 1.18] + [.24, 0., 0.]
    zero = abs(v[:, 2]) < 1e-5
    pads = [np.flatnonzero(zero & region) for region in (v[:, 0] < 2., v[:, 0] > 11.)]
    if min(map(len, pads)) < 3:
        raise ValueError("Missing heel or forefoot pads")
    return (v * [1., -1., 1.], v), edges, pads


def rotation(q):
    norm = np.linalg.norm(q)
    if abs(norm-1.) > .001:
        raise ValueError("Non-unit shoe quaternion")
    x, y, z, w = q/norm
    return np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)],
                     [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)],
                     [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])


def read_log(path):
    data = path.read_text(errors="replace")
    matches = TRACK.findall(data)
    if not matches or len(matches) != data.count("Step45 frame="):
        raise ValueError("Missing or malformed Step45 traces")
    series = []
    for k, values in enumerate(zip(*matches)):
        if k < 3:
            series.append(np.asarray(values, dtype=int))
            continue
        rows = np.asarray([line.split(",") for line in values], dtype=float)
        if rows.shape[1] != (3 if k < 5 else 7) or not np.isfinite(rows).all():
            raise ValueError("Invalid Step45 vector")
        series.append(rows)
    frame, way, ground, pos, hip, left, right = series
    if len(np.unique(way)) != 1 or (np.diff(frame) < 0).any():
        raise ValueError("Use one direction and one run per log")
    # UE can finalize more than once before the next world tick.
    keep = np.r_[np.diff(frame) > 0, True]
    return frame[keep], int(way[0]), ground[keep], pos[keep], np.stack([left[keep], right[keep]], 1), END.findall(data)


def assess(path, landings=False, stops=False):
    frames, way, ground, pos, poses, end = read_log(path)
    lane = float(np.median(pos[:, 1]))
    if not 210. <= abs(lane) <= 1193.:
        raise ValueError("Use a clear through lane outside the plinth and handrails")
    stone = Stone(lane)
    soles, edges, pads = shoes()
    n = len(frames)
    gap, step = np.empty((n, 2)), np.empty((n, 2), int)
    marker = np.empty((n, 2, 2, 2))
    extent = np.empty((n, 2, 2))
    for f in range(n):
        for s in range(2):
            p = poses[f, s]
            xyz = soles[s] @ rotation(p[3:]).T + p[:3]
            gap[f,s], step[f,s], marker[f,s], extent[f,s] = stone.measure(xyz, edges, pads)
    x = pos[:, 0]
    on = np.zeros(n, dtype=bool)
    held = np.zeros(sum(STEPS), dtype=int)
    slip = np.zeros(sum(STEPS))
    errors = []
    if (len(end) != 1 or end[0][1] != "1" or abs(int(end[0][0])-frames[-1]) > 1 or
            abs(float(end[0][3])-x[-1]) > 5. or (float(end[0][3])-(6980 if way>0 else 3860))*way < -.02):
        errors.append("need one completed Steps45 end marker at the far endpoint")
    if frames[0] > 1 or not np.all(np.diff(frames) == 1) or abs(x[0]-(3860 if way>0 else 6980)) > 5.:
        errors.append("missing samples or unexpected start position")
    # At the maximum free-run speed of 394 cm/s a 30 Hz update advances
    # 13.13 cm. Allow a little headroom for slope projection and rounding.
    if (np.abs(np.diff(x)) > 16.).any() or (np.diff(x)*way < -1.).any():
        errors.append("unexpected capsule jump or reversal")
    if (np.abs(pos[:, 1]-lane) > 8.).any():
        errors.append("unsupported lateral deviation from straight lane")
    for s in range(2):
        cuts = np.r_[0, np.flatnonzero((np.diff(step[:,s]) != 0) | (np.diff(frames) != 1))+1, n]
        for a, b in zip(cuts, cuts[1:]):
            i = step[a,s]
            if i < 0:
                continue
            held[i] = max(held[i], b-a)
            if b-a >= MIN_HOLD:
                points = marker[a:b,s]
                drift = np.linalg.norm(points-points[:1], axis=2).max()
                slip[i] = max(slip[i], drift)
    print(f"{path.name} {'up' if way > 0 else 'down'} | Y {lane:.2f} | {n} frames | "
          f"{len(soles[0])} vertices per shoe | pauses {end[0][2] if len(end)==1 else '?'}")
    print(f"limits in cm | both pads ±{FLAT} for {MIN_HOLD} frames | slip ≤{SLIP} | air ≤{AIR} | depth ≤{DEPTH}")
    total = 0
    for j, ((a,b), size) in enumerate(zip(stone.ranges, STEPS), 1):
        mask = (x >= a) & (x <= b)
        on |= mask
        if not mask.any():
            errors.append(f"flight {j} not traversed")
            total += size
            continue
        h = held[total:total+size]
        d = slip[total:total+size]
        # Include the foot crossing the first or last riser while its capsule
        # is still outside the stairs. A run must keep support throughout
        # each flight. Ordinary level walking is diagnosed separately.
        overlap = (extent[:, :, 1] >= a) & (extent[:, :, 0] <= b)
        f, s = np.unravel_index(np.argmin(np.where(overlap | mask[:, None], gap, np.inf)), gap.shape)
        worst = np.argmax(np.where(mask, gap.min(1), -np.inf))
        floating = np.count_nonzero(gap[mask].min(1) > AIR)
        off = np.count_nonzero(ground[mask] != 1)
        print(f"flight {j} | {mask.sum()} frames | held {(h>=MIN_HOLD).sum()}/{size} "
              f"(min {h.min()} frames) | drift {d.max():.3f} | depth {max(0.,-gap[f,s]):.3f} "
              f"at {frames[f]} {'LR'[s]} | air {max(gap[worst].min(),0.):.3f} "
              f"at {frames[worst]} ({floating} airborne, {off} capsule off)")
        if floating or off or gap[f,s] < -DEPTH:
            errors.append(f"flight {j} contact")
        total += size
    if (held < MIN_HOLD).any():
        errors.append(f"short or missing plants, steps {(np.flatnonzero(held < MIN_HOLD)+1).tolist()}")
    if (slip > SLIP).any():
        errors.append(f"sliding, steps {(np.flatnonzero(slip > SLIP)+1).tolist()}")
    # Initial placement leaves a short vertical drop before movement.
    # Ignore only the uninterrupted ungrounded prefix at the start XY, up
    # to the 0.45 s input delay. Never forgive a later loss of contact.
    falling = (ground == 0) & (np.linalg.norm(pos[:, :2]-pos[:1, :2], axis=1) <= .1) & (frames <= 14)
    valid = ~np.logical_and.accumulate(falling)
    print(f"initial placement | {np.count_nonzero(~valid)} ungrounded frames excluded")

    def report(label, mask):
        if not mask.any():
            if landings:
                errors.append(f"missing {label}")
            return
        f, side = np.unravel_index(np.argmin(np.where(mask[:, None], gap, np.inf)), gap.shape)
        worst = np.argmax(np.where(mask, gap.min(1), -np.inf))
        floating = np.count_nonzero(gap[mask].min(1) > AIR)
        off = np.count_nonzero(ground[mask] != 1)
        buried = np.count_nonzero(gap[mask].min(1) < -DEPTH)
        print(f"{label} | {mask.sum()} frames | depth {max(0.,-gap[f,side]):.3f} "
              f"at {frames[f]} {'LR'[side]} X={x[f]:.2f} | air {max(0.,gap[worst].min()):.3f} "
              f"at {frames[worst]} X={x[worst]:.2f} ({buried} deep, {floating} airborne, {off} capsule off)")
        if landings and (buried or floating or off):
            errors.append(f"{label} contact")

    if landings:
        bounds = [-np.inf] + [v for span in stone.ranges for v in span] + [np.inf]
        for name, a, b in zip(("plaza", "statue", "brick walk", "portico"), bounds[::2], bounds[1::2]):
            report(name, valid & (x > a) & (x < b))
        report("full route", valid)
    else:
        report("approaches and landings (informational)", valid & ~on)
    if stops:
        # Require an actual pause on each flight, including stable shoe
        # positions. Check both the stop and the following weight transfer.
        if len(end) != 1 or end[0][2] != "3":
            errors.append("missing stop markers")
        travel = np.linalg.norm(np.diff(poses[:, :, :3], axis=0), axis=2).max(axis=1)
        planted = (np.abs(np.diff(x)) < .02) & (travel < .08) & (np.abs(gap[1:]).max(axis=1) <= FLAT)
        for j, (a, b) in enumerate(stone.ranges, 1):
            mask = (x[1:] >= a) & (x[1:] <= b)
            cuts = np.flatnonzero(np.diff(np.r_[False, mask & planted, False]))
            duration = max((cuts[1::2]-cuts[::2]), default=0)
            peak = travel[mask].max(initial=0.)
            print(f"flight {j} stop | {duration} still frames | largest shoe displacement {peak:.2f} cm/frame")
            if duration < 10 or peak > 25.:
                errors.append(f"flight {j} stop or restart")
    scope = "full route including landings" if landings else "three flights only"
    print("FAIL | " + " | ".join(errors) if errors else f"PASS | {scope} and 43 stable plants")
    return not errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--strict", action="store_true", help="exit nonzero for missed limits")
    parser.add_argument("--landings", action="store_true",
                        help="enforce strict checks over the entire walk, including all approaches and landings")
    parser.add_argument("--stops", action="store_true", help="require one stable stop on each flight")
    args = parser.parse_args()
    passed = assess(args.log, args.landings, args.stops)
    raise SystemExit(int((args.strict or args.landings or args.stops) and not passed))
