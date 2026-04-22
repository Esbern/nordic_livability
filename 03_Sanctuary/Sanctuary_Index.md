# Sanctuary Index

Track project-local datasets and transformation lineage from raw to processed binaries.

## Transformation Lineage Log

This table documents each dataset journey through the processing pipeline, linking raw manifests to processed outputs and recording applied transformations.

| Raw Manifest Ref | Transformation Applied | Processed Manifest Ref | Binary Path (derived) | NOIR Coverage | Date |
|---|---|---|---|---|---|
| `raw/_manifest.md` row N | e.g. "reproject to EPSG:25833, filter by boundary, harmonize columns" | `processed/[dataset]_manifest.md` | `00_Binary/derived/[filename]` | *See processed manifest* | YYYY-MM-DD |
| `03_Sanctuary/raw/_manifest.md` boundary rows (2026-04-22) | Dissolve to one geometry per city, geometry validity normalization (`buffer(0)`), reproject EPSG:4326 -> EPSG:25833 | `03_Sanctuary/processed/city_boundaries_manifest.md` | `00_Binary/derived/boundary_*_epsg25833.gpkg` | `city` (Nominal), `geometry` (Nominal), area-derived metric (Ratio) | 2026-04-22 |
| `03_Sanctuary/raw/_manifest.md` amenity rows (2026-04-22) | Schema reduction to stable columns, null/empty geometry drop, reproject EPSG:4326 -> EPSG:25833 | `03_Sanctuary/processed/amenity_manifest.md` | `00_Binary/derived/amenity_*_epsg25833.gpkg` | `amenity` (Nominal), `name` (Nominal), `geometry` Point (Nominal) | 2026-04-22 |
| `03_Sanctuary/raw/_manifest.md` greenspace rows (2026-04-22) | Schema reduction, polygon `buffer(0)` validity fix, reproject EPSG:4326 -> EPSG:25833 | `03_Sanctuary/processed/greenspace_manifest.md` | `00_Binary/derived/greenspace_*_epsg25833.gpkg` | `leisure`/`landuse` (Nominal), `geometry` Polygon (Nominal), `area_m2` (Ratio) | 2026-04-22 |
| `03_Sanctuary/raw/_manifest.md` street rows (2026-04-22) | Schema reduction, null/empty geometry drop, reproject EPSG:4326 -> EPSG:25833 | `03_Sanctuary/processed/street_manifest.md` | `00_Binary/derived/street_network_*_epsg25833.gpkg` | `highway` (Nominal), `bicycle`/`foot` (Nominal), `geometry` LineString (Nominal), `length_m` (Ratio) | 2026-04-22 |
| `03_Sanctuary/raw/_manifest.md` transport rows (2026-04-22) | Schema reduction, null/empty geometry drop, reproject EPSG:4326 -> EPSG:25833 | `03_Sanctuary/processed/transport_manifest.md` | `00_Binary/derived/transport_stop_*_epsg25833.gpkg` | `public_transport`/`railway` (Nominal), `geometry` Point (Nominal) | 2026-04-22 |
| `03_Sanctuary/raw/_manifest.md` water rows (2026-04-22) | Schema reduction, polygon `buffer(0)` validity fix, null/empty drop, reproject EPSG:4326 -> EPSG:25833 | `03_Sanctuary/processed/water_manifest.md` | `00_Binary/derived/water_*_epsg25833.gpkg` | `natural`/`waterway` (Nominal), `geometry` mixed Poly/Line (Nominal), `area_m2`/`length_m` (Ratio) | 2026-04-22 |

## Usage

- One row per dataset transformation.
- Link to specific row numbers in raw manifest.
- Reference processed manifest for attribute-level NOIR levels and lineage detail.
- Update this index whenever a new processed dataset is derived.
