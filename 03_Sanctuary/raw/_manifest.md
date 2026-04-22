# Raw Data Manifest

This file is a logical provenance register for raw datasets.
- Unmodified source binaries are stored in `00_Binary/raw/` exactly as downloaded or received.
- No reprojection, column filtering, or geometry transformation occurs in the raw stage.
- All original attributes and the original CRS are preserved in the binary raw copy.
- Each raw binary file is logged in the table below before any processing begins.

Derived binary layers are stored in `00_Binary/derived/` (optionally via `00_Binary/staging/`).
The Sanctuary Index (`03_Sanctuary/Sanctuary_Index.md`) records transformation lineage from raw binaries to derived outputs.
`03_Sanctuary/` remains logical-only (manifests, lineage, semantic descriptors) and must not contain binary payloads.

## Provenance Log

Document each raw binary file with full source provenance. Include original CRS, attributes, and metadata.
For attribute-level detail and NOIR levels, see the corresponding processed manifest in `03_Sanctuary/processed/`.

| Filename | Binary Path | Source | Download date | Original CRS | Tool / method | Licence | Notes |
|---|---|---|---|---|---|---|---|
| `boundary_helsinki.gpkg` | `00_Binary/raw/boundary_helsinki.gpkg` | OpenStreetMap (Nominatim boundary relation) | 2026-04-22 | EPSG:4326 | `osmnx.geocode_to_gdf` | ODbL 1.0 | Query: `Helsinki, Finland`; 1 feature; open-sea fragments reduced by keeping main land polygon |
| `boundary_oslo.gpkg` | `00_Binary/raw/boundary_oslo.gpkg` | OpenStreetMap (Nominatim boundary relation) | 2026-04-22 | EPSG:4326 | `osmnx.geocode_to_gdf` | ODbL 1.0 | Query: `Oslo, Norway`; 1 feature |
| `boundary_copenhagen.gpkg` | `00_Binary/raw/boundary_copenhagen.gpkg` | OpenStreetMap (Nominatim boundary relation) | 2026-04-22 | EPSG:4326 | `osmnx.geocode_to_gdf` + dissolve | ODbL 1.0 | Queries: `Copenhagen Municipality, Denmark` + `Frederiksberg Municipality, Denmark`; dissolved union; 1 feature |
| `boundary_stockholm.gpkg` | `00_Binary/raw/boundary_stockholm.gpkg` | OpenStreetMap (Nominatim boundary relation) | 2026-04-22 | EPSG:4326 | `osmnx.geocode_to_gdf` | ODbL 1.0 | Query: `Stockholm Municipality, Sweden`; 1 feature |
| `amenity_helsinki.gpkg` | `00_Binary/raw/amenity_helsinki.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `amenity` core set; 2051 features |
| `greenspace_helsinki.gpkg` | `00_Binary/raw/greenspace_helsinki.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `leisure=park OR landuse=forest`; 3720 features |
| `street_network_helsinki.gpkg` | `00_Binary/raw/street_network_helsinki.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `highway=*`; 155105 features |
| `transport_stop_helsinki.gpkg` | `00_Binary/raw/transport_stop_helsinki.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `public_transport=stop_position OR railway=station OR highway=bus_stop`; 3212 features |
| `water_helsinki.gpkg` | `00_Binary/raw/water_helsinki.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `natural=water OR waterway=*`; 4118 features |
| `amenity_oslo.gpkg` | `00_Binary/raw/amenity_oslo.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `amenity` core set; 1678 features |
| `greenspace_oslo.gpkg` | `00_Binary/raw/greenspace_oslo.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `leisure=park OR landuse=forest`; 424 features |
| `street_network_oslo.gpkg` | `00_Binary/raw/street_network_oslo.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `highway=*`; 97996 features |
| `transport_stop_oslo.gpkg` | `00_Binary/raw/transport_stop_oslo.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `public_transport=stop_position OR railway=station OR highway=bus_stop`; 3465 features |
| `water_oslo.gpkg` | `00_Binary/raw/water_oslo.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `natural=water OR waterway=*`; 4866 features |
| `amenity_copenhagen.gpkg` | `00_Binary/raw/amenity_copenhagen.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `amenity` core set; 1912 features |
| `greenspace_copenhagen.gpkg` | `00_Binary/raw/greenspace_copenhagen.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `leisure=park OR landuse=forest`; 1493 features |
| `street_network_copenhagen.gpkg` | `00_Binary/raw/street_network_copenhagen.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `highway=*`; 43745 features |
| `transport_stop_copenhagen.gpkg` | `00_Binary/raw/transport_stop_copenhagen.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `public_transport=stop_position OR railway=station OR highway=bus_stop`; 2429 features |
| `water_copenhagen.gpkg` | `00_Binary/raw/water_copenhagen.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `natural=water OR waterway=*`; 812 features |
| `amenity_stockholm.gpkg` | `00_Binary/raw/amenity_stockholm.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `amenity` core set; 2828 features |
| `greenspace_stockholm.gpkg` | `00_Binary/raw/greenspace_stockholm.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `leisure=park OR landuse=forest`; 2156 features |
| `street_network_stockholm.gpkg` | `00_Binary/raw/street_network_stockholm.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `highway=*`; 73567 features |
| `transport_stop_stockholm.gpkg` | `00_Binary/raw/transport_stop_stockholm.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `public_transport=stop_position OR railway=station OR highway=bus_stop`; 2557 features |
| `water_stockholm.gpkg` | `00_Binary/raw/water_stockholm.gpkg` | OpenStreetMap (Overpass API) | 2026-04-22 | EPSG:4326 | `osmnx.features_from_polygon` | ODbL 1.0 | Boundary-clipped query: `natural=water OR waterway=*`; 460 features |
