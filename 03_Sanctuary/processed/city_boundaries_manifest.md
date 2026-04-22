# City Boundaries — Processed Manifest

## Source
- Raw manifest ref: `03_Sanctuary/raw/_manifest.md` boundary rows dated 2026-04-22
- Raw binary paths:
  - `00_Binary/raw/boundary_helsinki.gpkg`
  - `00_Binary/raw/boundary_oslo.gpkg`
  - `00_Binary/raw/boundary_copenhagen.gpkg`
  - `00_Binary/raw/boundary_stockholm.gpkg`

## Transformation
- Reprojected from EPSG:4326 to EPSG:25833.
- Dissolved to one geometry per city.
- Geometry validity normalization using `buffer(0)`.
- No thematic attribute filtering applied.

## Attributes (NOIR)

| Attribute | Type | NOIR Level | Ontology Ref |
|---|---|---|---|
| `city` | text | Nominal | `02_Modelling/Ontology.md#geographic` |
| `geometry` | polygon | Nominal | `02_Modelling/Ontology.md#geographic` |
| `area_km2` (derived in checkpoint) | float | Ratio | `02_Modelling/Ontology.md#measurement-units-and-scales` |

## Output
- Binary paths:
  - `00_Binary/derived/boundary_helsinki_epsg25833.gpkg`
  - `00_Binary/derived/boundary_oslo_epsg25833.gpkg`
  - `00_Binary/derived/boundary_copenhagen_epsg25833.gpkg`
  - `00_Binary/derived/boundary_stockholm_epsg25833.gpkg`
- CRS: EPSG:25833
- Row count: 1 feature per city
