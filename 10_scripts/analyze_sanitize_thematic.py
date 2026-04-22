"""
analyze_sanitize_thematic.py

Sanitize all 20 thematic OSM datasets into analysis-ready derived binaries.

Actions per file:
- Read raw thematic GeoPackage from 00_Binary/raw/.
- Fix invalid geometries with buffer(0).
- Reproject to EPSG:25833 (project analysis CRS).
- Write derived file to 00_Binary/derived/ with _epsg25833 suffix.
- Emit a structured CHECKPOINT REPORT with per-city-layer metrics.

Geometry type conventions (preserved from raw fetch stage):
  amenity    -> Point
  greenspace -> Polygon / MultiPolygon
  street     -> LineString / MultiLineString
  transport  -> Point
  water      -> Polygon / MultiPolygon / LineString / MultiLineString

Naming convention (mirrors fetch script):
  raw input  : 00_Binary/raw/{layer}_{city}.gpkg  (street/transport use full prefix)
  derived out: 00_Binary/derived/{layer}_{city}_epsg25833.gpkg
"""

from __future__ import annotations

from pathlib import Path
from datetime import date

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "00_Binary" / "raw"
DERIVED_DIR = ROOT / "00_Binary" / "derived"

DERIVED_DIR.mkdir(parents=True, exist_ok=True)

CITIES = ["helsinki", "oslo", "copenhagen", "stockholm"]
LAYERS = ["amenity", "greenspace", "street", "transport", "water"]
TARGET_CRS = 25833


def raw_filename(city: str, layer: str) -> str:
    if layer == "street":
        return f"street_network_{city}.gpkg"
    if layer == "transport":
        return f"transport_stop_{city}.gpkg"
    return f"{layer}_{city}.gpkg"


def derived_filename(city: str, layer: str) -> str:
    if layer == "street":
        return f"street_network_{city}_epsg25833.gpkg"
    if layer == "transport":
        return f"transport_stop_{city}_epsg25833.gpkg"
    return f"{layer}_{city}_epsg25833.gpkg"


def layer_metric(gdf: gpd.GeoDataFrame, layer: str) -> dict:
    """Compute a brief sanity metric per layer type."""
    if layer == "amenity":
        counts = gdf["amenity"].value_counts().to_dict() if "amenity" in gdf.columns else {}
        top = sorted(counts.items(), key=lambda x: -x[1])[:3]
        return {"type": "point_count", "total": len(gdf), "top_3_types": {k: v for k, v in top}}

    if layer == "greenspace":
        total_area_km2 = round(float(gdf.area.sum() / 1_000_000), 4)
        return {"type": "polygon_area_km2", "total_features": len(gdf), "total_area_km2": total_area_km2}

    if layer == "street":
        total_len_km = round(float(gdf.length.sum() / 1_000), 2)
        counts = gdf["highway"].value_counts().to_dict() if "highway" in gdf.columns else {}
        top = sorted(counts.items(), key=lambda x: -x[1])[:3]
        return {"type": "line_length_km", "total_features": len(gdf), "total_length_km": total_len_km, "top_3_highway": {k: v for k, v in top}}

    if layer == "transport":
        pt_col = next((c for c in ["public_transport", "railway"] if c in gdf.columns), None)
        counts = gdf[pt_col].value_counts().to_dict() if pt_col else {}
        top = sorted(counts.items(), key=lambda x: -x[1])[:3]
        return {"type": "point_count", "total": len(gdf), "top_3_types": {k: v for k, v in top}}

    if layer == "water":
        geom_types = gdf.geometry.type.value_counts().to_dict()
        area_km2 = round(float(gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])].area.sum() / 1_000_000), 4)
        len_km = round(float(gdf[gdf.geometry.type.isin(["LineString", "MultiLineString"])].length.sum() / 1_000), 2)
        return {"type": "mixed", "total_features": len(gdf), "geom_types": geom_types, "poly_area_km2": area_km2, "line_length_km": len_km}

    return {"total_features": len(gdf)}


def sanitize_thematic(city: str, layer: str) -> dict:
    in_name = raw_filename(city, layer)
    out_name = derived_filename(city, layer)
    in_path = RAW_DIR / in_name
    out_path = DERIVED_DIR / out_name

    if not in_path.exists():
        return {"city": city, "layer": layer, "status": "missing", "reason": f"{in_name} not found"}

    try:
        gdf = gpd.read_file(in_path)
    except Exception as exc:
        return {"city": city, "layer": layer, "status": "failed", "reason": f"read error: {exc}"}

    if gdf.empty:
        return {"city": city, "layer": layer, "status": "empty", "features_in": 0}

    # Fix invalid geometries only for polygon types (buffer(0) collapses Points/Lines).
    poly_mask = gdf.geometry.type.isin(["Polygon", "MultiPolygon"])
    if poly_mask.any():
        gdf.loc[poly_mask, "geometry"] = gdf.loc[poly_mask, "geometry"].buffer(0)

    # Drop any null or empty geometries.
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty].copy()

    # Reproject.
    gdf_proj = gdf.to_crs(epsg=TARGET_CRS)

    # Write.
    try:
        gdf_proj.to_file(out_path, driver="GPKG")
    except Exception as exc:
        return {"city": city, "layer": layer, "status": "failed", "reason": f"write error: {exc}"}

    metric = layer_metric(gdf_proj, layer)

    return {
        "city": city,
        "layer": layer,
        "status": "success",
        "input": str(in_path.relative_to(ROOT)),
        "output": str(out_path.relative_to(ROOT)),
        "features_in": len(gdf),
        "features_out": len(gdf_proj),
        "crs": f"EPSG:{TARGET_CRS}",
        "metric": metric,
        "date": date.today().isoformat(),
    }


def main():
    results = []
    for city in CITIES:
        for layer in LAYERS:
            print(f"  processing {city}/{layer}...", flush=True)
            results.append(sanitize_thematic(city, layer))

    success_count = sum(1 for r in results if r["status"] == "success")
    fail_count = sum(1 for r in results if r["status"] in ("failed", "missing"))

    print()
    print("=" * 70)
    print("CHECKPOINT REPORT")
    print("=" * 70)
    print("stage_name: sanitize_thematic")
    print(f"status: {'success' if fail_count == 0 else 'partial' if success_count > 0 else 'failed'}")
    print(f"success: {success_count}  /  attempted: {len(results)}")
    print()
    print("outputs:")
    for r in results:
        if r["status"] == "success":
            print(f"  - {r['output']}")
    print()
    print("sanity_metrics:")
    for r in results:
        tag = f"{r['city']}/{r['layer']}"
        if r["status"] == "success":
            m = r["metric"]
            if m.get("type") == "point_count":
                print(f"  {tag}: total={m['total']}, top_types={m.get('top_3_types', {})}")
            elif m.get("type") == "polygon_area_km2":
                print(f"  {tag}: features={m['total_features']}, area_km2={m['total_area_km2']}")
            elif m.get("type") == "line_length_km":
                print(f"  {tag}: features={m['total_features']}, length_km={m['total_length_km']}")
            elif m.get("type") == "mixed":
                print(f"  {tag}: features={m['total_features']}, poly_area_km2={m['poly_area_km2']}, line_km={m['line_length_km']}")
            else:
                print(f"  {tag}: features={m.get('total_features', '?')}")
        else:
            print(f"  {tag}: {r['status']} ({r.get('reason', '')})")
    print()
    print("notes_for_user_validation:")
    print("  - street layer feature counts may be large (50k-200k); this is expected.")
    print("  - greenspace area_km2 per city should be significant fraction of total city area.")
    print("  - water features vary greatly: coastal cities (Oslo, Copenhagen) will have more.")
    print("  - all outputs use EPSG:25833; lengths/areas are in metres and km².")
    print("=" * 70)


if __name__ == "__main__":
    main()
