# NOIR Attribute Catalog

Attribute-level NOIR (Nominal, Ordinal, Interval, Ratio) classification for key data elements in the livability study.

## Geographic / Boundary attributes

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `city_name` | Nominal | Categorical label with no order | "Helsinki", "Oslo", "Copenhagen", "Stockholm" |
| `country_code` | Nominal | 2-letter country code | "FI", "NO", "DK", "SE" |
| `boundary_geom` | Nominal | Geometric polygon (unordered category) | WKT or GeoJSON polygon |
| `boundary_area_m2` | Ratio | City area in square metres; has true zero and meaningful ratios | 715,000 (Helsinki area) |
| `boundary_area_km2` | Ratio | City area in km²; derived from area_m2 | 715 |

## Amenity attributes

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `amenity_type` | Nominal | OSM amenity tag value; unordered | "hospital", "cafe", "school", "pharmacy" |
| `amenity_name` | Nominal | Text name of facility | "Helsingin Keskussairaala" |
| `amenity_location_geom` | Nominal | Point geometry | (60.1234, 24.5678) |
| `amenity_access` | Ordinal | Accessibility level; ordered by degree of public access | public > permissive > restricted |
| `amenity_count_in_city` | Ratio | Total count of amenities of a type within city boundary; true zero | 45 hospitals |
| `amenity_density_per_km2` | Ratio | Amenities per unit area; true zero meaningful | 6.3 cafes/km² |
| `amenity_distance_to_nearest_m` | Ratio | Network or straight-line distance in metres; true zero | 340 m |

## Green space attributes

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `green_type` | Nominal | OSM leisure/landuse/natural tag; unordered | "park", "forest", "grass", "garden" |
| `green_area_m2` | Ratio | Polygon area in m²; true zero | 245,000 |
| `green_area_km2` | Ratio | Polygon area in km² | 2.45 |
| `green_access` | Ordinal | Public accessibility level; ordered | public > permissive > restricted/unknown |
| `green_coverage_pct` | Ratio | Percentage of city area covered by green space; 0–100% | 34.5% |
| `green_distance_to_nearest_m` | Ratio | Distance from a point (e.g., resident location) to nearest green space | 180 m |
| `green_within_15min_walk` | Nominal (binary) | Boolean: green space exists within ~1200 m network distance | true/false |

## Street network attributes

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `highway_type` | Nominal | OSM highway tag value; unordered | "residential", "primary", "cycleway", "footway" |
| `segment_length_m` | Ratio | Length of a street segment in metres; true zero | 235 m |
| `total_network_length_m` | Ratio | Cumulative length of all streets in city; true zero | 2,145,000 m |
| `bicycle_infrastructure` | Nominal | Tag or derived indicator for cycling facility | yes / no / unknown |
| `foot_access` | Nominal | Tag or inferred indicator for pedestrian access | yes / no / unknown |
| `intersection_count` | Ratio | Total number of street intersections in city; true zero | 3,420 |
| `intersection_density_per_km2` | Ratio | Intersections per km² (walkability indicator) | 4.8 intersections/km² |
| `average_block_length_m` | Ratio | Mean distance between intersections; true zero at single point | 92 m |

## Public transport attributes

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `stop_type` | Nominal | Type of transit service; unordered | "bus", "tram", "train", "metro" |
| `stop_name` | Nominal | Named stop or station | "Central Station" |
| `stop_location_geom` | Nominal | Point geometry | (59.9139, 10.7522) |
| `stop_count_in_city` | Ratio | Total stops by type in city; true zero | 892 bus stops |
| `stop_density_per_km2` | Ratio | Stops per km² (coverage metric) | 12.4 stops/km² |
| `stop_distance_to_nearest_m` | Ratio | Distance from resident/amenity to nearest stop | 240 m |
| `stop_within_400m` | Nominal (binary) | Boolean: stop exists within ~400 m walk | true/false |

## Water body attributes

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `water_type` | Nominal | OSM natural/waterway tag; unordered | "water", "river", "canal", "bay" |
| `water_area_m2` | Ratio | Polygon area in m²; true zero | 1,250,000 |
| `water_area_km2` | Ratio | Polygon area in km² | 12.5 |
| `water_access_public` | Ordinal | Public access level; ordered | public > permissive > restricted |
| `water_distance_to_nearest_m` | Ratio | Distance to nearest water body | 450 m |
| `waterfront_coverage_pct` | Ratio | Percentage of city perimeter with public waterfront access | 23% |

## Derived index attributes (output for final report)

| Attribute | Level | Description | Example |
|-----------|-------|-------------|----------|
| `green_access_score` | Ratio | Composite score 0–100 based on coverage and proximity | 78 |
| `active_mobility_score` | Ratio | Composite score 0–100 based on network density and connectivity | 82 |
| `walkability_score` | Ratio | Standard walkability index (intersection density, block length, etc.) | 71 |
| `amenity_richness_score` | Ratio | Composite diversity/density score for all amenity types | 75 |
| `transit_access_score` | Ratio | Composite score based on stop density and spatial coverage | 68 |
| `waterfront_access_score` | Ratio | Score based on coverage and public accessibility | 54 |
| `livability_rank` | Ordinal | Ordinal ranking of four cities by overall indicator | 1st, 2nd, 3rd, 4th |
