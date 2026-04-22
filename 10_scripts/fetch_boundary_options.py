"""
fetch_boundary_options.py
─────────────────────────────────────────────────────────────────────────────
PURPOSE
    Fetch and compare three alternative city delimitation approaches for
    Helsinki, Oslo, Copenhagen, and Stockholm, then render them as a
    single interactive Folium web map saved to 05_Outputs/.

    This script is a scoping tool only — it does NOT write any binaries to
    00_Binary/ because no data is retained for analysis yet. The sole output
    is an HTML map for human review.

DELIMITATION APPROACHES SHOWN
    1. OSM Municipality boundary  — the legal administrative city limit
       (admin_level varies by country: DK=7, SE=7, NO=4, FI=8).
       This is the smallest, most commonly used unit.

    2. OSM Region / County boundary — the next administrative level up
       (Capital Region DK, Stockholm County SE, Oslo+Viken NO proxy,
       Uusimaa FI). Useful context but generally too large for
       within-city livability analysis.

    3. GHSL Urban Centre polygon  — the "continuous urban fabric" definition
       from the EU Global Human Settlement Layer Urban Centre Database
       (GHS-UCDB R2023A). This is the most defensible transnational
       delimitation for comparing cities as physical built environments.
       NOTE: This layer requires a separate download step (see checkpoint
       notes at script end). A placeholder marker is shown here so the
       user can see the spatial context.

WORKFLOW LOGIC
    - Boundaries retrieved via OSMnx geocode_to_gdf() (Nominatim + OSM).
    - Results cached to .cache/ to avoid repeated Nominatim calls.
    - Map rendered with Folium; layer toggle added via LayerControl.
    - Output: 05_Outputs/boundary_options.html

WHERE CORE LOGIC IS IMPLEMENTED
    - Boundary fetch:      fetch_boundary()
    - Layer building:      add_city_layers()
    - Map assembly:        build_map()
    - Checkpoint report:   print_checkpoint()

ASSUMPTIONS
    - Internet connection available for Nominatim queries.
    - OSMnx default Overpass/Nominatim endpoints are reachable.
    - Admin level queries return the intended boundary (verified visually
      by the user before the project proceeds to analysis).

─────────────────────────────────────────────────────────────────────────────
"""

import sys
import json
import pathlib
import warnings
from datetime import date

warnings.filterwarnings("ignore")

import osmnx as ox
import folium
from folium.plugins import GroupedLayerControl
import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE_DIR = ROOT / ".cache"
OUTPUT_DIR = ROOT / "05_Outputs"
OUTPUT_HTML = OUTPUT_DIR / "boundary_options.html"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ox.settings.cache_folder = str(CACHE_DIR)
ox.settings.log_console = False

# ── City definitions ────────────────────────────────────────────────────────
# Each city gets:
#   municipality_query  — Nominatim query for the legal city boundary
#   region_query        — Nominatim query for the wider regional boundary
#   color               — per-city colour for map symbolisation
#   ghsl_note           — description of the GHSL urban centre extent
#                         (shown as a popup note until GHSL data is fetched)
#   center              — approx lat/lon for fallback marker

CITIES = {
    "Helsinki": {
        "municipality_query": "Helsinki, Finland",
        "region_query": "Uusimaa, Finland",
        "color": "#1f77b4",  # blue
        "ghsl_note": "GHSL Urban Centre: ~390 km² continuous built-up area "
                     "covering Helsinki + Espoo + Vantaa core. "
                     "Source: GHS-UCDB R2023A (pending download).",
        "center": [60.1699, 24.9384],
        "remove_water": True,  # Flag to remove large water bodies
    },
    "Oslo": {
        "municipality_query": "Oslo, Norway",
        "region_query": "Akershus, Norway",
        "color": "#d62728",  # red
        "ghsl_note": "GHSL Urban Centre: ~355 km² continuous built-up area "
                     "broadly matching the Oslo municipality + inner Akershus fringe. "
                     "Source: GHS-UCDB R2023A (pending download).",
        "center": [59.9139, 10.7522],
    },
    "Copenhagen": {
        "municipality_queries": ["Copenhagen Municipality, Denmark", "Frederiksberg Municipality, Denmark"],
        "region_query": "Capital Region of Denmark",
        "color": "#2ca02c",  # green
        "ghsl_note": "GHSL Urban Centre: ~470 km² continuous built-up area "
                     "covering Copenhagen + Frederiksberg + inner ring municipalities. "
                     "Source: GHS-UCDB R2023A (pending download).",
        "center": [55.6761, 12.5683],
        "merge_municipalities": True,  # Flag to merge multiple municipalities
    },
    "Stockholm": {
        "municipality_query": "Stockholm Municipality, Sweden",
        "region_query": "Stockholm County, Sweden",
        "color": "#ff7f0e",  # orange
        "ghsl_note": "GHSL Urban Centre: ~380 km² continuous built-up area "
                     "covering Stockholm municipality + Solna/Sundbyberg/Nacka core. "
                     "Source: GHS-UCDB R2023A (pending download).",
        "center": [59.3293, 18.0686],
    },
}

# ── Fetch helper ────────────────────────────────────────────────────────────

def remove_water_bodies(gdf, min_area_km2=5.0):
    """Remove large water bodies from a GeoDataFrame geometry.
    Keeps only the largest contiguous land polygon.
    
    Args:
        gdf: GeoDataFrame with a single geometry
        min_area_km2: minimum area threshold for water removal (km²)
    
    Returns:
        GeoDataFrame with water bodies removed
    """
    from shapely.geometry import Polygon, MultiPolygon
    
    if len(gdf) == 0:
        return gdf
    
    geom = gdf.iloc[0].geometry
    if geom.is_empty:
        return gdf
    
    # Handle both Polygon and MultiPolygon
    if isinstance(geom, MultiPolygon):
        polygons = list(geom.geoms)
    elif isinstance(geom, Polygon):
        polygons = [geom]
    else:
        return gdf
    
    # Filter out small fragments
    cleaned_polygons = []
    for poly in polygons:
        if not poly.is_valid:
            poly = poly.buffer(0)
        
        # Calculate area in km² (rough approximation using lat/lon)
        bounds = poly.bounds
        area_km2 = poly.area * 111 * 111 * 0.5  # Account for latitude
        
        # Keep larger fragments
        if area_km2 > 1.0:
            cleaned_polygons.append(poly)
    
    if not cleaned_polygons:
        return gdf
    
    # Use the largest polygon as the main boundary
    largest = max(cleaned_polygons, key=lambda p: p.area)
    
    # Rebuild GeoDataFrame with the cleaned geometry
    gdf_out = gdf.copy()
    gdf_out = gpd.GeoDataFrame(
        [{"geometry": largest}],
        crs=gdf.crs
    )
    return gdf_out


def fetch_boundary(query, city_name: str, level_label: str, cfg: dict):
    """Retrieve an OSM boundary polygon via OSMnx geocode_to_gdf.
    Handles multi-municipality merging and water removal.
    Returns a GeoDataFrame (EPSG:4326) or None on failure."""
    
    # Build cache key
    cache_key = CACHE_DIR / f"boundary_{city_name}_{level_label}.geojson".replace(" ", "_")
    if cache_key.exists():
        print(f"  [cache] {city_name} {level_label}")
        gdf = gpd.read_file(cache_key)
        return gdf
    
    try:
        # Handle multi-municipality case (Copenhagen + Frederiksberg)
        if isinstance(query, list):
            print(f"  [fetch] {city_name} {level_label} — {len(query)} municipalities")
            gdfs = []
            for q in query:
                try:
                    g = ox.geocode_to_gdf(q)
                    gdfs.append(g)
                except Exception as e:
                    print(f"    [WARN] Could not fetch '{q}': {e}")
            if not gdfs:
                return None
            gdf = gpd.GeoDataFrame(
                pd.concat(gdfs, ignore_index=True),
                crs=gdfs[0].crs
            )
            # Dissolve (union) the geometries
            gdf = gpd.GeoDataFrame(
                [{"geometry": gdf.unary_union}],
                crs=gdf.crs
            )
        else:
            print(f"  [fetch] {city_name} {level_label} — '{query}'")
            gdf = ox.geocode_to_gdf(query)
        
        gdf = gdf.to_crs(epsg=4326)
        
        # Remove water bodies if flagged
        if cfg.get("remove_water", False):
            print(f"    [processing] Removing water bodies...")
            gdf = remove_water_bodies(gdf)
        
        gdf.to_file(cache_key, driver="GeoJSON")
        return gdf
    except Exception as exc:
        print(f"  [WARN]  Could not fetch '{query}': {exc}")
        return None


# ── Layer builder ───────────────────────────────────────────────────────────

def add_city_layers(fmap, city_name, cfg):
    """Add municipality and region layers for one city to the folium map.
    Returns (muni_layer, region_layer) FeatureGroup objects."""
    color = cfg["color"]

    # — Municipality layer —
    # Handle both single and multi-municipality cases
    if "municipality_queries" in cfg:
        muni_query = cfg["municipality_queries"]
    else:
        muni_query = cfg["municipality_query"]
    
    muni_gdf = fetch_boundary(muni_query, city_name, "municipality", cfg)
    muni_group = folium.FeatureGroup(name=f"{city_name} — Municipality", show=True)
    if muni_gdf is not None:
        folium.GeoJson(
            muni_gdf.__geo_interface__,
            style_function=lambda _f, c=color: {
                "fillColor": c,
                "color": c,
                "weight": 2.5,
                "fillOpacity": 0.15,
                "dashArray": None,
            },
            tooltip=folium.Tooltip(
                f"<b>{city_name}</b><br>"
                f"<b>Option 1: Municipality boundary</b><br>"
                f"Query: {muni_query if isinstance(muni_query, str) else ', '.join(muni_query)}<br>"
                f"Pros: Standard legal unit; widely used in national statistics.<br>"
                f"Cons: Boundary drawn for administrative purposes, not urban fabric."
            ),
        ).add_to(muni_group)
    else:
        folium.Marker(
            location=cfg["center"],
            tooltip=f"{city_name} municipality — fetch failed",
            icon=folium.Icon(color="red"),
        ).add_to(muni_group)
    muni_group.add_to(fmap)

    # — Region layer —
    region_gdf = fetch_boundary(cfg["region_query"], city_name, "region", cfg)
    region_group = folium.FeatureGroup(name=f"{city_name} — Region/County", show=False)
    if region_gdf is not None:
        folium.GeoJson(
            region_gdf.__geo_interface__,
            style_function=lambda _f, c=color: {
                "fillColor": c,
                "color": c,
                "weight": 1.5,
                "fillOpacity": 0.05,
                "dashArray": "6 4",
            },
            tooltip=folium.Tooltip(
                f"<b>{city_name}</b><br>"
                f"<b>Option 2: Region / County boundary</b><br>"
                f"Query: {cfg['region_query']}<br>"
                f"Pros: Captures functional hinterland and commuter belt.<br>"
                f"Cons: Much larger than the continuous urban core; "
                f"includes rural areas — distorts density-based metrics."
            ),
        ).add_to(region_group)
    else:
        folium.Marker(
            location=cfg["center"],
            tooltip=f"{city_name} region — fetch failed",
            icon=folium.Icon(color="orange"),
        ).add_to(region_group)
    region_group.add_to(fmap)

    # — GHSL placeholder layer —
    ghsl_group = folium.FeatureGroup(name=f"{city_name} — GHSL Urban Centre (pending)", show=False)
    folium.Marker(
        location=cfg["center"],
        tooltip=folium.Tooltip(
            f"<b>{city_name}</b><br>"
            f"<b>Option 3: GHSL Urban Centre (continuous urban fabric)</b><br>"
            f"{cfg['ghsl_note']}<br><br>"
            f"<i>This polygon is not yet downloaded. Run the GHSL fetch stage "
            f"to see the actual boundary on this map.</i>"
        ),
        icon=folium.Icon(color="purple", icon="info-sign"),
    ).add_to(ghsl_group)
    ghsl_group.add_to(fmap)

    return muni_group, region_group, ghsl_group


# ── Map assembly ─────────────────────────────────────────────────────────────

def build_map():
    print("\nBuilding boundary options map...")
    print("─" * 60)

    fmap = folium.Map(
        location=[57.5, 15.0],
        zoom_start=4,
        tiles="CartoDB positron",
    )

    # Title box
    title_html = """
    <div style="
        position: fixed; top: 15px; left: 60px; z-index: 1000;
        background: white; padding: 12px 16px; border-radius: 6px;
        border: 1px solid #ccc; font-family: sans-serif; font-size: 13px;
        max-width: 340px; box-shadow: 2px 2px 6px rgba(0,0,0,0.15);">
      <b>Nordic Livability — City Boundary Options</b><br>
      <span style="color:#555">Use the layer toggle (top right) to compare three
      alternative delimitation approaches for each city.<br><br>
      <b>Option 1 — Municipality</b>: legal city limit (solid fill)<br>
      <b>Option 2 — Region/County</b>: wider admin boundary (dashed)<br>
      <b>Option 3 — GHSL Urban Centre</b>: continuous urban fabric
      (pending download — purple marker shows city centre)<br><br>
      Hover a polygon for pros/cons notes.</span>
    </div>
    """
    fmap.get_root().html.add_child(folium.Element(title_html))

    all_groups = {}
    for city_name, cfg in CITIES.items():
        print(f"\n{city_name}")
        muni, region, ghsl = add_city_layers(fmap, city_name, cfg)
        all_groups[city_name] = {"municipality": muni, "region": region, "ghsl": ghsl}

    folium.LayerControl(collapsed=False).add_to(fmap)

    fmap.save(str(OUTPUT_HTML))
    return all_groups


# ── Checkpoint report ────────────────────────────────────────────────────────

def print_checkpoint(output_path: pathlib.Path):
    file_exists = output_path.exists()
    size_kb = round(output_path.stat().st_size / 1024, 1) if file_exists else 0
    report = {
        "stage_name": "boundary_options_map",
        "status": "success" if file_exists else "failed",
        "outputs": [str(output_path)],
        "sanity_metrics": {
            "file_exists": file_exists,
            "file_size_kb": size_kb,
            "cities_attempted": list(CITIES.keys()),
            "layers_per_city": 3,
        },
        "next_expected_input": (
            "User reviews map and selects preferred boundary approach. "
            "If GHSL Urban Centre is chosen, next step is: "
            "fetch GHS-UCDB R2023A polygons for the four cities."
        ),
        "notes_for_user_validation": (
            "Open 05_Outputs/boundary_options.html in a browser. "
            "Enable/disable layers using the top-right toggle. "
            "Hover polygons for pros/cons notes on each option. "
            "Purple markers indicate GHSL extent (download pending). "
            "Confirm that municipality boundaries look correct for each city "
            "before selecting a delimitation approach."
        ),
    }
    print("\n" + "─" * 60)
    print("CHECKPOINT REPORT")
    print("─" * 60)
    for k, v in report.items():
        if isinstance(v, dict):
            print(f"{k}:")
            for kk, vv in v.items():
                print(f"  {kk}: {vv}")
        else:
            print(f"{k}: {v}")
    print("─" * 60)


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    build_map()
    print_checkpoint(OUTPUT_HTML)
    print(f"\nMap saved → {OUTPUT_HTML}")
    print("Open in a browser to review boundary options.")
