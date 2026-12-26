# Object Region Detector

[![Tests](https://github.com/Ykpern/object-region-detector/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/object-region-detector/actions/workflows/tests.yml)

Binary segmentation offers a compact way to explain how neighbouring pixels form distinct regions. This detector identifies components and then describes their shape.

## How it works

The region detector groups connected foreground pixels and filters by minimum area. The independent descriptor module performs four-neighbour flood fill, counts exposed edges as perimeter and calculates bounding box and centroid from component coordinates.

### Flood-fill shape analysis

The descriptor module explores four-neighbour connected foreground pixels and retains components that satisfy the minimum area.

```mermaid
flowchart TD
    A["Binary image"] --> B["Build set of unseen foreground pixels"]
    B --> C{"Unseen pixels remain?"}
    C -->|No| M["Return retained shape descriptors"]
    C -->|Yes| D["Seed queue with one unseen pixel"]
    D --> E{"Flood-fill queue empty?"}
    E -->|No| F["Pop pixel"]
    F --> P["Inspect next neighbour"]
    P --> G{"Neighbour is unseen foreground?"}
    G -->|Yes| H["Queue neighbour and mark seen"]
    G -->|No| I["Count edge if outside image or background"]
    H --> N{"More neighbours?"}
    I --> N
    N -->|Yes| P
    N -->|No| E
    E -->|Yes| J["Calculate area, perimeter, centroid and bounds"]
    J --> K{"Meets minimum area?"}
    K -->|Yes| L["Keep component"]
    K -->|No| C
    L --> C
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/object-region-detector.git
cd object-region-detector
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`images` contains rectangular arrays of foreground/background values; `minimum_area` filters small components.

| Field | Shape in the fixture |
| --- | --- |
| `minimum_area` | integer |
| `images` | array (2 items; array) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "minimum_area": 2,
  "images": [
    [
      [
        1,
        1,
        0
      ],
      [
        1,
        0,
        1
      ]
    ],
    [
      [
        1,
        1,
        0
      ],
      [
        0,
        0,
        0
      ]
    ]
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `total_regions` | Number of retained regions | `2` |
| `engineering_analysis.images` | Per-image region geometry | 2 items; first: `[{"area": 3, "perimeter": 8, "bbox": [0, 0, 1, 1], "centroid": [0.3333333333333333, 0.3333333333333333]}]` |

The `engineering_analysis` section comes from `shape_descriptors.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a disconnected foreground pixel and then connect it to an existing component; compare the area, perimeter and bounding box.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`connected_components.py`](connected_components.py) | Find connected foreground areas. |
| [`image_evaluation.py`](image_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`shape_descriptors.py`](shape_descriptors.py) | Calculate geometry descriptors. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `shape_descriptors.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_shape_descriptors.py`](test_shape_descriptors.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['images'][0][0]['area'], 3)
self.assertEqual(report['images'][0][0]['perimeter'], 8)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_connected_components.py
python test_image_evaluation.py
python test_server.py
python test_shape_descriptors.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is binary connected-component analysis, not a neural object detector, image classifier or robust photographic segmentation.
