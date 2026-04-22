"""
visualize_phase5_report.py

Phase 5 output script: create a PDF report with city maps and comparison graphs.

Workflow purpose:
- Load Phase 4 scores and derived city layers.
- Render one page per city with thematic overlays.
- Render comparison charts to highlight cross-city differences.
- Export a single PDF to 05_Outputs/.

Core logic:
- load_city_layers(): open boundary/thematic data per city
- make_city_map_page(): render individual city map page
- make_comparison_pages(): render score and metric charts
"""

from __future__ import annotations

import argparse
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "00_Binary" / "derived"
OUTPUT = ROOT / "05_Outputs"
SCORES_CSV = OUTPUT / "livability_scores.csv"
REPORT_PDF_STANDARD = OUTPUT / "nordic_livability_report.pdf"
REPORT_PDF_PRESENTATION = OUTPUT / "nordic_livability_report_presentation.pdf"
REPORT_PDF_PRINT = OUTPUT / "nordic_livability_report_print.pdf"

CITIES = ["Copenhagen", "Stockholm", "Oslo", "Helsinki"]


def layer_path(city: str, layer: str) -> Path:
    lc = city.lower()
    if layer == "boundary":
        return DERIVED / f"boundary_{lc}_epsg25833.gpkg"
    if layer == "amenity":
        return DERIVED / f"amenity_{lc}_epsg25833.gpkg"
    if layer == "greenspace":
        return DERIVED / f"greenspace_{lc}_epsg25833.gpkg"
    if layer == "street":
        return DERIVED / f"street_network_{lc}_epsg25833.gpkg"
    if layer == "transport":
        return DERIVED / f"transport_stop_{lc}_epsg25833.gpkg"
    if layer == "water":
        return DERIVED / f"water_{lc}_epsg25833.gpkg"
    raise ValueError(f"Unsupported layer: {layer}")


def load_city_layers(city: str) -> dict[str, gpd.GeoDataFrame]:
    layers = {
        "boundary": gpd.read_file(layer_path(city, "boundary")),
        "amenity": gpd.read_file(layer_path(city, "amenity")),
        "greenspace": gpd.read_file(layer_path(city, "greenspace")),
        "street": gpd.read_file(layer_path(city, "street")),
        "transport": gpd.read_file(layer_path(city, "transport")),
        "water": gpd.read_file(layer_path(city, "water")),
    }
    return layers


def sampled(gdf: gpd.GeoDataFrame, max_rows: int) -> gpd.GeoDataFrame:
    if len(gdf) <= max_rows:
        return gdf
    step = max(1, len(gdf) // max_rows)
    return gdf.iloc[::step].copy()


def save_page(pdf: PdfPages, fig: plt.Figure, variant: str, dpi: int = 300):
    """Use print-safe save settings for the print variant."""
    if variant == "print":
        pdf.savefig(fig, dpi=dpi)
    else:
        pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def make_title_page(pdf: PdfPages, scores: pd.DataFrame, variant: str):
    title_size = 28 if variant == "presentation" else 24
    subtitle_size = 14 if variant == "presentation" else 12
    body_size = 12 if variant == "presentation" else 11
    table_font = 12 if variant == "presentation" else 11

    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    ax.axis("off")

    ax.text(
        0.02,
        0.95,
        "Nordic Livability Comparative Report",
        fontsize=title_size,
        fontweight="bold",
        va="top",
    )
    subtitle = "Helsinki, Oslo, Copenhagen, Stockholm | OSM-based city-level comparison"
    if variant == "print":
        subtitle += " | Print-ready edition"

    ax.text(
        0.02,
        0.88,
        subtitle,
        fontsize=subtitle_size,
        color="#444444",
    )

    table_df = scores[["rank", "city", "livability_composite_score"]].copy()
    table_df["livability_composite_score"] = table_df["livability_composite_score"].map(lambda v: f"{v:.2f}")

    table = ax.table(
        cellText=table_df.values,
        colLabels=["Rank", "City", "Composite Score"],
        bbox=[0.02, 0.50, 0.55, 0.30],
        cellLoc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(table_font)

    ax.text(
        0.02,
        0.40,
        "Method notes",
        fontsize=subtitle_size + 2,
        fontweight="bold",
    )
    ax.text(
        0.02,
        0.36,
        "- Equal weighting across five dimensions (Green, Amenity, Mobility, Transit, Blue Space)",
        fontsize=body_size,
    )
    ax.text(
        0.02,
        0.32,
        "- Sub-metrics normalized with min-max scaling (0-100) across four cities",
        fontsize=body_size,
    )
    ax.text(
        0.02,
        0.28,
        "- Urban density dimension deferred (population layer not included)",
        fontsize=body_size,
    )

    save_page(pdf, fig, variant)


def make_city_map_page(pdf: PdfPages, city: str, row: pd.Series, layers: dict[str, gpd.GeoDataFrame], variant: str):
    boundary = layers["boundary"]
    greenspace = layers["greenspace"]
    if variant == "print":
        street_max, amenity_max, transport_max = 12000, 800, 900
    elif variant == "presentation":
        street_max, amenity_max, transport_max = 16000, 1200, 1200
    else:
        street_max, amenity_max, transport_max = 30000, 2500, 2500

    street = sampled(layers["street"], max_rows=street_max)
    amenity = sampled(layers["amenity"], max_rows=amenity_max)
    transport = sampled(layers["transport"], max_rows=transport_max)
    water = layers["water"]

    water_poly = water[water.geometry.type.isin(["Polygon", "MultiPolygon"])].copy()
    water_line = sampled(
        water[water.geometry.type.isin(["LineString", "MultiLineString"])].copy(),
        max_rows=6000 if variant == "print" else (8000 if variant == "presentation" else 15000),
    )

    if variant == "print":
        map_title = "Print Map"
    elif variant == "presentation":
        map_title = "Publication Map"
    else:
        map_title = "Layered Livability Context"
    title_size = 18 if variant == "presentation" else 16
    summary_size = 11 if variant == "presentation" else 10

    fig, ax = plt.subplots(figsize=(11.69, 8.27))
    ax.set_aspect("equal")

    if variant == "print":
        boundary.plot(ax=ax, facecolor="#fbfbfb", edgecolor="#111111", linewidth=1.8)
        greenspace.plot(ax=ax, color="#d9d9d9", alpha=0.95, linewidth=0)
        water_poly.plot(ax=ax, color="#bdbdbd", alpha=0.92, linewidth=0)
        street.plot(ax=ax, color="#7a7a7a", linewidth=0.28, alpha=0.55)
        water_line.plot(ax=ax, color="#4a4a4a", linewidth=0.55, alpha=0.9)
        amenity.plot(ax=ax, color="#303030", markersize=2.4, alpha=0.35)
        transport.plot(ax=ax, color="#101010", marker="^", markersize=5.2, alpha=0.7)
    else:
        boundary.plot(ax=ax, facecolor="#f8f8f8", edgecolor="#1f1f1f", linewidth=1.6)
        greenspace.plot(ax=ax, color="#5ca85a", alpha=0.55 if variant == "presentation" else 0.45, linewidth=0)
        water_poly.plot(ax=ax, color="#6aaed6", alpha=0.60 if variant == "presentation" else 0.55, linewidth=0)
        street.plot(ax=ax, color="#727272", linewidth=0.25 if variant == "presentation" else 0.20, alpha=0.45)
        water_line.plot(ax=ax, color="#2e6f9e", linewidth=0.45 if variant == "presentation" else 0.35, alpha=0.75)
        amenity.plot(ax=ax, color="#b33a3a", markersize=3.4 if variant == "presentation" else 3, alpha=0.45)
        transport.plot(ax=ax, color="#1a1a1a", marker="^", markersize=5.8 if variant == "presentation" else 5, alpha=0.65)

    minx, miny, maxx, maxy = boundary.total_bounds
    pad_x = (maxx - minx) * 0.05
    pad_y = (maxy - miny) * 0.05
    ax.set_xlim(minx - pad_x, maxx + pad_x)
    ax.set_ylim(miny - pad_y, maxy + pad_y)
    ax.set_title(f"{city} - {map_title}", fontsize=title_size, loc="left", pad=12)
    ax.set_axis_off()

    legend_items = [
        Patch(facecolor="#6dbf67", edgecolor="none", label="Greenspace"),
        Patch(facecolor="#7ab8e6", edgecolor="none", label="Water bodies"),
        Line2D([0], [0], color="#8c8c8c", lw=1.2, label="Street network"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#c53b3b", markersize=6, label="Amenities"),
        Line2D([0], [0], marker="^", color="w", markerfacecolor="#1c1c1c", markersize=7, label="Transport stops"),
    ]
    if variant == "print":
        legend_items = [
            Patch(facecolor="#d9d9d9", edgecolor="none", label="Greenspace"),
            Patch(facecolor="#bdbdbd", edgecolor="none", label="Water"),
            Line2D([0], [0], color="#7a7a7a", lw=1.2, label="Street network"),
            Line2D([0], [0], marker="^", color="w", markerfacecolor="#101010", markersize=7, label="Transport"),
        ]
    elif variant == "presentation":
        legend_items = [
            Patch(facecolor="#5ca85a", edgecolor="none", label="Greenspace"),
            Patch(facecolor="#6aaed6", edgecolor="none", label="Water"),
            Line2D([0], [0], color="#727272", lw=1.2, label="Street network"),
            Line2D([0], [0], marker="^", color="w", markerfacecolor="#1a1a1a", markersize=7, label="Transport"),
        ]
    ax.legend(handles=legend_items, loc="lower left", frameon=True, framealpha=0.92)

    summary_text = (
        f"Rank: {int(row['rank'])} | Composite: {row['livability_composite_score']:.2f}\n"
        f"Green: {row['green_space_score']:.2f} | Amenity: {row['amenity_richness_score']:.2f}\n"
        f"Mobility: {row['active_mobility_score']:.2f} | Transit: {row['transit_access_score']:.2f}\n"
        f"Blue space: {row['blue_space_score']:.2f}"
    )
    ax.text(
        0.99,
        0.02,
        summary_text,
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=summary_size,
        bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "#444444"},
    )

    save_page(pdf, fig, variant)


def make_comparison_pages(pdf: PdfPages, scores: pd.DataFrame, variant: str):
    title_size = 16 if variant == "presentation" else 13
    tick_size = 11 if variant == "presentation" else 10

    fig, axes = plt.subplots(2, 1, figsize=(11.69, 8.27), constrained_layout=True)

    city = scores["city"]
    composite = scores["livability_composite_score"]
    if variant == "print":
        bar_colors = ["#1f1f1f", "#4a4a4a", "#767676", "#a0a0a0"]
        bar_hatches = ["///", "\\\\", "xx", ".."]
        bars = axes[0].bar(city, composite, color=bar_colors, edgecolor="#111111")
        for b, h in zip(bars, bar_hatches):
            b.set_hatch(h)
    else:
        axes[0].bar(city, composite, color=["#c53b3b", "#7ab8e6", "#9b59b6", "#6dbf67"])
    axes[0].set_title("Composite Livability Scores", fontsize=title_size)
    axes[0].set_ylabel("Score (0-100)", fontsize=tick_size)
    axes[0].grid(axis="y", linestyle="--", alpha=0.3)
    axes[0].tick_params(axis="both", labelsize=tick_size)

    dim_cols = [
        "green_space_score",
        "amenity_richness_score",
        "active_mobility_score",
        "transit_access_score",
        "blue_space_score",
    ]
    dim_labels = ["Green", "Amenity", "Mobility", "Transit", "Blue"]
    x = range(len(city))
    width = 0.15
    for i, col in enumerate(dim_cols):
        bar = axes[1].bar([v + (i - 2) * width for v in x], scores[col], width=width, label=dim_labels[i])
        if variant == "print":
            hatch_cycle = ["///", "\\\\", "xx", "..", "++"]
            gray_cycle = ["#1f1f1f", "#3a3a3a", "#5a5a5a", "#7a7a7a", "#9a9a9a"]
            for b in bar:
                b.set_facecolor(gray_cycle[i])
                b.set_edgecolor("#111111")
                b.set_hatch(hatch_cycle[i])
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(city)
    axes[1].set_title("Dimension-Level Comparison", fontsize=title_size)
    axes[1].set_ylabel("Score (0-100)", fontsize=tick_size)
    axes[1].legend(ncol=5, loc="upper center")
    axes[1].grid(axis="y", linestyle="--", alpha=0.3)
    axes[1].tick_params(axis="both", labelsize=tick_size)

    save_page(pdf, fig, variant)

    fig2, axs = plt.subplots(2, 2, figsize=(11.69, 8.27), constrained_layout=True)

    axs[0, 0].bar(city, scores["green_coverage_pct"], color="#6dbf67" if variant != "print" else "#4a4a4a")
    axs[0, 0].set_title("Greenspace Coverage (%)", fontsize=title_size - 1)
    axs[0, 0].grid(axis="y", linestyle="--", alpha=0.3)

    axs[0, 1].bar(city, scores["amenity_density_per_km2"], color="#c53b3b" if variant != "print" else "#6a6a6a")
    axs[0, 1].set_title("Amenity Density (per km²)", fontsize=title_size - 1)
    axs[0, 1].grid(axis="y", linestyle="--", alpha=0.3)

    axs[1, 0].bar(city, scores["network_density_km_per_km2"], color="#8c8c8c" if variant != "print" else "#2f2f2f")
    axs[1, 0].set_title("Street Network Density (km per km²)", fontsize=title_size - 1)
    axs[1, 0].grid(axis="y", linestyle="--", alpha=0.3)

    axs[1, 1].bar(city, scores["transit_density_per_km2"], color="#1c1c1c" if variant != "print" else "#8a8a8a")
    axs[1, 1].set_title("Transit Stop Density (per km²)", fontsize=title_size - 1)
    axs[1, 1].grid(axis="y", linestyle="--", alpha=0.3)

    if variant == "print":
        hatch_map = ["//", "\\", "xx", ".."]
        for p in axs[0, 0].patches:
            p.set_hatch(hatch_map[0])
            p.set_edgecolor("#111111")
        for p in axs[0, 1].patches:
            p.set_hatch(hatch_map[1])
            p.set_edgecolor("#111111")
        for p in axs[1, 0].patches:
            p.set_hatch(hatch_map[2])
            p.set_edgecolor("#111111")
        for p in axs[1, 1].patches:
            p.set_hatch(hatch_map[3])
            p.set_edgecolor("#111111")

    for ax in axs.flat:
        ax.tick_params(axis="x", rotation=20)
        ax.tick_params(axis="both", labelsize=tick_size)

    save_page(pdf, fig2, variant)


def print_checkpoint(page_count: int, report_path: Path, variant: str):
    print("=" * 70)
    print("CHECKPOINT REPORT")
    print("=" * 70)
    print("stage_name: phase5_visual_report")
    print(f"variant: {variant}")
    print("status: success")
    print("outputs:")
    print(f"  - {report_path.relative_to(ROOT)}")
    print("sanity_metrics:")
    print(f"  pages_written: {page_count}")
    print(f"  file_size_mb: {report_path.stat().st_size / (1024 * 1024):.2f}")
    print("next_expected_input: user review of maps/charts for communication refinements")
    print("notes_for_user_validation:")
    print("  - Individual city maps include layered thematic context and score summary box.")
    print("  - Comparison pages emphasize rank, dimension spread, and key density differences.")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--quiet", action="store_true", help="Reduce progress logging")
    parser.add_argument(
        "--variant",
        choices=["standard", "presentation", "print"],
        default="standard",
        help="Report style variant",
    )
    args = parser.parse_args()

    if not SCORES_CSV.exists():
        raise FileNotFoundError(f"Missing score file: {SCORES_CSV.relative_to(ROOT)}")

    OUTPUT.mkdir(parents=True, exist_ok=True)
    scores = pd.read_csv(SCORES_CSV)
    scores = scores.sort_values("rank").reset_index(drop=True)
    if args.variant == "presentation":
        report_path = REPORT_PDF_PRESENTATION
    elif args.variant == "print":
        report_path = REPORT_PDF_PRINT
    else:
        report_path = REPORT_PDF_STANDARD

    page_count = 0
    with PdfPages(report_path) as pdf:
        if not args.quiet:
            print("rendering title page...")
        make_title_page(pdf, scores, args.variant)
        page_count += 1

        for city in CITIES:
            if not args.quiet:
                print(f"rendering map page: {city}...")
            row = scores[scores["city"] == city].iloc[0]
            layers = load_city_layers(city)
            make_city_map_page(pdf, city, row, layers, args.variant)
            page_count += 1

        if not args.quiet:
            print("rendering comparison chart pages...")
        make_comparison_pages(pdf, scores, args.variant)
        page_count += 2

    print_checkpoint(page_count, report_path, args.variant)


if __name__ == "__main__":
    main()
