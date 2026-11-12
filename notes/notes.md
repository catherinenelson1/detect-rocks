Earth Engine is Google's hosted platform for planetary-scale geospatial analysis. You write code that describes a computation, and Google's servers run it over a petabyte-scale catalog of satellite and elevation data. Nothing is downloaded until you ask for an export.

How it works

- The catalog. Hundreds of datasets are already ingested and tiled: Sentinel-2, Landsat, NAIP, 3DEP 1 m and 10 m DEMs, LANDFIRE, and the AlphaEarth embeddings. You reference them by ID and filter by place and date.
- Lazy, server-side computation. Objects like images and feature collections are descriptions, not data. When you add a layer to the map it computes only the pixels on screen, at the zoom you are looking at. Exports compute the full thing in batch.
- Two interfaces. The Code Editor is a browser IDE in JavaScript with a map, a drawing tool for polygons, and an inspector. The Python API does the same from a notebook, usually with the geemap library for the map. Most people start in the Code Editor.
- Built-in machine learning. Random forest, gradient boosting, SVM and CART run server-side on sampled pixels. Deep learning is not built in, though you can export to Vertex AI.
- Exports. Results go to Google Drive, Cloud Storage, or an Earth Engine asset. GeoTIFFs from Drive open straight into QGIS.

Account and cost

- You need a Google Cloud project with Earth Engine enabled. Noncommercial use, which includes personal projects and research, is free. Commercial use is billed.
- Free tier has quotas on concurrent batch tasks and on interactive request size. Big jobs just run as slower batch exports.

Why it fits the national version

- No data movement. The 10 TB of embeddings and the DEM stay in Google's catalog, and you only export the final class map.
- The classifier pipeline for this project maps directly: draw polygons, sample pixels, train a random forest, classify, export. It is roughly 60 lines.
- Masking to steep terrain nationally is one line, since the 3DEP DEM is already there.

Trade-offs versus the local plan

- It is opaque. You cannot step through pixel values with numpy, and errors like "computation timed out" or "user memory limit exceeded" take experience to fix.
- You learn the Earth Engine API rather than GDAL. The data model is its own thing, with its own idioms for projections, scales and reductions.
- You cannot use scikit-learn or custom models directly. The built-in classifiers are fine for this task.
- AlphaEarth is the embedding there, not TESSERA. Both are good, so a model trained locally on TESSERA features would need retraining on AlphaEarth features.

How it meets the QGIS learning goal

QGIS has an Earth Engine plugin that shows Earth Engine layers in the QGIS canvas, and exported GeoTIFFs are ordinary rasters. So the national stage could still end in QGIS for review and cartography, with GDAL used for tiling and reprojection of the exports.

## TESSERA

https://arxiv.org/abs/2506.20380
https://github.com/ucam-eo

TESSERA is a per-pixel foundation model from the University of Cambridge's Earth observation group. It compresses a whole year of satellite observations at each 10 m pixel into one short vector, and those vectors are precomputed for the entire planet so you download them instead of running the model.

What goes in

- A year of Sentinel-2 optical imagery, all bands, every cloud-free pass, and a year of Sentinel-1 radar. Each pixel is treated as a time-by-band matrix, which the authors call a d-pixel.
- Two parallel transformer encoders, one per sensor, with day-of-year positional encoding so the model knows when each observation happened. The two branches are fused into the final vector.

How it was trained

- Self-supervised, no labels. The objective is a modified Barlow Twins loss: the embedding should come out the same no matter which subset of the year's cloud-free observations you feed it, while the 128 dimensions stay decorrelated from each other.
- Pretraining used roughly 800 million d-pixels from about 3,000 Sentinel tiles worldwide across 2017 to 2024. Later versions add mix-up and shuffling regularisers.

What you get

- A 128-dimensional vector per 10 m pixel per year, stored as int8 to keep files small. The geotessera library dequantises to floats on load.
- Global coverage, annual layers for 2017 through 2025. Version 2 adds Matryoshka nesting, so you can take just the first 16, 32 or 64 dimensions and they are still meaningful.
- Model weights are CC0 and the library is MIT, subject to an acceptable use policy. For the Snoqualmie box, one year is about 15 million pixels and under 2 GB on disk.

How it is used

- Treat each vector as a feature set and put a simple model on top: a linear probe, k-nearest neighbours, or a random forest. The paper shows this matches or beats task-specific models on crop type, canopy height and land cover with little labelled data. That is exactly the recipe in our plan.

What this means for rocky slopes

- The year of time series is a real advantage. Snow melts and vegetation greens and browns, while rock
  stays constant across the year, so the persistent bare rock from seasonal cover better than any single image would.
- The embeddings are strictly per pixel. about neighbouring pixels, so surfacetexture and landform shape are invisible to them. That is why the DEM features carry the talus versus
  bedrock split, and why that split stay
- Radar helps on wet, cloudy west-side slopes where optical coverage is thin, and radar backscatter is
  sensitive to surface roughness, which gnature of its own.

Versus AlphaEarth

- AlphaEarth folds in more sources, inclnto 64 dimensions, but it lives only inEarth Engine and Google Cloud Storage. TESSERA has fewer inputs, more dimensions, open weights, and local downloads. For a local, learn-the-toolatural choice, and AlphaEarth is thenatural choice if the project moves to Earth Engine later.           