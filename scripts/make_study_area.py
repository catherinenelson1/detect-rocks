"""Write the study-area outline as a GeoPackage for QGIS.

Two layers: `grid_extent` is the exact rectangle covered by the 10 m rasters
(UTM, what the model will predict over); `bbox_wgs84` is the lon/lat box from
config.py, which is a slightly skewed quadrilateral in UTM.
"""
import geopandas as gpd
import rasterio
from shapely.geometry import box

from config import BBOX, CRS, DATA


def main() -> None:
    with rasterio.open(DATA / "dem_utm.tif") as src:
        grid = gpd.GeoDataFrame({"name": ["grid extent"]}, geometry=[box(*src.bounds)], crs=src.crs)
    wgs = gpd.GeoDataFrame({"name": ["bbox wgs84"]}, geometry=[box(*BBOX)], crs="EPSG:4326").to_crs(CRS)
    out = DATA / "study_area.gpkg"
    grid.to_file(out, layer="grid_extent", driver="GPKG")
    wgs.to_file(out, layer="bbox_wgs84", driver="GPKG", mode="a")
    print("wrote", out, "with layers grid_extent, bbox_wgs84")


if __name__ == "__main__":
    main()
