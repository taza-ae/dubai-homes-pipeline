# %% [markdown]
# # Dubai homes pipeline: starter notebook
#
# How many new homes in Dubai carry a registered end date in each year, and how many of the homes dated in past years
# were finished on time. City totals from the Dubai Land Department projects register, counted by
# [Taza](https://taza.ae/).
#
# "Due" is the developer's registered end date, not a forecast. The register rewrites the end dates of finished
# projects, so past on-time shares look better than they were.
#
# GitHub: [taza-ae/dubai-homes-pipeline](https://github.com/taza-ae/dubai-homes-pipeline) ·
# Map of Dubai homes: [taza.ae](https://taza.ae/)

# %%
import glob

import matplotlib.pyplot as plt
import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/dubai-homes-pipeline/v1.0.0/data/"
CREDIT = "Source: Taza (https://taza.ae), dubai-homes-pipeline. Data: Dubai Land Department."


def path(name):
    """Find a file of the dataset on Kaggle; elsewhere read it from the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    return hits[0] if hits else RELEASE + name


outcome = pd.read_csv(path("scheduled_year_outcome.csv"))
status = pd.read_csv(path("unfinished_by_due_year_status.csv"))
scen = pd.read_csv(path("scenarios_2027.csv"))
outcome[["scheduled_year", "homes_scheduled", "share_finished_by_year_end", "share_finished_by_edition"]]

# %% [markdown]
# ## Homes dated each year, and how many were finished that year

# %%
o = outcome.set_index("scheduled_year")
later = o.homes_finished_by_edition - o.homes_finished_by_year_end
fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(o.index, o.homes_finished_by_year_end, color="#2a6fb0", label="Finished that year")
ax.bar(o.index, later, bottom=o.homes_finished_by_year_end, color="#16a596", label="Finished later")
ax.bar(o.index, o.homes_unfinished_at_edition, bottom=o.homes_finished_by_edition, color="#f2753a", label="Not finished yet")
ax.set_ylabel("Homes")
ax.set_title("Homes with a registered end date in each year (2026: January to November)")
ax.legend(frameon=False)
fig.text(0.01, 0.01, CREDIT, fontsize=7, color="grey")
plt.show()

# %% [markdown]
# ## Unfinished homes by registered end year and status

# %%
status.pivot_table(index="due_year", columns="status", values="homes", aggfunc="sum", fill_value=0)

# %% [markdown]
# ## 2027: scenarios, each with its assumption

# %%
scen
