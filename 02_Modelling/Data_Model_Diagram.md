# Data Model Diagram

## Conceptual Model

```
┌──────────────────────────────────────────────────────────────────────┐
│                         CITY (municipality)                          │
│                                                                      │
│    Boundary: OSM admin polygon (EPSG:4326)                          │
│    Properties: name, country, area_m2, boundary_geom                │
└──────────────────────────────────────────────────────────────────────┘
                                  │
                  ┌───────────────┼───────────────┐
                  │               │               │
                  ▼               ▼               ▼
         ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
         │   AMENITY   │  │ GREEN SPACE  │  │   TRANSPORT  │
         │   (points)  │  │  (polygons)  │  │  STOP (pt)   │
         │             │  │              │  │              │
         │ type        │  │ type         │  │ type         │
         │ location    │  │ area_m2      │  │ location     │
         │ access      │  │ access       │  │ service_type │
         └──────────────┘  └──────────────┘  └──────────────┘
                  │               │               │
                  └───────────────┼───────────────┘
                                  │
                        ┌─────────┴─────────┐
                        │                   │
                        ▼                   ▼
                  ┌──────────────┐    ┌──────────────┐
                  │ STREET NETWORK│    │  WATER BODY │
                  │  (polylines)  │    │  (polygons)  │
                  │               │    │              │
                  │ highway_type  │    │ type         │
                  │ length_m      │    │ area_m2      │
                  │ bike/foot     │    │ access       │
                  └──────────────┘    └──────────────┘
```

## Logical Structure

### Raw OSM tables (input)

| Table | Geometry | Key attributes | OSM source |
|-------|----------|---|---|
| `boundaries` | Polygon | `name`, `admin_level`, `boundary` | `way/relation + tags` |
| `amenities` | Point | `amenity`, `name`, `access` | `node/way + amenity=*` |
| `greenspace` | Polygon | `leisure`/`landuse`/`natural`, `name`, `access` | `way/relation + leisure/landuse/natural` |
| `streets` | LineString | `highway`, `bicycle`, `foot` | `way + highway=*` |
| `transport_stops` | Point | `public_transport`, `railway`, `highway` | `node/way + stop tags` |
| `water` | Polygon | `natural`/`waterway`, `name` | `way/relation + water tags` |

### Derived analysis tables (output)

| Table | Geometry | Purpose |
|-------|----------|---|
| `city_extent` | Polygon | Clipping boundary for analysis |
| `amenity_by_type` | Point | Amenities classified by subtype for proximity analysis |
| `green_coverage` | Polygon | Green space layer with access classification |
| `pedestrian_network` | LineString | Street segments filtered for walkability analysis |
| `bicycle_network` | LineString | Street segments filtered for cycling analysis |
| `city_livability_scores` | None (tabular CSV) | One row per city with raw metrics, normalized scores, dimension scores, and composite ranking |
| `phase5_report_pdf` | None (document) | Multi-page report with city maps and cross-city comparison charts |

### Planned extension outputs (not yet implemented)

| Table | Geometry | Purpose |
|-------|----------|---|
| `walking_distance_bands` | Polygon | Isochrone-like buffers (5, 10, 15 min walk distances) |
| `amenity_accessibility` | Point | Amenities enriched with proximity to green space, distance to nearest transport, etc. |
| `city_livability_summary` | Polygon | City boundary feature with embedded indicator attributes |

## Data Flow

```
  OSM Source → Raw Fetch → Boundary Clip → Sanitize → Livability Metrics → Report
                   │            │             │            │                    │
               (00_Binary)   (staging)    (derived)   (analysis)           (05_Outputs)
```
