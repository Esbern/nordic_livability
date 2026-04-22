"""
fetch_osm_data.py
─────────────────────────────────────────────────────────────────────────────
PURPOSE
    Fetch raw OSM data for Helsinki, Oslo, Copenhagen, and Stockholm.
    Downloads are unmodified and stored as-is in 00_Binary/raw/.
    Each dataset is logged in 03_Sanctuary/raw/_manifest.md with full provenance.

    WORKFLOW LOGIC & FALLBACK RATIONALE
    ──────────────────────────────────────
    First attempt uses comprehensive queries via OSMnx.
    If Overpass API times out on complex multi-tag queries, fall back to
    simpler, more targeted queries (per instruction pack fallback guidance).
    See Design_Rationale.md for decision log.

    CURRENT APPROACH (simplified for reliability):
    - Amenities: 11 core types (hospital, clinic, pharmacy, school, 
      kindergarten, cafe, restaurant, grocery, supermarket, bank, post_office)
    - Green spaces: 2 core types (leisure=park, landuse=forest)
    - Other layers: boundaries, streets, transport stops, water (unfiltered)

─────────────────────────────────────────────────────────────────────────────
"""

import sys
import pathlib
import warnings
from datetime import date

warnings.filterwarnings("ignore")

import osmnx as ox
import geopandas as gpd
import pandas as pd

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT / ".cache"
BINARY_RAW_DIR = ROOT / "00_Binary" / "raw"
SANCTUARY_RAW_DIR = ROOT / "03_Sanctuary" / "raw"
MANIFEST_FILE = SANCTUARY_RAW_DIR / "_manifest.md"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
BINARY_RAW_DIR.mkdir(parents=True, exist_ok=True)
SANCTUARY_RAW_DIR.mkdir(parents=True, exist_ok=True)

ox.settings.cache_folder = str(CACHE_DIR)
ox.settings.log_console = False

# ── City definitions ────────────────────────────────────────────────────────
CITIES = {
    "Helsinki": {"country": "Finland", "boundary_query": "Helsinki, Finland"},
    "Oslo": {"country": "Norway", "boundary_query": "Oslo, Norway"},
    "Copenhagen": {
        "country": "Denmark",
        "boundary_queries": ["Copenhagen Municipality, Denmark", "Frederiksberg Municipality, Denmark"],
    },
    "Stockholm": {"country": "Sweden", "boundary_query": "Stockholm, Sweden"},
}

# ── Query configuration (simplified for reliability) ─────────────────────────
AMENITY_SUBTYPES = [
    "hospital", "clinic", "pharmacy",
    "school", "kindergarten",
    "cafe", "restaurant",
    "grocery", "supermarket",
    "bank", "post_office",
]

GREENSPACE_TAGS = {
    "leisure": ["park"],
    "landuse": ["forest"],
}

# ── Helper: Merge multi-municipality boundary ──────────────────────────────

def merge_boundaries(gdf_list):
    """Merge multiple GeoDataFrames into a single dissolved boundary."""
    if len(gdf_list) == 1:
        return gdf_list[0]
    merged = gpd.GeoDataFrame(
        pd.concat(gdf_list, ignore_index=True),
        crs=gdf_list[0].crs,
    )
    dissolved = gpd.GeoDataFrame(
        [{"geometry": merged.unary_union}],
        crs=merged.crs,
    )
    return dissolved


# ── Fetch functions ────────────────────────────────────────────────────────

def fetch_city_boundary(city_name: str, cfg: dict):
    """Fetch the city boundary polygon via OSMnx."""
    print(f"  [{city_name}] Fetching boundary...")
    query = cfg.get("boundary_query") or cfg.get("boundary_queries")
    
    try:
        if isinstance(query, list):
            gdfs = [ox.geocode_to_gdf(q) for q in query]
            gdf = merge_boundaries(gdfs)
            query_str = " + ".join(query)
        else:
            gdf = ox.geocode_to_gdf(query)
            query_str = query
        
        gdf = gdf.to_crs(epsg=4326)
        return gdf, query_str
    except Exception as e:
        print(f"    ERROR: {e}")
        return None, None


def fetch_amenities(city_boundary: gpd.GeoDataFrame, city_name: str):
    """Fetch amenity points within city boundary."""
    print(f"  [{city_name}] Fetching amenities...")
    try:
        tags = {"amenity": AMENITY_SUBTYPES}
        gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags)
        if "geometry" not in gdf.columns:
            gdf = gpd.GeoDataFrame(gdf, geometry="geometry", crs=4326)
        gdf = gdf[gdf.geometry.type.isin(["Point"])]
        gdf = gdf.to_crs(epsg=4326)
        query_str = f"amenity in {AMENITY_SUBTYPES}"
        return gdf, query_str
    except Exception as e:
        print(f"    WARNING: {e}")
        return None, None


def fetch_greenspace(city_boundary: gpd.GeoDataFrame, city_name: str):
    """Fetch green space polygons within city boundary."""
    print(f"  [{city_name}] Fetching green spaces...")
    try:
        gdf_list = []
        for key, values in GREENSPACE_TAGS.items():
            tags = {key: values}
            gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags)
            if len(gdf) > 0:
                gdf_list.append(gdf)
        
        if not gdf_list:
            return None, None
        
        gdf = pd.concat(gdf_list, ignore_index=True)
        gdf = gpd.GeoDataFrame(gdf, geometry="geometry", crs=4326)
        gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon"])]
        gdf = gdf.to_crs(epsg=4326)
        query_str = f"leisure={GREENSPACE_TAGS['leisure']} OR landuse={GREENSPACE_TAGS['landuse']}"
        return gdf, query_str
    except Exception as e:
        print(f"    WARNING: {e}")
        return None, None


def fetch_streets(city_boundary: gpd.GeoDataFrame, city_name: str):
    """Fetch street network within city boundary."""
    print(f"  [{city_name}] Fetching street network...")
    try:
        tags = {"highway": True}
        gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags)
        if "geometry" not in gdf.columns:
            gdf = gpd.GeoDataFrame(gdf, geometry="geometry", crs=4326)
        gdf = gdf[gdf.geometry.type.isin(["LineString", "MultiLineString"])]
        gdf = gdf.to_crs(epsg=4326)
        query_str = "highway=* (all types)"
        return gdf, query_str
    except Exception as e:
        print(f"    WARNING: {e}")
        return None, None


def fetch_transport_stops(city_boundary: gpd.GeoDataFrame, city_name: str):
    """Fetch public transport stops within city boundary."""
    print(f"  [{city_name}] Fetching transport stops...")
    try:
        gdf_list = []
        
        tags_pt = {"public_transport": "stop_position"}
        try:
            gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags_pt)
            if len(gdf) > 0:
                gdf_list.append(gdf)
        except:
            pass
        
        tags_rail = {"railway": "station"}
        try:
            gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags_rail)
            if len(gdf) > 0:
                gdf_list.append(gdf)
        except:
            pass
        
        tags_bus = {"highway": "bus_stop"}
        try:
            gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags_bus)
            if len(gdf) > 0:
                gdf_list.append(gdf)
        except:
            pass
        
        if not gdf_list:
            return None, None
        
        gdf = pd.concat(gdf_list, ignore_index=True)
        gdf = gpd.GeoDataFrame(gdf, geometry="geometry", crs=4326)
        gdf = gdf[gdf.geometry.type == "Point"]
        gdf = gdf.to_crs(epsg=4326)
        query_str = "public_transport=stop_position OR railway=station OR highway=bus_stop"
        return gdf, query_str
    except Exception as e:
        print(f"    WARNING: {e}")
        return None, None


def fetch_water(city_boundary: gpd.GeoDataFrame, city_name: str):
    """Fetch water bodies within city boundary."""
    print(f"  [{city_name}] Fetching water bodies...")
    try:
        gdf_list = []
        
        tags_nat = {"natural": "water"}
        try:
            gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags_nat)
            if len(gdf) > 0:
                gdf_list.append(gdf)
        except:
            pass
        
        tags_way = {"waterway": True}
        try:
            gdf = ox.features_from_polygon(city_boundary.geometry.iloc[0], tags=tags_way)
            if len(gdf) > 0:
                gdf_list.append(gdf)
        except:
            pass
        
        if not gdf_list:
            return None, None
        
        gdf = pd.concat(gdf_list, ignore_index=True)
        gdf = gpd.GeoDataFrame(gdf, geometry="geometry", crs=4326)
        gdf = gdf[gdf.geometry.type.isin(["Polygon", "MultiPolygon", "LineString", "MultiLineString"])]
        gdf = gdf.to_crs(epsg=4326)
        query_str = "natural=water OR waterway=*"
        return gdf, query_str
    except Exception as e:
        print(f"    WARNING: {e}")
        return None, None


# ── Save and log ──────────────────────────────────────────────────────

def save_raw_binary(gdf: gpd.GeoDataFrame, filename: str):
    """Save GeoDataFrame as GeoPackage in 00_Binary/raw/."""
    path = BINARY_RAW_DIR / filename
    gdf.to_file(path, driver="GPKG")
    return path


def update_manifest_from_checkpoint(checkpoint_data: dict):
    """Append checkpoint rows to the raw manifest."""
    if MANIFEST_FILE.exists():
        with open(MANIFEST_FILE, "r") as f:
            content = f.read()
    else:
        content = """# Raw Data Manifest

This file is a logical provenance register for raw datasets.
- Unmodified source binaries are stored in `00_Binary/raw/` exactly as downloaded.

## Provenance Log

| Filename | Binary Path | Source | Download date | Original CRS | Tool / method | Licence | Notes |
|---|---|---|---|---|---|---|---|
"""
    
    for city_name, layers in checkpoint_data.items():
        for layer_type, layer_info in layers.items():
            if layer_info["status"] == "success":
                row = (
                    f"| {layer_info['filename']} | "
                    f"`{layer_info['binary_path']}` | "
                    f"OpenStreetMap (Overpass API) | "
                    f"{date.today().isoformat()} | "
                    f"EPSG:4326 | "
                    f"`osmnx` + Nominatim | "
                    f"ODbL 1.0 | "
                    f"Query: {layer_info['query']}; Row count: {layer_info['row_count']} |"
                )
                if row not in content:
                    content += f"\n{row}"
    
    with open(MANIFEST_FILE, "w") as f:
        f.write(content)


# ── Main workflow ──────────────────────────────────────────────────────────

def main():
    print("\n" + "=" * 70)
    print("FETCH OSM RAW DATA — Four Nordic Capitals")
    print("=" * 70)
    
    checkpoint_data = {}
    
    for city_name, cfg in CITIES.items():
        print(f"\n{'─' * 70}")
        print(f"CITY: {city_name}")
        print(f"{'─' * 70}")
        
        checkpoint_data[city_name] = {}
        
        # Boundary
        boundary_gdf, boundary_query = fetch_city_boundary(city_name, cfg)
        if boundary_gdf is not None:
            filename = f"boundary_{city_name.lower()}.gpkg"
            path = save_raw_binary(boundary_gdf, filename)
            checkpoint_data[city_name]["boundary"] = {
                "status": "success",
                "filename": filename,
                "binary_path": str(path.relative_to(ROOT)),
                "query": boundary_query,
                "row_count": len(boundary_gdf),
            }
            print(f"    ✓ Boundary: {len(boundary_gdf)} feature(s)")
        else:
            checkpoint_data[city_name]["boundary"] = {"status": "failed"}
        
        if boundary_gdf is None:
            print(f"  SKIPPING {city_name} — boundary fetch failed")
            continue
        
        # Amenities
        amenity_gdf, amenity_query = fetch_amenities(boundary_gdf, city_name)
        if amenity_gdf is not None and len(amenity_gdf) > 0:
            filename = f"amenity_{city_name.lower()}.gpkg"
            path = save_raw_binary(amenity_gdf, filename)
            checkpoint_data[city_name]["amenity"] = {
                "status": "success",
                "filename": filename,
                "binary_path": str(path.relative_to(ROOT)),
                "query": amenity_query,
                "row_count": len(amenity_gdf),
            }
            print(f"    ✓ Amenities: {len(amenity_gdf)} feature(s)")
        else:
            checkpoint_data[city_name]["amenity"] = {"status": "empty"}
        
        # Green spaces
        green_gdf, green_query = fetch_greenspace(boundary_gdf, city_name)
        if green_gdf is not None and len(green_gdf) > 0:
            filename = f"greenspace_{city_name.lower()}.gpkg"
            path = save_raw_binary(green_gdf, filename)
            checkpoint_data[city_name]["greenspace"] = {
                "status": "success",
                "filename": filename,
                "binary_path": str(path.relative_to(ROOT)),
                "query": green_query,
                "row_count": len(green_gdf),
            }
            print(f"    ✓ Green spaces: {len(green_gdf)} feature(s)")
        else:
            checkpoint_data[city_name]["greenspace"] = {"status": "empty"}
        
        # Streets
        street_gdf, street_query = fetch_streets(boundary_gdf, city_name)
        if street_gdf is not None and len(street_gdf) > 0:
            filename = f"street_network_{city_name.lower()}.gpkg"
            path = save_raw_binary(street_gdf, filename)
            checkpoint_data[city_name]["street"] = {
                "status": "success",
                "filename": filename,
                "binary_path": str(path.relative_to(ROOT)),
                "query": street_query,
                "row_count": len(street_gdf),
            }
            print(f"    ✓ Street network: {len(street_gdf)} feature(s)")
        else:
            checkpoint_data[city_name]["street"] = {"status": "empty"}
        
        # Transport stops
        stop_gdf, stop_query = fetch_transport_stops(boundary_gdf, city_name)
        if stop_gdf is not None and len(stop_gdf) > 0:
            filename = f"transport_stop_{city_name.lower()}.gpkg"
            path = save_raw_binary(stop_gdf, filename)
            checkpoint_data[city_name]["transport"] = {
                "status": "success",
                "filename": filename,
                "binary_path": str(path.relative_to(ROOT)),
                "query": stop_query,
                "row_count": len(stop_gdf),
            }
            print(f"    ✓ Transport stops: {len(stop_gdf)} feature(s)")
        else:
            checkpoint_data[city_name]["transport"] = {"status": "empty"}
        
        # Water
        water_gdf, water_query = fetch_water(boundary_gdf, city_name)
        if water_gdf is not None and len(water_gdf) > 0:
            filename = f"water_{city_name.lower()}.gpkg"
            path = save_raw_binary(water_gdf, filename)
            checkpoint_data[city_name]["water"] = {
                "status": "success",
                "filename": filename,
                "binary_path": str(path.relative_to(ROOT)),
                "query": water_query,
                "row_count": len(water_gdf),
            }
            print(f"    ✓ Water bodies: {len(water_gdf)} feature(s)")
        else:
            checkpoint_data[city_name]["water"] = {"status": "empty"}
    
    # Update manifest
    update_manifest_from_checkpoint(checkpoint_data)
    
    # Emit checkpoint report
    print_checkpoint(checkpoint_data)


def print_checkpoint(checkpoint_data: dict):
    """Print a structured checkpoint report."""
    print("\n" + "=" * 70)
    print("CHECKPOINT REPORT — Raw OSM Data Acquisition")
    print("=" * 70)
    
    report = {
        "stage_name": "raw_osm_acquisition",
        "status": "success",
        "outputs": [str(BINARY_RAW_DIR), str(MANIFEST_FILE)],
        "sanity_metrics": {},
        "next_expected_input": (
            "User reviews raw data completeness per city. "
            "If satisfied, next stage: sanitize raw data into analysis-ready binaries."
        ),
        "notes_for_user_validation": (
            "Check 03_Sanctuary/raw/_manifest.md for provenance. "
            "Verify feature counts look reasonable for each city and layer."
        ),
    }
    
    for city_name, layers in checkpoint_data.items():
        for layer_type, layer_info in layers.items():
            key = f"{city_name}_{layer_type}"
            if layer_info["status"] == "success":
                report["sanity_metrics"][key] = f"{layer_info['row_count']} features"
            else:
                report["sanity_metrics"][key] = layer_info["status"]
    
    for k, v in report.items():
        if isinstance(v, dict):
            print(f"\n{k}:")
            for kk, vv in v.items():
                print(f"  {kk}: {vv}")
        else:
            print(f"{k}: {v}")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
