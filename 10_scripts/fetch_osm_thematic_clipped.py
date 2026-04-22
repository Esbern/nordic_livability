"""
fetch_osm_thematic_clipped.py

Boundary-clipped thematic OSM fetch script for city-by-city/layer-by-layer runs.

Why this stage exists:
- Public Overpass can be slow for large, multi-layer pulls.
- This script fetches one city and one thematic layer at a time so runs are smaller,
  faster, and easier to retry.

Usage examples:
- python fetch_osm_thematic_clipped.py --city helsinki --layer amenity
- python fetch_osm_thematic_clipped.py --city oslo --layer greenspace
- python fetch_osm_thematic_clipped.py --city copenhagen --layer transport
- python fetch_osm_thematic_clipped.py --city stockholm --layer water
- python fetch_osm_thematic_clipped.py --city helsinki --layer street
"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import geopandas as gpd
import osmnx as ox
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "00_Binary" / "raw"
CACHE_DIR = ROOT / ".cache"

ox.settings.cache_folder = str(CACHE_DIR)
ox.settings.log_console = False

VALID_CITIES = ["helsinki", "oslo", "copenhagen", "stockholm"]
VALID_LAYERS = ["amenity", "greenspace", "street", "transport", "water"]

LAYER_KEEP_COLUMNS = {
    "amenity": ["amenity", "name", "operator", "brand", "access"],
    "greenspace": ["leisure", "landuse", "natural", "name", "access"],
    "street": ["highway", "name", "bicycle", "foot", "oneway", "maxspeed", "surface"],
    "transport": ["public_transport", "railway", "highway", "name", "network", "operator"],
    "water": ["natural", "waterway", "name", "access", "boat", "tunnel"],
}


def load_boundary_polygon(city: str):
    boundary_path = RAW_DIR / f"boundary_{city}.gpkg"
    gdf = gpd.read_file(boundary_path).to_crs(4326)
    return gdf.geometry.iloc[0]


def fetch_layer(boundary_polygon, layer: str):
    if layer == "amenity":
        tags = {
            "amenity": [
                "hospital",
                "clinic",
                "pharmacy",
                "school",
                "kindergarten",
                "cafe",
                "restaurant",
                "grocery",
                "supermarket",
                "bank",
                "post_office",
            ]
        }
        gdf = ox.features_from_polygon(boundary_polygon, tags=tags)
        gdf = gdf[gdf.geometry.type == "Point"]
        query = "amenity core set"

    elif layer == "greenspace":
        tags = {"leisure": ["park"], "landuse": ["forest"]}
        gdf = ox.features_from_polygon(boundary_polygon, tags=tags)
        gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])]
        query = "leisure=park OR landuse=forest"

    elif layer == "street":
        tags = {"highway": True}
        gdf = ox.features_from_polygon(boundary_polygon, tags=tags)
        gdf = gdf[gdf.geometry.type.isin(["LineString", "MultiLineString"])]
        query = "highway=*"

    elif layer == "transport":
        # Run three small pulls and concat for stability.
        gdf_parts = []
        for tags in [
            {"public_transport": "stop_position"},
            {"railway": "station"},
            {"highway": "bus_stop"},
        ]:
            try:
                part = ox.features_from_polygon(boundary_polygon, tags=tags)
                if not part.empty:
                    gdf_parts.append(part)
            except Exception:
                continue
        if not gdf_parts:
            return gpd.GeoDataFrame(geometry=[], crs=4326), "public_transport/railway/bus_stop"
        gdf = gpd.GeoDataFrame(
            pd.concat(gdf_parts, ignore_index=True),
            crs=gdf_parts[0].crs,
        )
        gdf = gdf[gdf.geometry.type == "Point"]
        query = "public_transport=stop_position OR railway=station OR highway=bus_stop"

    elif layer == "water":
        gdf_parts = []
        for tags in [{"natural": "water"}, {"waterway": True}]:
            try:
                part = ox.features_from_polygon(boundary_polygon, tags=tags)
                if not part.empty:
                    gdf_parts.append(part)
            except Exception:
                continue
        if not gdf_parts:
            return gpd.GeoDataFrame(geometry=[], crs=4326), "natural=water OR waterway=*"
        gdf = gpd.GeoDataFrame(
            pd.concat(gdf_parts, ignore_index=True),
            crs=gdf_parts[0].crs,
        )
        gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon", "LineString", "MultiLineString"])]
        query = "natural=water OR waterway=*"

    else:
        raise ValueError(f"Unsupported layer: {layer}")

    return gdf.to_crs(4326), query


def output_filename(city: str, layer: str) -> str:
    if layer == "street":
        return f"street_network_{city}.gpkg"
    if layer == "transport":
        return f"transport_stop_{city}.gpkg"
    return f"{layer}_{city}.gpkg"


def prepare_for_gpkg(gdf: gpd.GeoDataFrame, layer: str) -> gpd.GeoDataFrame:
    """Reduce columns to a stable schema and coerce values to GPKG-safe types."""
    keep = [c for c in LAYER_KEEP_COLUMNS.get(layer, []) if c in gdf.columns]
    cols = keep + ["geometry"]
    cleaned = gdf.loc[:, cols].copy()

    for col in cleaned.columns:
        if col == "geometry":
            continue
        cleaned[col] = cleaned[col].apply(
            lambda v: ",".join(map(str, v)) if isinstance(v, (list, tuple, set)) else (str(v) if isinstance(v, dict) else v)
        )
    return cleaned


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--city", required=True, choices=VALID_CITIES)
    parser.add_argument("--layer", required=True, choices=VALID_LAYERS)
    args = parser.parse_args()

    city = args.city
    layer = args.layer

    boundary = load_boundary_polygon(city)
    gdf, query = fetch_layer(boundary, layer)

    out_name = output_filename(city, layer)
    out_path = RAW_DIR / out_name

    status = "success"
    if gdf.empty:
        status = "empty"
    else:
        gdf_out = prepare_for_gpkg(gdf, layer)
        gdf_out.to_file(out_path, driver="GPKG")

    print("=" * 70)
    print("CHECKPOINT REPORT")
    print("=" * 70)
    print("stage_name: clipped_thematic_fetch")
    print(f"status: {status}")
    print(f"outputs: {[str(out_path.relative_to(ROOT))] if status == 'success' else []}")
    print("sanity_metrics:")
    print(f"  city: {city}")
    print(f"  layer: {layer}")
    print(f"  query: {query}")
    print(f"  row_count: {len(gdf)}")
    print("next_expected_input: run next city/layer combination")
    print("notes_for_user_validation: if row_count is unexpectedly low, rerun later or broaden tags")
    print("=" * 70)


if __name__ == "__main__":
    main()
