"""Shared settings for detect-rocks."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LABELS = ROOT / "labels"
OUTPUTS = ROOT / "outputs"

# Snoqualmie Pass box: min_lon, min_lat, max_lon, max_lat (WGS84)
BBOX = (-121.65, 47.25, -121.15, 47.60)
YEAR = 2024
CRS = "EPSG:32610"   # UTM zone 10N
RES = 10             # metres
