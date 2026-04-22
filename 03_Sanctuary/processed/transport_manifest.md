# Public Transport Stops — Processed Manifest

## Source
- Raw manifest ref: `03_Sanctuary/raw/_manifest.md` transport rows dated 2026-04-22
- Raw binary paths:
  - `00_Binary/raw/transport_stop_helsinki.gpkg`
  - `00_Binary/raw/transport_stop_oslo.gpkg`
  - `00_Binary/raw/transport_stop_copenhagen.gpkg`
  - `00_Binary/raw/transport_stop_stockholm.gpkg`

## Transformation
- Reprojected from EPSG:4326 to EPSG:25833.
- Geometry validity normalization: `buffer(0)` skipped for Point geometries (not applicable).
- Null/empty geometries dropped.
- Column schema reduced at raw fetch stage to stable allowlist: `public_transport`, `railway`, `highway`, `name`, `network`, `operator`.
- Raw fetch combined three separate Overpass queries for stability: `public_transport=stop_position`, `railway=station`, `highway=bus_stop`.

## Attributes (NOIR)

| Attribute | Type | NOIR Level | Ontology Ref |
|---|---|---|---|
| `public_transport` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `railway` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `highway` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `name` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `network` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `operator` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `geometry` | point | Nominal | `02_Modelling/Ontology.md#geographic` |

## Output

| City | Derived File | Features | CRS |
|---|---|---|---|
| Helsinki | `00_Binary/derived/transport_stop_helsinki_epsg25833.gpkg` | 3,212 | EPSG:25833 |
| Oslo | `00_Binary/derived/transport_stop_oslo_epsg25833.gpkg` | 3,465 | EPSG:25833 |
| Copenhagen | `00_Binary/derived/transport_stop_copenhagen_epsg25833.gpkg` | 2,429 | EPSG:25833 |
| Stockholm | `00_Binary/derived/transport_stop_stockholm_epsg25833.gpkg` | 2,557 | EPSG:25833 |

## Notes
- Geometry type: Point.
- Top stop types: `platform`, `stop_position`, `station`.
- At analysis stage, de-duplicate stops within walking distance (e.g., 50 m buffer union) if counting unique service points.
- Sanitized: 2026-04-22 via `10_scripts/analyze_sanitize_thematic.py`.
