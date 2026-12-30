# Data dictionary

All tables represent the December 30, 2026 derived aggregate snapshot; no individual records or original source downloads are present. Sources: Kemenpar/SISIP and Statistics Indonesia (BPS August Sakernas); see [official source links](../SOURCES.md).

- total-employment-2018-2025.csv: 272 annual province-total tourism estimates, 34 harmonised units.
- ../panel.csv: 204 joint region-year observations, 2020–25; tourism/all employment by recorded sex and associated composition margins. Counts are survey-weighted estimates in people, shares are proportions and gaps percentage points.
- cohort-aggregate.csv: national aggregates for legacy34 and stable32 cohorts, weighted by counts.
- female-headcount-decomposition.csv, cohort-decomposition.csv: symmetric changes in female employment attributed arithmetically to workforce scale and share, not causal mechanisms.
- geographic-share-decomposition.csv, geographic-share-components.csv: accounting identity splitting national female share change into within-region share changes and geographic weight shifts.
- annual-cohorts.csv, provincial-recovery-cohorts.csv, recovery-heterogeneity.csv: total count dynamics, benchmark 2019=100, observed first annual recovery threshold.
- national-subsector-composition.csv, subsector-endpoint-comparison.csv: national subsector counts only; do not infer geography or sex subdivisions.

The separate GeoJSON source and analytical display geometry are under ODbL; the crosswalk is separate and no metric fields are embedded into the geometry.
