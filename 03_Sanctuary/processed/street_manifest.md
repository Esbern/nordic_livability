# Street Network — Processed Manifest

## Source
- Raw manifest ref: `03_Sanctuary/raw/_manifest.md` street rows dated 2026-04-22
- Raw binary paths:
  - `00_Binary/raw/street_network_helsinki.gpkg`
  - `00_Binary/raw/street_network_oslo.gpkg`
  - `00_Binary/raw/street_network_copenhagen.gpkg`
  - `00_Binary/raw/street_network_stockholm.gpkg`

## Transformation
- Reprojected from EPSG:4326 to EPSG:25833.
- Geometry validity normalization: `buffer(0)` skipped for LineString geometries (not applicable).
- Null/empty geometries dropped.
- Column schema reduced at raw fetch stage to stable allowlist: `highway`, `name`, `bicycle`, `foot`, `oneway`, `maxspeed`, `surface`.

## Attributes (NOIR)

| Attribute | Type | NOIR Level | Ontology Ref |
|---|---|---|---|
| `highway` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `name` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `bicycle` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `foot` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `oneway` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `maxspeed` | text | Ordinal | `02_Modelling/Ontology.md#mobility` |
| `surface` | text | Nominal | `02_Modelling/Ontology.md#mobility` |
| `geometry` | linestring | Nominal | `02_Modelling/Ontology.md#geographic` |
| `length_m` (derived at analysis) | float | Ratio | `02_Modelling/Ontology.md#measurement-units-and-scales` |

## Output

| City | Derived File | Features | Total Length (km) | CRS |
|---|---|---|---|---|
| Helsinki | `00_Binary/derived/street_network_helsinki_epsg25833.gpkg` | 155,105 | 8,181.75 | EPSG:25833 |
| Oslo | `00_Binary/derived/street_network_oslo_epsg25833.gpkg` | 97,996 | 8,137.81 | EPSG:25833 |
| Copenhagen | `00_Binary/derived/street_network_copenhagen_epsg25833.gpkg` | 43,745 | 3,220.64 | EPSG:25833 |
| Stockholm | `00_Binary/derived/street_network_stockholm_epsg25833.gpkg` | 73,567 | 6,226.87 | EPSG:25833 |

## Notes
- Geometry type: LineString / MultiLineString.
- OSM query: `highway=*` (all highway types).
- Copenhagen's lower count reflects the smaller municipal boundary area (100.91 km²).
- At analysis stage, filter to `highway` types supporting active mobility (e.g., footway, cycleway, residential, tertiary).
- Sanitized: 2026-04-22 via `10_scripts/analyze_sanitize_thematic.py`.
