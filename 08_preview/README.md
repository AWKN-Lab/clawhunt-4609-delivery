# 08_preview/ — 联系表、逐镜小样与渲染核对图

## 内容

| 文件 | 内容 |
|---|---|
| `contact_sheet_6shots_first_mid_last.png` | 每镜首 / 中 / 尾帧联排联系表（6 行 × 3 列）——一眼看完六镜的构图与昼夜变化 |
| `shot01_preview.mp4` … `shot06_preview.mp4` | 逐镜低码率小样（每镜 160 帧 / 6.67 秒 / 24 fps），用于快速审片 |
| `keyframes_1280x720/` | 18 张 **1280×720 / 8 采样 / Cycles CPU / OIDN** 全质量代表帧（每镜首、中、尾），代表交付档位以外的画质上限 |

## 关于「同帧渲染核对图」

客户文档要求「同帧渲染核对图」＝用同一帧号在两张不同档位下比对，确认降级档没有走样：

- `keyframes_1280x720/` 中的每一张，在 `04_render/shotNN/frame_XXXX.png` 里有**同一帧号**的 960×540 / 3 采样版本；
- 两档逐帧对照即可核对：构图、光源、窗光密度、粒子位置一致，差别只在采样数与分辨率（交付档位差异已在 DELIVERY.md 第 5 节如实标注）。

## 逐帧完整集在哪里

`04_render/shotNN/frame_XXXX.png` 共 960 帧 PNG 16 位（960×540），已按镜打包为 `07_output/shotNN_frames.zip`（6 个附件，sha256 见交付正文与 manifest.json）。
