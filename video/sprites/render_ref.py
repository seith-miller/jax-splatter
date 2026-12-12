"""Blender, headless: flat-colour orthographic renders of the smart-part models, as the drawing reference for sprites.
blender --background --python render_ref.py -- out.png view size name=colour:path.stl ..."""
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
out, view, size = argv[0], argv[1], int(argv[2])
import os
MODE = os.environ.get("MODE", "shaded")
bpy.ops.wm.read_factory_settings(use_empty=True)
objs = []
for spec in argv[3:]:
    col, path = spec.split(":", 1)
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    m = bpy.data.materials.new(col); rgb = [int(col[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    m.diffuse_color = (*[c ** 2.2 for c in rgb], 1) if MODE != 'light' else (0.8, 0.8, 0.8, 1)
    o.data.materials.append(m); objs.append(o)
lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
ctr = (lo + hi) / 2; ext = hi - lo
print("BOUNDS", tuple(round(v, 1) for v in lo), tuple(round(v, 1) for v in hi))
dirs = {"front": (0, -1, 0), "back": (0, 1, 0), "left": (-1, 0, 0), "right": (1, 0, 0), "fq": (-0.6, -1, 0.15), "fq2": (0.6, -1, 0.15),
        "ypos": (0, 1, 0), "fq3": (0.7, 1, 0.1), "fq4": (-0.7, 1, 0.1)}
d = Vector(dirs[view]).normalized()
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(ext) * 1.08; cam.data.clip_end = 1e6
cam.location = ctr + d * max(ext) * 4
cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler() if abs(d.z) < 0.9 else (0, 0, 0)
sc = bpy.context.scene; sc.camera = cam
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "FLAT" if MODE == "flat" else "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = MODE != "flat"; sh.cavity_type = "BOTH"; sh.show_shadows = False
sh.show_object_outline = False
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = size
sc.render.filepath = out; sc.view_settings.view_transform = "Standard"
bpy.ops.render.render(write_still=True)
