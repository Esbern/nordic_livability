# Output Narrative

Narrative framing of findings, limitations, and implications.

## Phase 4 Results (2026-04-22)

### Method Summary

- Equal weighting across five dimensions: Green Space, Amenity Richness, Active Mobility, Transit Access, Blue Space.
- Sub-metrics normalized to 0-100 using min-max scaling across the four cities.
- Composite livability score = arithmetic mean of the five dimension scores.
- Urban density dimension deferred due to missing population dataset in current sanctuary scope.

### Ranked Composite Scores

| Rank | City | Composite Score |
|---|---|---|
| 1 | Copenhagen | 71.09 |
| 2 | Stockholm | 64.93 |
| 3 | Oslo | 23.23 |
| 4 | Helsinki | 16.32 |

### Interpretation Notes

- Copenhagen leads due consistently high amenity, transit, and network-density scores in a compact municipal area.
- Stockholm scores strongly on green and blue-space metrics, with a very high water coverage ratio.
- Oslo and Helsinki are penalized by area-normalized density metrics because their municipal boundaries are much larger.
- Cross-city comparisons should be interpreted as municipality-level morphology comparisons, not neighborhood-level quality of life estimates.

### Known Limitations

- Min-max scaling with four cities is sensitive to outliers; Stockholm's blue-space extent strongly influences scale spread.
- No population or socioeconomic layers are included, so the framework measures infrastructure presence/intensity only.
- No network travel-time modeling is included in this phase; proximity/accessibility remains a future extension.

### Reproducibility

- Source file: `05_Outputs/livability_scores.csv`
- Script: `10_scripts/analyze_phase4_livability_scores.py`
- CRS: EPSG:25833 across all derived inputs
