# T71 modeling and camera scripts

[Back to the project](../README.md) · [Open the scene file](../SoulSociety.blend)

Start with `SoulSociety.blend` in the repository root. It already contains the geometry, materials and animation produced by these modules. Use the scripts to study how the scene was built, reuse individual tools and compare edits against the original camera path.

**Do not run the full sequence of `build(scene)` calls on the finished model.** Some steps delete meshes, move buildings or overwrite materials. They depend on earlier scenes that are no longer available, so these scripts cannot rebuild the entire city from an empty file. The version numbers in filenames preserve the original module imports and help match code to object names and custom properties.

## Find a module by location

| Area | Modules | What to look for |
| --- | --- | --- |
| White Road Gate and Rukongai | [gate67](gate67.py), [street69](street69.py), [perimeter70](perimeter70.py) | Materials on the rising gate, shopfronts, thresholds, perimeter walls and road edges |
| Streets inside the gate | [maze71](maze71.py), [inner70](inner70.py), [legacy71](legacy71.py) | Courtyard boundaries in `LOTS`, paving in `street_floor` and road clearance in `verify_bounds` |
| Outer districts and houses | [precinct71](precinct71.py), [precinct70](precinct70.py), [houses70](houses70.py), [city_core66](city_core66.py) | District layout, courtyard orientation, roofs and mesh batching |
| Senzaikyū and surrounding buildings | [palace71](palace71.py), [architecture68](architecture68.py), [city69](city69.py) | `gallery`, `masonry`, stairs, the tower’s stepped profile and rain streaks |
| Sōkyoku Hill and the high bridge | [ground68](ground68.py), [hill67](hill67.py), [art68](art68.py), [timber69](timber69.py) | Plateau alignment, the transition from bridge deck to summit, landmarks and timber surfaces |
| Cliffs and ground surfaces | [stone71](stone71.py), [stone69](stone69.py), [field69](field69.py), [patina68](patina68.py) | `sculpt`, `finish`, constraints at the foot of the cliff, surface detail and weathering |
| Ridges and vegetation | [ridge71](ridge71.py), [ridge69](ridge69.py), [nature68](nature68.py) | The mountain silhouette in the final frame, tree placement and root contact with the terrain |
| Camera and gate animation | [flight](flight.py), [make_camera](make_camera.py) | Camera path, orientation, focus distance, gate timing and Bézier curves |

## Run the checks

Use the Python interpreter bundled with Blender 4.5.15 LTS. Most modules import `bpy`, `mathutils` or `bmesh`. For numerical work, `flight.py` also runs in a standalone Python environment with NumPy.

### Camera and gate

From the repository root, run the following command with `blender` on your system path.

```sh
blender -b --factory-startup --disable-autoexec SoulSociety.blend --python-exit-code 1 --python modeling/make_camera.py
```

The script compares the camera position, orientation, focal length, focus distance and gate height against the reference animation at 11 points along the route. It restores the playhead position and exits without rendering or saving the scene.

### Geometry

Open the scene in Blender and enter these lines in the Python Console. They add the modeling directory to the module search path, import the relevant modules and check the streets inside the gate and the mountain skyline.

```python
import bpy, sys
sys.path.insert(0, bpy.path.abspath("//modeling"))
import maze71, ridge71
maze71.verify_bounds(bpy.context.scene)
ridge71.verify(bpy.context.scene)
```

The six modules used for the T71 update were `precinct71`, `maze71`, `legacy71`, `palace71`, `stone71` and `ridge71`, in that order. Each module's `verify(scene)` check passed on the published scene. These checks assume the original object names, dimensions and layout. Review those assumptions when you change the design.

## Reuse the camera path

- In [flight.py](flight.py), `POINTS` controls camera position and `LOOK` controls orientation and focus distance. `sample(t)` returns a 3 × 4 camera transform in world space and the focus distance. `gate(t)` returns the gate height. Time is in seconds, with `t = (frame - 1) / 24`.
- [make_camera.py](make_camera.py) retains the original curve-writing logic. It no longer migrates older scenes or saves files automatically. **Save a working copy before replacing keyframes.** Calling `make_camera.bind(bpy.context.scene, replace_existing=True)` explicitly replaces the existing animation on the camera object, its data and the gate.
- [ridge69.py](ridge69.py) stores the reference camera matrix and focal length from frame 1080. Both ridge modules use that fixed viewpoint so you can compare the skyline before and after a change, even if you move the camera.
