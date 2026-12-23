# Data dictionary

All files: UTF-8, comma-separated, one header row, `\n` line ends. Shares are fractions (0.285 = 28.5%), three
decimals. Homes = flats + villas as declared in the Dubai Land Department projects register. The register edition is
in `summary.json` (`register_edition`).

## unfinished_by_due_year_status.csv
| Column | Meaning |
|---|---|
| `due_year` | Year of the registered end date; `2024_or_earlier`, `2031_or_later` or `no_date` |
| `status` | `under_construction`, `not_started`, `registration_pending`, `other_unfinished` (conditional activation, frozen, or small cells merged); `<status>_and_other` when small cells were merged into it |
| `projects` | Projects in the cell (at least 5) |
| `homes` | Flats + villas |
| `flats` | Units declared (`no_of_units`) |
| `villas` | Villas declared (`no_of_villas`) |

## unfinished_by_due_year_progress.csv
| Column | Meaning |
|---|---|
| `due_year` | As above |
| `percent_built` | Band of DLD's inspected percent complete: `0` (under 1%), `1-24`, `25-49`, `50-74`, `75-99`; merged bands such as `25-99`; `100` where an unfinished project shows 100% (in this edition only inside the merged band `75-100`) |
| `projects`, `homes` | As above |

## scheduled_year_outcome.csv
| Column | Meaning |
|---|---|
| `scheduled_year` | Year of the current registered end date |
| `dates_from`, `dates_to` | End dates covered (for the edition year, up to the day before the edition) |
| `projects` | Projects dated in the year |
| `homes_scheduled` | Their homes |
| `homes_finished_by_year_end` | Homes in those projects with a completion date on or before 31 December of the year |
| `share_finished_by_year_end` | The previous column over `homes_scheduled` |
| `homes_finished_by_edition` | Homes in those projects finished by the edition date |
| `share_finished_by_edition` | The previous column over `homes_scheduled` |
| `homes_unfinished_at_edition` | Homes in those projects not finished on the edition date |
| `finished_projects` | Projects of the year that are finished |
| `share_finished_projects_due_date_equals_completion_date` | Share of them whose end date is the same day as their completion date: a sign the date was rewritten |

## current_year_by_due_month.csv
| Column | Meaning |
|---|---|
| `due_month` | Month of the registered end date, edition year |
| `projects`, `homes_scheduled` | Projects and homes dated that month |
| `homes_finished_by_edition`, `share_finished_by_edition` | Finished by the edition date |

## finished_by_year.csv
| Column | Meaning |
|---|---|
| `completion_year` | Year of the register's completion date, from 2010 |
| `counted_to` | Last day counted |
| `projects`, `homes_finished` | Finished projects and their homes |
| `of_which_dated_same_year` | Homes in those projects whose end date is in the same year |
| `of_which_dated_other_year_or_undated` | The rest |
| `share_projects_due_date_equals_completion_date` | Share of projects whose end date equals the completion date |

## past_due_now.csv
| Column | Meaning |
|---|---|
| `lateness` | `under_1_year`, `1_to_2_years`, `over_2_years` past the registered end date; `all_past_date`; `no_date_on_file`; `all_under_construction` |
| `projects`, `homes` | Projects under construction in the group and their homes |
| `median_percent_built` | Median of DLD's percent complete across those projects |

## scenarios_2027.csv
| Column | Meaning |
|---|---|
| `scenario` | A to E |
| `assumption` | What is assumed |
| `share_of_dated_homes` | Share of the unfinished homes dated 2027 |
| `homes_rounded` | That share of the homes, rounded to the thousand |

## summary.json
Headline counts used in the README and the page, the register edition, the number of projects in the file and the
SHA-256 of the file. Projects with a cancellation date on file are counted here only.
