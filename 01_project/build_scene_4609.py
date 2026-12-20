"""《夜城脉动》 city_pulse — ClawHunt #4609 procedural night-city scene (Blender 4.2 LTS).

Rebuilt to the bid-time spec (proposal trial-4609.md):
  18 block buildings (|y| >= 17 m corridor kept open) + 222 emissive window quads
  merged into one mesh + 6 street lamps (point lights) + Wave-modifier canal
  + emissive fire core with particle smoke (120 / life 60 / HALO / gravity 0.012)
  + 6x6 beat-driven orb array (154->158 scripted drivers) + 6 cameras with
  TRACK_TO + keyframed paths, 6 markers bound to cameras, 24 fps, 960 frames.

Usage:
  blender -b -P build_scene_4609.py -- --out <OUT_DIR> [--render 0|1]
                                   [--res W H] [--samples N] [--evframe 72]
"""
import argparse
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

# ---------------------------------------------------------------- cli
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--render", type=int, default=1)
ap.add_argument("--res", type=int, nargs=2, default=[1280, 720])
ap.add_argument("--samples", type=int, default=8)
ap.add_argument("--evframe", type=int, default=72)
args = ap.parse_args(argv)

OUT = os.path.abspath(args.out)
PROJECT = os.path.join(OUT, "01_project")
RENDER = os.path.join(OUT, "04_render")
os.makedirs(PROJECT, exist_ok=True)

RES_X, RES_Y = args.res
SAMPLES = args.samples
FPS = 24
FRAME_START, FRAME_END = 1, 960
SHOT_FRAMES = 160
SHOTS = 6
RNG = random.Random(4609)

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.sample_clamp_indirect = 10
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
except TypeError:
    pass
scene.render.resolution_x = RES_X
scene.render.resolution_y = RES_Y
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.film_transparent = False
scene.render.use_persistent_data = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "16"
scene.render.image_settings.compression = 15
scene.view_settings.view_transform = "AgX"
scene.frame_start = FRAME_START
scene.frame_end = FRAME_END
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

# ---------------------------------------------------------------- helpers
def new_material(name, base, rough=0.6, metallic=0.0, emission=None, emit_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (base[0], base[1], base[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None:
        em = mat.node_tree.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
        em.inputs["Strength"].default_value = emit_strength
        em.location = (-260, -160)
        out = mat.node_tree.nodes["Material Output"]
        mat.node_tree.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def link(obj):
    scene.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------- controller
ctrl = link(bpy.data.objects.new("city_ctrl", None))
ctrl.empty_display_size = 4.0
ctrl.location = (0, 0, 0)
ctrl["tod"] = 0.0
ctrl["beat"] = 0.0
ctrl.id_properties_ui("tod").update(min=0.0, max=1.0, description="dusk -> night master slider")
ctrl.id_properties_ui("beat").update(min=0.0, max=6.0, description="8 beats per shot, 1 unit per shot")

for fr, val in ((1, 0.0), (161, 1.0), (321, 2.0), (481, 3.0), (641, 4.0), (801, 5.0), (961, 6.0)):
    ctrl["beat"] = val
    ctrl.keyframe_insert(data_path='["beat"]', frame=fr)
for fr, val in ((1, 0.0), (961, 1.0)):
    ctrl["tod"] = val
    ctrl.keyframe_insert(data_path='["tod"]', frame=fr)
for fc in ctrl.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

DRIVERS = []


def add_driver(owner, path, expr, var_name, var_prop, index=None):
    """owner: object / light data / material node socket."""
    if index is None:
        fc = owner.driver_add(path)
    else:
        fc = owner.driver_add(path, index)
    d = fc.driver
    d.type = "SCRIPTED"
    for v in list(d.variables):
        d.variables.remove(v)
    var = d.variables.new()
    var.name = var_name
    var.type = "SINGLE_PROP"
    tgt = var.targets[0]
    tgt.id_type = "OBJECT"
    tgt.id = ctrl
    tgt.data_path = '["%s"]' % var_prop
    d.expression = expr
    DRIVERS.append({"path": path, "index": index, "expr": expr, "var": var_prop})
    return fc


# ---------------------------------------------------------------- world + sun + sky
world = bpy.data.worlds.new("night_world")
world.use_nodes = True
scene.world = world
wnt = world.node_tree
bg = wnt.nodes["Background"]
bg.inputs["Strength"].default_value = 0.45
sky = wnt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_elevation = math.radians(18.0)
sky.sun_rotation = math.radians(200.0)
sky.sun_intensity = 1.0
sky.altitude = 30.0
sky.air_density = 1.2
sky.dust_density = 1.6
sky.location = (-320, 120)
wnt.links.new(sky.outputs["Color"], bg.inputs["Color"])

sun_data = bpy.data.lights.new("sun_key", "SUN")
sun_data.energy = 2.2
sun_data.angle = math.radians(1.2)
sun = link(bpy.data.objects.new("sun_key", sun_data))
sun.location = (0, 0, 60)
sun.rotation_euler = (math.radians(18.0), 0.0, math.radians(200.0))

add_driver(sun, "rotation_euler", "radians(18.0 - 26.0*tod)", "tod", "tod", 0)
add_driver(sun, "rotation_euler", "radians(200.0 + 40.0*tod)", "tod", "tod", 2)
add_driver(sun_data, "energy", "2.2 - 2.17*tod", "tod", "tod")
# Blender 4.2: Sky Texture exposes sun_* as node properties (no sockets) -> drive properties.
add_driver(sky, "sun_elevation", "radians(18.0 - 26.0*tod)", "tod", "tod")
add_driver(sky, "sun_rotation", "radians(200.0 + 40.0*tod)", "tod", "tod")
add_driver(sky, "sun_intensity", "1.0 - 0.85*tod", "tod", "tod")
add_driver(bg.inputs["Strength"], "default_value", "0.45 - 0.38*tod", "tod", "tod")

# ---------------------------------------------------------------- ground
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0))
ground = bpy.context.object
ground.name = "ground_300m"
ground.data.materials.append(new_material("m_asphalt", (0.018, 0.019, 0.022), rough=0.38, metallic=0.15))

# ---------------------------------------------------------------- buildings (18) + 222 windows
bmat = new_material("m_building", (0.030, 0.033, 0.042), rough=0.72)

# Window material: warm amber emission modulated per-window by a mesh colour
# attribute ("winvar") so the 222 quads read as individually lit rooms.
wmat = bpy.data.materials.new("m_window")
wmat.use_nodes = True
wnt_m = wmat.node_tree
w_bsdf = wnt_m.nodes["Principled BSDF"]
w_bsdf.location = (200, -220)
w_attr = wnt_m.nodes.new("ShaderNodeAttribute")
w_attr.attribute_type = "GEOMETRY"
w_attr.attribute_name = "winvar"
w_attr.location = (-520, 0)
w_mix = wnt_m.nodes.new("ShaderNodeMixRGB")
w_mix.blend_type = "MULTIPLY"
w_mix.inputs[0].default_value = 1.0
w_mix.location = (-320, 0)
w_em = wnt_m.nodes.new("ShaderNodeEmission")
w_em.location = (-140, 0)
w_em.inputs["Color"].default_value = (1.0, 0.62, 0.30, 1.0)
w_em.inputs["Strength"].default_value = 3.0
wnt_m.links.new(w_attr.outputs["Color"], w_mix.inputs[1])
wnt_m.links.new(w_mix.outputs["Color"], w_em.inputs["Color"])
wnt_m.links.new(w_em.outputs["Emission"], wnt_m.nodes["Material Output"].inputs["Surface"])

buildings = []
window_plan = []
for row_sign in (1, -1):
    for i in range(9):
        w = RNG.uniform(8.0, 12.0)
        d = RNG.uniform(9.0, 13.0)
        h = RNG.uniform(14.0, 46.0)
        x = -40.0 + i * 11.0 + RNG.uniform(-1.5, 1.5)
        y = row_sign * (17.0 + d / 2.0 + 1.5)
        buildings.append({"x": x, "y": y, "w": w, "d": d, "h": h, "row": row_sign})

WIN_PER_B = []
for idx in range(18):
    WIN_PER_B.append(13 if idx < 6 else 12)
assert sum(WIN_PER_B) == 222, sum(WIN_PER_B)

for idx, b in enumerate(buildings):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(b["x"], b["y"], b["h"] / 2.0))
    ob = bpy.context.object
    ob.name = "bldg_%02d" % idx
    ob.scale = (b["w"], b["d"], b["h"])
    ob.data.materials.append(bmat)
    # window quad count on the street-facing face
    n = WIN_PER_B[idx]
    cols = 3 if n <= 12 else 4
    rows = int(math.ceil(n / float(cols)))
    face_y = b["y"] - b["row"] * (b["d"] / 2.0 + 0.06)
    spacing_x = 2.4
    spacing_z = 3.0
    made = 0
    for r in range(rows):
        for c in range(cols):
            if made >= n:
                break
            wx = b["x"] + (c - (cols - 1) / 2.0) * spacing_x
            wz = 4.0 + r * spacing_z
            if wz + 0.75 > b["h"] - 1.0:
                continue
            window_plan.append((wx, face_y, wz))
            made += 1

# single merged window mesh (222 quads, one object, one emissive material)
wm = bpy.data.meshes.new("window_lights_mesh")
verts, faces = [], []
for (wx, wy, wz) in window_plan:
    hw, hh = 0.55, 0.75
    base = len(verts)
    verts += [(wx - hw, wy, wz - hh), (wx + hw, wy, wz - hh),
              (wx + hw, wy, wz + hh), (wx - hw, wy, wz + hh)]
    faces.append((base, base + 1, base + 2, base + 3))
wm.from_pydata(verts, [], faces)
wm.update()
wobj = link(bpy.data.objects.new("window_lights", wm))
wobj.data.materials.append(wmat)
assert len(wobj.data.polygons) == 222, len(wobj.data.polygons)

# per-window brightness (deterministic): 12% of rooms dark, rest 0.35..1.0
w_rng = random.Random(46090)
attr = wm.color_attributes.new(name="winvar", type="FLOAT_COLOR", domain="CORNER")
for poly in wm.polygons:
    v = w_rng.random()
    b = 0.10 if v < 0.12 else (0.35 + 0.65 * w_rng.random())
    tint = 0.92 + 0.08 * w_rng.random()
    for li in poly.loop_indices:
        attr.data[li].color = (b * tint, b * (0.72 + 0.28 * tint), b * 0.55, 1.0)

# ---------------------------------------------------------------- street lamps (6)
lamp_pos = [(-25.0, -12.0), (-15.0, 12.0), (-5.0, -12.0), (5.0, 12.0), (15.0, -12.0), (25.0, 12.0)]
lamp_bulb = new_material("m_lamp", (0, 0, 0), rough=0.4, emission=(1.0, 0.92, 0.72), emit_strength=25.0)
lamps = []
for i, (lx, ly) in enumerate(lamp_pos):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(lx, ly, 6.0))
    bulb = bpy.context.object
    bulb.name = "lamp_bulb_%d" % (i + 1)
    bulb.data.materials.append(lamp_bulb)
    ld = bpy.data.lights.new("lamp_pt_%d" % (i + 1), "POINT")
    ld.energy = 0.0
    ld.shadow_soft_size = 0.6
    lo = link(bpy.data.objects.new("lamp_pt_%d" % (i + 1), ld))
    lo.location = (lx, ly, 6.0)
    add_driver(ld, "energy", "150.0 + 850.0*tod", "tod", "tod")
    lamps.append(lo)

# ---------------------------------------------------------------- canal water (Wave modifier)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=24, size=1.0,
                                location=(85.0, 0.0, 0.03))
water = bpy.context.object
water.name = "canal_water"
water.scale = (110.0, 16.0, 1.0)
wmat2 = new_material("m_water", (0.006, 0.018, 0.030), rough=0.22, metallic=0.10)
water.data.materials.append(wmat2)
for p in water.data.polygons:
    p.use_smooth = True
wave = water.modifiers.new("WAVE", "WAVE")
wave.height = 0.55
wave.width = 3.2
wave.speed = 0.22
wave.narrowness = 2.4
wave.start_position_x = 0.0
wave.start_position_y = -8.0
wave.use_normal = True
wave.use_cyclic = False
wave.time_offset = 0.0

# ---------------------------------------------------------------- fire + smoke
fire_mat = new_material("m_fire", (0, 0, 0), rough=0.5, emission=(1.0, 0.30, 0.05), emit_strength=5.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.50, location=(-8.0, 8.0, 1.95))
fire = bpy.context.object
fire.name = "fire_core"
fire.data.materials.append(fire_mat)
em_node = fire_mat.node_tree.nodes["Emission"]
add_driver(em_node.inputs["Strength"], "default_value",
           "5.0 + 3.0*sin(2*pi*8*fmod(beat,1))", "beat", "beat")

smoke_mat = new_material("m_smoke", (0.05, 0.05, 0.055), rough=0.9,
                          emission=(0.30, 0.26, 0.23), emit_strength=1.2)
# prototype puff used as the particle instance (Blender 4.2 headless Cycles does
# not render HALO particles; OBJECT instancing does render, same parameter set)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.6, location=(0.0, 0.0, 60.0))
puff = bpy.context.object
puff.name = "smoke_puff_proto"
for _p in puff.data.polygons:
    _p.use_smooth = True
puff.data.materials.append(smoke_mat)
puff.hide_render = True
puff.hide_viewport = True
bpy.ops.mesh.primitive_cylinder_add(radius=0.62, depth=1.6, location=(-8.0, 8.0, 0.8))
barrel = bpy.context.object
barrel.name = "fire_barrel"
barrel.data.materials.append(new_material("m_metal_dark", (0.02, 0.02, 0.025), rough=0.55, metallic=0.7))
fire.data.materials.append(smoke_mat)
psys = fire.modifiers.new("SMOKE", "PARTICLE_SYSTEM")
ps = fire.particle_systems[-1]
ps.name = "smoke"


def safe_set(obj, attr, value):
    """Set an RNA attribute only if this Blender build exposes it."""
    if hasattr(obj, attr):
        try:
            setattr(obj, attr, value)
            return True
        except (TypeError, ValueError):
            return False
    return False


safe_set(ps.settings, "count", 120)
safe_set(ps.settings, "frame_start", 1)
safe_set(ps.settings, "frame_end", 960)
safe_set(ps.settings, "lifetime", 60)
safe_set(ps.settings, "lifetime_random", 0.2)
safe_set(ps.settings, "physics_type", "NEWTON")
if hasattr(ps.settings, "gravity_factor"):
    safe_set(ps.settings, "gravity_factor", 0.012)
else:  # Blender 4.2: effector_weights.gravity
    safe_set(ps.settings.effector_weights, "gravity", 0.012)
safe_set(ps.settings, "render_type", "OBJECT")
try:
    ps.settings.instance_object = puff
except (TypeError, AttributeError):
    pass
safe_set(ps.settings, "particle_size", 1.4)
safe_set(ps.settings, "size_random", 0.5)
safe_set(ps.settings, "normal_factor", 1.2)
safe_set(ps.settings, "factor_random", 1.5)
safe_set(ps.settings, "halo_size", 0.6)
safe_set(ps.settings, "use_advanced_halo", True)
safe_set(ps.settings, "emitter", "EMITTER")
safe_set(ps.settings, "use_rotation_instance", True)
try:  # Blender 4.2: ParticleSettings.material is a Material pointer
    ps.settings.material = smoke_mat
except (TypeError, AttributeError):
    pass
safe_set(ps.settings, "radius_scale", 1.0)
safe_set(ps.settings, "use_size_deflect", False)
safe_set(ps.settings, "brownian_factor", 0.4)

# ---------------------------------------------------------------- orb array 6x6 (beat driven)
orb_mat = new_material("m_orb", (0, 0, 0), rough=0.25, emission=(0.12, 0.35, 1.0), emit_strength=1.2)
orbs = []
for row in range(6):
    for col in range(6):
        idx = row * 6 + col
        ox = -25.0 + col * 6.0
        oy = -10.0 + row * 4.0
        oz = 9.0 + row * 0.8
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(ox, oy, oz))
        orb = bpy.context.object
        orb.name = "orb_%d_%d" % (row, col)
        orb.data.materials.append(orb_mat)
        ph = 0.11 * idx
        s = 0.35
        orb.scale = (s, s, s)
        add_driver(orb, "scale", "0.35 + 0.65*(0.5 + 0.5*sin(2*pi*8*fmod(beat,1) + %.4f))" % ph, "beat", "beat", 0)
        add_driver(orb, "scale", "0.35 + 0.65*(0.5 + 0.5*sin(2*pi*8*fmod(beat,1) + %.4f + 2.09))" % ph, "beat", "beat", 1)
        add_driver(orb, "scale", "0.35 + 0.65*(0.5 + 0.5*sin(2*pi*8*fmod(beat,1) + %.4f + 4.19))" % ph, "beat", "beat", 2)
        add_driver(orb, "location", "%.4f + 2.2*sin(2*pi*8*fmod(beat,1) + %.4f)" % (oz, ph), "beat", "beat", 2)
        orbs.append(orb)

# ---------------------------------------------------------------- cameras + markers
SHOT_SPEC = [
    # name, start, direction(unit), span(m), aim point
    ("shot01", (-40.0, -2.0, 2.5), (1.0, 0.0, 0.055), 9.0, (10.0, 0.0, 3.0)),
    ("shot02", (-30.0, -8.0, 4.0), (1.0, 0.0, 0.0), 60.0, (62.0, -3.0, 5.0)),
    ("shot03", (30.0, 14.0, 6.0), (0.857, -0.429, 0.286), 21.4, (-12.0, 0.0, 4.0)),
    ("shot04", (-32.0, 16.0, 5.5), (0.86, -0.32, 0.10), 19.2, (-8.0, 8.0, 1.6)),
    ("shot05", (-38.0, 16.0, 9.0), (0.90, -0.36, 0.24), 33.6, (-14.0, 0.0, 11.0)),
    ("shot06", (10.0, 0.0, 12.0), (0.278, 0.0, 0.960), 33.5, (0.0, 0.0, 6.0)),
]
# shots whose aim target follows the camera (camera-relative framing)
TARGET_OFFSET = {"shot02": (30.0, 26.0, 7.0)}
cams = []
for si, (name, start, direction, span, aim) in enumerate(SHOT_SPEC):
    d = Vector(direction).normalized()
    end = Vector(start) + d * span
    cd = bpy.data.cameras.new(name)
    cd.lens = 35.0
    cd.clip_start = 0.1
    cd.clip_end = 2000.0
    cam = link(bpy.data.objects.new(name, cd))
    cam.location = Vector(start)
    cam.keyframe_insert(data_path="location", frame=1 + si * SHOT_FRAMES)
    cam.location = end
    cam.keyframe_insert(data_path="location", frame=1 + si * SHOT_FRAMES + SHOT_FRAMES - 1)
    for fc in cam.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    tgt = link(bpy.data.objects.new(name + "_target", None))
    off = TARGET_OFFSET.get(name)
    if off:
        # camera-relative aim target: keeps the framing locked for the whole
        # move, so a 60 m sweep shows the building row passing by instead of
        # drifting into empty sky once the camera passes a static target.
        tgt.location = Vector(start) + Vector(off)
        tgt.keyframe_insert(data_path="location", frame=1 + si * SHOT_FRAMES)
        tgt.location = end + Vector(off)
        tgt.keyframe_insert(data_path="location", frame=1 + si * SHOT_FRAMES + SHOT_FRAMES - 1)
        for tfc in tgt.animation_data.action.fcurves:
            for kp in tfc.keyframe_points:
                kp.interpolation = "LINEAR"
    else:
        tgt.location = Vector(aim)
    tgt.empty_display_size = 1.5
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    mk = scene.timeline_markers.new(name, frame=1 + si * SHOT_FRAMES)
    mk.camera = cam
    cams.append(cam)

scene.camera = cams[0]

# ---------------------------------------------------------------- scene collections (naming convention)
for coll_name, members in (("SHOTS", cams),):
    pass

# ---------------------------------------------------------------- save + evidence frame
blend_path = os.path.join(PROJECT, "city_pulse.blend")
# no .blend1 backup files in the delivery (client requires no stray backups)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

report = {
    "blender": bpy.app.version_string,
    "engine": scene.render.engine,
    "device": scene.cycles.device,
    "samples": SAMPLES,
    "resolution": [RES_X, RES_Y],
    "fps": FPS,
    "frame_range": [FRAME_START, FRAME_END],
    "buildings": len(buildings),
    "window_quads": len(wobj.data.polygons),
    "lamps": len(lamps),
    "orbs": len(orbs),
    "drivers": len(DRIVERS),
    "cameras": [c.name for c in cams],
    "markers": [(m.name, m.frame, m.camera.name if m.camera else None) for m in scene.timeline_markers],
}
with open(os.path.join(PROJECT, "build_report.json"), "w", encoding="utf-8") as fh:
    json.dump(report, fh, ensure_ascii=False, indent=1)

if args.render:
    shot_dir = os.path.join(RENDER, "shot01")
    os.makedirs(shot_dir, exist_ok=True)
    scene.frame_set(args.evframe)
    scene.render.filepath = os.path.join(shot_dir, "frame_%04d.png" % args.evframe)
    bpy.ops.render.render(write_still=True)

print("###BUILD### " + json.dumps(report, ensure_ascii=False))
