#!/usr/bin/env python3
"""Build the city totals of dubai-homes-pipeline from one open file: the Dubai Land Department
"Projects" table (dataset `projects`, Dubai Data portal, https://data.dubai/).

    python tools/build.py path/to/projects_*.csv.gz        # or a plain .csv

Python standard library only. The project rows are read in memory and only city totals are
written to data/. No project name, number, developer or area is ever written out.
"""
import csv, gzip, hashlib, io, json, os, statistics, sys
from collections import defaultdict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

MIN_PROJECTS = 5          # no published cell describes fewer than 5 projects
LAST_YEAR = 2030          # later due years are grouped

STATUS_GROUP = {          # DLD project_status -> group used here
    "FINISHED": "finished",
    "ACTIVE": "under_construction",
    "NOT_STARTED": "not_started",
    "PENDING": "registration_pending",
    "CONDITIONAL_ACTIVATING": "other_unfinished",
    "FRIEZED": "other_unfinished",       # DLD spelling of "frozen"
}
UNFINISHED = ["under_construction", "not_started", "registration_pending", "other_unfinished"]
BANDS = ["0", "1-24", "25-49", "50-74", "75-99", "100"]


def num(x):
    try:
        return int(round(float(x)))
    except (TypeError, ValueError):
        return 0


def pct(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def day(x):
    x = (x or "").strip()[:10]
    try:
        return date.fromisoformat(x)
    except ValueError:
        return None


def band(p):
    if p >= 100: return "100"
    if p < 1: return "0"
    if p < 25: return "1-24"
    if p < 50: return "25-49"
    if p < 75: return "50-74"
    return "75-99"


def year_order(g):
    if g == "no_date": return 9999
    return int(g[:4])


def read(path):
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    if path.endswith(".gz"):
        raw = gzip.decompress(raw)
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    need = {"project_status", "project_end_date", "completion_date", "cancellation_date",
            "percent_completed", "no_of_units", "no_of_villas", "load_timestamp"}
    miss = need - set(rows[0])
    if miss:
        sys.exit(f"not the DLD projects table: missing {sorted(miss)}")
    return rows, sha


def prepare(rows):
    out = []
    for r in rows:
        st = r["project_status"].strip().upper()
        if st not in STATUS_GROUP:
            sys.exit(f"unknown project_status {st!r}: update STATUS_GROUP")
        g = STATUS_GROUP[st]
        flagged = bool(r["cancellation_date"].strip()) and g != "finished"
        out.append({
            "group": "cancellation_date_on_file" if flagged else g,
            "flats": num(r["no_of_units"]), "villas": num(r["no_of_villas"]),
            "due": day(r["project_end_date"]), "done": day(r["completion_date"]),
            "pct": pct(r["percent_completed"]),
        })
    for p in out:
        p["homes"] = p["flats"] + p["villas"]
    return out


def write(name, header, rows):
    os.makedirs(DATA, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    path = os.path.join(DATA, name)
    new = buf.getvalue().encode("utf-8")
    if not os.path.exists(path) or open(path, "rb").read() != new:   # write only if changed
        open(path, "wb").write(new)


def share(a, b):
    return f"{a / b:.3f}" if b else ""


def build(path):
    rows, sha = read(path)
    edition = day(rows[0]["load_timestamp"])
    P = prepare(rows)
    summary = {"source_file_sha256": sha, "register_edition": edition.isoformat(), "projects_in_file": len(P)}

    # 1. unfinished homes by due year and status -------------------------------------------------
    cell = defaultdict(lambda: [0, 0, 0, 0])
    for p in P:
        if p["group"] in UNFINISHED:
            c = cell[(pipe_year(p["due"], edition), p["group"])]
            c[0] += 1; c[1] += p["homes"]; c[2] += p["flats"]; c[3] += p["villas"]
    out = []
    for yg in sorted({k[0] for k in cell}, key=year_order):
        rs = [[yg, g] + cell[(yg, g)] for g in UNFINISHED if (yg, g) in cell]
        out += fold_status(rs)
    write("unfinished_by_due_year_status.csv", ["due_year", "status", "projects", "homes", "flats", "villas"], out)

    # 2. unfinished homes by due year and progress band ------------------------------------------
    cell = defaultdict(lambda: [0, 0])
    for p in P:
        if p["group"] in UNFINISHED:
            c = cell[(pipe_year(p["due"], edition), band(p["pct"]))]
            c[0] += 1; c[1] += p["homes"]
    out = []
    for yg in sorted({k[0] for k in cell}, key=year_order):
        out += fold_bands([[yg, b] + cell[(yg, b)] for b in BANDS if (yg, b) in cell])
    write("unfinished_by_due_year_progress.csv", ["due_year", "percent_built", "projects", "homes"], out)

    # 3. what happened to each scheduled year ----------------------------------------------------
    out = []
    for y in range(2015, edition.year + 1):
        end = date(y, 12, 31) if y < edition.year else edition
        S = [p for p in P if p["due"] and p["due"].year == y and p["due"] < edition]
        fin = [p for p in S if p["group"] == "finished"]
        by_end = [p for p in fin if p["done"] and p["done"] <= date(y, 12, 31)]
        same_day = [p for p in fin if p["done"] and p["done"] == p["due"]]
        homes = sum(p["homes"] for p in S)
        out.append([y, (date(y, 1, 1)).isoformat(), min(end, date(y, 12, 31)).isoformat(), len(S), homes,
                    sum(p["homes"] for p in by_end), share(sum(p["homes"] for p in by_end), homes),
                    sum(p["homes"] for p in fin), share(sum(p["homes"] for p in fin), homes),
                    sum(p["homes"] for p in S if p["group"] != "finished"),
                    len(fin), share(len(same_day), len(fin))])
    write("scheduled_year_outcome.csv",
          ["scheduled_year", "dates_from", "dates_to", "projects", "homes_scheduled",
           "homes_finished_by_year_end", "share_finished_by_year_end",
           "homes_finished_by_edition", "share_finished_by_edition", "homes_unfinished_at_edition",
           "finished_projects", "share_finished_projects_due_date_equals_completion_date"], out)

    # 4. months of the current year --------------------------------------------------------------
    out = []
    for m in range(1, edition.month):
        S = [p for p in P if p["due"] and p["due"].year == edition.year and p["due"].month == m]
        fin = [p for p in S if p["group"] == "finished"]
        h, hf = sum(p["homes"] for p in S), sum(p["homes"] for p in fin)
        out.append([f"{edition.year}-{m:02d}", len(S), h, hf, share(hf, h)])
    out = [r for r in out if r[1] >= MIN_PROJECTS] + [r for r in out if r[1] < MIN_PROJECTS]
    if any(r[1] < MIN_PROJECTS for r in out):
        sys.exit("a month has fewer than 5 projects: group months before publishing")
    write("current_year_by_due_month.csv",
          ["due_month", "projects", "homes_scheduled", "homes_finished_by_edition", "share_finished_by_edition"],
          sorted(out))

    # 5. homes finished per calendar year (register completion date) -----------------------------
    cell = defaultdict(lambda: [0, 0, 0, 0])
    for p in P:
        if p["group"] == "finished" and p["done"]:
            y = p["done"].year
            if y < 2010:
                continue
            c = cell[y]
            c[0] += 1; c[1] += p["homes"]
            if p["due"] and p["due"].year == y: c[2] += p["homes"]
            if p["due"] and p["done"] == p["due"]: c[3] += 1
    out = [[y, (date(y, 12, 31) if y < edition.year else edition).isoformat(), c[0], c[1], c[2], c[1] - c[2],
            share(c[3], c[0])] for y, c in sorted(cell.items())]
    write("finished_by_year.csv",
          ["completion_year", "counted_to", "projects", "homes_finished", "of_which_dated_same_year",
           "of_which_dated_other_year_or_undated", "share_projects_due_date_equals_completion_date"], out)

    # 6. under construction and past the registered date ----------------------------------------
    act = [p for p in P if p["group"] == "under_construction"]
    late = [p for p in act if p["due"] and p["due"] < edition]
    bands_late = [("under_1_year", 0, 365), ("1_to_2_years", 365, 730), ("over_2_years", 730, 10 ** 6)]
    out = []
    for name, lo, hi in bands_late:
        L = [p for p in late if lo <= (edition - p["due"]).days < hi]
        out.append([name, len(L), sum(p["homes"] for p in L), round(statistics.median([p["pct"] for p in L]), 1)])
    out.append(["all_past_date", len(late), sum(p["homes"] for p in late),
                round(statistics.median([p["pct"] for p in late]), 1)])
    nod = [p for p in act if not p["due"]]
    out.append(["no_date_on_file", len(nod), sum(p["homes"] for p in nod), round(statistics.median([p["pct"] for p in nod]), 1)])
    out.append(["all_under_construction", len(act), sum(p["homes"] for p in act), round(statistics.median([p["pct"] for p in act]), 1)])
    if any(r[1] < MIN_PROJECTS for r in out):
        sys.exit("a lateness band has fewer than 5 projects")
    write("past_due_now.csv", ["lateness", "projects", "homes", "median_percent_built"], out)

    # 7. headline and scenarios --------------------------------------------------------------------
    nxt = edition.year + 1
    D = [p for p in P if p["group"] in UNFINISHED and p["due"] and p["due"].year == nxt]
    Dall = [p for p in P if p["group"] != "finished" and p["due"] and p["due"].year == nxt]
    due = sum(p["homes"] for p in D)
    sy = {r[0]: r for r in csv.reader(open(os.path.join(DATA, "scheduled_year_outcome.csv")))}
    cur = sy[str(edition.year)]; prev = sy[str(edition.year - 1)]
    r_cur = int(cur[5]) / int(cur[4]); r_prev = int(prev[5]) / int(prev[4])
    built50 = sum(p["homes"] for p in D if p["pct"] >= 50)
    built25 = sum(p["homes"] for p in D if p["pct"] >= 25)
    scen = [
        ["A", f"like the homes dated January to {date(edition.year, edition.month - 1, 1).strftime('%B')} {edition.year}: {r_cur:.0%} finished by {edition.day} {edition.strftime('%B')}",
         f"{r_cur:.3f}", int(round(due * r_cur, -3))],
        ["B", f"like the homes dated {edition.year - 1}: {r_prev:.0%} finished by 31 December {edition.year - 1}",
         f"{r_prev:.3f}", int(round(due * r_prev, -3))],
        ["C", "only the homes in projects already at least 50% built are finished",
         share(built50, due), round(built50, -3)],
        ["D", "only the homes in projects already at least 25% built are finished",
         share(built25, due), round(built25, -3)],
        ["E", "every project finishes by its registered date (has not happened in any year on file)",
         "1.000", round(due, -3)],
    ]
    write(f"scenarios_{nxt}.csv", ["scenario", "assumption", "share_of_dated_homes", "homes_rounded"], scen)

    fin_cur = [p for p in P if p["group"] == "finished" and p["done"] and p["done"].year == edition.year]
    summary.update({
        "next_year": nxt,
        "homes_dated_next_year_unfinished": due, "projects_dated_next_year_unfinished": len(D),
        "homes_dated_next_year_incl_cancellation_flag": sum(p["homes"] for p in Dall),
        "projects_dated_next_year_with_no_homes": sum(1 for p in D if p["homes"] == 0),
        "homes_dated_next_year_under_construction": sum(p["homes"] for p in D if p["group"] == "under_construction"),
        "homes_dated_next_year_at_least_50pct_built": built50,
        "current_year_dated_homes": int(cur[4]), "current_year_dated_homes_finished": int(cur[5]),
        "current_year_share_finished": round(r_cur, 3),
        "previous_year_share_finished_by_year_end": round(r_prev, 3),
        "homes_finished_current_year_to_edition": sum(p["homes"] for p in fin_cur),
        "under_construction_past_date_projects": len(late),
        "under_construction_past_date_homes": sum(p["homes"] for p in late),
        "under_construction_projects": len(act),
        "under_construction_past_date_median_percent_built": round(statistics.median([p["pct"] for p in late]), 1),
        "unfinished_with_cancellation_date_projects": sum(1 for p in P if p["group"] == "cancellation_date_on_file"),
        "unfinished_with_cancellation_date_homes": sum(p["homes"] for p in P if p["group"] == "cancellation_date_on_file"),
        "unfinished_projects_all_years": sum(1 for p in P if p["group"] in UNFINISHED),
        "unfinished_homes_all_years": sum(p["homes"] for p in P if p["group"] in UNFINISHED),
    })
    new = (json.dumps(summary, indent=2) + "\n").encode()
    path = os.path.join(DATA, "summary.json")
    if not os.path.exists(path) or open(path, "rb").read() != new:
        open(path, "wb").write(new)
    return summary


def pipe_year(d, edition):
    """Due-year groups for unfinished projects: one group for dates more than a year past."""
    if d is None: return "no_date"
    if d.year < edition.year - 1: return f"{edition.year - 2}_or_earlier"
    if d.year > LAST_YEAR: return f"{LAST_YEAR + 1}_or_later"
    return str(d.year)


def fold_status(rs):
    """Cells under MIN_PROJECTS join `other_unfinished`; if that is still small it joins the
    smallest large cell of the year, whose label gets `_and_other`."""
    small = [r for r in rs if r[2] < MIN_PROJECTS or r[1] == "other_unfinished"]
    big = [r for r in rs if r not in small]
    if not small:
        return rs
    m = [rs[0][0], "other_unfinished"] + [sum(r[i] for r in small) for i in range(2, len(rs[0]))]
    if m[2] >= MIN_PROJECTS:
        return big + [m]
    if not big:
        sys.exit(f"{rs[0][0]}: fewer than {MIN_PROJECTS} projects in the whole year group")
    t = min(big, key=lambda r: r[2])
    big[big.index(t)] = [t[0], t[1] + "_and_other"] + [t[i] + m[i] for i in range(2, len(m))]
    return big


def fold_bands(rs):
    """Merge a band under MIN_PROJECTS with its smaller neighbour, labelled lo-hi, until none is small."""
    rs = [list(r) for r in rs]
    while len(rs) > 1 and min(r[2] for r in rs) < MIN_PROJECTS:
        i = min(range(len(rs)), key=lambda k: rs[k][2])
        j = i - 1 if i == len(rs) - 1 or (i > 0 and rs[i - 1][2] <= rs[i + 1][2]) else i + 1
        a, b = sorted((i, j))
        lo, hi = rs[a][1].split("-")[0], rs[b][1].split("-")[-1]
        rs[a:b + 1] = [[rs[a][0], lo if lo == hi else f"{lo}-{hi}"] + [rs[a][k] + rs[b][k] for k in range(2, len(rs[a]))]]
    if rs[0][2] < MIN_PROJECTS:
        sys.exit(f"{rs[0][0]}: fewer than {MIN_PROJECTS} projects in the whole year group")
    return rs


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    s = build(sys.argv[1])
    print(json.dumps(s, indent=2))
