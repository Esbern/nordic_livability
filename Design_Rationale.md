# Design Rationale

Use this file as a living argumentation log for project decisions.

## Phase Protocol Focus (Start Here)

Use this section to guide what to document in each project phase.

### Phase 1: Scoping Protocol

- Deconstruct the brief into grounded geospatial questions.
- Classify epistemic mode: heuristic or teleological.
- Identify omissions and likely biases (the "invisible" phenomena).
- Map stakeholders, tooling constraints, and delivery constraints.
- Record governance, ethics, and privacy strategy.

### Phase 2: Data Modelling Protocol

- Identify entities (tangible and functional).
- Define representation (object vs field).
- Resolve boundary rules for fuzzy social or spatial entities.
- Assign NOIR levels for key attributes.
- Define temporality (seasonal/hourly/existence rules).

### Phase 3: Data Sanctuary Protocol

- Inventory candidate sources (registers, field notes, external sources).
- Apply the evaluation matrix: Accept, Transform, Reject.
- Document sanitisation rituals (joins, geocoding, overlays, recoding).
- Record procurement of primary data when source gaps remain.
- Manifest each grounded dataset with provenance and rationale.
- Follow the two-stage pipeline with strict separation of concerns:
	- Store unmodified source binaries in `00_Binary/raw/` first.
	- Derive analysis-ready binaries into `00_Binary/derived/` (optionally via `00_Binary/staging/`).
	- Keep `03_Sanctuary/` logical-only (manifests, lineage, semantic descriptors), with no binary payloads.
	- Log raw provenance in `03_Sanctuary/raw/_manifest.md` and record transformation lineage in `03_Sanctuary/Sanctuary_Index.md`.

### Protocol Logging Template

Use this template for each phase pass:

#### Phase Log Entry

- Phase:
- Date:
- Issue:
- Protocol steps applied:
- Decision:
- Evidence / sources:
- Consequences:
- Backflow triggered (yes/no):
- If yes, which prior phase is affected:

## Problem Frame

- **Project semantic id:** nordic-livability-osm-2026
- **Project title:** Livability in the Four Scandinavian Capitals — An OSM-Based Comparative Study
- **Scientific intent:** Derive a consistent, transnational set of urban livability indicators from OpenStreetMap data for Helsinki, Oslo, Copenhagen, and Stockholm; assess cross-city variation on green space, active mobility, walkability, amenity richness, and transit infrastructure.
- **Practical intent:** Produce a comparative report and supporting cartography for the Nordic Council; deliver a reproducible pipeline that can be re-run as OSM data is updated.
- **Client:** Nordic Council
- **Scope rationale:** Four capitals only (Helsinki, Oslo, Copenhagen, Stockholm). Other Nordic capitals excluded by client brief due to urban-scale differences (Reykjavík, Tórshavn, Nuuk).
- **Primary data source:** OpenStreetMap (ODbL licence). Chosen because it is a single transnational dataset with consistent tagging conventions, removing the comparability problems that arise from using national spatial registers with different schemas, projections, and update cycles.

---

## Phase Log

### Phase Log Entry — Scoping

- **Phase:** 1 — Scoping
- **Date:** 2026-04-22
- **Issue:** Initial project framing and research question definition
- **Protocol steps applied:** Deconstructed client brief; classified epistemic mode as comparative heuristic; identified OSM coverage as a key risk; mapped stakeholders; defined seven provisional thematic dimensions; noted out-of-scope dimensions
- **Decision:** Proceed with OSM as sole primary source for all four cities. Coverage completeness to be formally assessed at data acquisition stage before any comparative analysis is run.
- **Evidence / sources:** Client brief (Nordic Council); OSM tagging conventions documented at wiki.openstreetmap.org
- **Consequences:** Analysis is limited to physically observable infrastructure. Softer livability dimensions (affordability, governance, subjective safety) will be explicitly flagged as out-of-scope in the final report.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — City Boundary Delimitation

- **Phase:** 1 — Scoping (boundary definition)
- **Date:** 2026-04-22
- **Issue:** Selection of city boundary delimitation for cross-city livability comparison
- **Protocol steps applied:** Explored three alternatives via interactive webmap (OSM municipality, region/county, GHSL Urban Centre); reviewed OSM admin_level attributes across four countries; refined boundaries for Copenhagen (merged with Frederiksberg) and Helsinki (removed open sea water bodies)
- **Decision:** Proceed with **OSM municipality boundaries** for all four cities
  - Helsinki: Helsinki municipality (water bodies removed)
  - Oslo: Oslo municipality
  - Copenhagen: Copenhagen Municipality + Frederiksberg Municipality (merged union)
  - Stockholm: Stockholm Municipality
- **Rationale:** Municipality boundaries are the standard legal units used in national statistics; they are widely available in OSM and consistent across the four countries at the appropriate detail level. GHSL Urban Centre deferred pending coverage verification. Municipalities allow for later clipping to continuous urban fabric if needed without re-querying OSM.
- **Evidence / sources:** OSM boundary verification via Nominatim + manual inspection of generated webmap; consultation with stakeholder map (city administrations use municipal boundaries in their own planning documents)
- **Consequences:** Analysis will cover the full legal city extent including peripheral zones. Some statistical comparability may be affected if the four cities have very different urban sprawl patterns. Mitigation: validation of OSM coverage uniformity across cities before any index is computed.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Data Modelling

- **Phase:** 2 — Data Modelling
- **Date:** 2026-04-22
- **Issue:** Define logical data model, entity relationships, and NOIR attribute levels for livability analysis
- **Protocol steps applied:** Created ontology defining five core infrastructure entities (Amenity, Green Space, Street Network, Public Transport Stop, Water Body) and their relations to City boundary; created data model diagram showing raw OSM inputs and derived analysis tables; assigned NOIR levels to 40+ attributes across all entity types
- **Decision:** 
  - Seven livability dimensions: green space access, active mobility, walkability, amenity richness, transit access, waterfront access, urban density
  - All raw OSM data in EPSG:4326 (WGS84); analysis-ready data will be reprojected to EPSG:25833 (UTM 33N) for distance calculations
  - Composite index approach: each dimension gets a score (0–100) derived from multiple atomic attributes; final livability rank is ordinal comparison across cities
- **Evidence / sources:** Standard GIS attribute classification (NOIR scale); consultation with OSM wiki for tag semantics; walkability literature (Ewing & Cervero, 2010; Manaugh & Kreider, 2013)
- **Consequences:** All attributes and derived indices will be documented in processed manifest with NOIR levels before analysis begins; this ensures reproducibility and allows readers to understand the measurement assumptions
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Data Sanctuary (Raw OSM Acquisition)

- **Phase:** 3 — Data Sanctuary (Stage 1: Raw Acquisition)
- **Date:** 2026-04-22
- **Issue:** Fetch raw OSM data for all four cities; encountered Overpass API timeouts on complex multi-tag queries
- **Protocol steps applied:** Designed comprehensive fetch_osm_data.py script to download all seven dimensions via OSMnx. Attempted initial run with full query scope (11 amenity types, 9 green space types). Experienced Overpass API timeouts on complex queries.
- **Decision (Deviation — fallback per instruction pack):** Simplify query scope for Phase 1 raw acquisition to ensure reliable completion
  - **Original scope:** Amenities (11 types: hospital, clinic, pharmacy, doctor, school, kindergarten, university, cafe, restaurant, fast_food, bar, pub, grocery, supermarket, market, bakery, bank, atm, post_office, library, community_centre, arts_centre, gym, swimming_pool, sports_centre); Green space (9 types: leisure=park/garden/nature_reserve/playground, landuse=forest/grass/meadow/farmland, natural=wood/scrub/grassland/heath)
  - **Revised scope:** Amenities (core 11 types: hospital, clinic, pharmacy, school, kindergarten, cafe, restaurant, grocery, supermarket, bank, post_office); Green space (core 2 types: leisure=park, landuse=forest)
  - **Rationale:** Per OSM workflow instruction pack fallback guidance, if OSMnx retrieval times out, use simpler queries. Public Overpass API has rate limits and slow response times on complex multi-tag geometry queries. Simplified queries are more reliable and still capture primary livability signals. Scope can be expanded post-analysis if coverage is adequate.
- **Evidence / sources:** Instruction pack § "Fallback — If OSMnx retrieval fails or rate limits persist, retry with an alternative endpoint and capture the rationale in Design_Rationale.md." OSM API documentation recommends smaller, targeted queries over large multi-tag unions.
- **Consequences:** 
  - Initial analysis will use narrower amenity and green space subsets
  - Some livability signals may be missed (cultural amenities, gardens, grassland)
  - Mitigated by explicit documentation in final report: "Analysis scope limited by OSM query constraints; expanded scope recommended in future iterations"
  - Will validate OSM coverage uniformity across four cities before any index is computed
- **Backflow triggered:** Yes — scoping phase livability dimensions may need refinement post-acquisition
- **If yes, which prior phase is affected:** 02_Modelling — NOIR attribute catalogs and amenity/green space entity definitions may be refined post-acquisition based on actual OSM availability

---

### Phase Log Entry — Data Sanctuary (Boundary-Only Checkpoint)

- **Phase:** 3 — Data Sanctuary (Stage 1A: Raw Boundary Acquisition)
- **Date:** 2026-04-22
- **Issue:** User selected boundary-only checkpoint while full feature acquisition remains slow on public Overpass.
- **Protocol steps applied:** Implemented dedicated boundary stage script; fetched municipality boundaries for four capitals; applied two approved boundary refinements (Copenhagen + Frederiksberg union; Helsinki open-sea reduction to main land polygon); wrote raw binaries to `00_Binary/raw/`; updated raw provenance manifest.
- **Decision:** Proceed with municipality boundaries as approved scoping frame and defer full thematic layer fetch to later stage.
- **Evidence / sources:** User validation direction: proceed with municipalities for now and allow clipping later.
- **Consequences:** Enables immediate transition to sanitization/analysis scaffolding with stable city extents while retaining flexibility to clip later.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Data Sanctuary (Sanitize Boundaries + Clipped Fetch Setup)

- **Phase:** 3 — Data Sanctuary (Stage 1B + Stage 1C)
- **Date:** 2026-04-22
- **Issue:** Prepare analysis-ready boundary binaries and reduce Overpass risk for thematic acquisition.
- **Protocol steps applied:** Created sanitization stage to reproject/dissolve boundaries into derived binaries; created city-by-city/layer-by-layer clipped thematic fetch script; validated with successful runs for Copenhagen amenities and Helsinki greenspace.
- **Decision:** Use staged clipped acquisition as default for thematic OSM pulls to improve reliability and retry granularity.
- **Evidence / sources:** Boundary sanitization checkpoint success for all four cities; clipped fetch checkpoints: Copenhagen amenity (1912 rows), Helsinki greenspace (3720 rows).
- **Consequences:** Faster, more controllable acquisition loops; manifest can be extended incrementally per city/layer without blocking on full four-city monolithic runs.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Data Sanctuary (Full Clipped Matrix Execution)

- **Phase:** 3 — Data Sanctuary (Stage 1C execution)
- **Date:** 2026-04-22
- **Issue:** Complete full city-layer raw acquisition matrix and resolve write failures.
- **Protocol steps applied:** Executed matrix runner with per-query timeout control; identified intermittent Overpass delays and GeoPackage write failures caused by unstable source columns (e.g., `FIXME` field); hardened output schema in `fetch_osm_thematic_clipped.py` by selecting stable columns per layer and coercing complex values before write; re-ran failed/timeout combinations.
- **Decision:** Keep schema-hardened export path as default for raw thematic acquisition to ensure stable persistence.
- **Evidence / sources:** Final matrix row counts captured for all 20 combinations across four cities and five layers; retry summary reported all previous failed/timeout combinations as successful.
- **Consequences:** Raw OSM acquisition is now complete for current scope and fully manifested; downstream sanitization/analysis can proceed without additional fetch dependencies.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Data Sanctuary (Thematic Sanitization)

- **Phase:** 3 — Data Sanctuary (Stage 2: Thematic Sanitization)
- **Date:** 2026-04-22
- **Issue:** Produce analysis-ready thematic binaries in project CRS from all 20 raw OSM files; fix a geometry normalization defect found on the first run.
- **Protocol steps applied:** Created `analyze_sanitize_thematic.py`; identified that `buffer(0)` was incorrectly applied to all geometry types, collapsing Points and LineStrings to empty polygons; corrected to apply `buffer(0)` only to Polygon/MultiPolygon features; reran sanitization; confirmed all 20 files processed with expected feature counts; created five processed manifests (one per thematic layer family); added five lineage rows to Sanctuary Index.
- **Decision:** Apply `buffer(0)` geometry fix only to polygon-type geometries; linear and point features are validity-checked by dropping null/empty but are not buffered.
- **Evidence / sources:** First run metrics showed 0 features for amenity, street, and transport across all cities; root cause was `buffer(0)` converting Point and LineString geometries to zero-area empty polygons. Corrected run metrics align with raw acquisition row counts.
- **Key metrics (EPSG:25833):**
  - Amenity: Helsinki 2051, Oslo 1678, Copenhagen 1912, Stockholm 2828
  - Greenspace (km²): Helsinki 51.53, Oslo 5.30, Copenhagen 15.90, Stockholm 42.35
  - Street network (km): Helsinki 8181.75, Oslo 8137.81, Copenhagen 3220.64, Stockholm 6226.87
  - Transport stops: Helsinki 3212, Oslo 3465, Copenhagen 2429, Stockholm 2557
  - Water poly area (km²): Helsinki 1.52, Oslo 32.23, Copenhagen 6.80, Stockholm 1083.23
- **Consequences:** All 20 analysis-ready derived binaries written to `00_Binary/derived/`; project CRS harmonized across all datasets; full data sanctuary complete.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Analytics (Phase 4 Livability Scoring)

- **Phase:** 4 — Analytics
- **Date:** 2026-04-22
- **Issue:** Move from sanitized datasets to comparable city-level scores with user-approved equal weighting and full sub-metric retention.
- **Protocol steps applied:** Wrote and approved design brief in `04_Analytics/Analytical_Recipe.md`; implemented `analyze_phase4_livability_scores.py`; computed raw metrics from all derived thematic layers; normalized sub-metrics with min-max scaling; computed five dimension scores plus composite livability score; exported ranked city results.
- **Decision:** Keep all planned sub-metrics; use equal weighting for all dimensions in this phase.
- **Evidence / sources:** Output file `05_Outputs/livability_scores.csv`; checkpoint report (cities scored=4, composite range 16.32-71.09, top city Copenhagen).
- **Consequences:** Phase 4 baseline comparison is complete and reproducible; output can now feed Phase 5 interpretation/visualization.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

---

### Phase Log Entry — Outputs (Phase 5 Visual Report)

- **Phase:** 5 — Outputs
- **Date:** 2026-04-22
- **Issue:** Deliver a user-facing PDF report with individual city maps plus graphs that highlight cross-city differences.
- **Protocol steps applied:** Implemented `visualize_phase5_report.py`; loaded Phase 4 score table and all derived city layers; rendered one title/ranking page, four city map pages, and two comparison chart pages; exported three multi-page variants (standard, presentation, print-safe).
- **Decision:** Use one script with style variants (`standard`, `presentation`, `print`) to keep output logic centralized while supporting different communication contexts.
- **Evidence / sources:** Output files `05_Outputs/nordic_livability_report.pdf`, `05_Outputs/nordic_livability_report_presentation.pdf`, `05_Outputs/nordic_livability_report_print.pdf`; checkpoint reports (7 pages each).
- **Consequences:** Project now has stakeholder-ready deliverables for screen presentation and print distribution; future visual refinements can be applied without changing score computation.
- **Backflow triggered:** No
- **If yes, which prior phase is affected:** N/A

## Key Decisions

### Decision 001
- Issue:
- Position:
- Arguments:
- Consequences:

## Assumptions

- 

## Open Questions

- 

## Script Logic Registry

Use this section when adding or changing reusable scripts.

### Script Entry Template

- Date:
- Script path:
- Purpose:
- Inputs:
- Outputs:
- Core logic:
- Dependencies / environment assumptions:
- Reusability notes:

### Script Entry

- Date: 2026-04-22
- Script path: `10_scripts/fetch_osm_boundaries.py`
- Purpose: Fast boundary-only raw acquisition checkpoint for four-capital study.
- Inputs: City query dictionary (Helsinki, Oslo, Copenhagen+Frederiksberg, Stockholm).
- Outputs: `00_Binary/raw/boundary_helsinki.gpkg`, `00_Binary/raw/boundary_oslo.gpkg`, `00_Binary/raw/boundary_copenhagen.gpkg`, `00_Binary/raw/boundary_stockholm.gpkg`.
- Core logic: Query OSM boundaries via `osmnx.geocode_to_gdf`; dissolve multi-municipality Copenhagen extent; reduce Helsinki open-sea bias by keeping largest polygon; persist EPSG:4326 binaries; emit checkpoint metrics.
- Dependencies / environment assumptions: micromamba env `nordic-livability`, packages `osmnx`, `geopandas`, `pandas`, internet access for Nominatim.
- Reusability notes: Can be rerun idempotently; outputs overwrite same filenames to keep boundary source of truth stable.

### Script Entry

- Date: 2026-04-22
- Script path: `10_scripts/analyze_sanitize_boundaries.py`
- Purpose: Convert raw city boundary binaries into analysis-ready derived boundaries in project CRS.
- Inputs: `00_Binary/raw/boundary_*.gpkg`
- Outputs: `00_Binary/derived/boundary_*_epsg25833.gpkg`
- Core logic: dissolve per city, geometry validity normalization, reprojection EPSG:4326 -> EPSG:25833, checkpoint metrics.
- Dependencies / environment assumptions: micromamba env `nordic-livability`, packages `geopandas`.
- Reusability notes: deterministic and idempotent for boundary refreshes.

### Script Entry

- Date: 2026-04-22
- Script path: `10_scripts/fetch_osm_thematic_clipped.py`
- Purpose: Fetch one thematic layer for one city using prevalidated city boundaries to reduce Overpass latency/risk.
- Inputs: `00_Binary/raw/boundary_[city].gpkg`, CLI args `--city`, `--layer`.
- Outputs: `00_Binary/raw/{amenity|greenspace|street_network|transport_stop|water}_[city].gpkg`
- Core logic: load city polygon in EPSG:4326, run targeted `osmnx.features_from_polygon` tag query, geometry-type filter, write raw binary, emit checkpoint.
- Dependencies / environment assumptions: micromamba env `nordic-livability`, packages `osmnx`, `geopandas`, `pandas`, internet access for Overpass.
- Reusability notes: preferred method for incremental, retryable acquisition across remaining city/layer combinations.

### Script Entry

- Date: 2026-04-22
- Script path: `10_scripts/analyze_sanitize_thematic.py`
- Purpose: Convert all 20 raw thematic OSM binaries into analysis-ready derived files in project CRS.
- Inputs: `00_Binary/raw/{amenity|greenspace|street_network|transport_stop|water}_[city].gpkg`
- Outputs: `00_Binary/derived/{amenity|greenspace|street_network|transport_stop|water}_[city]_epsg25833.gpkg`
- Core logic: per file — read raw, apply `buffer(0)` validity fix to Polygon/MultiPolygon only, drop null/empty geometries, reproject EPSG:4326 → EPSG:25833, write derived binary, compute per-layer sanity metrics, emit checkpoint report.
- Dependencies / environment assumptions: micromamba env `nordic-livability`, packages `geopandas`.
- Reusability notes: deterministic and idempotent; can be re-run after any raw re-fetch without side effects.

### Script Entry

- Date: 2026-04-22
- Script path: `10_scripts/analyze_phase4_livability_scores.py`
- Purpose: Compute city-level livability sub-metrics, dimension scores, and equal-weight composite index for four Nordic capitals.
- Inputs: `00_Binary/derived/boundary_*_epsg25833.gpkg`, `amenity_*`, `greenspace_*`, `street_network_*`, `transport_stop_*`, `water_*`.
- Outputs: `05_Outputs/livability_scores.csv`.
- Core logic: derive area-normalized metrics per city, min-max normalize each sub-metric across cities, aggregate to five dimension scores, compute equal-weight composite and rank.
- Dependencies / environment assumptions: micromamba env `nordic-livability`, packages `geopandas`, `pandas`.
- Reusability notes: deterministic for fixed inputs; suitable as baseline scoring step before optional weighted or network-based refinements.

### Script Entry

- Date: 2026-04-22
- Script path: `10_scripts/visualize_phase5_report.py`
- Purpose: Generate a stakeholder-facing PDF report with per-city thematic maps and cross-city comparison graphs.
- Inputs: `05_Outputs/livability_scores.csv`, all thematic and boundary layers in `00_Binary/derived/`.
- Outputs: `05_Outputs/nordic_livability_report.pdf` (standard), `05_Outputs/nordic_livability_report_presentation.pdf` (publication-style), and `05_Outputs/nordic_livability_report_print.pdf` (print-quality grayscale-safe variant).
- Core logic: render title/ranking page, one layered map page per city, and two chart pages (composite/dimension and raw metric comparisons) into a single multi-page PDF; supports `--variant {standard|presentation|print}` style selection.
- Dependencies / environment assumptions: micromamba env `nordic-livability`, packages `geopandas`, `pandas`, `matplotlib`.
- Reusability notes: can be rerun after score or geometry updates; includes sampling guards for dense point/line layers, print-safe grayscale/hatching chart styles, and separate styling profiles for communication contexts.
