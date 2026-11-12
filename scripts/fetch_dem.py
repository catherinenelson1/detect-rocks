"""Download the USGS 3DEP seamless 10 m DEM for the box from Planetary Computer.

Writes data/dem_wgs84.tif: the raw 1/3 arc-second tile clipped to the box, still
in geographic coordinates. Reprojection to the 10 m UTM grid and the slope /
roughness / hillshade derivatives are done on the command line with GDAL.
"""
import planetary_computer as pc
import pystac_client
import rasterio
from rasterio.windows import from_bounds

from config import BBOX, DATA

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"


def main() -> None:
    DATA.mkdir(exist_ok=True)
    cat = pystac_client.Client.open(STAC, modifier=pc.sign_inplace)
    items = list(cat.search(collections=["3dep-seamless"], bbox=list(BBOX)).items())
    items = [it for it in items if it.properties.get("gsd") == 10]
    if len(items) != 1:
        raise SystemExit(f"expected one 10 m tile covering the box, got {len(items)}: {[i.id for i in items]}")
    href = items[0].assets["data"].href
    print("source:", href.split("?")[0])

    out = DATA / "dem_wgs84.tif"
    with rasterio.open(href) as src:
        win = from_bounds(*BBOX, transform=src.transform).round_offsets().round_lengths()
        data = src.read(1, window=win)
        profile = src.profile.copy()
        profile.update(
            height=data.shape[0], width=data.shape[1],
            transform=src.window_transform(win),
            driver="GTiff", compress="deflate", tiled=True,
        )
        with rasterio.open(out, "w", **profile) as dst:
            dst.write(data, 1)
    print("wrote", out, data.shape, "nodata =", profile.get("nodata"))


if __name__ == "__main__":
    main()
