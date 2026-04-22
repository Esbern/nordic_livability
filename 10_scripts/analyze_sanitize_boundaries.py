"""
analyze_sanitize_boundaries.py

Sanitize municipality boundary datasets into analysis-ready derived binaries.

Actions:
- Read raw boundary GeoPackages from 00_Binary/raw/.
- Validate geometries and normalize to single feature per city.
- Reproject to EPSG:25833 (project convention for analysis stage).
- Write derived boundaries to 00_Binary/derived/.
- Emit checkpoint report with output paths and sanity metrics.
"""

from pathlib import Path
from datetime import date

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "00_Binary" / "raw"
DERIVED_DIR = ROOT / "00_Binary" / "derived"

DERIVED_DIR.mkdir(parents=True, exist_ok=True)

CITIES = ["helsinki", "oslo", "copenhagen", "stockholm"]
TARGET_CRS = 25833


def sanitize_boundary(city: str) -> dict:
    in_path = RAW_DIR / f"boundary_{city}.gpkg"
    out_path = DERIVED_DIR / f"boundary_{city}_epsg25833.gpkg"

    gdf = gpd.read_file(in_path)
    if gdf.empty:
        return {"city": city, "status": "failed", "reason": "empty input"}

    # Keep one dissolved feature for each city.
    union_geom = gdf.geometry.union_all()
    gdf_one = gpd.GeoDataFrame([{"city": city.title(), "geometry": union_geom}], crs=gdf.crs)

    # Fix invalid geometry if required.
    gdf_one["geometry"] = gdf_one["geometry"].buffer(0)

    gdf_proj = gdf_one.to_crs(epsg=TARGET_CRS)
    area_km2 = float(gdf_proj.area.iloc[0] / 1_000_000)

    gdf_proj.to_file(out_path, driver="GPKG")

    return {
        "city": city,
        "status": "success",
        "input": str(in_path.relative_to(ROOT)),
        "output": str(out_path.relative_to(ROOT)),
        "features": int(len(gdf_proj)),
        "area_km2": round(area_km2, 2),
        "crs": f"EPSG:{TARGET_CRS}",
        "date": date.today().isoformat(),
    }


def main():
    results = []
    for city in CITIES:
        results.append(sanitize_boundary(city))

    success = all(r["status"] == "success" for r in results)

    print("=" * 70)
    print("CHECKPOINT REPORT")
    print("=" * 70)
    print("stage_name: sanitize_boundaries")
    print(f"status: {'success' if success else 'failed'}")
    print("outputs:")
    for r in results:
        if r["status"] == "success":
            print(f"  - {r['output']}")
    print("sanity_metrics:")
    for r in results:
        if r["status"] == "success":
            print(f"  {r['city']}: features={r['features']}, area_km2={r['area_km2']}, crs={r['crs']}")
        else:
            print(f"  {r['city']}: failed ({r.get('reason', 'unknown')})")
    print("next_expected_input: boundary-clipped thematic fetch per city/layer")
    print("notes_for_user_validation: compare projected areas with raw-stage areas for gross anomalies")
    print("=" * 70)


if __name__ == "__main__":
    main()
