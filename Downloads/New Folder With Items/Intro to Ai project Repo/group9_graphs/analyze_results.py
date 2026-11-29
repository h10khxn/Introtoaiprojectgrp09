"""Builds the summary tables and charts from the experiment results.

Reads testing_package/detailed_results.csv and testing_package/heuristic_check.csv
(written by run_experiments_v2.py) and writes:
  * testing_package/summary_tables.csv   tables T1-T9
  * testing_package/charts/c1-c5 *.png   charts used in the testing README

Run from the group9_graphs folder after run_experiments_v2.py:
    python analyze_results.py
Needs matplotlib (already required by visualization.py).
"""

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write image files only, no window
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
pkg = folder / "testing_package"
charts = pkg / "charts"
charts.mkdir(exist_ok=True)

ALGORITHMS = ("UCS", "Greedy", "A*")
DATASETS = ("synthetic", "campus")
CASE_TYPES = ("direct", "non-direct")
DENSITIES = ("sparse", "medium", "dense")
COLORS = {"UCS": "#2a78d6", "Greedy": "#eb6834", "A*": "#1aae78"}
CAMPUS_FILE = "graph_otu_campus_real.json"


# ---------- load ----------

def load_rows():
    with (pkg / "detailed_results.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["layout_nodes"] = int(r["layout_nodes"])
        for key in ("found", "path_valid", "reported_cost_correct", "is_optimal"):
            r[key] = r[key] == "True"
        for key in ("queue_pops", "expansions", "distinct_nodes_expanded",
                    "pops_not_expanded", "repeat_expansions"):
            r[key] = int(r[key])
        for key in ("reported_cost", "optimal_cost", "time_median_us", "time_iqr_us"):
            r[key] = float(r[key])
        r["cost_gap_pct"] = float(r["cost_gap_pct"]) if r["cost_gap_pct"] != "" else None
    return rows


def pick(rows, **filters):
    return [r for r in rows if all(r[k] == v for k, v in filters.items())]


def mean(values):
    return statistics.mean(values) if values else 0.0


def f2(x):
    return f"{x:.2f}"


def pct(part, whole):
    return round(100 * part / whole, 1) if whole else 0.0


def synthetic_layouts(rows):
    return sorted({r["layout_nodes"] for r in rows if r["dataset"] == "synthetic"})


def graph_sort_key(name):
    # campus last, synthetic by node count then sparse/medium/dense
    if name == CAMPUS_FILE:
        return (1, 0, 0)
    parts = Path(name).stem.split("_")  # graph_synthetic_12_sparse
    return (0, int(parts[2]), DENSITIES.index(parts[3]))


# ---------- tables ----------

def build_tables(rows, heuristic_rows, meta):
    tables = []
    layouts = synthetic_layouts(rows)
    n_synth_graphs = len({r["graph"] for r in rows if r["dataset"] == "synthetic"})

    # T1: dataset overview (use UCS rows: one row per case)
    edges = {h["graph"]: int(h["edges"]) for h in heuristic_rows}
    t = [["Graph", "Dataset", "Nodes", "Density", "Edges", "Cases", "Direct-edge", "Non-direct"]]
    totals = [0, 0, 0, 0]
    for g in sorted({r["graph"] for r in rows}, key=graph_sort_key):
        cases = pick(rows, graph=g, algorithm="UCS")
        direct = sum(r["case_type"] == "direct" for r in cases)
        first = cases[0]
        t.append([Path(g).stem, first["dataset"], first["layout_nodes"], first["density"],
                  edges[g], len(cases), direct, len(cases) - direct])
        if first["dataset"] == "synthetic":
            totals = [totals[0] + edges[g], totals[1] + len(cases),
                      totals[2] + direct, totals[3] + len(cases) - direct]
    t.append(["All synthetic", "synthetic", "", "", *totals])
    tables.append(("T1: Dataset overview (ordered start/goal pairs, start != goal)", t,
                   f"Note: The {n_synth_graphs} synthetic graphs are {len(layouts)} node layouts "
                   f"({', '.join(map(str, layouts))} nodes) x 3 densities."))

    # T2: validation
    t = [["Dataset", "Algorithm", "Cases", "Path found", "Path valid",
          "Reported cost correct", "Cost = true shortest"]]
    for d in DATASETS:
        for a in ALGORITHMS:
            s = pick(rows, dataset=d, algorithm=a)
            t.append([d, a, len(s), sum(r["found"] for r in s), sum(r["path_valid"] for r in s),
                      sum(r["reported_cost_correct"] for r in s), sum(r["is_optimal"] for r in s)])
    tables.append(("T2: Validation against an independent exact shortest-path calculation (Floyd-Warshall)", t,
                   "Note: Path valid = starts at start, ends at goal, uses only real edges, no repeated node. "
                   "Costs compared exactly using fractions, not floating point."))

    # T3: main comparison
    t = [["Dataset", "Case type", "Algorithm", "Cases", "Shortest-cost paths", "% shortest",
          "Mean nodes explored", "Median nodes explored", "Mean distinct nodes expanded"]]
    for d in DATASETS:
        for c in CASE_TYPES:
            for a in ALGORITHMS:
                s = pick(rows, dataset=d, case_type=c, algorithm=a)
                opt = sum(r["is_optimal"] for r in s)
                pops = [r["queue_pops"] for r in s]
                t.append([d, c, a, len(s), opt, pct(opt, len(s)), f2(mean(pops)),
                          statistics.median(pops) if pops else 0,
                          f2(mean([r["distinct_nodes_expanded"] for r in s]))])
    tables.append(("T3: Main comparison by dataset and case type", t,
                   "Note: Nodes explored = the counter returned by main.py (column queue_pops in "
                   "detailed_results.csv). It counts each distinct node removed from the queue, goal included."))

    # T4: Greedy extra cost
    t = [["Dataset", "Case type", "Cases", "Higher-cost cases", "% higher-cost",
          "Mean extra cost %", "Median extra cost %", "Max extra cost %"]]
    for d in DATASETS:
        for c in CASE_TYPES:
            s = pick(rows, dataset=d, case_type=c, algorithm="Greedy")
            gaps = [r["cost_gap_pct"] for r in s if not r["is_optimal"]]
            stats = [f2(mean(gaps)), f2(statistics.median(gaps)), f2(max(gaps))] if gaps else ["-"] * 3
            t.append([d, c, len(s), len(gaps), pct(len(gaps), len(s)), *stats])
    tables.append(("T4: How much more Greedy paid when it missed the shortest path", t,
                   "Note: Extra cost % = (Greedy cost - shortest cost) / shortest cost x 100, "
                   "over higher-cost cases only."))

    # T5 / T6: synthetic non-direct by density and by layout size
    def breakdown(key, values):
        out = []
        for v in values:
            s = [r for r in rows if r["dataset"] == "synthetic"
                 and r["case_type"] == "non-direct" and r[key] == v]
            by = {a: [r for r in s if r["algorithm"] == a] for a in ALGORITHMS}
            missed = sum(not r["is_optimal"] for r in by["Greedy"])
            n = len(by["UCS"])
            out.append([v, n, *(f2(mean([r["queue_pops"] for r in by[a]])) for a in ALGORITHMS),
                        missed, pct(missed, n)])
        return out

    head = ["Cases", "UCS mean explored", "Greedy mean explored", "A* mean explored",
            "Greedy higher-cost cases", "Greedy % higher-cost"]
    tables.append(("T5: Synthetic non-direct cases by density",
                   [["Density", *head], *breakdown("density", DENSITIES)], None))
    tables.append(("T6: Synthetic non-direct cases by layout nodes",
                   [["Layout nodes", *head], *breakdown("layout_nodes", layouts)], None))

    # T7: nodes explored vs. actual expansions
    t = [["Dataset", "Algorithm", "Mean nodes explored", "Mean expansions", "Mean distinct expanded",
          "Mean repeat expansions", "Cases with repeat expansions"]]
    for d in DATASETS:
        for a in ALGORITHMS:
            s = pick(rows, dataset=d, case_type="non-direct", algorithm=a)
            t.append([d, a, *(f"{mean([r[k] for r in s]):.3f}" for k in
                              ("queue_pops", "expansions", "distinct_nodes_expanded", "repeat_expansions")),
                      sum(r["repeat_expansions"] > 0 for r in s)])
    tables.append(("T7: Nodes explored vs. actual expansions (non-direct cases)", t,
                   "Note: Nodes explored = the counter returned by main.py, which counts each node once "
                   "(the goal included). Expansions = neighbour lookups. A* has no check for outdated "
                   "queue entries, so it can expand the same node again (repeat expansions)."))

    # T8: timing
    t = [["Dataset", "Case type", "Algorithm", "Cases", "Median time (us)", "Median spread IQR (us)"]]
    for d in DATASETS:
        for c in CASE_TYPES:
            for a in ALGORITHMS:
                s = pick(rows, dataset=d, case_type=c, algorithm=a)
                t.append([d, c, a, len(s), f2(statistics.median([r["time_median_us"] for r in s])),
                          f"{statistics.median([r['time_iqr_us'] for r in s]):.3f}"])
    tables.append(("T8: Measured run time per call on one machine (indicative only)", t,
                   f"Note: Each case: {meta['timing_repeats']} timed batches x {meta['calls_per_repeat']} "
                   f"calls per algorithm, order shuffled (seed {meta['seed']}), after warm-up runs, "
                   f"garbage collector off. Python {meta['python']} on {meta['platform']}."))

    # T9: heuristic vs rounded weights
    t = [["Graph", "Edges", "Edges with weight < straight line", "Max overestimate on one edge",
          "Max overestimate of true cost", "All weights multiples of 0.01"]]
    for h in sorted(heuristic_rows, key=lambda h: graph_sort_key(h["graph"])):
        t.append([Path(h["graph"]).stem, h["edges"], h["edges_weight_below_straight_line"],
                  h["max_consistency_overestimate"], h["max_admissibility_overestimate"],
                  h["all_weights_multiple_of_0.01"]])
    tables.append(("T9: Euclidean heuristic vs. rounded edge weights", t,
                   "Note: Weights are straight-line lengths rounded to 2 decimals; the heuristic uses "
                   "the unrounded length, so it can be up to 0.005 too high for one edge, and the "
                   "error can add up along a path (last column)."))

    with (pkg / "summary_tables.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for i, (title, table, note) in enumerate(tables):
            if i:
                writer.writerow([])
            writer.writerow([title])
            writer.writerows(table)
            if note:
                writer.writerow([note])


# ---------- charts ----------

def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#cccccc")
    ax.spines["bottom"].set_color("#cccccc")
    ax.tick_params(colors="#444444")
    ax.yaxis.grid(True, color="#e3e3e3")
    ax.set_axisbelow(True)


def grouped_bars(ax, groups, values_by_alg, label_fmt="{:.1f}"):
    width = 0.27
    for i, a in enumerate(ALGORITHMS):
        xs = [g + (i - 1) * width for g in range(len(groups))]
        bars = ax.bar(xs, values_by_alg[a], width * 0.93, color=COLORS[a], label=a)
        for b, v in zip(bars, values_by_alg[a]):
            ax.annotate(label_fmt.format(v), (b.get_x() + b.get_width() / 2, v),
                        xytext=(0, 4), textcoords="offset points", ha="center", fontsize=10)
    ax.set_xticks(range(len(groups)), groups)


def chart_pops_by_case_type(rows):
    fig, ax = plt.subplots(figsize=(10.24, 4.8), dpi=125)
    groups, vals = [], {a: [] for a in ALGORITHMS}
    for c, name in (("direct", "Direct-edge"), ("non-direct", "Non-direct")):
        n = len(pick(rows, dataset="synthetic", case_type=c, algorithm="UCS"))
        groups.append(f"{name} cases ({n:,})")
        for a in ALGORITHMS:
            vals[a].append(mean([r["queue_pops"] for r in pick(rows, dataset="synthetic", case_type=c, algorithm=a)]))
    grouped_bars(ax, groups, vals)
    ax.set_ylabel("Mean nodes explored", color="#444444")
    ax.legend(frameon=False, ncol=3, loc="upper left")
    style(ax)
    fig.tight_layout()
    fig.savefig(charts / "c1_queue_pops_by_case_type.png")
    plt.close(fig)


def chart_pops_by_size(rows):
    fig, ax = plt.subplots(figsize=(10.24, 4.8), dpi=125)
    layouts = synthetic_layouts(rows)
    for a in ALGORITHMS:
        ys = [mean([r["queue_pops"] for r in rows if r["dataset"] == "synthetic"
                    and r["case_type"] == "non-direct" and r["algorithm"] == a
                    and r["layout_nodes"] == n]) for n in layouts]
        ax.plot(layouts, ys, marker="o", color=COLORS[a], label=a, linewidth=2.2)
    ax.set_xticks(layouts)
    ax.set_xlabel("Nodes in graph (synthetic, non-direct cases)", color="#444444")
    ax.set_ylabel("Mean nodes explored", color="#444444")
    ax.legend(frameon=False, loc="upper left")
    style(ax)
    fig.tight_layout()
    fig.savefig(charts / "c2_queue_pops_by_size.png")
    plt.close(fig)


def chart_greedy_rate(rows):
    fig, ax = plt.subplots(figsize=(10.24, 4.48), dpi=125)
    labels, values = [], []
    for d in DENSITIES:
        s = [r for r in rows if r["dataset"] == "synthetic" and r["case_type"] == "non-direct"
             and r["algorithm"] == "Greedy" and r["density"] == d]
        labels.append(f"{d.capitalize()} ({len(s):,})")
        values.append(pct(sum(not r["is_optimal"] for r in s), len(s)))
    s = pick(rows, dataset="campus", case_type="non-direct", algorithm="Greedy")
    labels.append(f"Campus ({len(s):,})")
    values.append(pct(sum(not r["is_optimal"] for r in s), len(s)))
    bars = ax.bar(labels, values, 0.6, color=COLORS["Greedy"])
    for b, v in zip(bars, values):
        ax.annotate(f"{v:.1f}%", (b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=10)
    ax.set_ylabel("Greedy higher-cost cases (%)", color="#444444")
    style(ax)
    fig.tight_layout()
    fig.savefig(charts / "c3_greedy_higher_cost_rate.png")
    plt.close(fig)


def chart_greedy_hist(rows):
    gaps = [r["cost_gap_pct"] for r in pick(rows, dataset="synthetic", case_type="non-direct",
                                            algorithm="Greedy") if not r["is_optimal"]]
    fig, ax = plt.subplots(figsize=(10.24, 4.48), dpi=125)
    cap = 60  # a few extreme cases would squash the chart; they are noted on it instead
    shown = [g for g in gaps if g <= cap]
    above = [g for g in gaps if g > cap]
    ax.hist(shown, bins=[i * 2 for i in range(cap // 2 + 1)], color=COLORS["Greedy"], rwidth=0.92)
    med = statistics.median(gaps) if gaps else 0
    ax.axvline(med, color="#444444", linestyle="--", linewidth=1.5)
    ax.annotate(f"median {med:.1f}%", (med, 1), xycoords=("data", "axes fraction"),
                xytext=(6, -16), textcoords="offset points", fontsize=10)
    if above:
        ax.annotate(f"{len(above)} cases above {cap}% not shown (max {max(above):.0f}%)",
                    (1, 1), xycoords="axes fraction", xytext=(-6, -16),
                    textcoords="offset points", ha="right", fontsize=10, color="#444444")
    ax.set_xlabel("Greedy extra cost over the shortest path (%)", color="#444444")
    ax.set_ylabel("Number of cases", color="#444444")
    style(ax)
    fig.tight_layout()
    fig.savefig(charts / "c4_greedy_extra_cost_hist.png")
    plt.close(fig)


def chart_campus_example(rows):
    graph = json.loads((folder / "graphs" / CAMPUS_FILE).read_text(encoding="utf-8"))
    pos = {k: tuple(v) for k, v in graph["positions"].items()}
    labels = graph.get("labels", {})
    start, goal = "0", str(max(int(k) for k in pos))
    case = {r["algorithm"]: r for r in pick(rows, dataset="campus", start=start, goal=goal)}

    fig, ax = plt.subplots(figsize=(10.24, 8.64), dpi=125)
    for u, nbrs in graph["adjacency"].items():
        for v in nbrs:
            if int(u) < int(v):
                ax.plot(*zip(pos[u], pos[v]), color="#c8c6c2", linewidth=1.6, zorder=1)

    def draw_path(path_text, color, width, label):
        nodes = path_text.split(" -> ")
        for a, b in zip(nodes, nodes[1:]):
            ax.plot(*zip(pos[a], pos[b]), color=color, linewidth=width, zorder=2,
                    solid_capstyle="round")
        ax.plot([], [], color=color, linewidth=4, label=label)

    g, u = case["Greedy"], case["UCS"]
    draw_path(g["path"], COLORS["Greedy"], 4.5, f"Greedy: {g['path']}  cost {g['reported_cost']:.2f}")
    same = u["path"] == case["A*"]["path"]
    draw_path(u["path"], COLORS["UCS"], 4.5 if g["path"] != u["path"] else 7,
              f"{'UCS and A*' if same else 'UCS'}: {u['path']}  cost {u['reported_cost']:.2f}")

    for n, (x, y) in pos.items():
        edge = "black" if n in (start, goal) else "#888888"
        ax.scatter([x], [y], s=380, color="white", edgecolors=edge, linewidths=2.2, zorder=3)
        ax.annotate(n, (x, y), ha="center", va="center", fontsize=10, zorder=4)
        if n in labels:
            ax.annotate(labels[n], (x, y), xytext=(0, -24), textcoords="offset points",
                        ha="center", fontsize=10, color="#444444", zorder=4)
    if any(p[1] < 0 for p in pos.values()) is False:
        ax.invert_yaxis()  # map coordinates: y grows downward
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.02), fontsize=11)
    fig.tight_layout()
    fig.savefig(charts / "c5_campus_example.png")
    plt.close(fig)


def main_run():
    rows = load_rows()
    with (pkg / "heuristic_check.csv").open(encoding="utf-8") as f:
        heuristic_rows = list(csv.DictReader(f))
    meta = json.loads((pkg / "run_metadata.json").read_text(encoding="utf-8"))

    build_tables(rows, heuristic_rows, meta)
    chart_pops_by_case_type(rows)
    chart_pops_by_size(rows)
    chart_greedy_rate(rows)
    chart_greedy_hist(rows)
    chart_campus_example(rows)
    print(f"Wrote {pkg / 'summary_tables.csv'} and 5 charts in {charts}")


if __name__ == "__main__":
    main_run()