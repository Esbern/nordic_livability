"""
analyze_phase4_livability_scores.py

Phase 4 analysis: compute per-city livability dimension scores and a composite index.

Workflow purpose:
- Use sanitized thematic binaries in 00_Binary/derived/.
- Calculate city-level raw metrics for five dimensions.
- Normalize sub-metrics to 0-100 via min-max scaling across four cities.
- Apply equal weighting across dimensions for the composite score.

Core logic location:
- Metric derivation: compute_city_metrics()
- Normalization: minmax_scores()
- Dimension scoring and output assembly: build_scores()

Assumptions:
- EPSG:25833 inputs for all layers.
- City-level aggregate metrics only (no network routing in this phase).
- Urban density dimension is deferred (population layer unavailable).

Usage:
- micromamba run -n nordic-livability python 10_scripts/analyze_phase4_livability_scores.py
- micromamba run -n nordic-livability python 10_scripts/analyze_phase4_livability_scores.py --quiet
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DERIVED_DIR = ROOT / "00_Binary" / "derived"
OUTPUT_DIR = ROOT / "05_Outputs"
OUTPUT_CSV = OUTPUT_DIR / "livability_scores.csv"

CITIES = ["helsinki", "oslo", "copenhagen", "stockholm"]
ACTIVE_HIGHWAY_TYPES = {"cycleway", "footway", "pedestrian", "path", "living_street"}
ESSENTIAL_AMENITIES = {"hospital", "clinic", "pharmacy", "school"}


@dataclass
class CityMetrics:
    city: str
    city_area_km2: float
    green_coverage_pct: float
    green_feature_density_per_km2: float
    amenity_density_per_km2: float
    essential_amenity_completeness: float
    total_street_length_km: float
    active_street_pct: float
    network_density_km_per_km2: float
    transit_density_per_km2: float
    water_coverage_pct: float
    waterway_density_km_per_km2: float


def _load(path: Path) -> gpd.GeoDataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing required input: {path.relative_to(ROOT)}")
    return gpd.read_file(path)


def _paths(city: str) -> dict[str, Path]:
    return {
        "boundary": DERIVED_DIR / f"boundary_{city}_epsg25833.gpkg",
        "amenity": DERIVED_DIR / f"amenity_{city}_epsg25833.gpkg",
        "greenspace": DERIVED_DIR / f"greenspace_{city}_epsg25833.gpkg",
        "street": DERIVED_DIR / f"street_network_{city}_epsg25833.gpkg",
        "transport": DERIVED_DIR / f"transport_stop_{city}_epsg25833.gpkg",
        "water": DERIVED_DIR / f"water_{city}_epsg25833.gpkg",
    }


def compute_city_metrics(city: str) -> CityMetrics:
    p = _paths(city)

    boundary = _load(p["boundary"])
    amenity = _load(p["amenity"])
    greenspace = _load(p["greenspace"])
    street = _load(p["street"])
    transport = _load(p["transport"])
    water = _load(p["water"])

    city_area_km2 = float(boundary.geometry.area.sum() / 1_000_000)

    green_area_km2 = float(greenspace.geometry.area.sum() / 1_000_000)
    green_coverage_pct = (green_area_km2 / city_area_km2 * 100.0) if city_area_km2 > 0 else 0.0
    green_feature_density_per_km2 = float(len(greenspace) / city_area_km2) if city_area_km2 > 0 else 0.0

    amenity_density_per_km2 = float(len(amenity) / city_area_km2) if city_area_km2 > 0 else 0.0
    amenity_types = set(amenity["amenity"].dropna().astype(str).tolist()) if "amenity" in amenity.columns else set()
    essential_present = sum(1 for t in ESSENTIAL_AMENITIES if t in amenity_types)
    essential_amenity_completeness = float(essential_present / len(ESSENTIAL_AMENITIES) * 100.0)

    total_street_length_km = float(street.geometry.length.sum() / 1_000)
    if "highway" in street.columns:
        active_mask = street["highway"].astype(str).isin(ACTIVE_HIGHWAY_TYPES)
        active_street_length_km = float(street.loc[active_mask, "geometry"].length.sum() / 1_000)
    else:
        active_street_length_km = 0.0
    active_street_pct = (active_street_length_km / total_street_length_km * 100.0) if total_street_length_km > 0 else 0.0
    network_density_km_per_km2 = float(total_street_length_km / city_area_km2) if city_area_km2 > 0 else 0.0

    transit_density_per_km2 = float(len(transport) / city_area_km2) if city_area_km2 > 0 else 0.0

    poly_mask = water.geometry.type.isin(["Polygon", "MultiPolygon"])
    line_mask = water.geometry.type.isin(["LineString", "MultiLineString"])
    water_poly_area_km2 = float(water.loc[poly_mask, "geometry"].area.sum() / 1_000_000)
    water_line_length_km = float(water.loc[line_mask, "geometry"].length.sum() / 1_000)
    water_coverage_pct = (water_poly_area_km2 / city_area_km2 * 100.0) if city_area_km2 > 0 else 0.0
    waterway_density_km_per_km2 = float(water_line_length_km / city_area_km2) if city_area_km2 > 0 else 0.0

    return CityMetrics(
        city=city,
        city_area_km2=city_area_km2,
        green_coverage_pct=green_coverage_pct,
        green_feature_density_per_km2=green_feature_density_per_km2,
        amenity_density_per_km2=amenity_density_per_km2,
        essential_amenity_completeness=essential_amenity_completeness,
        total_street_length_km=total_street_length_km,
        active_street_pct=active_street_pct,
        network_density_km_per_km2=network_density_km_per_km2,
        transit_density_per_km2=transit_density_per_km2,
        water_coverage_pct=water_coverage_pct,
        waterway_density_km_per_km2=waterway_density_km_per_km2,
    )


def minmax_scores(series: pd.Series) -> pd.Series:
    minimum = float(series.min())
    maximum = float(series.max())
    if maximum == minimum:
        return pd.Series([100.0] * len(series), index=series.index)
    return ((series - minimum) / (maximum - minimum) * 100.0).round(4)


def build_scores(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    score_columns = {
        "green_coverage_pct": "score_green_coverage",
        "green_feature_density_per_km2": "score_green_density",
        "amenity_density_per_km2": "score_amenity_density",
        "active_street_pct": "score_active_street_pct",
        "network_density_km_per_km2": "score_network_density",
        "transit_density_per_km2": "score_transit_density",
        "water_coverage_pct": "score_water_coverage",
        "waterway_density_km_per_km2": "score_waterway_density",
    }

    for raw_col, score_col in score_columns.items():
        df[score_col] = minmax_scores(df[raw_col])

    df["green_space_score"] = (
        df[["score_green_coverage", "score_green_density"]].mean(axis=1).round(4)
    )
    df["amenity_richness_score"] = df[["score_amenity_density"]].mean(axis=1).round(4)
    df["active_mobility_score"] = (
        df[["score_active_street_pct", "score_network_density"]].mean(axis=1).round(4)
    )
    df["transit_access_score"] = df[["score_transit_density"]].mean(axis=1).round(4)
    df["blue_space_score"] = (
        df[["score_water_coverage", "score_waterway_density"]].mean(axis=1).round(4)
    )

    df["livability_composite_score"] = (
        df[
            [
                "green_space_score",
                "amenity_richness_score",
                "active_mobility_score",
                "transit_access_score",
                "blue_space_score",
            ]
        ]
        .mean(axis=1)
        .round(4)
    )

    df["city"] = df["city"].str.title()
    df = df.sort_values("livability_composite_score", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1
    return df


def print_checkpoint(df: pd.DataFrame):
    top = df.iloc[0]

    print("=" * 70)
    print("CHECKPOINT REPORT")
    print("=" * 70)
    print("stage_name: phase4_livability_scoring")
    print("status: success")
    print("outputs:")
    print(f"  - {OUTPUT_CSV.relative_to(ROOT)}")
    print("sanity_metrics:")
    print(f"  cities_scored: {len(df)}")
    print(
        "  composite_score_range: "
        f"min={df['livability_composite_score'].min():.2f}, "
        f"max={df['livability_composite_score'].max():.2f}"
    )
    print(
        "  top_city: "
        f"{top['city']} (score={top['livability_composite_score']:.2f})"
    )
    print("next_expected_input: phase5 narrative synthesis and visualization")
    print("notes_for_user_validation:")
    print("  - Equal weighting applied across all five dimensions.")
    print("  - Urban density dimension is excluded in this phase (population layer unavailable).")
    print("  - Water-heavy cities may dominate blue-space score under min-max scaling.")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quiet", action="store_true", help="Reduce progress logging")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for city in CITIES:
        if not args.quiet:
            print(f"processing {city}...", flush=True)
        rows.append(compute_city_metrics(city).__dict__)

    raw_df = pd.DataFrame(rows)
    scored_df = build_scores(raw_df)
    scored_df.to_csv(OUTPUT_CSV, index=False)

    print_checkpoint(scored_df)


if __name__ == "__main__":
    main()
