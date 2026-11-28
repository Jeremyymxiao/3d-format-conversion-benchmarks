# 3D Format Conversion Benchmarks

Five downloadable 3MF fixtures show how different exporters handle units, open meshes, required extensions, slicer cuts, and saved print plates. The benchmark includes the commands and raw measurements so you can rerun the comparison.

[Download all five fixtures](https://github.com/Jeremyymxiao/3d-format-conversion-benchmarks/releases/download/v1.0.0/3mf-benchmark-fixtures-v1.0.0.zip) · [Published 3MF to STL benchmark](https://3dconverter.org/blog/3mf-to-stl-benchmark) · [3MF to STL converter](https://3dconverter.org/convert/3mf-to-stl)

![STLs from the same through-hole fixture. 3D Converter preserves the hole and Three.js exports the cutter as a separate solid.](assets/3mf-to-stl-comparison.png)

## Bundled fixtures

### Cross-tool results

Measured on November 28, 2026. Dimensions are the raw STL coordinate spans read as millimeters. The Blender run used a millimeter scene. Plate numbers indicate selected scopes in the web converter. The open-source runners exported the full build wherever import succeeded.

| Input | What it tests | 3D Converter | Blender + ThreeMF_io | Three.js | Assimp | trimesh |
| --- | --- | --- | --- | --- | --- | --- |
| [Inch box](fixtures/inch-box.3mf) | Convert `unit="inch"` to millimeters | 25.4 × 12.7 × 6.35 | 25.4 × 12.7 × 6.35 | 1 × 0.5 × 0.25 | 1 × 0.5 × 0.25 | Root model path error |
| [Open box](fixtures/open-box.3mf) | Report an open boundary from a missing triangle | 11 triangles, 3 boundary edges, warning | 11 triangles, 3 boundary edges | 11 triangles, 3 boundary edges | 11 triangles, 3 boundary edges | Root model path error |
| [Required extension](fixtures/required-extension.3mf) | Handle an unknown `requiredextensions` namespace | Rejected | Warned, exported STL | Exported STL | Exported STL | Root model path error |
| [Through-hole block](fixtures/through-hole.3mf) | Subtract a cutter marked `negative_part` in slicer metadata | Through-hole, 32 triangles, 912 mm³ | Block + cutter, 24 triangles | Block + cutter, 24 triangles | Block + cutter, 24 triangles | Root model path error |
| [Ripple vase set](fixtures/ripple-vase-set.3mf) | Select saved print plates and retain instance placement | Plate 1: 15,744 triangles. Plate 2: 31,488 triangles. | Full build, 47,232 triangles, 15,744 coincident facets | Full build, 47,232 triangles | Full build, 47,232 triangles | Full build, 47,232 triangles |

These five fixtures target common mesh-to-STL edge cases. The [64-case benchmark](#slicer-and-format-compatibility) records other 3D Converter outcomes, including four 3MF Consortium positive cases that produced no STL and an OrcaSlicer cut blocked by collapsed triangles.

The trimesh importer looked for `3D/3dmodel.model`. The four synthetic packages use the OPC StartPart relationship in `_rels/.rels` to locate `/3D/part.model`, a valid model part name under the [3MF Core packaging rules](https://github.com/3MFConsortium/spec_core/blob/master/3MF%20Core%20Specification.md#chapter-2-parts-and-relationships). A diagnostic rerun changed only the filename and relationship target. All four then exported. The inch box kept its raw coordinates, the required-extension case exported, and the hole stayed filled.

Versions, settings, commands, fixture hashes, and downloaded STL measurements are available in the [method](METHOD.md) and [results JSON](results/cross-tool-3mf-to-stl-2026-11-28.json).

## Slicer and format compatibility

The November 23, 2026 benchmark ran 64 cases from 62 distinct inputs with 3D Converter revision `5c89e7b` on Node.js 22.22.2. The [complete case list](results/3mf-to-stl-v1.tsv) includes original download links, input hashes, export scope, and observed results.

| Input group | Pass | Warning | No STL | Example from the run |
| --- | ---: | ---: | ---: | --- |
| 3MF Consortium positive tests | 29 | 2 | 4 | An empty root model exported geometry from a child model. |
| 3MF Consortium negative tests | 6 | 1 | 8 | A missing model entry stopped conversion. |
| Slicer repository samples | 5 | 2 | 0 | The PrusaSlicer sample exported with 11 degenerate triangles. |
| Saved print plates | 2 | 2 | 0 | Plate 2 exported 6 objects in Bambu Studio's Stacker project and 5 repeated instances in the OrcaSlicer project. |
| Negative-part projects | 2 | 0 | 1 | One Bambu Studio cube cut removed 15,625 mm³. Collapsed triangles stopped a separate OrcaSlicer case. |
| **Total** | **44** | **7** | **13** | |

A pass means the converter reopened the STL and matched the triangle coordinates and winding to the mesh prepared for export. A warning means that comparison passed and the converter flagged a mesh issue or an omitted project feature. The Consortium's positive and negative labels describe its input conformance cases. Some negative cases still contain usable mesh geometry.

## Repeat a case

1. Download a bundled 3MF or use the `download_url` in the [historical case list](results/3mf-to-stl-v1.tsv). For a ZIP attachment, extract the 3MF whose SHA-256 matches the row.
2. Choose the listed scope and binary STL encoding in the [web converter](https://3dconverter.org/convert/3mf-to-stl), or run a tool using the [reproduction commands](METHOD.md). A historical engine case that offers **Export with missing cuts** reached its recorded **No STL** outcome before confirmation.
3. Read the downloaded mesh using Python 3. The inspector uses the standard library and counts a triangle as degenerate when its three stored vertices have zero area.

```sh
python3 scripts/inspect_stl.py /path/to/through-hole-converted.stl
```

```json
{
  "triangles": 32,
  "dimensions_mm": [12.0, 10.0, 8.0],
  "degenerate_triangles": 0,
  "boundary_edges": 0,
  "non_manifold_edges": 0,
  "signed_volume_mm3": 912.0
}
```

Regenerate the four synthetic inputs with `python3 scripts/generate_fixtures.py`. The ripple vase set is the original [example from 3D Converter](https://3dconverter.org/samples/ripple-vase-set.3mf).

## Contributing

If a 3MF fails or loses a feature, open an issue with a shareable sample, the application that created it, and the expected result. To add a conversion tool, open a pull request with its version, the exact command or settings, the fixture hash, and the inspector output.

## License

The original fixtures, benchmark records, and scripts are available under the [MIT License](LICENSE). Linked third-party files retain their upstream terms.
