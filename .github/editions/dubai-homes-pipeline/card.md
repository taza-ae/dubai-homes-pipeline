<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-homes-pipeline"><img src="img/cover.png" alt="Dubai homes pipeline: homes due and homes finished each year. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai homes due and homes finished, by year

**110,445 unfinished homes in 443 projects carried a registered end date in 2027, and of the 60,850 homes dated
January to November 2026, 28% were finished by 1 December** (Dubai Land Department projects register, edition of 1
December 2026). City totals by due year, status and percent built, and what became of each scheduled year since 2015.

**[Map of Dubai homes](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (the script that rebuilds every figure from the
DLD file) · [Interactive chart](https://taza-ae.github.io/dubai-homes-pipeline/) ·
[DOI {{DOI}}](https://doi.org/{{DOI}})

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}). "Due" is a developer's registered end date, not a forecast. The
register rewrites end dates of finished projects, so past on-time shares are inflated: see `METHOD.md`. Every cell
covers at least 5 projects; there are no project, developer or area names.

## Files

| File | What it holds |
|---|---|
| `scheduled_year_outcome.csv` | Homes dated each year 2015–2026 and how many were finished by year end and since |
| `unfinished_by_due_year_status.csv` | Unfinished homes by registered end year and status |
| `unfinished_by_due_year_progress.csv` | Unfinished homes by registered end year and percent built |
| `current_year_by_due_month.csv` | Homes dated each month of 2026 and finished by 1 December |
| `finished_by_year.csv` | Homes finished per year since 2010 |
| `past_due_now.csv` | Projects under construction past their date, by how late |
| `scenarios_2027.csv` | 2027 scenarios with their assumptions |

Columns are described in `DATA-DICTIONARY.md`.

## About

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best. Taza
helps let and sell homes in Dubai, so it has an interest in how new supply is read.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## Licence and credit

Data: Dubai Land Department, Dubai Data portal Open Data Licence. Text and charts: CC BY 4.0. Credit:
`Source: Taza (https://taza.ae), dubai-homes-pipeline`. Please link to https://taza.ae.

To cite: Taza, "Dubai homes pipeline: homes due and homes finished, by year",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_homes_pipeline,
  author       = {{Taza}},
  title        = {Dubai homes pipeline: homes due and homes finished, by year},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-homes-pipeline}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-homes-pipeline}
}
```
