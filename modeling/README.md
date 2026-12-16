# T71 建模与相机脚本

从仓库根目录的 [SoulSociety.blend](../SoulSociety.blend) 开始编辑。场景已经包含这些模块的制作结果。脚本适合查阅几何生成逻辑、提取局部工具、核对相机轨迹和比较修改前后的效果。

**请勿在完成版上批量调用 `build(scene)`。** 原制作流程以较早版本的场景为输入，部分操作会删除旧网格、移动建筑或改写材质。早期工程已清理，无法用这组脚本从空场景重建全城。保留文件名中的版本号，是为了让模块间的导入、对象名和自定义属性保持对应。

## 按场景查找

| 部位 | 主模块与复用组件 | 关注点 |
| --- | --- | --- |
| 白道门、流魂街 | [gate67](gate67.py)、[street69](street69.py)、[perimeter70](perimeter70.py) | 升门材质、店铺与门槛、环墙和道路边界 |
| 门内街巷 | [maze71](maze71.py)、[inner70](inner70.py)、[legacy71](legacy71.py) | `LOTS` 院界、`street_floor` 铺石、`verify_bounds` 道路净空 |
| 外城与民居 | [precinct71](precinct71.py)、[precinct70](precinct70.py)、[houses70](houses70.py)、[city_core66](city_core66.py) | 街坊分区、院落朝向、屋顶与批量网格 |
| 忏罪宫与街区建筑 | [palace71](palace71.py)、[architecture68](architecture68.py)、[city69](city69.py) | `gallery`、`masonry`、台阶、塔身退台与雨痕 |
| 双殛之丘与高桥 | [ground68](ground68.py)、[hill67](hill67.py)、[art68](art68.py)、[timber69](timber69.py) | 岩台主轴、桥面衔接、台上地标与木材表面 |
| 岩壁与地表 | [stone71](stone71.py)、[stone69](stone69.py)、[field69](field69.py)、[patina68](patina68.py) | `sculpt`、`finish`、岩脚约束、细部纹理与风化 |
| 山脊与植被 | [ridge71](ridge71.py)、[ridge69](ridge69.py)、[nature68](nature68.py) | 末帧山脊轮廓、树根接地与种植分布 |
| 运镜与升门 | [flight](flight.py)、[make_camera](make_camera.py) | 相机路线、朝向、对焦距离、升门时序与贝塞尔曲线 |

## 读取与检查

建议使用 Blender 4.5.15 LTS 自带的 Python。除 `flight.py` 等纯计算模块外，多数脚本依赖 Blender 的 `bpy`、`mathutils` 或 `bmesh`。从仓库根目录执行下面的命令，可在 11 个时点比较相机位置、方向、焦距、对焦距离和白道门高度。脚本会恢复时间线位置，不渲染，也不保存工程。

```sh
blender -b --factory-startup --disable-autoexec SoulSociety.blend --python-exit-code 1 --python modeling/make_camera.py
```

要检查局部模型，先在 Blender 打开工程，然后在 Python 控制台逐行执行以下示例。第一行将本目录加入模块搜索路径，导入模块后，最后两行读取门内街巷与山脊的校验结果。

```python
import bpy, sys
sys.path.insert(0, bpy.path.abspath("//modeling"))
import maze71, ridge71
maze71.verify_bounds(bpy.context.scene)
ridge71.verify(bpy.context.scene)
```

六个直接参与 T71 更新的模块依次为 `precinct71`、`maze71`、`legacy71`、`palace71`、`stone71` 和 `ridge71`。它们的 `verify(scene)` 在本仓库工程上通过了检查。检查条件针对原有对象名称、尺度和几何布局，修改设计后需要相应复核。

## 复用运镜

- [flight.py](flight.py) 的 `POINTS` 控制位置，`LOOK` 控制朝向和对焦距离。`sample(t)` 返回 3 × 4 的相机世界变换矩阵和对焦距离，`gate(t)` 返回门的高度。时间单位为秒，帧号换算为 `t = (frame - 1) / 24`。
- [make_camera.py](make_camera.py) 保留了原曲线写入逻辑，移除了依赖旧场景的自动迁移与存盘操作。若要重新写入动画，先另存工作副本。只有显式调用 `make_camera.bind(bpy.context.scene, replace_existing=True)` 才会替换相机、镜头数据和门体的已有动画。
- [ridge69.py](ridge69.py) 内置了原第 1080 帧的参考矩阵与镜头焦距，供两份山脊脚本共用。改变运镜后，山脊检查仍使用原机位，便于同角度比较。
