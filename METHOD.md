# Method

## Source

One file: the Dubai Land Department **Projects** table (dataset `projects`, Dubai Data portal, https://data.dubai/),
edition loaded on 1 December 2026 (`load_timestamp` 2026-12-01). 3,505 projects. Its SHA-256 is in
`data/summary.json`. Nothing else is used.

Fields read: `project_status`, `project_end_date`, `completion_date`, `cancellation_date`, `percent_completed`,
`no_of_units`, `no_of_villas`, `load_timestamp`. Names, numbers, developers, areas and plots are not read into any
output.

## Definitions

- **Homes** = `no_of_units` + `no_of_villas` (flats and villas as declared for the project).
- **Due year** = the year of `project_end_date`, the developer's end date as registered with DLD on the edition date. It is not a forecast.
- **Finished** = `project_status` is `FINISHED`; **finished on** = `completion_date`.
- **Unfinished** = status `ACTIVE` (shown as under construction), `NOT_STARTED`, `PENDING` (registration pending),
  `CONDITIONAL_ACTIVATING` or `FRIEZED` (frozen; the last two shown as other).
- **Cancellation date on file**: an unfinished project with a `cancellation_date` is left out of every table and
  counted only in `summary.json` (13 projects, 4,252 homes). With them, 2027 has 111,120 homes in 446 projects.
- **Percent built** = `percent_completed`, from DLD's site inspections, in bands 0 (under 1%), 1–24, 25–49, 50–74,
  75–99.
- **Past date** = under construction and `project_end_date` before the edition date.

## Tables

- `scheduled_year_outcome.csv`: for each year, the projects whose current end date falls in it (for the edition year,
  only dates before the edition date). Finished by year end = finished with `completion_date` on or before 31 December
  of that year. The last column is the share of the year's finished projects whose end date equals their completion
  date to the day.
- `finished_by_year.csv`: finished projects by the year of `completion_date`, from 2010.
- `scenarios_2027.csv`: the 2027 unfinished homes times a share. A and B take the share of homes finished from the
  edition year (January to November, finished by the edition date) and from the year before (finished by 31
  December). C and D count homes in projects already at least 50% or 25% built. E is every home. Rounded to the
  thousand.

## Small cells

No cell describes fewer than 5 projects. In the status table, small cells join `other_unfinished`; if that is still
small, it joins the smallest large cell of the year, whose label gets `_and_other`. In the progress table, a small band
merges with its smaller neighbour (labels like `25-99`). Unfinished projects dated before 2025 form one group,
`2024_or_earlier`; those dated after 2030 form `2031_or_later`.

## What can go wrong

1. **Overwritten dates.** DLD keeps only the current end date. For finished projects it usually ends up equal to the
   completion date: 75% to 95% of projects finished in 2018–2024, 38% of those finished in 2025, 1% of those finished
   in 2026. Shares of "finished by year end" for older years are therefore inflated and are shown only to make that
   visible.
2. **Slipped projects leave the year.** A project dated June 2026 that gets a new date in 2027 now counts in 2027. The
   2026 share (28%) is measured against today's dates, not the dates first promised.
3. **Declared counts.** `no_of_units` and `no_of_villas` are as declared and may be revised by DLD in
   later editions.
4. **Possible double registration.** 19 land plots carry two or more unfinished projects. Most are phases with
   different homes. Counting every smaller project on such a plot as a duplicate would remove 7,222 homes in all, of
   which 2,328 are dated 2027: an upper bound, not a correction we apply.
5. **Units that are not homes.** The register's units include some hotel rooms, hotel flats, shops and offices.
6. **Pending and not-started projects** are counted as unfinished. Some will never start.

## Interest

Taza helps let and sell homes in Dubai, so it has an interest in how new supply is read. Nothing here is weighted,
modelled or adjusted: every figure is a count from the one file named above.
