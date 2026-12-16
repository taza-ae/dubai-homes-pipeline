#!/usr/bin/env python3
"""Checks for dubai-homes-pipeline. Runs on every push (GitHub Actions).

    python tools/check.py                         # checks the published tables
    python tools/check.py path/to/projects.csv.gz # also rebuilds them from the DLD file, byte for byte
"""
import csv, filecmp, glob, json, os, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
fails = []


def ok(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def rows(name):
    return list(csv.DictReader(open(os.path.join(DATA, name), encoding="utf-8")))


S = json.load(open(os.path.join(DATA, "summary.json")))
nxt = str(S["next_year"])

# every table: no cell describes fewer than 5 projects, and no column could name a project
BANNED = ["project_name", "project_number", "project_id", "developer", "area", "master", "escrow", "property_id", "parcel"]
for f in sorted(glob.glob(os.path.join(DATA, "*.csv"))):
    name = os.path.basename(f)
    r = rows(name)
    head = list(r[0].keys())
    ok(not any(b in h for h in head for b in BANNED), f"{name}: no column names a project, developer or area")
    if "projects" in head:
        ok(min(int(x["projects"]) for x in r) >= 5, f"{name}: every cell has at least 5 projects")
    text = open(f, encoding="utf-8").read()
    ok(all(ord(c) < 128 for c in text), f"{name}: plain ASCII, no names in any script")

# the two views of the unfinished pipeline add up to the same totals
st, pr = rows("unfinished_by_due_year_status.csv"), rows("unfinished_by_due_year_progress.csv")
tot = lambda r, k="homes": sum(int(x[k]) for x in r)
ok(tot(st) == tot(pr) == S["unfinished_homes_all_years"], "status and progress tables both add up to all unfinished homes")
ok(tot(st, "projects") == tot(pr, "projects") == S["unfinished_projects_all_years"], "same for projects")
ok(all(int(x["flats"]) + int(x["villas"]) == int(x["homes"]) for x in st), "homes = flats + villas in every row")
ok(tot([x for x in st if x["due_year"] == nxt]) == S["homes_dated_next_year_unfinished"], f"{nxt} rows add up to the headline")
ok(tot([x for x in pr if x["due_year"] == nxt and x["percent_built"] in ("50-74", "75-99")]) ==
   S["homes_dated_next_year_at_least_50pct_built"], f"{nxt}: homes in projects at least 50% built")

# scheduled years: shares are what the counts say
for x in rows("scheduled_year_outcome.csv"):
    h = int(x["homes_scheduled"])
    ok(abs(int(x["homes_finished_by_year_end"]) / h - float(x["share_finished_by_year_end"])) < 0.0006
       and int(x["homes_finished_by_edition"]) + int(x["homes_unfinished_at_edition"]) == h,
       f"scheduled year {x['scheduled_year']}: shares and totals agree")
cur = [x for x in rows("scheduled_year_outcome.csv") if x["scheduled_year"] == S["register_edition"][:4]][0]
m = rows("current_year_by_due_month.csv")
ok(tot(m, "homes_scheduled") == int(cur["homes_scheduled"]) and
   tot(m, "homes_finished_by_edition") == int(cur["homes_finished_by_edition"]), "months add up to the current year")

# finished per year: parts add up
for x in rows("finished_by_year.csv"):
    ok(int(x["of_which_dated_same_year"]) + int(x["of_which_dated_other_year_or_undated"]) == int(x["homes_finished"]),
       f"finished in {x['completion_year']}: parts add up")

# past due: bands add up
pd_ = {x["lateness"]: x for x in rows("past_due_now.csv")}
ok(sum(int(pd_[k]["homes"]) for k in ("under_1_year", "1_to_2_years", "over_2_years")) == int(pd_["all_past_date"]["homes"])
   == S["under_construction_past_date_homes"], "lateness bands add up")

# scenarios are the share times the headline, rounded to the thousand
for x in rows(f"scenarios_{nxt}.csv"):
    if x["scenario"] in ("A", "B", "E"):
        ok(abs(int(x["homes_rounded"]) - S["homes_dated_next_year_unfinished"] * float(x["share_of_dated_homes"])) <= 600,
           f"scenario {x['scenario']} matches its share")

# optional: rebuild from the DLD file and compare byte for byte
if len(sys.argv) > 1:
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import build
    with tempfile.TemporaryDirectory() as t:
        build.DATA = t
        build.build(sys.argv[1])
        for f in sorted(glob.glob(os.path.join(DATA, "*"))):
            ok(filecmp.cmp(f, os.path.join(t, os.path.basename(f)), shallow=False), f"rebuilt {os.path.basename(f)} is identical")

print(f"\n{len(fails)} failed" if fails else "\nall checks passed")
sys.exit(1 if fails else 0)
