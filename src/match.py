"""Match the earlier build to the three new lenses for A/B comparisons."""

from pathlib import Path

import bpy

root = Path(__file__).resolve().parents[1]
s = bpy.context.scene
for marker in list(s.timeline_markers):
    s.timeline_markers.remove(marker)
s.render.resolution_x = 1584
s.render.resolution_y = 891
s.render.resolution_percentage = 100
s.cycles.device = "CPU"
s.cycles.samples = 13
s.render.use_persistent_data = True
with bpy.data.libraries.load(
    str(root / "output/Golden/Morningside.blend"), link=False
) as (src, dst):
    dst.objects = ["After Rain", "Avenue", "Steps at four"]
for obj in dst.objects:
    s.collection.objects.link(obj)
    s.camera = obj
    s.render.filepath = str(root / "output/Golden" / ("Before - " + obj.name + ".png"))
    bpy.ops.render.render(write_still=True)
