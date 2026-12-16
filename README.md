# 雨过白道门 · T71

用 Blender 制作的《BLEACH》尸魂界三维环境漫游。镜头从流魂街穿过白道门，绕过两道院墙后升空，俯瞰瀞灵廷。经过忏罪宫时，镜头边转弯边下降，沿高桥抵达双殛之丘。

**45 秒 · 24 fps · 1,080 帧 · 一镜到底**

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
2. 在 3D 视图中按小键盘 `0` 切换到相机视图，按空格播放。也可以直接跳到下表的帧号查看构图。
3. 工程包含整座城市和远山森林，首次读取需要一些时间。检查运镜时建议使用实体着色模式。

| 帧号 | 画面 |
| --- | --- |
| 1 | 流魂街，远处是白道门 |
| 207 | 进入瀞灵廷后的第一座院落 |
| 353 | 绕过白墙，准备升空 |
| 478 | 瀞灵廷全景与忏罪宫 |
| 709 | 下降至高桥入口上方 |
| 1080 | 双殛之丘收尾 |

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
