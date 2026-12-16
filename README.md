# 雨过白道门 · T71

用 Blender 制作的《BLEACH》尸魂界三维环境漫游。镜头从流魂街穿过白道门，绕过两道院墙后升空，俯瞰瀞灵廷。经过忏罪宫时，镜头边转弯边下降，沿高桥抵达双殛之丘。

**45 秒 · 24 fps · 1,080 帧 · 一镜到底**

[![瀞灵廷全景，双殛之丘与忏罪宫之间的高桥](gallery/F0478.jpg)](gallery/F0478.jpg)

*第 478 帧 · 19.88 秒 · 从内街升空，环城街区、双殛之丘与忏罪宫进入同一画面。*

[下载与打开](#下载与打开) · [建模脚本索引](modeling/README.md) · [渲染设置](#渲染设置)

## 镜头选帧

六张图均由 T71 成片的 16 位 PNG 源帧转存为 JPEG，保留 2560 × 1440 原始构图。点击图片可查看大图，帧号与 Blender 时间线一致。

| 第 1 帧 · 流魂街 | 第 92 帧 · 白道门 |
| --- | --- |
| [![雨后的茶铺与流魂街](gallery/F0001.jpg)](gallery/F0001.jpg) | [![白道门外的石灯与门板](gallery/F0092.jpg)](gallery/F0092.jpg) |
| **第 194 帧 · 门内第一院** | **第 752 帧 · 高桥** |
| [![白墙、石灯和积水倒影](gallery/F0194.jpg)](gallery/F0194.jpg) | [![沿桥面接近双殛之丘](gallery/F0752.jpg)](gallery/F0752.jpg) |

[![双殛之丘的收尾画面](gallery/F1080.jpg)](gallery/F1080.jpg)

*第 1080 帧 · 44.96 秒 · 镜头在双殛之丘停稳。*

## 下载与打开

本仓库提供可编辑的 [SoulSociety.blend](SoulSociety.blend)。场景包含网格、材质、灯光、相机动画和 72 张内嵌图像。无需额外的素材目录、建模脚本或 Blender 插件。

先安装 [Git LFS](https://git-lfs.com/)，再在终端执行以下命令。

```sh
git clone https://github.com/Durixas/SoulSociety-Blender.git
cd SoulSociety-Blender
git lfs install --local
git lfs pull
git lfs fsck
```

工程文件大小为 **1,332,872,786 字节**。如果本地文件只有数百字节，说明下载到的是 Git LFS 指针。请在仓库目录中执行上面的 LFS 命令获取完整文件。

1. 用 Blender 4.5.15 LTS 打开 `SoulSociety.blend`，将时间线定位到第 1 帧。
2. 在 3D 视图中按小键盘 `0` 切换到相机视图，按空格播放。也可以跳到[选帧](#镜头选帧)标注的位置查看构图。
3. 工程包含整座城市和远山森林，首次读取需要一些时间。检查运镜时建议使用实体着色模式。

## 建模脚本

[建模脚本索引](modeling/README.md)按街巷、建筑、地貌、植被和相机列出核心模块与检查方法。后续修改请从 `SoulSociety.blend` 开始。建模脚本包含多轮增量操作，直接在完成版上批量运行 `build()` 会破坏已有布局。

## 渲染设置

| 项目 | 设置 |
| --- | --- |
| 时间线 | 1–1080 帧，24 fps |
| 画面 | 工程默认 3840 × 2160，成片使用 2560 × 1440，100% |
| 渲染 | Cycles，AgX，最多 192 采样，自适应阈值 0.018，OpenImageDenoise |
| 相机 | 22 mm，景深，180° 快门 |
| 成片输出 | 16 位 RGB PNG 序列，HEVC Main 10，BT.709，CRF 14 |

## 素材来源

这是基于久保带人《BLEACH》制作的非官方同人场景。下列许可仅适用于对应的素材。

- 模型、纹理与环境光来自 [Poly Haven](https://polyhaven.com/license)，采用 CC0 许可。
- 远山地貌参考美国地质调查局的 [USGS 3DEP 高程数据](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3)，数据区块为 `n38w120`，属于公共领域。
- 详细素材记录已保存在 Blender 工程的文本数据块中。

## 工程校验

```text
be448019faaa819748ad30ec7db956ffeb06c2dbf67fb868b621aea2eb37a18c  SoulSociety.blend
```
