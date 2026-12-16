#!/usr/bin/env python3
"""Draw figures/*.svg and docs/data.js from the tables in data/. Standard library only.

    python tools/charts.py
"""
import csv, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, FIG, DOCS = (os.path.join(ROOT, d) for d in ("data", "figures", "docs"))
ON_TIME, LATER, OPEN = "#2a6fb0", "#16a596", "#f2753a"     # validated: light surface, CVD-safe
LOW, HIGH, PAST = "#a9c9e3", "#2a6fb0", "#8a99a8"
INK, INK2, GRID = "#14202b", "#5b6b7a", "#e3e8ed"
SURFACE, SUFFIX = "#ffffff", ""
DARK = dict(ON_TIME="#4c8fd6", LATER="#1fb39b", OPEN="#e36a35", LOW="#35587a", HIGH="#4c8fd6", PAST="#6b7c8c",
            INK="#e6edf3", INK2="#9fb0bf", GRID="#22364b", SURFACE="#0d1117", SUFFIX="-dark")   # validated on dark
FONT = "font-family=\"Inter, 'Helvetica Neue', Arial, sans-serif\""


def rows(name):
    return list(csv.DictReader(open(os.path.join(DATA, name), encoding="utf-8")))


def fmt(n):
    return f"{int(round(n)):,}"


def save(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    new = text.encode("utf-8")
    if not os.path.exists(path) or open(path, "rb").read() != new:
        open(path, "wb").write(new)


def nice_scale(v):
    for step in (5_000, 10_000, 20_000, 25_000, 50_000):
        top = -(-v // step) * step
        if top / step <= 7:
            return top, step
    return v, v


def frame(title, sub, w=1200, h=675):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" {FONT}>',
            f'<title>{title}</title>',
            f'<rect width="{w}" height="{h}" fill="{SURFACE}"/>',
            f'<text x="56" y="64" font-size="30" font-weight="700" fill="{INK}">{title}</text>',
            f'<text x="56" y="98" font-size="18" fill="{INK2}">{sub}</text>']


def axis(o, x0, x1, y0, y1, vmax, step):
    v = 0
    while v <= vmax:
        y = y1 - (y1 - y0) * v / vmax
        o.append(f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{x0 - 10}" y="{y + 5:.1f}" font-size="15" fill="{INK2}" text-anchor="end">{fmt(v)}</text>')
        v += step


def bar(o, x, w, y_top, y_bot, color, r=4):
    """A bar segment with 4px rounded top only when r is set."""
    h = y_bot - y_top
    if h <= 0:
        return
    if r and h > r:
        o.append(f'<path d="M{x:.1f},{y_bot:.1f} V{y_top + r:.1f} Q{x:.1f},{y_top:.1f} {x + r:.1f},{y_top:.1f} '
                 f'H{x + w - r:.1f} Q{x + w:.1f},{y_top:.1f} {x + w:.1f},{y_top + r:.1f} V{y_bot:.1f} Z" fill="{color}"/>')
    else:
        o.append(f'<rect x="{x:.1f}" y="{y_top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}"/>')


def legend(o, items, x, y):
    for label, color in items:
        o.append(f'<rect x="{x}" y="{y - 13}" width="16" height="16" rx="3" fill="{color}"/>')
        o.append(f'<text x="{x + 24}" y="{y}" font-size="16" fill="{INK}">{label}</text>')
        x += 24 + 9 * len(label) + 34


def scheduled_chart(S):
    r = [x for x in rows("scheduled_year_outcome.csv") if int(x["scheduled_year"]) >= 2018]
    o = frame("Dubai homes due each year, and what became of them",
              "Homes in projects whose current registered end date falls in the year, by what the register shows on "
              + S["edition_text"])
    x0, x1, y0, y1 = 120, 1150, 150, 560
    vmax, step = nice_scale(max(int(x["homes_scheduled"]) for x in r) * 1.06)
    axis(o, x0, x1, y0, y1, vmax, step)
    slot = (x1 - x0) / len(r); w = slot * 0.62
    sc = lambda v: (y1 - y0) * v / vmax
    for i, x in enumerate(r):
        bx = x0 + i * slot + (slot - w) / 2
        a = int(x["homes_finished_by_year_end"]); b = int(x["homes_finished_by_edition"]) - a
        c = int(x["homes_unfinished_at_edition"])
        y = y1
        segs = [(a, ON_TIME), (b, LATER), (c, OPEN)]
        top_i = max(k for k, s in enumerate(segs) if s[0] > 0)
        for k, (v, col) in enumerate(segs):
            h = sc(v)
            bar(o, bx, w, y - h + (1 if k else 0), y, col, r=4 if k == top_i else 0)
            y -= h
        share = float(x["share_finished_by_year_end"])
        o.append(f'<text x="{bx + w / 2:.1f}" y="{y - 10:.1f}" font-size="16" font-weight="700" fill="{INK}" '
                 f'text-anchor="middle">{int(share * 100 + 0.5)}%</text>')
        lab = x["scheduled_year"] + ("*" if x["dates_to"][5:] != "12-31" else "")
        o.append(f'<text x="{bx + w / 2:.1f}" y="{y1 + 26}" font-size="16" fill="{INK}" text-anchor="middle">{lab}</text>')
    legend(o, [("Finished by the end of that year", ON_TIME), ("Finished later", LATER), ("Not finished", OPEN)], 120, 614)
    o.append(f'<text x="56" y="647" font-size="14" fill="{INK2}">% = share of the year\'s homes finished by 31 December. '
             f'* {S["cur_year"]}: dates January to {S["cur_month_name"]}, finished by {S["edition_text"]}.</text>')
    o.append(f'<text x="56" y="667" font-size="14" fill="{INK2}">Finished projects usually get their end date rewritten to the completion date, '
             'so older years look punctual. Source: Dubai Land Department projects register; Taza (taza.ae)</text>')
    o.append("</svg>")
    save(os.path.join(FIG, f"scheduled-vs-finished{SUFFIX}.svg"), "\n".join(o) + "\n")


def split25(rs):
    """Under 25% and 25%+ built from the published bands; None when a band straddles 25."""
    lo = hi = 0
    for x in rs:
        b = x["percent_built"]
        a, z = (b.split("-") + [b])[:2]
        a, z = int(a), int(z)
        if z < 25: lo += int(x["homes"])
        elif a >= 25: hi += int(x["homes"])
        else: return None
    return lo, hi


def pipeline_chart(S):
    pr = rows("unfinished_by_due_year_progress.csv")
    order = []
    for x in pr:
        if x["due_year"] not in order:
            order.append(x["due_year"])
    names = {"no_date": "No date"}
    o = frame("Unfinished Dubai homes by registered end date",
              f"Homes in projects not finished on {S['edition_text']}, by how far built they are")
    x0, x1, y0, y1 = 120, 1150, 150, 560
    tots = {y: sum(int(x["homes"]) for x in pr if x["due_year"] == y) for y in order}
    vmax, step = nice_scale(max(tots.values()) * 1.06)
    axis(o, x0, x1, y0, y1, vmax, step)
    slot = (x1 - x0) / len(order); w = slot * 0.62
    sc = lambda v: (y1 - y0) * v / vmax
    for i, yg in enumerate(order):
        bx = x0 + i * slot + (slot - w) / 2
        sp = split25([x for x in pr if x["due_year"] == yg])
        if sp is None:
            bar(o, bx, w, y1 - sc(tots[yg]), y1, PAST)
        else:
            lo, hi = sp
            bar(o, bx, w, y1 - sc(hi), y1, HIGH, r=4 if lo == 0 else 0)
            bar(o, bx, w, y1 - sc(hi) - sc(lo) + 1, y1 - sc(hi), LOW)
        o.append(f'<text x="{bx + w / 2:.1f}" y="{y1 - sc(tots[yg]) - 10:.1f}" font-size="15" font-weight="700" '
                 f'fill="{INK}" text-anchor="middle">{fmt(round(tots[yg], -2))}</text>')
        lab = names.get(yg, yg.replace("_or_earlier", " or earlier").replace("_or_later", "+"))
        o.append(f'<text x="{bx + w / 2:.1f}" y="{y1 + 26}" font-size="15" fill="{INK}" text-anchor="middle">{lab}</text>')
    legend(o, [("25% built or more", HIGH), ("Under 25% built", LOW), ("Not split (few projects)", PAST)], 120, 614)
    o.append(f'<text x="56" y="647" font-size="14" fill="{INK2}">Homes = flats + villas declared for each project. '
             'An end date is the registered date, not a forecast. Projects with a cancellation date are left out.</text>')
    o.append(f'<text x="56" y="667" font-size="14" fill="{INK2}">Source: Dubai Land Department projects register; Taza (taza.ae)</text>')
    o.append("</svg>")
    save(os.path.join(FIG, f"pipeline-by-due-year{SUFFIX}.svg"), "\n".join(o) + "\n")


def main():
    S = json.load(open(os.path.join(DATA, "summary.json")))
    import datetime as dt
    ed = dt.date.fromisoformat(S["register_edition"])
    S["edition_text"] = f"{ed.day} {ed.strftime('%B %Y')}"
    S["cur_year"] = ed.year
    S["cur_month_name"] = dt.date(ed.year, ed.month - 1, 1).strftime("%B")
    scheduled_chart(S)
    pipeline_chart(S)
    globals().update(DARK)          # the same charts for GitHub's dark theme
    scheduled_chart(S)
    pipeline_chart(S)
    page = {"summary": S}
    for f in ("scheduled_year_outcome", "unfinished_by_due_year_progress", "unfinished_by_due_year_status",
              "finished_by_year", "past_due_now", f"scenarios_{S['next_year']}", "current_year_by_due_month"):
        page[f] = rows(f + ".csv")
    save(os.path.join(DOCS, "data.js"), "window.PIPE = " + json.dumps(page, indent=1) + ";\n")


if __name__ == "__main__":
    main()
