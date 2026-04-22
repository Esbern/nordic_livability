# Analytical Recipe

Describe analysis logic independent of execution engine.

## Design Brief Template

For each multi-step analysis, fill in a design brief below **before** writing code.
Present it to the user for approval. Simple single-operation tasks may skip this.

### Brief: [Analysis Name]

- **Objective**: What question does this analysis answer?
- **Input data**: Which datasets (from `00_Binary/derived/`) are consumed?
- **Method**: What operations are performed, in what order? (plain language, no code)
- **Assumptions**: What spatial, temporal, or methodological assumptions are made?
- **Expected output**: What is produced? (file format, location, key columns/layers)
- **Approval**: [ ] User approved / [ ] Revision requested

---

_After implementation, note any deviations from the approved brief below the relevant entry._

### Implementation Note (2026-04-22)

- Implemented via `10_scripts/analyze_phase4_livability_scores.py`.
- Output generated: `05_Outputs/livability_scores.csv`.
- Results are documented in `05_Outputs/Output_Narrative.md` to keep narrative artifacts consolidated.

---

## Brief: City-Level Livability Scores — Phase 4 Analysis

- **Objective**: Compute a per-city composite livability index and five thematic dimension scores for Helsinki, Oslo, Copenhagen, and Stockholm using OSM-derived data in EPSG:25833.

- **Input data** (all from `00_Binary/derived/`):
  - `boundary_{city}_epsg25833.gpkg` — city area denominator
  - `amenity_{city}_epsg25833.gpkg` — point features
  - `greenspace_{city}_epsg25833.gpkg` — polygon features
  - `street_network_{city}_epsg25833.gpkg` — linestring features
  - `transport_stop_{city}_epsg25833.gpkg` — point features
  - `water_{city}_epsg25833.gpkg` — polygon + linestring features

- **Method** (per city, then normalized across all four cities):

  1. **Compute city area (km²)** from boundary polygon.

  2. **Green Space dimension** — two sub-metrics:
     - `green_coverage_pct`: total greenspace polygon area / city area × 100
     - `green_feature_density`: greenspace feature count / city area

  3. **Amenity Richness dimension** — two sub-metrics:
     - `amenity_density_per_km2`: total amenity point count / city area
     - `essential_amenity_coverage`: count of cities with ≥1 each of hospital/clinic/pharmacy/school present (binary completeness; used as a cross-city floor check, not ranked)

  4. **Active Mobility dimension** — two sub-metrics:
     - `active_street_pct`: length of highway types `cycleway`, `footway`, `pedestrian`, `path`, `living_street` as a percentage of total network length
     - `network_density_km_per_km2`: total street network length (km) / city area

  5. **Transit Access dimension** — one sub-metric:
     - `transit_density_per_km2`: total transport stop count / city area

  6. **Waterfront / Blue Space dimension** — two sub-metrics:
     - `water_coverage_pct`: total water polygon area / city area × 100
     - `waterway_density_km_per_km2`: total waterway linestring length (km) / city area

  7. **Normalize each sub-metric to 0–100** using min-max scaling across the four cities:
     - `score = (value − min) / (max − min) × 100`
     - Ties at equal values score 100 (all cities equal → all score 100)

  8. **Dimension score** = unweighted mean of its normalized sub-metric scores (0–100).

  9. **Composite Livability Index** = unweighted mean of the five dimension scores (0–100).

  10. Output a results table: one row per city, columns = all raw metrics + dimension scores + composite index.

- **Assumptions**:
  - Straight-line / areal metrics only; no network routing. Proximity sub-metrics deferred to a future iteration.
  - All seven scoped dimensions are covered by the five data families we have. "Urban Density" (7th dimension) has no population layer available and is excluded from scoring; it is noted in the output narrative.
  - Min-max normalization is sensitive to outliers (e.g., Stockholm's large water area). This is acceptable for a four-city comparison; flag outlier-driven scores in the output.
  - Equal weighting across dimensions. If the client requires weighted scoring, that is a Phase 5 revision.

- **Expected output**:
  - `05_Outputs/livability_scores.csv` — one row per city, raw metrics + dimension scores + composite index
   - `05_Outputs/Output_Narrative.md` — formatted findings, interpretation notes, and limitations
  - Checkpoint report to stdout

- **Approval**: [x] User approved / [ ] Revision requested

---

_After implementation, note any deviations from the approved brief below the relevant entry._
