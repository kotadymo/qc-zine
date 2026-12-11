# PR review follow-up: chart corrections

Target reviewed HEAD: `4ea30953718d079bc0d174e268a6ea0fab4113a8`.

## Episode 013

`qc-013-02.png` now compares the baseline nonconforming-product rates by line
(A 15.0%, B 32.5%, C 18.5%) and shows the category composition of 151 defects
(67, 38, 21, 16, and 9). The line plot is labeled in percent. The pie chart
title identifies its 151-defect denominator. Both measures come from
`rates("baseline")` and `counts("baseline")`, respectively. The article's
source figure and text already use these measures and were not changed.

## Episode 038

`qc-038-01.png` highlights the moving range ending at observation 28, at x=28.
`qc-038-02.png` highlights observation 28. Both markers are blue and the shared
legend labels them `第28点（限界内）`; red remains reserved for limit violations.
The article caption already describes the same observation and both charts
remain within their control limits.

## Full 76-figure reconciliation

`figure-semantic-audit.csv` records one row for each generated PNG. It maps the
article and figure order, original caption, generation method, registered
function and declared data source where applicable, regenerated title and axes,
and reconciliation result. All 54 Python-generated rows were checked against
their registered function's data selection/calculation and article description.
The other 22 PNGs render the matching SVG fragment directly, preserving its
labels, units, geometry, and figure order without a second data source.

The 76 regenerated PNGs were checked for registry/article mapping, dimensions,
format, and nonblank content. Contact sheets for all 76 were visually checked.
The focused semantic regression tests cover the data values and units in 013,
and the data point, limit status, blue marker, and legend in both 038 charts.
