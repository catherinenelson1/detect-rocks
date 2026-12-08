"""Build a remote virtual mosaic of the USGS 3DEP 1 m lidar DEM tiles for the box.

Nothing large is downloaded. The script asks the USGS National Map API for the
1 m DEM tiles that intersect the box, writes their URLs to data/lidar_urls.txt,
and builds data/lidar_1m_remote.vrt, a GDAL virtual raster whose sources are
/vsicurl/ URLs. The tiles are cloud-optimised GeoTIFFs with overviews, so
reading the VRT at 5 m with gdalwarp pulls only the overview levels needed.
"""
import json
import subprocess
import urllib.parse
import urllib.request

from config import BBOX, DATA

TNM = "https://tnmaccess.nationalmap.gov/api/v1/products"


def main() -> None:
    DATA.mkdir(exist_ok=True)
    query = {
        "datasets": "Digital Elevation Model (DEM) 1 meter",
        "bbox": ",".join(str(v) for v in BBOX),
        "prodFormats": "GeoTIFF",
        "max": 500,
        "outputFormat": "JSON",
    }
    with urllib.request.urlopen(f"{TNM}?{urllib.parse.urlencode(query)}", timeout=60) as r:
        items = json.load(r)["items"]
    urls = sorted(i["downloadURL"] for i in items)
    size_gb = sum(i.get("sizeInBytes") or 0 for i in items) / 1e9
    print(f"{len(urls)} tiles intersect the box ({size_gb:.1f} GB at full 1 m resolution, not downloaded)")

    url_file = DATA / "lidar_urls.txt"
    url_file.write_text("".join(f"/vsicurl/{u}\n" for u in urls))

    vrt = DATA / "lidar_1m_remote.vrt"
    subprocess.run(["gdalbuildvrt", "-q", "-input_file_list", str(url_file), str(vrt)], check=True)
    print("wrote", vrt)


if __name__ == "__main__":
    main()
