"""Three short travelling shots. Motion is evaluated on the Cycles geometry for every frame."""

from math import sin, tau
from random import Random

import bpy
from mathutils import Vector

from canopy import Spray

# Preceded on the same timeline by the architectural viewpoints.
START = 1201
LENGTH = 192
SHOTS = [
    (
        0,
        "On the walk",
        (42.8, -2.9, 0.84),
        (36, -2.18, 1.41),
        (-26, -1.96, 3.81),
        (-26, -1.96, 5.64),
        37,
        0.034,
    ),
    (
        64,
        "In bronze",
        (3.82, 44.01, 4.39),
        (1.64, 43.21, 5.25),
        (0, 49, 6.82),
        (-0.12, 49, 6.96),
        34,
        0.015,
    ),
    (
        120,
        "The steps",
        (-7.24, 20.35, 3.24),
        (0.41, 22.1, 4.17),
        (0.33, 77, 14.19),
        (0, 77, 13.92),
        24.4,
        0.066,
    ),
]


def animate(scene, rig, mats):
    scene.render.fps = 24
    scene.frame_end = START + LENGTH - 1
    for i, (f, tag, p0, p1, t0, t1, lens, shift) in enumerate(SHOTS):
        data = bpy.data.cameras.new(tag)
        data.lens = lens
        data.clip_end = 2300
        data.shift_y = shift
        data.dof.use_dof = True
        data.dof.aperture_fstop = 3.5 if i == 1 else 5.6
        data.dof.aperture_blades = 9
        eye = bpy.data.objects.new(tag, data)
        rig.objects.link(eye)
        scene.timeline_markers.new("Film | " + tag, frame=START + f).camera = eye
        last = SHOTS[i + 1][0] - 1 if i + 1 < len(SHOTS) else LENGTH - 1
        for j in range(f, last + 1):
            x = (j - f) / (last - f)
            t = x + 0.26 * x * (1 - x) * (2 * x - 1)
            eye.location = Vector(p0).lerp(Vector(p1), t)
            sight = Vector(t0).lerp(Vector(t1), t) - eye.location
            eye.rotation_euler = sight.to_track_quat("-Z", "Y").to_euler()
            data.dof.focus_distance = sight.length if i == 1 else (21 if i == 0 else 51)
            eye.keyframe_insert("location", frame=START + j)
            eye.keyframe_insert("rotation_euler", frame=START + j)
            data.dof.keyframe_insert("focus_distance", frame=START + j)
    # Wind drives the descent of curled plane leaves. Each has its own terminal speed.
    rng = Random(116)
    r = rng.uniform
    pigments = [
        bpy.data.materials[f"November | chlorophyll {i:02d}"] for i in range(10)
    ] + [mats["Bark"]]
    for k in range(97):
        s = Spray(rng)
        s.leaf(
            Vector((0, 0, 0)),
            0,
            0,
            r(0.055, 0.131),
            rng.choice([3, 4, 5, 6, 7, 8]),
            True,
        )
        leaf = bpy.data.objects.new("Falling leaf", s.mesh("Flutter", pigments))
        rig.objects.link(leaf)
        if k < 74:
            x, y, z = r(-13, 35), r(-5.8, 1.5), r(0.9, 9)
        else:
            x, y, z = r(-15, 12), r(25, 39), r(9, 19)
        phase, speed, drift, spin = r(0, tau), r(0.81, 1.51), r(0.68, 1.47), r(2.6, 7.2)
        rest = 0.051 if k < 74 else 2.028
        for j in range(-4, LENGTH + 5, 4):
            t = min(j / 24, (z - rest) / speed)
            a = t * spin + phase
            height = max(rest, z - speed * t + 0.092 * sin(a * 1.24))
            leaf.location = (
                x + drift * t + 0.27 * sin(a),
                y + 0.32 * sin(a * 0.61),
                height,
            )
            fall = min(1, max(0, (height - rest) * 6))
            leaf.rotation_euler = (
                fall * 0.87 * sin(a),
                fall * (0.53 + 0.58 * sin(a * 0.8)),
                a * 0.58,
            )
            leaf.keyframe_insert("location", frame=START + j)
            leaf.keyframe_insert("rotation_euler", frame=START + j)
    scene.frame_set(1)
