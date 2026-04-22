# Visualisation Spec

Define maps/charts, layers, symbols, and explanatory text.

## Deliverables (Implemented)

- `05_Outputs/nordic_livability_report.pdf` (standard)
- `05_Outputs/nordic_livability_report_presentation.pdf` (presentation)
- `05_Outputs/nordic_livability_report_print.pdf` (print-safe)

## Page Structure

1. Title + method summary + ranking table
2. Copenhagen city map
3. Stockholm city map
4. Oslo city map
5. Helsinki city map
6. Composite and dimension score charts
7. Raw metric difference charts

## Map Layer Stack (City Pages)

- Boundary polygon (base extent)
- Greenspace polygons
- Water polygons
- Street network lines (sampled for readability)
- Waterway lines
- Amenity points (sampled)
- Transport stop points (sampled)

## Chart Specification

- Composite score bar chart (city ranking emphasis)
- Dimension score grouped bars (Green, Amenity, Mobility, Transit, Blue)
- Raw metric bars:
	- greenspace coverage (%)
	- amenity density (per km²)
	- street network density (km per km²)
	- transit density (per km²)

## Variant Styling Rules

### Standard

- Balanced thematic color map suitable for exploratory reading.

### Presentation

- Larger typography and simplified legend for meeting slides.
- Reduced sampling density for less clutter.

### Print

- Grayscale-safe palette.
- Hatch patterns on bars for black-and-white distinction.
- Higher line/fill contrast and print-safe figure export settings.

## Explanatory Text Requirements

- Show rank and composite score on every city page.
- Show five dimension scores on every city page.
- Include method caveat: equal weighting and min-max normalization.
- Include limitation note: urban density excluded due to missing population layer.
