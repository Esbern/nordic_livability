# Ontology

Core entities, relations, and concepts for the Nordic livability study.

## Entities

### Geographic

**City** — A municipality-bounded urban area serving as the unit of analysis.
- Instance: Helsinki, Oslo, Copenhagen, Stockholm
- Boundary: OSM municipality polygon with water bodies removed where applicable
- Properties: `name`, `country`, `boundary_geom`, `area_m2`

**Boundary** — The spatial envelope (polygon) representing the city extent.
- Scope: Defined by OSM `admin_level` boundaries, refined per user specification
- CRS: EPSG:4326 (WGS84)
- Used for: Clipping all infrastructure queries to the city extent

### Infrastructure

**Amenity** — A facility or service point that residents access regularly (healthcare, food, education, services).
- OSM proxy tags: `amenity=*`
- Examples: `amenity=hospital`, `amenity=cafe`, `amenity=school`
- Properties: `type`, `name`, `location_geom`, `access_level` (public/restricted)

**Green Space** — An area of vegetation accessible (openly or semi-openly) to the public.
- OSM proxy tags: `leisure=park`, `landuse=forest`, `landuse=grass`, `natural=wood`, `leisure=garden`
- Properties: `type`, `area_m2`, `access_level`

**Street Network** — Connected pathways for pedestrian or vehicular movement.
- OSM proxy tags: `highway=*` (with distinctions by type)
- Subtypes: `highway=residential`, `highway=primary`, `highway=cycleway`, `highway=footway`
- Properties: `highway_type`, `length_m`, `bicycle_infrastructure` (yes/no/unknown), `foot_access` (yes/no)

**Public Transport Stop** — A designated location where public transit services halt to board/alight passengers.
- OSM proxy tags: `public_transport=stop_position`, `railway=station`, `highway=bus_stop`
- Properties: `type` (bus/tram/train/metro), `name`, `location_geom`

**Water Body** — Surface water (sea, lake, river, canal).
- OSM proxy tags: `natural=water`, `waterway=*`
- Properties: `type`, `area_m2`, `public_access` (yes/no/unknown)

## Relations

**City contains Amenity** — Each amenity is either inside or outside a city boundary.
- Operationalized as: Point-in-polygon test

**City contains Green Space** — Each green space is inside or outside a city boundary.
- Operationalized as: Polygon overlay / intersection

**Amenity is reachable via Street Network** — Amenities are connected by walkable/cyclable network paths.
- Operationalized as: Network shortest-path distance from any residential node

**Resident accesses Amenity** — Proximity threshold for "accessibility".
- Operationalized as: Straight-line distance or network distance within a threshold (e.g., 400m walk = 5-min walk, 1.5 km cycle = 10-min cycle)

**Green Space provides benefit within Walking Distance** — Residents can reach green space on foot within a time budget.
- Operationalized as: Proximity analysis; typically 15-minute walk ≈ 1.2 km straight-line, 1.5–2 km network

## Concepts

### Livability dimensions (derived from entities and relations)

1. **Green Space Access** — Proximity of residents to accessible green areas
2. **Active Mobility Infrastructure** — Quality and connectivity of cycling and walking networks
3. **Walkability** — Network structure enabling pedestrian movement (intersection density, block length, connectivity index)
4. **Amenity Richness** — Diversity and density of daily-use facilities
5. **Public Transit Infrastructure** — Stop density and spatial coverage
6. **Waterfront Access** — Proximity to and public accessibility of water bodies
7. **Urban Density** — Built environment density and street network intensity

### Measurement units and scales

- **Count** — Number of amenities, stops, etc. within a city or per unit area
- **Density** — Features per km² of city area
- **Distance** — Straight-line or network distance in meters/km
- **Coverage** — Percentage of city area within a threshold distance of a feature type
- **Connectivity index** — Intersection density, cyclomatic complexity of street network
- **Time accessibility** — Approximate walking/cycling time (derived from distance)

### Data quality dimensions

- **Completeness** — Proportion of actual amenities/infrastructure that are tagged and present in OSM for each city
- **Positional accuracy** — Whether coordinates represent the true location (building entrance vs. area centroid)
- **Attribute accuracy** — Whether tags correctly describe the entity (e.g., `foot=yes` genuinely permits pedestrian access)
