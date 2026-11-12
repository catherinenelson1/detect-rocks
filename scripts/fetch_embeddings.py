"""Download TESSERA embedding tiles for the box as GeoTIFFs (one per 0.1 degree tile).

Writes data/tessera/<year>/grid_*.tiff. Mosaicking and warping to the shared
10 m UTM grid is done with GDAL on the command line.
"""
from geotessera import GeoTessera

from config import BBOX, DATA, YEAR


def main() -> None:
    gt = GeoTessera()
    tiles = gt.registry.load_blocks_for_region(bounds=BBOX, year=YEAR)
    print(f"{len(tiles)} tiles for {YEAR} in box {BBOX}")
    out = DATA / "tessera" / str(YEAR)
    out.mkdir(parents=True, exist_ok=True)
    files = gt.export_embedding_geotiffs(tiles_to_fetch=tiles, output_dir=str(out), compress="lzw")
    print(f"wrote {len(files)} GeoTIFFs to {out}")


if __name__ == "__main__":
    main()
