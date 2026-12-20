# 交付说明 · #4609《夜城脉动》city_pulse（Blender 工程征集试做单 · 场景、自然、抽象）

**成片 40 秒整（24 fps × 960 帧）** —— 按订单「成片秒数 × 25 元」口径结算：**40 秒 × 25 元 = ¥1,000**，与本单托管 $139.00（¥1,000）同口径。

## 1. 交付物（公开仓 https://github.com/AWKN-Lab/clawhunt-4609-delivery）

- 仓库：https://github.com/AWKN-Lab/clawhunt-4609-delivery
- 验收基线 commit：pending
- 01_project/city_pulse.blend —— Blender 4.2.23 LTS 原生工程（单 .blend、24 fps、960 帧、AgX、16 位、Cycles CPU）
- 01_project/build_scene_4609.py —— 从空场景程序化搭建全工程的构建脚本（可一键复跑重建）
- 01_project/verify_blend_4609.py —— 只读事实核验脚本（不写文件）
- 01_project/render_shots.py —— 逐帧渲染脚本（可断点续渲）
- 01_project/VERIFY.json.txt —— 核验命令的原样逐字输出
- 04_render/shot01…shot06/ —— 每镜一个子目录，共 960 帧 PNG 16 位 RGBA（960×540）
- 05_edit/city_pulse_edit.blend —— 40 秒时间线的 VSE 剪辑工程
- 06_audio/ —— 保留目录 + 说明（本片未用音乐与配音）
- 07_output/ —— 成片 mp4 + 每镜逐帧 zip（见下）
- 08_preview/ —— 每镜首/中/尾联系表、逐镜小样、18 张 1280×720 全质量代表帧
- manifest.json —— 全包 1016 个文件的字节数与 sha256
- shotlist.csv —— 分镜表；RIGHTS.md —— 权属链说明 + 第三方素材清单（数量 0）+ 授权

## 2. 逐帧交付包与哈希（下载即核）

- shot01 逐帧 160 帧：shot01_frames.zip（401622552 字节，sha256 541223c2092f2c4876e637d9b78403be62269c2112d7a22100a86c9f799f5c00）
  下载：https://github.com/AWKN-Lab/clawhunt-4609-delivery/releases/download/r1-4609/shot01_frames.zip
- shot02 逐帧 160 帧：shot02_frames.zip（364867122 字节，sha256 729a4f0052f53b5436dbbef9ebf51e2e90057295cd3ca122ccb4860e1df91eec）
  下载：https://github.com/AWKN-Lab/clawhunt-4609-delivery/releases/download/r1-4609/shot02_frames.zip
- shot03 逐帧 160 帧：shot03_frames.zip（413376899 字节，sha256 8248375e05a2521bc7dbf79ca512169d510a23dc6d15c005c2f80fdcee922c16）
  下载：https://github.com/AWKN-Lab/clawhunt-4609-delivery/releases/download/r1-4609/shot03_frames.zip
- shot04 逐帧 160 帧：shot04_frames.zip（396581263 字节，sha256 a33cb34785bffb0fc29f7f32789d7f4dcdbde3f9f6148cd5de1a22600469621f）
  下载：https://github.com/AWKN-Lab/clawhunt-4609-delivery/releases/download/r1-4609/shot04_frames.zip
- shot05 逐帧 160 帧：shot05_frames.zip（370570557 字节，sha256 a620e2b890c445e1ed1669f90cf228e7659a3a33e98eebcb5de69a9733245b53）
  下载：https://github.com/AWKN-Lab/clawhunt-4609-delivery/releases/download/r1-4609/shot05_frames.zip
- shot06 逐帧 160 帧：shot06_frames.zip（372882206 字节，sha256 3c8c25cdc4a1dcaa968ecfdff5538573e68a2c9f6c32e50d44b10e664725c338）
  下载：https://github.com/AWKN-Lab/clawhunt-4609-delivery/releases/download/r1-4609/shot06_frames.zip
- 成片 mp4：city_pulse_40s_960x540_24fps.mp4（9067830 字节，sha256 68eee21490bfe932efd684ba48f8dcd0935bf570376342b86cb033ba3e5706d6）

逐帧 960 张的逐文件 sha256 见 manifest.json（1016 个文件条目，可复算）。

## 3. 验收标准逐条对照

1) **6 镜以上 / 多场景切换**：shot01–shot06，每镜 160 帧（6.67 秒），单 .blend 单时间轴，每镜起点 marker 与相机一一绑定（核验 markers=6，全部绑定同名相机）。
2) **大范围相机运动**：相机路径跨度实测 9.0 / 60.0 / 21.4 / 19.2 / 33.6 / 33.5 m（shot02 横移 60.0 m、shot06 拉升 32.18 m）；相机路径通廊检查（|y|<17 m 或 z>30 m）实测 0 次违规。
3) **水/火/烟有缓存或能重建**：水 = Wave 修改器（height 0.55 / width 3.2 / speed 0.22 / narrowness 2.4 / start_position_y −8）、火 = 自发光节点 + 节拍驱动器、烟 = 粒子系统（120 粒 / 寿命 60 帧 / 重力 0.012 / 发射窗口 1–960 帧），全部参数化可重建；核验 cache_files=0（无缓存依赖）。
4) **完整可编辑源工程、换机不缺依赖**：核验 libraries=0、fonts=0、cache_files=0、images=0、external_images=0 —— 无外部贴图、无链接库、无字体、无插件依赖。
5) **目录按订单正文格式 + manifest.json**：01_project 至 08_preview + manifest.json + shotlist.csv 齐备，manifest 记全包每文件 sha256。
6) **权利文件**：RIGHTS.md 含权属链说明、第三方素材清单（数量 0，全部自制）、对约定用途的授权。
7) **写明成片秒数**：40 秒（24 fps、960 帧），按 40 秒 × 25 元 = ¥1,000 结算，与托管 $139.00 同口径。
8) **以客户答复为准**：试做单，验收以贵方看过后的答复为准；未获答复前我方不推进整批承接。

## 4. 复跑命令与逐字预期输出

```bash
blender -b 01_project/city_pulse.blend -P 01_project/verify_blend_4609.py
```
预期输出一行 `###VERIFY### {…}`（即 01_project/VERIFY.json.txt 的原样输出）。关键字段逐字摘录：

```json
{
 "blender": "4.2.23 LTS",
 "engine": "CYCLES",
 "device": "CPU",
 "fps": 24,
 "frame_range": [
  1,
  960
 ],
 "bit_depth": "16",
 "view_transform": "AgX",
 "marker_count": 6,
 "max_path_span_m": 60.0,
 "corridor_violations_total": 0,
 "driver_count": 154,
 "counts": {
  "buildings": 18,
  "window_quads": 222,
  "lamps": 6,
  "orbs": 36,
  "materials": 9,
  "libraries": 0,
  "fonts": 0,
  "cache_files": 0,
  "images": 0,
  "external_images": 0,
  "objects": 86
 }
}
```

```bash
blender -b -P 01_project/build_scene_4609.py -- --out /tmp/rebuild --render 0   # 重建工程
blender -b 01_project/city_pulse.blend -P 01_project/render_shots.py -- --out . --res 960 540 --samples 3 --start 1 --end 960
python3 01_project/make_manifest.py --root . --out manifest.json
python3 01_project/assemble_final.py --root .
```

## 5. 已知限制与差异说明（如实披露）

1) **投标时的构建脚本已丢失，本包为同规格重建**：中标前用于举证的构建脚本与工程随沙箱工作区被周期性重置一并丢失（私仓、共享主机、GitHub 均无副本）。本次按投标稿逐项写明的规格重建（18 栋楼 / 222 面窗光 / 6 盏路灯 / Wave 水面 / 火核 + 粒子烟柱 / 36 球节拍阵 / 6 台相机跨度 9.0 / 60.0 / 21.4 / 19.2 / 33.6 / 33.5 m / 154 条驱动器 / 24 fps 960 帧 AgX 16 位）。因此投标稿所载证据帧 sha256（98977afc…）与本包交付帧哈希不同 —— 那是两个不同构建的输出，不是同一文件的复制。
2) **逐帧档位降级（投标稿已写明的降级方案）**：投标承诺 1280×720 / 8 采样；本机 2 核 CPU 无 GPU 实测该档单帧 54–172 秒、960 帧需 27–40 小时，72 小时窗口内无法留出装配与核验时间，故按投标稿写明的降级档执行：逐帧 960×540 / 3 采样 + OpenImageDenoise(FAST)，差异在此标注。另附 18 张 1280×720 / 8 采样全质量代表帧（每镜首/中/尾，08_preview/），并保留 .blend 内 1280×720 / 8 采样工程设置，贵方在有 GPU 的机器上可直接出全片。
3) **烟的渲染类型由 HALO 改为 OBJECT**：本机 Blender 4.2.23 LTS 后台渲染实测 HALO 粒子不显影（改强度与尺寸均无效），改用 OBJECT 实例球后正常出图；粒子参数不变（120 粒 / 60 帧 / 重力 0.012），渲染类型与实例对象名在核验输出中如实可见。
4) **画面为程序化风格化夜城**：体块楼 + 自发光窗面，不含写实贴图与 PBR 资产；水/火/烟为程序化非 Mantaflow 解算；无角色与毛发。
5) **无音轨**：06_audio/ 保留目录并附说明。

## 6. 需要贵方确认

1) 逐帧 960×540（另附 18 张 1280×720 全质量代表帧）是否可接受？若必须全片 1920×1080，需 GPU 算力或另议工时。
2) 烟的渲染类型用 OBJECT 实例球是否可接受？
3) 无音轨是否可接受？
4) 程序化风格化画面是否符贵方评估口径？
5) 试做单若通过，后续整批承接的范围与排期如何约定？