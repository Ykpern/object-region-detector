# Object Region Detector

Binary segmentation offers a compact way to explain how neighbouring pixels form distinct regions. This detector identifies components and then describes their shape.

[![Tests](https://github.com/Ykpern/object-region-detector/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/object-region-detector/actions/workflows/tests.yml)

## Connectivity and geometry

The region detector groups connected foreground pixels and filters by minimum area. The independent descriptor module performs four-neighbour flood fill, counts exposed edges as perimeter and calculates bounding box and centroid from component coordinates.

Four-neighbour connectivity separates diagonally touching pixels. Perimeter counts exposed cell edges, while box and centroid are derived from coordinates; these are descriptors of a binary mask, not object recognition labels.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`connected_components.py`](connected_components.py) | Find connected foreground areas | `regions` |
| [`image_evaluation.py`](image_evaluation.py) | Component shape inventory (scenario orchestration) | `base_run`, `run` |
| [`shape_descriptors.py`](shape_descriptors.py) | Calculate geometry descriptors | `components`, `analyze` |

## Find shapes in a small binary grid

The fixture contains two binary images with a minimum area of two pixels. The accepted components total two, and geometry includes a three-pixel region with perimeter eight.

`images` contains rectangular arrays of foreground/background values; `minimum_area` filters small components.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Number of retained regions | `2` | `total_regions` |
| Per-image region geometry | 2 items; first: `[{"area": 3, "perimeter": 8, "bbox": [0, 0, 1, 1], "centroid": [0.3333333333333333, 0.3333333333333333]}]` | `engineering_analysis.images` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/object-region-detector.git
cd object-region-detector
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Add a disconnected foreground pixel and then connect it to an existing component; compare the area, perimeter and bounding box.

## Model assumptions and limits

This is binary connected-component analysis, not a neural object detector, image classifier or robust photographic segmentation.

## Algorithm verification

[`test_shape_descriptors.py`](test_shape_descriptors.py) checks the sample invariants, including:

```python
self.assertEqual(report['images'][0][0]['area'], 3)
self.assertEqual(report['images'][0][0]['perimeter'], 8)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_connected_components.py
python test_image_evaluation.py
python test_server.py
python test_shape_descriptors.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
