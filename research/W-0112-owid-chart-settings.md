# What a reader can set on an Our World in Data chart, and which settings fit this site (W-0112)

2026-12-20. Our World in Data's charts are drawn by one engine, Grapher, from a configuration file per chart. This write-up lists what the configuration lets the author fix and the reader change, how a choice is kept, and which settings fit our views. Its interface design is out of scope, as the owner asked.

**How it was read.** I read Grapher's published configuration schema (`grapher-schema.latest.json`, read 2026-12-20) and the list of address parameters in Grapher's source, the `GrapherQueryParams` type in `packages/@ourworldindata/types/src/grapherTypes/GrapherTypes.ts` (owid/owid-grapher, master, read 2026-12-20), and opened the Life expectancy chart on an emulated iPhone in W-0106, where switching to the table and the map changed the address (`?tab=table&time=latest`, `?tab=map`).

---

## The settings

The schema separates what the author sets once from what the reader may change. "Reader" means a control exists unless the author hides it; the hiding switches are listed with each setting. Two controls start hidden: `hideRelativeToggle` and `hideFacetControl` both default to true, so the author must turn them on.

| Setting | Values in the schema | Who | Kept in the address |
|---|---|---|---|
| View | chart, map or table, and the chart types the author allows (line, slope, scatter, stacked area, bars, stacked bars, Marimekko, dumbbell, swimlane) | Reader, among the author's `chartTypes` | Yes (`tab=`) |
| Entities shown | Initial selection; the reader can add, change or neither (`addCountryMode`); authors can include or exclude entities | Reader | Yes (`country=`) |
| Peer comparison | Strategy for suggesting comparable entities: parent regions, similar GDP or population, neighbours, data range | Author sets the strategy | Yes (`peerCountries=`, `peerCount=`) |
| Time span | Start and end of the shown span; limits on the timeline; the timeline can be hidden | Reader | Yes (`time=`) |
| Absolute or relative | `stackMode` absolute or relative; a toggle that can be hidden (`hideRelativeToggle`) | Reader, when the author turns the toggle on (hidden by default) | Yes (`stackMode=`) |
| Scale | Linear or log on each axis, when the author allows the change | Reader | Yes (`xScale=`, `yScale=`) |
| Split | Facet by none, entity or metric (small multiples), when the author turns the control on (hidden by default) | Reader | Yes (`facet=`, with `uniformYAxis=`) |
| End points only | A scatter of first and last points only (`compareEndPointsOnly`) | Author, reader on some charts | Yes (`endpointsOnly=`) |
| Sort | For bar-type charts: by a column, total, name, change, start or end value; ascending or descending | Author | No |
| Missing data | Hide or show entities with no data | Author | No (`showNoDataArea=` keeps a related display choice) |
| Comparison lines | Reference lines drawn on the chart | Author | No |
| Focus | Series highlighted at the start (`focusedSeriesNames`) | Author, reader by tapping | Yes (`focus=`) |
| Zoom to selection | Axes fitted to the selected entities | Author, reader | Yes (`zoomToSelection=`) |

"Yes" means the parameter is in `GrapherQueryParams`; `tab=`, `time=` and `country=` were also seen in the address on the live chart. "No" means the setting has no address parameter in that type.

---

## Which settings fit our views

Our resources (songs, shows, venues, years) take the place of OWID's entities. These rows offer more ways to look and replace nothing, so they fit the owner's "smart subtle configurations" with no "instead of".

| Setting | Our use | Views it bears on | Item |
|---|---|---|---|
| Chart, table or map of the same data | Every chart gets a table view of the same numbers. Some already have one: Turnover and Slots, by a "Table view" control. | All views | Candidate from W-0106 |
| Entities chosen by the reader | Pick the songs or shows a chart compares; peers suggested by era, by co-occurrence (Affinity) or by similarity (Show map) | Repertoire, Across the years, Song length, Affinity | New item |
| Time span | A year range on every chart over time, kept in the address | Repertoire, Turnover, Across the years, Slots, Song length | New item |
| Absolute or relative | Counts or shares of shows, on every chart that counts | Repertoire, Across the years, Year in review, Slots | New item; matches the owner's "relative and absolute" on W-0103 |
| Linear or log scale | For long-tailed counts (plays per song) | Repertoire (rarest), Turnover | Part of the item above |
| Split into small multiples | Split a chart by decade, by set or by song | Song length, Slots, Set two | New item |
| Sort choices | Sort by total, change, first or last value | Repertoire already sorts four ways | Existing; extend to other lists |
| Gap in shows or days | OWID has no such setting; it is the owner's example of a both-ways setting | W-0115, W-0116, W-0120 | Added |
| One settings record per chart, kept in the address | Every chart's settings written to and read from its address, so a link reproduces the view | All views | W-0102 |

The structural lesson is the last row. OWID keeps one configuration per chart and the reader's changes as a difference from it, written into the address. A shared module that reads and writes a view's settings from its address would give every chart the same behaviour.

## Sources

- Our World in Data. Grapher configuration schema. https://files.ourworldindata.org/schemas/grapher-schema.latest.json
- Our World in Data. Life expectancy (chart). https://ourworldindata.org/grapher/life-expectancy
- Boukarim, M., Swinehart, C., & Mersmann, S. (2023-10-18). Redesigning our interactive data visualizations. https://ourworldindata.org/redesigning-our-interactive-data-visualizations
- Our World in Data. owid-grapher source, `GrapherQueryParams` type. https://github.com/owid/owid-grapher/blob/master/packages/@ourworldindata/types/src/grapherTypes/GrapherTypes.ts
