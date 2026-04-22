# Project Outline

## Intent Summary

Produce a comparative livability report for the Nordic Council, profiling four Scandinavian capitals — **Helsinki, Oslo, Copenhagen, and Stockholm** — using OpenStreetMap (OSM) as the primary data source. The report will identify patterns and differences in the urban environments of these cities that are relevant to residents' quality of life.

OSM is chosen because it is a single transnational dataset with consistent tagging conventions across all four cities, which removes the cross-border comparability problem that arises when using each country's national spatial registers (different projections, classification schemes, update cycles, and licensing terms).

## Scope

### Geographic units
- Four cities: Helsinki (FI), Oslo (NO), Copenhagen (DK), Stockholm (SE)
- Analysis boundaries: OSM administrative boundary for each city (admin_level=4 or 6 as appropriate per country, to be confirmed at data acquisition stage)
- Scale rationale: Other Nordic capitals (Reykjavík, Tórshavn, Nuuk) excluded by Nordic Council brief due to population and urban-fabric scale differences

### Thematic dimensions (provisional — subject to OSM coverage assessment)
| Dimension | OSM proxy | Notes |
|---|---|---|
| Green space access | `leisure=park`, `landuse=forest`, `landuse=grass`, `natural=wood` | Area and proximity |
| Active mobility | `highway=cycleway`, `bicycle=*`, `foot=*`, dedicated lane tags | Network length and connectivity |
| Walkability | Pedestrian network density, intersection count | OSMnx walkability metrics |
| Public transit access | `public_transport=stop_position`, `railway=station` | Stop density, not service frequency |
| Amenity richness | `amenity=*` (healthcare, education, food, services) | Counts per capita or per km² |
| Waterfront access | `natural=water`, `waterway=*`, `leisure=marina` | Proximity of public access |
| Urban density proxy | Building footprints, street network density | Indirect density signal |

### Known OSM limitations
- OSM coverage and completeness is uneven across cities and tag categories; completeness assessment is required before any ranking
- OSM does not capture service frequency, quality, or pricing — only physical infrastructure
- Some dimensions (indoor air quality, socioeconomic indicators, subjective safety) are outside OSM scope and will be noted as out-of-scope in the report

### Deliverables
- A comparative written report for the Nordic Council
- Supporting maps and charts for each city and dimension
- A reproducible analysis pipeline so the study can be updated when OSM data is refreshed

## Epistemic Mode

**Comparative heuristic.** The study ranks and profiles cities on measurable OSM-derived proxies. It does not claim to measure a single ground-truth livability score; it produces a structured set of indicators that together describe urban fabric quality. Readers should interpret differences as indicative signals, not definitive rankings.

## Key Assumptions

1. OSM completeness is sufficiently uniform across the four cities for indicator comparisons to be meaningful — this must be verified at the data stage.
2. Administrative boundary polygons from OSM accurately delimit the populated city extent for each capital.
3. Physical infrastructure presence in OSM is a reasonable proxy for availability (i.e., the infrastructure is accessible and functional).
4. The four cities are sufficiently comparable in scale and context for cross-city comparisons to be interpretable.
