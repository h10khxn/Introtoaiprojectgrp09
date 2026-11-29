# Search Algorithm Testing and Evaluation

← [Back to the project README](../../../../../README.md)

This is the detailed testing documentation for the project. The
[project README](../../../../../README.md) explains the problem, the algorithms, how to run the program,
and the main results. This document adds the full method, all nine result tables, the analysis by
density and graph size, and a description of every column in the result files.

The evaluation covers the three search algorithms in [`main.py`](../main.py): Uniform Cost Search
(UCS), Greedy Best-First Search (Greedy) and A*. The algorithm code and graph files were not changed
for this evaluation.

> **Version 2 (November 2026).** This evaluation was re-run on the updated graph set (16 graphs, up to
> 50 nodes) and the updated `main.py`. The first version (October 2026) used 13 graphs of up to 25
> nodes. Its numbers are not directly comparable, because both the graphs and the "nodes explored"
> counter in `main.py` have changed (see [Section 2](#2-how-results-were-checked-and-measured)).

## Summary

We ran every possible start/goal pair on all 16 project graphs: **12,258 cases** and 36,774 algorithm
runs. Every returned path was checked against a separate, exact shortest-path calculation.

- All 36,774 runs found a path. Every path was valid and every reported cost was correct.
- UCS and A* returned a shortest-cost path in all 12,258 cases.
- Greedy returned a higher-cost path in **4,446 of 9,454** synthetic non-direct cases (47.0%) and in
  25 of 90 campus non-direct cases (27.8%). Its worst route cost 276% more than the shortest one.
- On synthetic non-direct cases, mean nodes explored were UCS 25.06, A* 7.19 and Greedy 5.33. A*
  explored 71% fewer nodes than UCS, and the gap widens as graphs get larger.
- Two new issues showed up in the larger graphs: A* expanded some nodes twice in 1,340 cases, and
  weight rounding made Greedy miss the shortest path in 4 cases where start and goal were directly
  connected. Neither changed the correctness of UCS or A*.
- Run times are indicative only. They come from one machine, and each run takes a few microseconds.

## Contents

| File | Description |
|---|---|
| [`../run_experiments_v2.py`](../run_experiments_v2.py) | Experiment script: runs all cases, validates results, measures time |
| [`../analyze_results.py`](../analyze_results.py) | Builds `summary_tables.csv` and the charts from the results |
| [`detailed_results.csv`](detailed_results.csv) | One row per algorithm run (36,774 rows) |
| [`summary_tables.csv`](summary_tables.csv) | Comparison tables T1-T9 shown below |
| [`heuristic_check.csv`](heuristic_check.csv) | Heuristic overestimate measured on each graph |
| [`run_metadata.json`](run_metadata.json) | Seed, timing settings, Python version and platform |
| [`charts/`](charts/) | Figures used in this README |

## 1. What was tested

**Algorithms.** The existing functions in `main.py`: `uniform_cost_search`, `greedy_best_first_search`
and `a_star_search`. Greedy and A* use straight-line (Euclidean) distance to the goal as the heuristic.

**Synthetic dataset.** There are five node layouts (12, 15, 20, 30 and 50 nodes), each with three
densities (sparse, medium, dense), giving 15 graph files. The three densities of a layout use the same
node positions, and each denser graph keeps all the edges of the sparser one and adds more. So these
are not 15 independent graphs. Edge weights are straight-line lengths rounded to two decimals.

**Campus graph.** The OTU campus graph (12 buildings, 21 paths) is reported separately (132 cases).

**Cases.** Every ordered start/goal pair where start and goal are different. A case is labelled
*direct* if there is an edge straight from start to goal, and *non-direct* otherwise. Direct cases are
easy: 2,672 of the 12,126 synthetic cases (22.0%) are direct. The two groups are reported separately so
that easy cases do not hide differences between the algorithms.

**Table 1. Dataset overview (ordered start/goal pairs, start != goal)**

| Graph | Dataset | Nodes | Density | Edges | Cases | Direct-edge | Non-direct |
|---|---|---|---|---|---|---|---|
| graph_synthetic_12_sparse | synthetic | 12 | sparse | 16 | 132 | 32 | 100 |
| graph_synthetic_12_medium | synthetic | 12 | medium | 29 | 132 | 58 | 74 |
| graph_synthetic_12_dense | synthetic | 12 | dense | 49 | 132 | 98 | 34 |
| graph_synthetic_15_sparse | synthetic | 15 | sparse | 21 | 210 | 42 | 168 |
| graph_synthetic_15_medium | synthetic | 15 | medium | 38 | 210 | 76 | 134 |
| graph_synthetic_15_dense | synthetic | 15 | dense | 67 | 210 | 134 | 76 |
| graph_synthetic_20_sparse | synthetic | 20 | sparse | 35 | 380 | 70 | 310 |
| graph_synthetic_20_medium | synthetic | 20 | medium | 61 | 380 | 122 | 258 |
| graph_synthetic_20_dense | synthetic | 20 | dense | 99 | 380 | 198 | 182 |
| graph_synthetic_30_sparse | synthetic | 30 | sparse | 52 | 870 | 104 | 766 |
| graph_synthetic_30_medium | synthetic | 30 | medium | 102 | 870 | 204 | 666 |
| graph_synthetic_30_dense | synthetic | 30 | dense | 177 | 870 | 354 | 516 |
| graph_synthetic_50_sparse | synthetic | 50 | sparse | 99 | 2450 | 198 | 2252 |
| graph_synthetic_50_medium | synthetic | 50 | medium | 177 | 2450 | 354 | 2096 |
| graph_synthetic_50_dense | synthetic | 50 | dense | 314 | 2450 | 628 | 1822 |
| graph_otu_campus_real | campus | 12 | real | 21 | 132 | 42 | 90 |
| All synthetic | synthetic |  |  | 1336 | 12126 | 2672 | 9454 |

*The 15 synthetic graphs are 5 node layouts (12, 15, 20, 30, 50 nodes) x 3 densities.*

## 2. How results were checked and measured

**Independent check.** For each graph, all true shortest-path costs were computed with the
Floyd-Warshall algorithm, using exact fractions so there is no rounding error. This check does not
share any code with the algorithms being tested. For every run, the script checks that:

- the path starts and ends at the right nodes,
- it uses only real edges and does not repeat a node,
- the reported cost equals the sum of its edge weights.

It also records whether that cost equals the true shortest cost.

**Nodes explored.** This is the counter `main.py` returns for each search. In the updated `main.py`
it counts each node once when it is first removed from the queue, including the goal. (In the first
version it counted every queue removal, including outdated duplicates, so the old numbers were
higher.) In `detailed_results.csv` this value is still stored in the `queue_pops` column, so the
column names match version 1. Actual node expansions were also counted without changing the algorithm
code: the script passes in an adjacency dictionary that records each neighbour lookup.

**Timing.** Timing is measured separately from the correctness run, as follows:

- **Warm-up:** before timing each graph, the first 20 cases are run untimed.
- **Repeats:** each algorithm is timed 7 times per case, and each timing covers 50 calls in a row,
  because a single call takes only a few microseconds.
- **Fair order:** the order of the three algorithms is shuffled for every repeat using a fixed random
  seed (2026), so no algorithm always goes first.
- **Garbage collector:** Python's garbage collector is turned off during timing.

The tables report the median of the 7 repeats, with the interquartile range (IQR) as the spread.

**Table 2. Validation against an independent exact shortest-path calculation (Floyd-Warshall)**

| Dataset | Algorithm | Cases | Path found | Path valid | Reported cost correct | Cost = true shortest |
|---|---|---|---|---|---|---|
| synthetic | UCS | 12126 | 12126 | 12126 | 12126 | 12126 |
| synthetic | Greedy | 12126 | 12126 | 12126 | 12126 | 7676 |
| synthetic | A\* | 12126 | 12126 | 12126 | 12126 | 12126 |
| campus | UCS | 132 | 132 | 132 | 132 | 132 |
| campus | Greedy | 132 | 132 | 132 | 132 | 107 |
| campus | A\* | 132 | 132 | 132 | 132 | 132 |

*Path valid = starts at start, ends at goal, uses only real edges, no repeated node. Costs compared exactly using fractions, not floating point.*

## 3. Results

### 3.1 Path quality and search effort

**Table 3. Main comparison by dataset and case type**

| Dataset | Case type | Algorithm | Cases | Shortest-cost paths | % shortest | Mean nodes explored | Median nodes explored | Mean distinct nodes expanded |
|---|---|---|---|---|---|---|---|---|
| synthetic | direct | UCS | 2672 | 2672 | 100.0 | 6.21 | 5.0 | 5.21 |
| synthetic | direct | Greedy | 2672 | 2668 | 99.9 | 2.00 | 2.0 | 1.00 |
| synthetic | direct | A\* | 2672 | 2672 | 100.0 | 2.00 | 2.0 | 1.00 |
| synthetic | non-direct | UCS | 9454 | 9454 | 100.0 | 25.06 | 23.0 | 24.06 |
| synthetic | non-direct | Greedy | 9454 | 5008 | 53.0 | 5.33 | 4.0 | 4.33 |
| synthetic | non-direct | A\* | 9454 | 9454 | 100.0 | 7.19 | 5.0 | 6.19 |
| campus | direct | UCS | 42 | 42 | 100.0 | 3.57 | 3.0 | 2.57 |
| campus | direct | Greedy | 42 | 42 | 100.0 | 2.00 | 2.0 | 1.00 |
| campus | direct | A\* | 42 | 42 | 100.0 | 2.00 | 2.0 | 1.00 |
| campus | non-direct | UCS | 90 | 90 | 100.0 | 8.60 | 9.0 | 7.60 |
| campus | non-direct | Greedy | 90 | 65 | 72.2 | 3.49 | 3.0 | 2.49 |
| campus | non-direct | A\* | 90 | 90 | 100.0 | 3.62 | 3.0 | 2.62 |

*Nodes explored = the counter returned by main.py (column queue_pops in detailed_results.csv). It counts each distinct node removed from the queue, goal included.*

![Mean nodes explored by case type](charts/c1_queue_pops_by_case_type.png)

*Figure 1. Mean nodes explored on the synthetic graphs. In direct-edge cases, Greedy and A* stop after
two nodes, while UCS keeps exploring until it removes the goal from the queue.*

![Mean nodes explored by layout size](charts/c2_queue_pops_by_size.png)

*Figure 2. Mean nodes explored in synthetic non-direct cases by layout size. UCS grows much faster
with graph size than Greedy and A*.*

UCS and A* always found the shortest path. A* explored far fewer nodes than UCS because the
straight-line heuristic guides it toward the goal. Greedy explored the fewest nodes, but it often
accepted a longer route. The campus graph shows the same pattern: mean nodes explored on non-direct
cases were UCS 8.60, A* 3.62 and Greedy 3.49.

### 3.2 Greedy path cost

**Table 4. How much more Greedy paid when it missed the shortest path**

| Dataset | Case type | Cases | Higher-cost cases | % higher-cost | Mean extra cost % | Median extra cost % | Max extra cost % |
|---|---|---|---|---|---|---|---|
| synthetic | direct | 2672 | 4 | 0.1 | 0.00 | 0.00 | 0.00 |
| synthetic | non-direct | 9454 | 4446 | 47.0 | 7.46 | 5.05 | 276.25 |
| campus | direct | 42 | 0 | 0.0 | - | - | - |
| campus | non-direct | 90 | 25 | 27.8 | 11.43 | 9.51 | 47.91 |

*Extra cost % = (Greedy cost - shortest cost) / shortest cost x 100, over higher-cost cases only.*

![Greedy higher-cost rate](charts/c3_greedy_higher_cost_rate.png)

*Figure 3. Share of non-direct cases where Greedy returned a path costing more than the shortest path.*

![Greedy extra cost distribution](charts/c4_greedy_extra_cost_hist.png)

*Figure 4. Extra cost Greedy paid in the 4,446 synthetic non-direct cases where it missed the shortest
path. Most misses cost a few percent extra; 16 cases above 60% are left off the chart so the rest
stays readable.*

**Worst case.** On `graph_synthetic_30_sparse`, from node 23 to node 28, Greedy took a 14-edge detour
(23 -> 27 -> 26 -> 3 -> 9 -> 0 -> 4 -> 10 -> 17 -> 5 -> 16 -> 24 -> 7 -> 19 -> 28, cost 2481.94)
instead of the 4-edge shortest route 23 -> 13 -> 7 -> 19 -> 28 (cost 659.66), which is 276% more. It
also explored 19 nodes, more than UCS (12) and A* (6). Greedy can get pulled toward nodes that look
close to the goal but lead into a dead end in a sparse graph, and it never reconsiders the distance
already travelled. All 16 misses above 60% were on the sparse 15-, 20- and 30-node graphs.

**Direct cases.** Greedy missed the shortest path in 4 direct cases (Table 4), all between nodes 20
and 44 of the 50-node medium and dense graphs. The direct edge is stored as 229.97, but the two-edge
route 20 -> 33 -> 44 is stored as 229.96, because node 33 lies almost exactly on the straight line and
each weight was rounded separately. Greedy took the direct edge; UCS and A* found the route that is
0.01 cheaper. This is a side effect of weight rounding, not a real detour.

### 3.3 By density and by layout size

**Table 5. Synthetic non-direct cases by density**

| Density | Cases | UCS mean explored | Greedy mean explored | A\* mean explored | Greedy higher-cost cases | Greedy % higher-cost |
|---|---|---|---|---|---|---|
| sparse | 3596 | 23.06 | 7.58 | 10.29 | 1022 | 28.4 |
| medium | 3228 | 24.89 | 4.32 | 6.04 | 1746 | 54.1 |
| dense | 2630 | 28.02 | 3.50 | 4.37 | 1678 | 63.8 |

**Table 6. Synthetic non-direct cases by layout nodes**

| Layout nodes | Cases | UCS mean explored | Greedy mean explored | A\* mean explored | Greedy higher-cost cases | Greedy % higher-cost |
|---|---|---|---|---|---|---|
| 12 | 208 | 9.00 | 4.47 | 4.84 | 79 | 38.0 |
| 15 | 378 | 10.78 | 3.84 | 4.38 | 121 | 32.0 |
| 20 | 750 | 13.75 | 3.88 | 4.59 | 287 | 38.3 |
| 30 | 1948 | 19.28 | 4.62 | 5.62 | 879 | 45.1 |
| 50 | 6170 | 29.68 | 5.85 | 8.26 | 3080 | 49.9 |

**Density.** In sparse graphs, Greedy and A* explored more nodes (Greedy 7.58 compared with 3.50 in
dense graphs), because sparse graphs offer fewer edges toward the goal. Greedy's rate of higher-cost
paths went the other way: 28.4% in sparse, 54.1% in medium and 63.8% in dense graphs. A likely reason
is that in a dense graph most nearby pairs are directly connected. The remaining non-direct pairs are
then the harder, longer ones with many possible routes. This explanation was not tested separately.

**Layout size.** From 12 to 50 nodes, UCS's mean nodes explored grew from 9.00 to 29.68 (3.3 times),
A*'s from 4.84 to 8.26 (1.7 times), and Greedy's from 4.47 to 5.85. Greedy's higher-cost rate rose
from 38.0% at 12 nodes to 49.9% at 50 nodes, though not steadily (32.0% at 15 nodes). These patterns
come from only five layouts, so they are observations about this dataset, not general rules.

### 3.4 Nodes explored vs. actual work

**Table 7. Nodes explored vs. actual expansions (non-direct cases)**

| Dataset | Algorithm | Mean nodes explored | Mean expansions | Mean distinct expanded | Mean repeat expansions | Cases with repeat expansions |
|---|---|---|---|---|---|---|
| synthetic | UCS | 25.062 | 24.062 | 24.062 | 0.000 | 0 |
| synthetic | Greedy | 5.329 | 4.329 | 4.329 | 0.000 | 0 |
| synthetic | A\* | 7.191 | 6.461 | 6.191 | 0.270 | 1340 |
| campus | UCS | 8.600 | 7.600 | 7.600 | 0.000 | 0 |
| campus | Greedy | 3.489 | 2.489 | 2.489 | 0.000 | 0 |
| campus | A\* | 3.622 | 2.622 | 2.622 | 0.000 | 0 |

*Nodes explored = the counter returned by main.py, which counts each node once (the goal included). Expansions = neighbour lookups. A\* has no check for outdated queue entries, so it can expand the same node again (repeat expansions).*

The "nodes explored" number is close to, but not the same as, the actual work done:

- **A\*** expanded the same node a second time in 1,340 synthetic non-direct cases (mean 0.27 extra
  expansions per case). Most of these were on the 50-node graphs (1,181 cases), and none on the
  campus graph. Because each node is counted only once, these repeat expansions do not show up in the
  nodes-explored number.
- **UCS** skips outdated queue entries, so it never expands a node twice.
- **Greedy** never has outdated entries, because it marks nodes as visited when they are added to the
  queue.

### 3.5 Run time (indicative only)

**Table 8. Measured run time per call on one machine (indicative only)**

| Dataset | Case type | Algorithm | Cases | Median time (us) | Median spread IQR (us) |
|---|---|---|---|---|---|
| synthetic | direct | UCS | 2672 | 6.67 | 0.054 |
| synthetic | direct | Greedy | 2672 | 3.81 | 0.034 |
| synthetic | direct | A\* | 2672 | 6.04 | 0.050 |
| synthetic | non-direct | UCS | 9454 | 19.01 | 0.107 |
| synthetic | non-direct | Greedy | 9454 | 7.12 | 0.062 |
| synthetic | non-direct | A\* | 9454 | 10.82 | 0.077 |
| campus | direct | UCS | 42 | 2.63 | 0.021 |
| campus | direct | Greedy | 42 | 2.09 | 0.017 |
| campus | direct | A\* | 42 | 2.78 | 0.024 |
| campus | non-direct | UCS | 90 | 5.19 | 0.041 |
| campus | non-direct | Greedy | 90 | 3.53 | 0.026 |
| campus | non-direct | A\* | 90 | 4.36 | 0.037 |

*Each case: 7 timed batches x 50 calls per algorithm, order shuffled (seed 2026), after warm-up runs, garbage collector off. Python 3.12.10 on Windows-11-10.0.26200-SP0.*

These times come from one Windows machine running Python, and every call takes only a few
microseconds. On synthetic non-direct cases the median time per call was UCS 19.01 µs, A* 10.82 µs
and Greedy 7.12 µs, which agrees with the nodes-explored results. They should not be used to claim
that one algorithm is faster in general. Re-running the script will give slightly different times.

## 4. Representative example (campus graph)

From **U5 Building** (node 0) to **Campus Field House** (node 11). This example is typical: Greedy's
extra cost here is 9.51%, which is the median of the 25 campus cases where Greedy missed the shortest
path.

![Campus example](charts/c5_campus_example.png)

*Figure 5. Campus graph with the two routes. Node positions are the map coordinates in
`graph_otu_campus_real.json`.*

| Algorithm | Path | Cost | Nodes explored | Shortest? |
|---|---|---|---|---|
| UCS | 0 -> 3 -> 4 -> 5 -> 11 | 1017.16 | 11 | yes |
| Greedy | 0 -> 3 -> 8 -> 11 | 1113.92 | 4 | no |
| A* | 0 -> 3 -> 4 -> 5 -> 11 | 1017.16 | 5 | yes |

Greedy always expands the queued node that is closest to the goal in a straight line, and it never
considers the distance already travelled. Both routes start U5 -> Library (284.30). From the Library,
Greedy heads for the Science Building because it is closer to the Field House in a straight line, but
that route costs 829.62 from the Library. UCS and A* go through the Energy Research Centre and
Business & IT, which costs 732.86 from the Library, 96.76 less. A* found this route after exploring 5
nodes, while UCS explored 11.

## 5. Issues found in the algorithm code (not changed)

`main.py` was left unchanged. These points are for discussion within the team:

- **Heuristic rounding.** Edge weights are rounded to two decimals, but the heuristic uses the exact
  straight-line length. On 756 of 1,357 edges, the rounded weight is slightly shorter than the
  straight line, so the heuristic can be too high by up to 0.005 on one edge (Table 9). On the 50-node
  graphs these errors add up along a path, and the heuristic overestimated the true remaining cost by
  up to 0.0079. Strictly speaking, the heuristic is therefore neither admissible nor consistent on
  these files.

  A* still returned shortest paths here, because the error stayed below 0.01, every path cost is a
  multiple of 0.01, and A* in `main.py` re-opens nodes when it finds a cheaper route. That is a
  property of these files, not a general guarantee. Rounding weights *up* in the generator, or keeping
  unrounded weights, would remove the issue. The same rounding causes Greedy's 4 direct-case misses
  (Section 3.2).
**Table 9. Euclidean heuristic vs. rounded edge weights**

| Graph | Edges | Edges with weight < straight line | Max overestimate on one edge | Max overestimate of true cost | All weights multiples of 0.01 |
|---|---|---|---|---|---|
| graph_synthetic_12_sparse | 16 | 11 | 0.004787 | 0.004787 | True |
| graph_synthetic_12_medium | 29 | 20 | 0.004999 | 0.004999 | True |
| graph_synthetic_12_dense | 49 | 32 | 0.004999 | 0.004999 | True |
| graph_synthetic_15_sparse | 21 | 15 | 0.004787 | 0.004787 | True |
| graph_synthetic_15_medium | 38 | 24 | 0.004999 | 0.004999 | True |
| graph_synthetic_15_dense | 67 | 38 | 0.004999 | 0.004999 | True |
| graph_synthetic_20_sparse | 35 | 21 | 0.004972 | 0.004972 | True |
| graph_synthetic_20_medium | 61 | 36 | 0.004972 | 0.004972 | True |
| graph_synthetic_20_dense | 99 | 58 | 0.004999 | 0.004999 | True |
| graph_synthetic_30_sparse | 52 | 30 | 0.004787 | 0.004787 | True |
| graph_synthetic_30_medium | 102 | 60 | 0.004972 | 0.004972 | True |
| graph_synthetic_30_dense | 177 | 104 | 0.004999 | 0.004999 | True |
| graph_synthetic_50_sparse | 99 | 53 | 0.004981 | 0.007867 | True |
| graph_synthetic_50_medium | 177 | 88 | 0.004981 | 0.007867 | True |
| graph_synthetic_50_dense | 314 | 158 | 0.004981 | 0.007867 | True |
| graph_otu_campus_real | 21 | 8 | 0.004865 | 0.004865 | True |

*Weights are straight-line lengths rounded to 2 decimals; the heuristic uses the unrounded length, so it can be up to 0.005 too high for one edge, and the error can add up along a path (last column).*

- **A\* does not skip outdated queue entries.** It has no "already found a cheaper route" check, so it
  expanded nodes a second time in 1,340 cases. Results were still correct, but the work was wasted.
  UCS already has this check (`if current_g > g_score[current]: continue`); adding the same check to
  A* would fix it.
- **The explored list is searched linearly.** UCS and A* check `if current not in explored_sequence`
  on a list, which gets slower as the list grows. Keeping a separate `set` for this check would be
  faster on large graphs. It makes no difference on graphs of this size.
- **A\* start priority.** The start node is added with priority 0 instead of its heuristic value.
  This does not change any results.

## 6. Limitations

- The graphs are still small (12 to 50 nodes), and there are only five synthetic node layouts, so
  there is little variety.
- Edge weights are almost exactly straight-line distances, which makes the Euclidean heuristic very
  accurate. A* and Greedy would likely do worse on graphs where roads bend or have different speeds.
- All graphs are undirected and connected, so finding a path in every case was expected.
- "Nodes explored" counts each node once, so it hides A*'s repeat expansions (Table 7). It also does
  not count other work, such as the square root A* and Greedy compute for each neighbour.
- Timing comes from one machine and one Python version, and each run is very short. It does not
  support general speed claims.
- A* returning the shortest path in every case here does not prove that A* is always optimal with
  this heuristic (see the rounding issue in Section 5).

## 7. Remaining work

- Generate more layouts (more random seeds) and larger graphs, and repeat the same tests.
- Add graphs where edge weights are larger than straight-line distance (detours), so that the
  heuristic is less accurate.
- Agree as a team on adding the outdated-entry check to A* and fixing the weight rounding, then re-run
  these scripts to confirm the results and see how the work counts change.
- Repeat the timing on a second machine to see whether the pattern holds.

## Reproducing the results

Requires Python 3. From the `group9_graphs` folder:

```bash
python run_experiments_v2.py
python analyze_results.py
```

`run_experiments_v2.py` uses only the standard library and takes about 15 minutes, mostly on the
50-node graphs. It reruns all 12,258 cases and rewrites `detailed_results.csv`, `heuristic_check.csv`
and `run_metadata.json` in `testing_package/`. `analyze_results.py` needs `matplotlib` and takes a few
seconds. It rebuilds `summary_tables.csv` and the five charts from those files.

Paths, costs, nodes explored and validation columns are deterministic and should match the committed
files exactly. Timing columns (`time_median_us`, `time_min_us`, `time_iqr_us`) and the date, Python
version and platform in `run_metadata.json` depend on the machine and will differ.

### Columns in `detailed_results.csv`

| Column | Meaning |
|---|---|
| `dataset`, `graph`, `layout_nodes`, `density` | Which graph the case comes from |
| `start`, `goal`, `start_label`, `goal_label` | The case (labels are building names on the campus graph) |
| `case_type` | `direct` if a start-goal edge exists, otherwise `non-direct` |
| `algorithm` | `UCS`, `Greedy` or `A*` |
| `found`, `path`, `path_edges` | Whether a path was returned, the path, and its number of edges |
| `reported_cost` | Cost returned by `main.py` (rounded to 2 decimals) |
| `exact_path_cost`, `optimal_cost` | Exact cost of the returned path and the true shortest cost (Floyd-Warshall) |
| `path_valid`, `reported_cost_correct`, `is_optimal` | Validation results |
| `cost_gap`, `cost_gap_pct` | Extra cost over the shortest path |
| `queue_pops` | The "nodes explored" count returned by `main.py` (each node counted once, goal included). The name is kept from version 1 |
| `expansions`, `distinct_nodes_expanded` | Neighbour lookups made, and how many different nodes they covered |
| `repeat_expansions` | Expansions of a node that had already been expanded (A* only) |
| `pops_not_expanded` | Version 1 column: skipped outdated queue entries. With the updated counter it no longer has that meaning and is not used in the tables |
| `time_median_us`, `time_min_us`, `time_iqr_us` | Time per call in microseconds: median, minimum and IQR of 7 repeats |