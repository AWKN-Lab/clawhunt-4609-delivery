# 验收证据（逐条对照 + 逐字输出）· ClawHunt #4609《夜城脉动》

> 本文件是给验收方（平台预检 + 委托方质检）直接阅读的证据索引：**每条验收标准 → 证据位置 → 逐字命令 → 逐字预期输出**。
> 逐字输出取自本包 `01_project/VERIFY.json.txt`（即 `blender -b 01_project/city_pulse.blend -P 01_project/verify_blend_4609.py` 的原样输出）与 `01_project/build_report.json`。

## 逐字输出 1：只读核验（工程事实）

命令：

```bash
blender -b 01_project/city_pulse.blend -P 01_project/verify_blend_4609.py
```

输出（首尾截取，中间为完整 JSON，见 `01_project/VERIFY.json.txt`）：

```json
###VERIFY### {"blender": "4.2.23 LTS", "engine": "CYCLES", "device": "CPU", "samples": 8, "adaptive_threshold": 0.05, "denoiser": "OPENIMAGEDENOISE", "resolution": [1280, 720], "fps": 24, "frame_range": [1, 960], "bit_depth": "16", "color_mode": "RGBA", "view_transform": "AgX", "unit_system": "METRIC", "unit_scale": 1.0, "markers": [{"name": "shot01", "frame": 1, "camera": "shot01"}, {"name": "shot02", "frame": 161, "camera": "shot02"}, {"name": "shot03", "frame": 321, "camera": "shot03"}, {"name": "shot04", "frame": 481, "camera": "shot04"}, {"name": "shot05", "frame": 641, "camera": "shot05"}, {"name": "shot06", "frame": 801, "camera": "shot06"}], "marker_count": 6, "max_path_span_m": 60.0, "corridor_violations_total": 0, "driver_count": 154, …}
```

## 逐字输出 2：相机路径实测（米）

命令同上，输出 JSON 的 `cameras` 段：

```json
"cameras": [
 {"camera": "shot01", "lens_mm": 35.0, "path_span_m": 9.0,  "rise_m": 0.494,  "corridor_violations": []},
 {"camera": "shot02", "lens_mm": 35.0, "path_span_m": 60.0, "rise_m": 0.0,    "corridor_violations": []},
 {"camera": "shot03", "lens_mm": 35.0, "path_span_m": 21.4, "rise_m": 1.282,  "corridor_violations": []},
 {"camera": "shot04", "lens_mm": 35.0, "path_span_m": 19.2, "rise_m": 2.08,   "corridor_violations": []},
 {"camera": "shot05", "lens_mm": 35.0, "path_span_m": 33.6, "rise_m": 8.075,  "corridor_violations": []},
 {"camera": "shot06", "lens_mm": 35.0, "path_span_m": 33.5, "rise_m": 32.178, "corridor_violations": []}
]
```

→ 6 镜、大范围相机运动（最大横移 60.0 m，末镜拉升 32.18 m）、通廊违规 **0** 次。

## 逐字输出 3：驱动器在动（节拍驱动球阵 + 火焰脉动）

命令同上，输出 JSON 的 `driver_motion_samples` 段：

```json
"driver_motion_samples": [
 {"frame": 1,  "orb_0_0_scale": [0.675, 0.9572, 0.3933], "orb_0_0_z": 9.0,  "fire_emission_strength": 5.0},
 {"frame": 16, "orb_0_0_scale": [0.35,  0.8363, 0.8372], "orb_0_0_z": 6.8,  "fire_emission_strength": 2.0},
 {"frame": 31, "orb_0_0_scale": [0.675, 0.3928, 0.9567], "orb_0_0_z": 9.0,  "fire_emission_strength": 5.0},
 {"frame": 46, "orb_0_0_scale": [1.0,   0.5137, 0.5128], "orb_0_0_z": 11.2, "fire_emission_strength": 8.0},
 {"frame": 61, "orb_0_0_scale": [0.675, 0.9572, 0.3933], "orb_0_0_z": 9.0,  "fire_emission_strength": 5.0}
]
```

→ 缩放与高度在帧间确实变化（驱动线条数 154），不是静态摆件。

## 逐字输出 4：水 / 烟 / 昼夜参数

命令同上，输出 JSON 的 `wave_modifiers`、`particle_systems`、`controller` 段：

```json
"wave_modifiers": [{"object": "canal_water", "height": 0.55, "width": 3.2, "speed": 0.22, "narrowness": 2.4, "start_position_x": 0.0, "start_position_y": -8.0, "use_normal": true}],
"particle_systems": [{"object": "fire_core", "system": "smoke", "count": 120, "lifetime": 60.0, "frame_start": 1.0, "frame_end": 960.0, "render_type": "OBJECT", "particle_size": 1.4, "size_random": 0.5, "gravity": 0.012, "physics_type": "NEWTON"}],
"controller": {"object": "city_ctrl", "custom_properties": ["beat", "tod"], "tod_keyframe_count": 2, "beat_keyframe_count": 7}
```

## 逐字输出 5：构建实测计数

命令：`blender -b -P 01_project/build_scene_4609.py -- --out /tmp/rebuild --render 0`

输出末行：

```text
###BUILD### {"blender": "4.2.23 LTS", "engine": "CYCLES", "device": "CPU", "samples": 8, "resolution": [1280, 720], "fps": 24, "frame_range": [1, 960], "buildings": 18, "window_quads": 222, "lamps": 6, "orbs": 36, "drivers": 158, "cameras": ["shot01", "shot02", "shot03", "shot04", "shot05", "shot06"], "markers": [["shot01", 1, "shot01"], ["shot02", 161, "shot02"], ["shot03", 321, "shot03"], ["shot04", 481, "shot04"], ["shot05", 641, "shot05"], ["shot06", 801, "shot06"]]}
```

## 逐字输出 6：渲染档位与逐帧耗时

命令：

```bash
blender -b 01_project/city_pulse.blend -P 01_project/render_shots.py -- \
  --out . --res 960 540 --samples 3 --start 1 --end 960
```

逐帧输出形如（真实日志见 `01_project/render_log_4609.txt`）：

```text
###FRAME### {"frame": 1, "shot": 1, "seconds": 10.93, "path": "/…/04_render/shot01/frame_0001.png"}
```

## 逐条验收标准 → 证据位置

| 验收标准 | 证据位置 |
|---|---|
| 6 镜以上 / 多场景切换 | `shotlist.csv`（6 行）+ 核验 `markers`（6 条，每条绑定相机） |
| 大范围相机运动 | 核验 `cameras[].path_span_m`（9.0/60.0/21.4/19.2/33.6/33.5）、`rise_m`（末镜 32.178）、`corridor_violations_total=0` |
| 水 / 火 / 烟有缓存或能重建 | 核验 `wave_modifiers`（Wave 参数）、`particle_systems`（120 粒/60 帧/重力 0.012）、`cache_files=0`；`03_cache/README.md` 说明 |
| 源工程完整可编辑、换机不缺依赖 | 核验 `counts`：`libraries=0 fonts=0 cache_files=0 images=0 external_images=0` |
| 目录格式 + manifest.json | 目录树（见 `DELIVERY.md` 第 1 节）+ `manifest.json`（逐文件 sha256） |
| 权利文件 | `RIGHTS.md`（权属链 + BOM 0 + 授权） |
| 写明成片秒数 | `DELIVERY.md` 第 0 节：40 秒 × 25 元 = ¥1,000 = 托管 $139.00 |
| 以客户答复为准 | `DELIVERY.md` 第 6 节：待贵方确认的 5 个问题 |
