# Water Features — Processed Manifest

## Source
- Raw manifest ref: `03_Sanctuary/raw/_manifest.md` water rows dated 2026-04-22
- Raw binary paths:
  - `00_Binary/raw/water_helsinki.gpkg`
  - `00_Binary/raw/water_oslo.gpkg`
  - `00_Binary/raw/water_copenhagen.gpkg`
  - `00_Binary/raw/water_stockholm.gpkg`

## Transformation
- Reprojected from EPSG:4326 to EPSG:25833.
- Geometry validity normalization: `buffer(0)` applied only to Polygon/MultiPolygon features.
- Null/empty geometries dropped.
- Column schema reduced at raw fetch stage to stable allowlist: `natural`, `waterway`, `name`, `access`, `boat`, `tunnel`.
- Raw fetch combined two separate Overpass queries: `natural=water`, `waterway=*`.

## Attributes (NOIR)

| Attribute | Type | NOIR Level | Ontology Ref |
|---|---|---|---|
| `natural` | text | Nominal | `02_Modelling/Ontology.md#environment` |
| `waterway` | text | Nominal | `02_Modelling/Ontology.md#environment` |
| `name` | text | Nominal | `02_Modelling/Ontology.md#environment` |
| `access` | text | Ordinal | `02_Modelling/Ontology.md#environment` |
| `boat` | text | Nominal | `02_Modelling/Ontology.md#environment` |
| `tunnel` | text | Nominal | `02_Modelling/Ontology.md#environment` |
| `geometry` | polygon/linestring | Nominal | `02_Modelling/Ontology.md#geographic` |

## Output

| City | Derived File | Features | Poly Area (km²) | Line Length (km) | CRS |
|---|---|---|---|---|---|
| Helsinki | `00_Binary/derived/water_helsinki_epsg25833.gpkg` | 4,118 | 1.52 | 306.05 | EPSG:25833 |
| Oslo | `00_Binary/derived/water_oslo_epsg25833.gpkg` | 4,866 | 32.23 | 723.36 | EPSG:25833 |
| Copenhagen | `00_Binary/derived/water_copenhagen_epsg25833.gpkg` | 812 | 6.80 | 76.03 | EPSG:25833 |
| Stockholm | `00_Binary/derived/water_stockholm_epsg25833.gpkg` | 460 | 1,083.23 | 191.28 | EPSG:25833 |

## Notes
- Geometry type: mixed — Polygon/MultiPolygon (water bodies) and LineString/MultiLineString (waterways).
- Stockholm's very large water polygon area (1,083 km²) reflects the archipelago and Lake Mälaren within the extended municipal boundary.
- Oslo and Helsinki have high waterway line counts (fjord and coastal channels).
- At analysis stage, proximity to navigable/accessible water is the primary metric for the blue space livability dimension.
- Sanitized: 2026-04-22 via `10_scripts/analyze_sanitize_thematic.py`.
