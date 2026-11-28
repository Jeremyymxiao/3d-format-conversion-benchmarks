# 3D Format Conversion Benchmarks

Download 3MF fixtures and compare measured STL exports from 3D Converter. The first benchmark covers unit conversion, saved print plates, negative parts, and cases that returned warnings or stopped before export.

[Published 3MF to STL benchmark](https://3dconverter.org/blog/3mf-to-stl-benchmark) · [3MF to STL converter](https://3dconverter.org/convert/3mf-to-stl)

## Bundled fixtures

These six cases were run through the live converter on November 28, 2026, in Chromium 151. Each downloaded binary STL was reopened with the [STL inspector](scripts/inspect_stl.py).

| Input | Export scope | Observed result |
| --- | --- | --- |
| [Inch box](fixtures/inch-box.3mf) | Full build | 12 triangles, 25.4 × 12.7 × 6.35 mm. |
| [Open box](fixtures/open-box.3mf) | Full build | STL with a warning, 11 triangles and 3 boundary edges. |
| [Required extension](fixtures/required-extension.3mf) | Full build | The converter stopped at an unknown required extension. |
| [Through-hole block](fixtures/through-hole.3mf) | Full build | 32 triangles. The closed output measured 912 mm³, down from 960 mm³. |
| [Ripple vase set](fixtures/ripple-vase-set.3mf) | Plate 1 | One tall vase, 15,744 triangles, 132 mm high. |
| [Ripple vase set](fixtures/ripple-vase-set.3mf) | Plate 2 | Two bud vases, 31,488 triangles, 78 mm high. |

The [browser results JSON](results/bundled-fixtures-2026-11-28.json) contains input SHA-256 hashes, the full Chromium version, and measurements from the downloads.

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
2. Choose the file in the [converter](https://3dconverter.org/convert/3mf-to-stl), select the listed export scope, and keep binary STL encoding. If offered **Export with missing cuts**, the historical engine result is **No STL**. Confirming that option produces a separate base-mesh export.
3. Download the STL and inspect its triangle count, dimensions in millimeters, and edge counts. The inspector runs on Python 3 with the standard library.

```sh
python3 scripts/inspect_stl.py /path/to/download.stl
```

Regenerate the four synthetic inputs with `python3 scripts/generate_fixtures.py`. The ripple vase set is the original [example from 3D Converter](https://3dconverter.org/samples/ripple-vase-set.3mf).

## License

The original fixtures, benchmark records, and scripts are available under the [MIT License](LICENSE). Linked third-party files retain their upstream terms.
