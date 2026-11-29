"""A still of the XXXmas room under one look, with no console running.

Runs inside Blender. Builds the room from a twin JSON with lighting-console's
own builder (blender/stage.py), then sets every placed light from a look in
show/looks.yaml and the swatch palette - the same roles, letters and levels
the console resolves on the night. previz.sh is the way to call it.

    blender --background --python previz.py -- --twin twin.json --looks looks.json \
        --palette show/palettes/jax.json --look pink --video loop.mp4 --render out/pink.png
"""
import argparse
import json
import os
import sys
from pathlib import Path

import bpy

CONSOLE = Path(os.environ.get("LIGHTING_CONSOLE", "~/Code/lighting-console")).expanduser()
sys.path.insert(0, str(CONSOLE / "blender"))
import stage  # noqa: E402


def linear(hexcode):
    """sRGB hex -> linear RGB, which is what a Blender light colour is."""
    v = [int(hexcode.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--twin", required=True); ap.add_argument("--looks", required=True)
    ap.add_argument("--palette", required=True); ap.add_argument("--look", required=True)
    ap.add_argument("--video"); ap.add_argument("--frame", type=int, default=90)
    ap.add_argument("--render", required=True)
    ap.add_argument("--haze", type=float, default=0.10, help="room haze density (the builder's rest value is 0.05)")
    ap.add_argument("--worklight", type=float, default=0.0)
    ap.add_argument("--view", default="audience", choices=["audience", "top"])
    a = ap.parse_args(argv)

    twin = json.loads(Path(a.twin).read_text())
    show = json.loads(Path(a.looks).read_text())
    colors = json.loads(Path(a.palette).read_text())["colors"]
    stage.build(twin, video=a.video)

    look = show["looks"][a.look]
    for role, handles in show["roles"].items():
        spec = look.get(role)
        for h in handles:
            ld = bpy.data.lights.get(f"fx:{h}")
            if ld is None or not spec:
                continue
            c = colors[spec["color"]]
            hexcode, white = (c, 0.0) if isinstance(c, str) else (c["hex"], float(c.get("white", 0)))
            ld.color = linear(hexcode)
            ld.energy = float(spec["level"]) * float(ld.get("power", 100.0)) * (1.0 + 0.6 * white)

    for mat in bpy.data.materials:                      # the room's haze, and the plume if the fog role is up
        nt = getattr(mat, "node_tree", None)
        if not nt:
            continue
        if "HazeDensity" in nt.nodes:
            nt.nodes["HazeDensity"].outputs[0].default_value = a.haze
        if "FogDensity" in nt.nodes:
            nt.nodes["FogDensity"].outputs[0].default_value = 0.6 * float((look.get("fog") or {}).get("level", 0))
    if a.worklight and bpy.data.lights.get("HouseWorkLight"):
        bpy.data.lights["HouseWorkLight"].energy = a.worklight

    scene = bpy.context.scene
    if a.video:
        scene.frame_end = max(scene.frame_end, a.frame)
        scene.frame_set(a.frame)
    if a.view == "top":                                 # straight down on the deck: where the beams land
        riser = twin["venue"]["riser"]
        cam = bpy.data.cameras.new("TopCam"); cam.type = "ORTHO"; cam.ortho_scale = twin["venue"]["room"]["width"] * 1.15
        ob = bpy.data.objects.new("TopCam", cam); scene.collection.objects.link(ob)
        ob.location = (0, riser["depth"] / 2, twin["venue"]["room"]["height"] - 0.05); ob.rotation_euler = (0, 0, 0)
        scene.camera = ob
    scene.render.resolution_x, scene.render.resolution_y = 1600, 900
    scene.render.filepath = str(Path(a.render).expanduser().resolve())
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("rendered", scene.render.filepath)


main()
