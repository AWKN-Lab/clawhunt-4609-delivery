"""Read-only fact check of city_pulse.blend (ClawHunt #4609).

Run:
  blender -b 01_project/city_pulse.blend -P 01_project/verify_blend_4609.py

Prints one line "###VERIFY### {json}" — it opens nothing and writes nothing; it only
reads the scene that is already loaded, then prints the facts the client can re-run.
"""
import json
import math

import bpy

scene = bpy.context.scene
rep = {}

# ---------------------------------------------------------------- render setup
rep["blender"] = bpy.app.version_string
rep["engine"] = scene.render.engine
rep["device"] = scene.cycles.device
rep["samples"] = scene.cycles.samples
rep["adaptive_threshold"] = round(scene.cycles.adaptive_threshold, 4)
rep["denoiser"] = getattr(scene.cycles, "denoiser", None)
rep["denoise_prefilter"] = getattr(scene.cycles, "denoising_prefilter", None)
rep["sample_clamp_indirect"] = scene.cycles.sample_clamp_indirect
rep["resolution"] = [scene.render.resolution_x, scene.render.resolution_y]
rep["fps"] = scene.render.fps
rep["frame_range"] = [scene.frame_start, scene.frame_end]
rep["bit_depth"] = scene.render.image_settings.color_depth
rep["color_mode"] = scene.render.image_settings.color_mode
rep["view_transform"] = scene.view_settings.view_transform
rep["unit_system"] = scene.unit_settings.system
rep["unit_scale"] = scene.unit_settings.scale_length

# ---------------------------------------------------------------- markers
rep["markers"] = [
    {"name": m.name, "frame": m.frame, "camera": m.camera.name if m.camera else None}
    for m in sorted(scene.timeline_markers, key=lambda x: x.frame)
]
rep["marker_count"] = len(rep["markers"])

# ---------------------------------------------------------------- camera paths
cams = []
for ob in sorted([o for o in bpy.data.objects if o.type == "CAMERA"], key=lambda o: o.name):
    loc_fc = {}
    if ob.animation_data and ob.animation_data.action:
        for c in ob.animation_data.action.fcurves:
            if c.data_path == "location":
                loc_fc[c.array_index] = c
    def loc_at(fr):
        if not loc_fc:
            return None
        return [round(loc_fc[i].evaluate(fr), 3) if i in loc_fc else None for i in (0, 1, 2)]
    pts = []
    if loc_fc:
        frames = sorted({int(round(kp.co[0])) for c in loc_fc.values() for kp in c.keyframe_points})
        for fr in frames:
            pts.append({"frame": fr, "loc": loc_at(fr)})
    span = rise = None
    if pts:
        span = round(math.dist(pts[0]["loc"], pts[-1]["loc"]), 3)
        rise = round(pts[-1]["loc"][2] - pts[0]["loc"][2], 3)
    violations = []
    if pts:
        for fr in range(pts[0]["frame"], pts[-1]["frame"] + 1, 4):
            v = loc_at(fr)
            if not (abs(v[1]) < 17.0 or v[2] > 30.0):
                violations.append(fr)
    cams.append({
        "camera": ob.name,
        "lens_mm": round(ob.data.lens, 1),
        "keyframes": pts,
        "path_span_m": span,
        "rise_m": rise,
        "corridor_violations": violations,
        "track_to": [c.target.name for c in ob.constraints if c.type == "TRACK_TO"],
    })
rep["cameras"] = cams
rep["max_path_span_m"] = max([c["path_span_m"] or 0 for c in cams]) if cams else 0
rep["corridor_violations_total"] = sum(len(c["corridor_violations"]) for c in cams)

# ---------------------------------------------------------------- drivers
def driver_rows(ad_owner, label):
    rows = []
    ad = getattr(ad_owner, "animation_data", None)
    if not ad:
        return rows
    for d in ad.drivers:
        rows.append({
            "owner": label,
            "path": d.data_path,
            "index": d.array_index,
            "expression": d.driver.expression,
            "variables": [v.name for v in d.driver.variables],
        })
    return rows


all_drivers = []
for ob in bpy.data.objects:
    all_drivers += driver_rows(ob, ob.name)
for lt in bpy.data.lights:
    all_drivers += driver_rows(lt, lt.name)
for mat in bpy.data.materials:
    if mat.use_nodes and mat.node_tree:
        all_drivers += driver_rows(mat.node_tree, mat.name + ".node_tree")
rep["driver_count"] = len(all_drivers)
rep["driver_owner_groups"] = sorted({d["owner"].split("_")[0] for d in all_drivers})
rep["driver_expressions_distinct"] = len({d["expression"] for d in all_drivers})
rep["driver_sample"] = sorted({d["expression"] for d in all_drivers})[:4]

ctrl = bpy.data.objects.get("city_ctrl")
rep["controller"] = {
    "object": ctrl.name if ctrl else None,
    "custom_properties": sorted(ctrl.keys()) if ctrl else [],
    "tod_keyframe_count": 0,
    "beat_keyframe_count": 0,
}
if ctrl and ctrl.animation_data and ctrl.animation_data.action:
    for c in ctrl.animation_data.action.fcurves:
        if "tod" in c.data_path:
            rep["controller"]["tod_keyframe_count"] = len(c.keyframe_points)
        if "beat" in c.data_path:
            rep["controller"]["beat_keyframe_count"] = len(c.keyframe_points)

# ---------------------------------------------------------------- water / particles
rep["wave_modifiers"] = [
    {
        "object": ob.name,
        "height": round(m.height, 3),
        "width": round(m.width, 3),
        "speed": round(m.speed, 3),
        "narrowness": round(m.narrowness, 3),
        "start_position_x": round(m.start_position_x, 3),
        "start_position_y": round(m.start_position_y, 3),
        "use_normal": m.use_normal,
    }
    for ob in bpy.data.objects for m in ob.modifiers if m.type == "WAVE"
]
rep["particle_systems"] = [
    {
        "object": ob.name,
        "system": psys.name,
        "count": psys.settings.count,
        "lifetime": psys.settings.lifetime,
        "frame_start": psys.settings.frame_start,
        "frame_end": psys.settings.frame_end,
        "render_type": psys.settings.render_type,
        "particle_size": round(psys.settings.particle_size, 3),
        "size_random": round(psys.settings.size_random, 3),
        "gravity": round(psys.settings.effector_weights.gravity, 4),
        "physics_type": psys.settings.physics_type,
    }
    for ob in bpy.data.objects for psys in ob.particle_systems
]

# ---------------------------------------------------------------- census
rep["counts"] = {
    "buildings": len([o for o in bpy.data.objects if o.name.startswith("bldg_")]),
    "window_quads": len(bpy.data.objects["window_lights"].data.polygons) if "window_lights" in bpy.data.objects else 0,
    "lamps": len([o for o in bpy.data.objects if o.name.startswith("lamp_pt_")]),
    "orbs": len([o for o in bpy.data.objects if o.name.startswith("orb_")]),
    "materials": len(bpy.data.materials),
    "libraries": len(bpy.data.libraries),
    "fonts": len(bpy.data.fonts),
    "cache_files": len(bpy.data.cache_files),
    "images": len(bpy.data.images),
    "external_images": len([i for i in bpy.data.images if i.source == "FILE"]),
    "objects": len(bpy.data.objects),
}

# ---------------------------------------------------------------- driver motion proof
motion = []
orb = bpy.data.objects.get("orb_0_0")
fire_mat = bpy.data.materials.get("m_fire")
em = None
if fire_mat and fire_mat.use_nodes:
    for n in fire_mat.node_tree.nodes:
        if n.type == "EMISSION":
            em = n
for fr in (1, 16, 31, 46, 61):
    scene.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    row = {"frame": fr}
    if orb:
        ev = orb.evaluated_get(dg)
        row["orb_0_0_scale"] = [round(v, 4) for v in ev.scale]
        row["orb_0_0_z"] = round(ev.matrix_world.translation.z, 4)
    if em:
        row["fire_emission_strength"] = round(em.inputs["Strength"].default_value, 4)
    motion.append(row)
rep["driver_motion_samples"] = motion

scene.frame_set(1)
print("###VERIFY### " + json.dumps(rep, ensure_ascii=False))
