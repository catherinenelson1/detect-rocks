"""Download TESSERA embeddings for the box as one float32 GeoTIFF.

geotessera >= 0.11 reads a Zarr store on source.coop and writes
data/tessera/tessera_<YEAR>_utm10.tif (128 bands, native 10 m UTM grid, NaN
nodata). Aligning it to the DEM grid is a GDAL step.

Equivalent command line:
    uv run geotessera download --bbox W,S,E,N --year 2024 --output data/tessera
"""
import subprocess
import sys

from config import BBOX, DATA, YEAR


def main() -> None:
    out = DATA / "tessera"
    out.mkdir(parents=True, exist_ok=True)
    cmd = [
        "geotessera", "download",
        "--bbox", ",".join(str(v) for v in BBOX),
        "--year", str(YEAR),
        "--format", "tiff",
        "--compress", "lzw",
        "--output", str(out),
        *sys.argv[1:],          # e.g. --dry-run, --depth 64
    ]
    print(" ".join(cmd))
    raise SystemExit(subprocess.call(cmd))


if __name__ == "__main__":
    main()
