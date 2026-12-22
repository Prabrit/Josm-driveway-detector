# Driveway Segmentation Dataset Preparation

Kaggle notebook for generating image/mask training chips of residential driveways from GeoJSON annotations and Mapbox satellite imagery.

## Environment & Prerequisites

- **Platform:** Kaggle Notebooks (Python 3.13.16, CPU)
- **Secret Required:** `MAPBOX_TOKEN` configured in Kaggle Secrets (loaded via `UserSecretsClient`)
- **Inputs** (under `/kaggle/input/datasets/prabritdas/`):
  - `prepare-driveway-dataset/prepare_driveway_dataset.py` — dataset preparation script
  - `training-area/training_area.geojson` — GeoJSON polygons defining the training region
  - `drivewaysdataset/driveways.geojson` — GeoJSON features annotated with `nbcu:surface_type=driveway`

## Pipeline Overview

1. Inspect `/kaggle/input` to verify attached datasets.
2. Load `MAPBOX_TOKEN` from Kaggle Secrets.
3. Copy `prepare_driveway_dataset.py` to `/kaggle/working/` and configure paths:
   - `DRIVEWAYS_PATH`: `/kaggle/input/datasets/prabritdas/drivewaysdataset/driveways.geojson`
   - `TRAINING_AREA_PATH`: `/kaggle/input/datasets/prabritdas/training-area/training_area.geojson`
   - `OUT_DIR`: `/kaggle/working/driveway_dataset`
   - `TILE_CACHE_DIR`: `/kaggle/working/tile_cache`
4. Run `pdd.main()` to filter features, download Mapbox tiles, rasterize masks into 512×512 px chips (~153 m), and render `preview_montage.png` for visual QA.

> **Note:** Make sure to run the final cell (Cell 5) rather than Cell 3. Cell 3 points both paths to `training_area.geojson` (yielding `100.0%` driveway masks), which was corrected in Cell 5.

## Latest Run Summary

- **Features read:** 103 of 111 kept (`nbcu:surface_type=driveway`) → 98 polygons used, 5 skipped (points/open lines)
- **Spatial filtering:** 79 driveways inside the training area, 19 outside (ignored)
- **Training area:** 6 polygons read, 0 skipped
- **Tiles downloaded:** 28 Mapbox tiles
- **Chips generated:** 7 chips of 512×512 px (~153 m)

| Split | Chips | Driveway % |
|-------|-------|------------|
| train | 6     | 7.11%      |
| val   | 1     | 5.26%      |
| test  | 0     | —          |

## Outputs

All outputs are written to `/kaggle/working/driveway_dataset/`:
- `images/` — RGB satellite image chips
- `masks/` — binary driveway segmentation masks
- `chips.csv` — chip metadata and split assignments
- `preview/` — individual overlay previews
- `preview_montage.png` — montage for visual verification (`red` = driveway mask, `darkened` = ignored area)
