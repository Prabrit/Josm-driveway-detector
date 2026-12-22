# Dataset & Tagging Schema

This directory holds the JOSM-exported vector GeoJSON layers used by `scripts/prepare_driveway_dataset.py` to generate `512×512` pixel training chips and ground-truth segmentation masks.

## Files in This Folder

| File | Description | Required Tag |
|---|---|---|
| `driveways.geojson` | Individual mapped driveway polygons inside your neighborhoods. | `nbcu:surface_type=driveway` |
| `training_area.geojson` | Closed outlines marking blocks where **every** driveway has been mapped. | `training_area=yes` |
| `test_area.geojson` *(optional)* | Closed outlines for a separate, held-out neighborhood used only for final evaluation. | `training_area=yes` |

---

## JOSM Tagging Schema

### 1. Driveways (`driveways.geojson`)
Each driveway should be drawn as a closed way with the following tags:

```text
nbcu:feature=surface_area
nbcu:surface_type=driveway
area=yes
```

* Closed `LineString` ways exported from JOSM are automatically converted into valid Shapely polygons by `prepare_driveway_dataset.py`.
* Open lines, standalone nodes/points, and untagged features are skipped automatically.

### 2. Training Areas (`training_area.geojson`)
Draw a closed outline around every city block or section where you have mapped **100% of the driveways**:

```text
training_area=yes
```

> **Why this matters:** Any unmapped neighboring house outside a `training_area=yes` polygon is masked as **ignore (`255`)** instead of background (`0`). That way, the model isn't penalized for finding a real driveway that you simply hadn't mapped yet.

---

## Mask Encoding Guide

Each generated image chip aligns with the **Web Mercator (`EPSG:3857`) Zoom 19** tile grid (`2×2` Mapbox Satellite tiles = `512×512` px). Every pixel in the corresponding PNG mask (`masks/<split>/*.png`) uses one of three integer values:

| Pixel Value | Class | Meaning | Used in Loss / IoU? |
|---|---|---|---|
| **`0`** | Background | Inside `training_area=yes`, not a driveway | Yes |
| **`1`** | Driveway | Inside a `nbcu:surface_type=driveway` polygon | Yes |
| **`255`** | Ignore | Outside `training_area=yes` (unmapped zone) | **No** (excluded) |

---

## Current Baseline & Adding More Data

The included dataset was built from a **single neighborhood training set** covering roughly a hundred houses (79 mapped driveways across 7 chips: 6 train, 1 val).

To improve accuracy and generalization across different neighborhoods, tree shade, dark asphalt, and parked cars:

1. Open JOSM and run `josm/detect_driveways.py` on 2–3 new blocks to pre-map driveways with your current model.
2. Adjust rough edges, delete false positives, and hand-draw any missed driveways.
3. Draw closed `training_area=yes` outlines around every completely mapped block.
4. Re-export the updated `driveways.geojson` and `training_area.geojson` into this folder (plus an optional `test_area.geojson` for a held-out benchmark).
5. Re-run `scripts/prepare_driveway_dataset.py` and retrain with `scripts/train_unet.py`.
