# After the Rain at the White Road Gate · T71

**A single-take flythrough of Soul Society from *BLEACH*, created in Blender.**

45 seconds · 24 fps · 1,080 frames

The camera leaves Rukongai, passes through the White Road Gate and weaves around two courtyard walls. It rises above the rooftops of the Seireitei, then turns past the Senzaikyū and descends onto the bridge to Sōkyoku Hill.

[![Aerial view of the Seireitei, with the bridge connecting Sōkyoku Hill and the Senzaikyū](gallery/F0478.jpg)](gallery/F0478.jpg)

*Frame 478 · 19.88 s · The camera clears the rooftops, revealing the city's concentric streets, Sōkyoku Hill and the Senzaikyū.*

[Open the scene](#open-the-scene) · [Modeling and camera scripts](modeling/README.md) · [Render settings](#render-settings)

## Selected frames

These six JPEGs come from the final 16-bit PNG sequence. Click any image to view it at 2560 × 1440. Frame numbers match the Blender timeline.

| Frame 1 · Rukongai | Frame 92 · White Road Gate |
| --- | --- |
| [![Teahouses along a rain-soaked street in Rukongai](gallery/F0001.jpg)](gallery/F0001.jpg) | [![Stone lanterns flanking the White Road Gate](gallery/F0092.jpg)](gallery/F0092.jpg) |
| **Frame 194 · First courtyard** | **Frame 752 · The high bridge** |
| [![White walls and a stone lantern reflected in puddles](gallery/F0194.jpg)](gallery/F0194.jpg) | [![Looking across the bridge toward Sōkyoku Hill](gallery/F0752.jpg)](gallery/F0752.jpg) |

[![The final view from the summit of Sōkyoku Hill](gallery/F1080.jpg)](gallery/F1080.jpg)

*Frame 1080 · 44.96 s · The camera comes to rest on Sōkyoku Hill.*

## Open the scene

[SoulSociety.blend](SoulSociety.blend) contains the editable meshes, materials, lighting, camera animation and all 72 packed images. You can open it without an external asset folder, setup scripts or Blender add-ons.

Install [Git LFS](https://git-lfs.com/), then run these commands in a terminal.

```sh
git clone https://github.com/Durixas/SoulSociety-Blender.git
cd SoulSociety-Blender
git lfs install --local
git lfs pull
git lfs fsck
```

The full `.blend` file is **1,332,872,786 bytes**. If your copy is only a few hundred bytes, you have a Git LFS pointer. Run the three `git lfs` commands above from the repository root to download and verify the scene.

1. Open `SoulSociety.blend` in **Blender 4.5.15 LTS** and go to frame 1.
2. In the 3D Viewport, press `Numpad 0` to enter camera view and `Spacebar` to play. To inspect a composition, jump to one of the [selected frames](#selected-frames).
3. The city and surrounding forests can take time to load. Use Solid viewport shading for smoother playback while reviewing the camera move.

## Modeling scripts

Start edits from the finished `.blend` file. The [script guide](modeling/README.md) maps each part of the scene to the modules that built it and explains how to run the geometry and camera checks.

**Do not run all the `build()` functions on the finished scene.** They apply incremental changes to earlier layouts and can overwrite parts of the current model.

## Render settings

| Parameter | Setting |
| --- | --- |
| Timeline | Frames 1–1080 at 24 fps |
| Resolution | 3840 × 2160 in the scene file, 2560 × 1440 at 100% for the final film |
| Renderer | Cycles, AgX, up to 192 samples, adaptive noise threshold of 0.018, OpenImageDenoise |
| Camera | 22 mm lens, depth of field, 180° shutter |
| Output | 16-bit RGB PNG sequence encoded as HEVC Main 10, BT.709, CRF 14 |

## Asset credits

This is an unofficial fan project based on Tite Kubo's *BLEACH*. The licenses below apply only to the assets listed.

- Models, textures and environment lighting come from [Poly Haven](https://polyhaven.com/license) under CC0.
- The distant mountains use public-domain elevation data from the U.S. Geological Survey's [3D Elevation Program](https://data.usgs.gov/datacatalog/data/USGS%3A3a81321b-c153-416f-98b7-cc8e5f0e17c3), tile `n38w120`.
- The Blender file includes detailed source records in its text data-blocks.

## Scene checksum

SHA-256 for the full file after Git LFS checkout.

```text
be448019faaa819748ad30ec7db956ffeb06c2dbf67fb868b621aea2eb37a18c  SoulSociety.blend
```
