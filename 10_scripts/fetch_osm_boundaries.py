"""
fetch_osm_boundaries.py

Boundary-only raw acquisition stage for Nordic livability scoping.

What this script does:
- Fetches municipality boundaries for Helsinki, Oslo, Copenhagen (+ Frederiksberg), Stockholm.
- Applies project-specific boundary refinements:
  - Copenhagen: merge Copenhagen + Frederiksberg municipalities.
  - Helsinki: remove large open sea fragments by keeping main contiguous land polygon.
- Stores raw boundaries in 00_Binary/raw/ as GeoPackage files.
- Emits a stage checkpoint summary for user validation.

This is a phase-gated, boundary-only checkpoint (Option 2) before full OSM layer fetch.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import geopandas as gpd
import osmnx as ox
import pandas as pd
from shapely.geometry import MultiPolygon, Polygon

ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT / ".cache"
RAW_DIR = ROOT / "00_Binary" / "raw"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
RAW_DIR.mkdir(parents=True, exist_ok=True)

ox.settings.cache_folder = str(CACHE_DIR)
ox.settings.log_console = False

CITIES = {
    "Helsinki": {
        "queries": ["Helsinki, Finland"],
        "remove_open_sea": True,
    },
    "Oslo": {
        "queries": ["Oslo, Norway"],
        "remove_open_sea": False,
    },
    "Copenhagen": {
        "queries": [
            "Copenhagen Municipality, Denmark",
            "Frederiksberg Municipality, Denmark",
        ],
        "remove_open_sea": False,
    },
    "Stockholm": {
        "queries": ["Stockholm Municipality, Sweden"],
        "remove_open_sea": False,
    },
}


def keep_largest_polygon(geom):
    """Keep only largest polygon from polygon/multipolygon geometry."""
    if isinstance(geom, Polygon):
        return geom
    if isinstance(geom, MultiPolygon):
        return max(geom.geoms, key=lambda p: p.area)
    return geom


def fetch_city_boundary(city: str, queries: list[str]) -> gpd.GeoDataFrame:
    """Fetch one or multiple municipality boundaries and dissolve to one feature."""
    gdfs = [ox.geocode_to_gdf(q) for q in queries]
    merged = gpd.GeoDataFrame(pd.concat(gdfs, ignore_index=True), crs=gdfs[0].crs)
    geometry_union = merged.geometry.union_all()
    dissolved = gpd.GeoDataFrame([{"city": city, "geometry": geometry_union}], crs=merged.crs)
    return dissolved.to_crs(epsg=4326)


def save_boundary(city: str, gdf: gpd.GeoDataFrame) -> Path:
    out_path = RAW_DIR / f"boundary_{city.lower()}.gpkg"
    gdf.to_file(out_path, driver="GPKG")
    return out_path


def main():
    print("=" * 70)
    print("BOUNDARY-ONLY RAW ACQUISITION")
    print("=" * 70)

    results: dict[str, dict] = {}

    for city, cfg in CITIES.items():
        print(f"\n[{city}] fetching boundary...")
        try:
            gdf = fetch_city_boundary(city, cfg["queries"])
            if cfg["remove_open_sea"]:
                gdf["geometry"] = gdf["geometry"].apply(keep_largest_polygon)

            out_path = save_boundary(city, gdf)

            area_km2 = float(gdf.to_crs(3857).area.iloc[0] / 1_000_000)
            results[city] = {
                "status": "success",
                "file": str(out_path.relative_to(ROOT)),
                "queries": " + ".join(cfg["queries"]),
                "features": int(len(gdf)),
                "area_km2": round(area_km2, 2),
                "download_date": date.today().isoformat(),
            }
            print(f"  saved -> {results[city]['file']} | area_km2={results[city]['area_km2']}")
        except Exception as exc:
            results[city] = {
                "status": "failed",
                "error": str(exc),
            }
            print(f"  ERROR: {exc}")

    stage_success = all(v.get("status") == "success" for v in results.values())

    print("\n" + "=" * 70)
    print("CHECKPOINT REPORT")
    print("=" * 70)
    print("stage_name: raw_boundary_acquisition")
    print(f"status: {'success' if stage_success else 'failed'}")
    print("outputs:")
    for city, info in results.items():
        if info.get("status") == "success":
            print(f"  - {info['file']}")
    print("sanity_metrics:")
    for city, info in results.items():
        if info.get("status") == "success":
            print(
                f"  {city}: features={info['features']}, area_km2={info['area_km2']}"
            )
        else:
            print(f"  {city}: failed")
    print("next_expected_input: Update raw manifest and validate boundary geometry visually")
    print(
        "notes_for_user_validation: Copenhagen includes Frederiksberg. Helsinki keeps main land polygon to reduce open sea bias."
    )
    print("=" * 70)


if __name__ == "__main__":
    main()
