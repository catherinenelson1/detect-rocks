# detect-rocks: rocky-slope map layer (quick, local version)

Goal: classify one Washington test area into bedrock / talus-scree-boulders /
vegetated / other using precomputed foundation-model embeddings (TESSERA) +
terrain + a random forest. Local tools only: Python, GDAL, QGIS.
Secondary goal: learn QGIS and GDAL along the way.

## Agreed scope (2026-11-11)
- Region: Snoqualmie Pass, WA. Box lon -121.65..-121.15, lat 47.25..47.60
  (~38 x 39 km, centred a little north of the pass to include the Alpine
  Lakes peaks: Chair Peak, Kaleetan, Snoqualmie Mountain).
- Classes: 0 bedrock, 1 talus/scree/boulder field, 2 vegetated, 3 other
  (snow, water, roads, buildings, ski runs, flat bare ground, deep shadow).
- Resolution: 10 m output grid, EPSG:32610 (TESSERA grid).
- Terrain: USGS 3DEP 1 m lidar DEM read remotely at 5 m from the COG
  overviews (38 tiles, nothing downloaded at 1 m), derivatives aggregated to
  the 10 m grid. The 10 m seamless DEM turned out to be contour-derived here
  (stepped slope) and is kept only for comparison.
- Embeddings: TESSERA 2024 via the geotessera library.
- Output: `outputs/classes.tif` and `outputs/prob_rocky.tif`. Nothing more.

## Installs
- `brew install gdal` and `brew install --cask qgis` (Catherine).
- Python env: uv project in this folder with rasterio, rioxarray, geopandas,
  shapely, numpy, scikit-learn, geotessera, pystac-client, planetary-computer,
  matplotlib, jupyter.

## Steps
1. Embeddings: `fetch_embeddings.py` downloads TESSERA 2024 tiles for the box
   and mosaics them to one GeoTIFF on the 10 m grid.
2. Terrain (GDAL learning step):
   - `fetch_dem.py` pulls the 3DEP 10 m tiles for the box from Planetary
     Computer (STAC search + signed COG URLs).
   - On the command line: `gdalbuildvrt` -> `gdalwarp` to the embedding grid
     -> `gdaldem slope`, `gdaldem roughness`, `gdaldem TRI`, `gdaldem hillshade`.
3. Annotation (QGIS learning step):
   - Load embedding false colour, 5 m hillshade (NW and SE lit, Multiply
     blend), slope, plus an XYZ satellite basemap. Create `labels/labels.gpkg`
     with integer field `class` and text field `notes`. No split field.
   - Draw 10-15 small polygons per class, spread across the box. Rocky
     classes will mostly sit above ~1500 m.
   - Train/test split is done by `train.py`, not by hand: per polygon, spatial
     (polygons grouped by 4 km grid cell, whole cells held out, ~25%), fixed
     seed, per-class test counts printed, split written to
     `outputs/labels_split.gpkg` for review in QGIS.
4. Model: `train.py` rasterises polygons, samples pixels, fits a random
   forest on embedding + slope + TRI + relief + elevation (all lidar-derived
   at 10 m), prints a confusion matrix on the held-out polygons, writes the
   two output rasters.
5. Iterate: review in QGIS, add polygons where it is wrong, rerun step 4.

## Known limits
- Talus vs bedrock relies on slope + roughness from a 10 m DEM; small
  features blur and the split will be rough. Lidar would sharpen it.
- Accuracy is a polygon hold-out, not a rigorous spatial cross-validation.
- One year of embeddings; snow and shadow may confuse. Label them "other".
- Wet, forested area: rocky classes cover a small share of the box.

## Later, if wanted
Lidar terrain (WA DNR portal); bigger AOI or statewide (Earth Engine +
AlphaEarth route); multi-year embeddings; web tiles; GeoFM fine-tuning
(needs cloud GPU).

## References
- TESSERA: https://arxiv.org/abs/2506.20380 ; https://github.com/ucam-eo
- 3DEP seamless on Planetary Computer:
  https://planetarycomputer.microsoft.com/dataset/3dep-seamless
- GDAL DEM tools: https://gdal.org/programs/gdaldem.html

## Status
- 2026-11-12: uv env created; `scripts/config.py`, `scripts/fetch_dem.py`,
  `scripts/fetch_embeddings.py` written. DEM downloaded to
  `data/dem_wgs84.tif`. GDAL terrain step handed to Catherine (commands in
  chat; outputs go to `data/dem_utm.tif`, `slope.tif`, `roughness.tif`,
  `tri.tif`, `hillshade.tif`). TESSERA download hosts (dl / dl2.geotessera.org)
  were unreachable; retry `uv run python scripts/fetch_embeddings.py`.
- 2026-11-12 (later): Catherine ran the GDAL terrain step; `data/dem_utm.tif`,
  `slope.tif`, `roughness.tif`, `tri.tif`, `hillshade.tif` all on the 3852x3968
  grid. geotessera 0.11 (Zarr source on source.coop) downloaded
  `data/tessera/tessera_2024_utm10.tif` (128 x float32, 8.6 GB, uncompressed on
  purpose: LZW output bloated to 46 GB because of block rewrites). Next: align
  embeddings to the DEM grid with gdalwarp, then QGIS annotation, then train.py.
- 2026-11-13: 10 m DEM slope shows contour-line artefacts (DEM interpolated
  from contours). Lidar 1 m download (7.5 GB) rejected as too large; instead
  `scripts/fetch_lidar.py` builds `data/lidar_1m_remote.vrt` over /vsicurl/
  COG tiles and gdalwarp reads the 4 m overviews to make a 5 m local DEM.
  7x7 km test: 4 s, clean slope. Full-box GDAL commands handed to Catherine.
