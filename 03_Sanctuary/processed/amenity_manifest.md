# Amenity — Processed Manifest

## Source
- Raw manifest ref: `03_Sanctuary/raw/_manifest.md` amenity rows dated 2026-04-22
- Raw binary paths:
  - `00_Binary/raw/amenity_helsinki.gpkg`
  - `00_Binary/raw/amenity_oslo.gpkg`
  - `00_Binary/raw/amenity_copenhagen.gpkg`
  - `00_Binary/raw/amenity_stockholm.gpkg`

## Transformation
- Reprojected from EPSG:4326 to EPSG:25833.
- Geometry validity normalization: `buffer(0)` applied only to Polygon/MultiPolygon features.
- Null/empty geometries dropped.
- Column schema reduced at raw fetch stage to stable allowlist: `amenity`, `name`, `operator`, `brand`, `access`.

## Attributes (NOIR)

| Attribute | Type | NOIR Level | Ontology Ref |
|---|---|---|---|
| `amenity` | text | Nominal | `02_Modelling/Ontology.md#amenity` |
| `name` | text | Nominal | `02_Modelling/Ontology.md#amenity` |
| `operator` | text | Nominal | `02_Modelling/Ontology.md#amenity` |
| `brand` | text | Nominal | `02_Modelling/Ontology.md#amenity` |
| `access` | text | Ordinal | `02_Modelling/Ontology.md#amenity` |
| `geometry` | point | Nominal | `02_Modelling/Ontology.md#geographic` |

## Output

| City | Derived File | Features | CRS |
|---|---|---|---|
| Helsinki | `00_Binary/derived/amenity_helsinki_epsg25833.gpkg` | 2051 | EPSG:25833 |
| Oslo | `00_Binary/derived/amenity_oslo_epsg25833.gpkg` | 1678 | EPSG:25833 |
| Copenhagen | `00_Binary/derived/amenity_copenhagen_epsg25833.gpkg` | 1912 | EPSG:25833 |
| Stockholm | `00_Binary/derived/amenity_stockholm_epsg25833.gpkg` | 2828 | EPSG:25833 |

## Notes
- Top amenity types (by count): restaurant, café, kindergarten/bank.
- Geometry type: Point.
- Sanitized: 2026-04-22 via `10_scripts/analyze_sanitize_thematic.py`.
