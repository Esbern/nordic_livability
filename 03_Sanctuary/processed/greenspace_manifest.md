# Greenspace — Processed Manifest

## Source
- Raw manifest ref: `03_Sanctuary/raw/_manifest.md` greenspace rows dated 2026-04-22
- Raw binary paths:
  - `00_Binary/raw/greenspace_helsinki.gpkg`
  - `00_Binary/raw/greenspace_oslo.gpkg`
  - `00_Binary/raw/greenspace_copenhagen.gpkg`
  - `00_Binary/raw/greenspace_stockholm.gpkg`

## Transformation
- Reprojected from EPSG:4326 to EPSG:25833.
- Geometry validity normalization: `buffer(0)` applied to Polygon/MultiPolygon features.
- Null/empty geometries dropped.
- Column schema reduced at raw fetch stage to stable allowlist: `leisure`, `landuse`, `natural`, `name`, `access`.

## Attributes (NOIR)

| Attribute | Type | NOIR Level | Ontology Ref |
|---|---|---|---|
| `leisure` | text | Nominal | `02_Modelling/Ontology.md#greenspace` |
| `landuse` | text | Nominal | `02_Modelling/Ontology.md#greenspace` |
| `natural` | text | Nominal | `02_Modelling/Ontology.md#greenspace` |
| `name` | text | Nominal | `02_Modelling/Ontology.md#greenspace` |
| `access` | text | Ordinal | `02_Modelling/Ontology.md#greenspace` |
| `geometry` | polygon | Nominal | `02_Modelling/Ontology.md#geographic` |
| `area_m2` (derived at analysis) | float | Ratio | `02_Modelling/Ontology.md#measurement-units-and-scales` |

## Output

| City | Derived File | Features | Area (km²) | CRS |
|---|---|---|---|---|
| Helsinki | `00_Binary/derived/greenspace_helsinki_epsg25833.gpkg` | 3720 | 51.53 | EPSG:25833 |
| Oslo | `00_Binary/derived/greenspace_oslo_epsg25833.gpkg` | 424 | 5.30 | EPSG:25833 |
| Copenhagen | `00_Binary/derived/greenspace_copenhagen_epsg25833.gpkg` | 1493 | 15.90 | EPSG:25833 |
| Stockholm | `00_Binary/derived/greenspace_stockholm_epsg25833.gpkg` | 2156 | 42.35 | EPSG:25833 |

## Notes
- Geometry type: Polygon / MultiPolygon.
- OSM query: `leisure=park OR landuse=forest`.
- Oslo's low feature count and area reflects tight municipal boundary (inner city only).
- Helsinki and Stockholm have the largest greenspace coverage by area.
- Sanitized: 2026-04-22 via `10_scripts/analyze_sanitize_thematic.py`.
