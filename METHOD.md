# Repeat the cross-tool comparison

The comparison used the same five 3MF inputs on macOS arm64 on November 28, 2026. The result JSON contains input hashes and measurements for 20 open-source runs plus six 3D Converter runs. All successful exports were measured as binary STL with [the repository inspector](scripts/inspect_stl.py).

STL coordinates have no declared unit. `dimensions_mm` reports raw XYZ spans under the convention that each STL coordinate unit is one millimeter. Counts and dimensions cover the emitted triangles. Edge counts join vertices at exactly equal coordinates. Signed volume is reported for outputs with two uses per edge and no zero-area triangles. Overlapping closed shells contribute their individual signed volumes.

The `required-extension` fixture declares an unrecognized extension in the model root. The 3MF Core specification directs editors and manufacturing devices to stop when they lack a required extension. The table records whether each tested pipeline produced an STL. [3MF Core specification](https://github.com/3MFConsortium/spec_core/blob/master/3MF%20Core%20Specification.md)

The ripple vase contains one tall vase on plate 1 and two instances of a bud vase on plate 2. The web converter was run once per plate. Each open-source runner requested the full build. For the Blender export, 15,744 facets had the same three vertex coordinates as another facet, and 23,616 edges had more than two uses.

## 3D Converter

Upload a fixture to the live [3MF to STL converter](https://3dconverter.org/convert/3mf-to-stl) and choose the full build or the plate listed in the data. Keep binary STL encoding. This was tested in Chromium 151.0.7922.34. [Browser observations](results/bundled-fixtures-2026-11-28.json)

## Blender 5.2.0 LTS with ThreeMF_io 2.7.3

Extract the extension ZIP into a folder containing `__init__.py`. The runner starts with an empty metric scene at 0.001 meters per Blender unit, uses the extension's standard import operator, and writes binary STL with one output coordinate unit per millimeter. [ThreeMF_io 2.7.3 release](https://github.com/Clonephaze/3MF-Blender-Add-on---Maintained/releases/tag/v2.7.3)

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python scripts/run_blender.py -- /path/to/extracted-extension \
  fixtures/inch-box.3mf /tmp/blender-inch-box.stl
```

## Three.js 0.185.1

The runner uses `ThreeMFLoader` and `STLExporter` with a DOM parser from LinkeDOM. It updates scene world matrices before export. This was run on Node.js 24.8.0.

```sh
npm install --no-save --no-package-lock three@0.185.1 linkedom@0.18.12
node scripts/run_three.mjs fixtures/inch-box.3mf /tmp/three-inch-box.stl
```

## Assimp 6.0.6

Use the native shared library for your OS from the release. The wrapper imports with `aiProcess_Triangulate`, then writes the `stlb` format with Assimp's C export API. This was tested with the official macOS arm64 library. [Assimp 6.0.6 release](https://github.com/assimp/assimp/releases/tag/v6.0.6)

```sh
python3 scripts/run_assimp.py /path/to/libassimp.6.0.6.dylib \
  fixtures/inch-box.3mf /tmp/assimp-inch-box.stl
```

## trimesh 5.2.2

Run this inside a Python 3.12 virtual environment. The wrapper loads the scene with trimesh defaults and exports its combined mesh.

```sh
python3 -m pip install trimesh==5.2.2 numpy==2.5.5 lxml==6.2.0 networkx==3.7 pillow==13.0.0
python3 scripts/run_trimesh.py fixtures/ripple-vase-set.3mf /tmp/trimesh-vases.stl
```

To repeat the root-path diagnostic, make a copy of a synthetic package, rename the ZIP member `3D/part.model` to `3D/3dmodel.model`, and update the relationship `Target` in `_rels/.rels` to `/3D/3dmodel.model`. Keep the model XML and every other entry byte-for-byte. Rerun the same command with the repackaged input. Both the original-file runs and diagnostic measurements are in the [results JSON](results/cross-tool-3mf-to-stl-2026-11-28.json).
