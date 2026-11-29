# Introtoaiprojectgrp09

**Intelligent route planning with classical search algorithms**: an Intro to AI course project
(SOFE 3720, Group 9).

The project models a map as a weighted graph and finds a route between two locations with three
search algorithms: Uniform Cost Search, Greedy Best-First Search and A*. It includes a graph of the
Ontario Tech University (OTU) campus, 15 generated test graphs, an interactive route planner, and a
testing package that checks every route the algorithms return.

## Contents

1. [Project overview](#1-project-overview)
2. [How the system works](#2-how-the-system-works)
3. [Implemented algorithms](#3-implemented-algorithms)
4. [Project structure](#4-project-structure)
5. [Setup and usage](#5-setup-and-usage)
6. [Example output](#6-example-output)
7. [Testing and evaluation](#7-testing-and-evaluation)
8. [Key results](#8-key-results)
9. [Limitations and next steps](#9-limitations-and-next-steps)
10. [Reproducing the experiments](#10-reproducing-the-experiments)

---

## 1. Project overview

**The problem.** Given a map of locations connected by paths of known length, find a route from a
start location to a goal location. A good route should be cheap (short), and the search for it
should be efficient (it should not examine more of the map than necessary).

**The approach.** The map is stored as a graph, and route finding is treated as a *search problem*:
the program begins at the start location and explores outward until it reaches the goal. Different
search strategies decide differently which location to explore next. That choice determines both the
cost of the route found and the amount of work done.

**Educational purpose.** The project compares uninformed search, which uses no knowledge of where the
goal is, with informed search, which uses an estimate of the remaining distance. It shows in practice
the trade-offs taught in the course:

- whether an algorithm is guaranteed to find the cheapest route,
- how much of the graph it explores,
- how a heuristic (an estimate of the remaining distance) changes its behaviour.

The project has three parts:

| Part | What it provides |
|---|---|
| Environment | A real 12-building OTU campus graph and 15 synthetic test graphs (12 to 50 nodes) |
| Search algorithms | UCS, Greedy Best-First and A*, run from one command or the interactive route planner |
| Testing and evaluation | All-pairs experiments, independent validation of every path, and measured results |

## 2. How the system works

### Graph terms

| Term | Meaning in this project |
|---|---|
| **Node** | A location, such as a campus building. Each node has an ID (`"0"`, `"1"`, ...) and an *(x, y)* position. |
| **Edge** | A direct path between two nodes. All edges can be travelled in both directions. |
| **Weight** | The cost of travelling an edge. Here it is the straight-line length of the edge, rounded to two decimals. |
| **Start / goal state** | The node where the search begins and the node it must reach. |
| **Path cost, g(n)** | The total weight of the edges travelled from the start to node *n*. |
| **Heuristic, h(n)** | An estimate of the remaining cost from node *n* to the goal. |

The heuristic used by Greedy and A* is the **Euclidean (straight-line) distance** from a node to the
goal:

```
h(n) = sqrt((x_n - x_goal)^2 + (y_n - y_goal)^2)
```

No route can be shorter than a straight line, so this is a natural lower-bound estimate of the
remaining cost. (A rounding detail in the stored weights affects this guarantee slightly; see
[Section 9](#9-limitations-and-next-steps).)

### Program flow

```mermaid
flowchart LR
    A["Graph file<br/>graphs/*.json"] --> B["load_graph()<br/>build_normalized_graph()"]
    B --> C["Start and goal:<br/>given, or first non-adjacent pair"]
    C --> D["Run UCS, Greedy<br/>and A*"]
    D --> E["Print cost, nodes explored,<br/>time and path for each"]
```

Each graph file stores node positions and a weighted adjacency list (each node's neighbours and edge
weights). `main.py` loads the file, converts it to a common internal format, runs the three
algorithms on one start/goal pair, and prints a comparison.

### A small route example

The diagram shows part of the campus graph (7 of the 12 buildings and selected paths between them). Edge labels are the actual edge weights from
`graphs/graph_otu_campus_real.json`. Each node also shows *h*, its straight-line distance to the goal,
Campus Field House (node 11).

```mermaid
graph LR
    N0["0 U5 Building<br/>h = 929.14"]
    N2["2 Shawenjigewinng Hall<br/>h = 709.37"]
    N3["3 Library<br/>h = 673.29"]
    N4["4 Energy Research Ctr<br/>h = 446.88"]
    N5["5 Business & IT<br/>h = 230.22"]
    N8["8 Science Building<br/>h = 399.16"]
    N11["11 Campus Field House<br/>goal, h = 0"]
    N0 ---|284.30| N3
    N0 ---|310.64| N2
    N2 ---|277.31| N4
    N3 ---|270.05| N4
    N3 ---|430.46| N8
    N4 ---|232.59| N5
    N5 ---|230.22| N11
    N8 ---|399.16| N11
    linkStyle 0,3,5,6 stroke:#2a78d6,stroke-width:4px
    linkStyle 4,7 stroke:#eb6834,stroke-width:4px
```

*Blue: the cheapest route, 0 → 3 → 4 → 5 → 11, total cost 1017.16. Orange: the route Greedy
chooses after the Library, 0 → 3 → 8 → 11, total cost 1113.92. The edge 0 → 3 is on both routes.
The layout is schematic; [Figure 1](#6-example-output) shows the real positions.*

At the Library, the search has two main options:

| Next node | Path cost so far, g | Straight-line estimate, h | g + h |
|---|---|---|---|
| 8 Science Building | 284.30 + 430.46 = 714.76 | 399.16 | 1113.92 |
| 4 Energy Research Ctr | 284.30 + 270.05 = 554.35 | 446.88 | 1001.23 |

- **Greedy** looks only at *h*. The Science Building looks closer to the goal (399.16 < 446.88), so
  Greedy goes there, even though the route through it is more expensive.
- **A\*** looks at *g + h*. The Energy Research Centre has the lower total (1001.23 < 1113.92), so
  A* continues that way and finds the cheaper route.

## 3. Implemented algorithms

All three algorithms are in [`main.py`](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/main.py).
UCS, Greedy and A* keep a **priority queue**: a list of discovered nodes ordered by a score. At each
step they remove the node with the lowest score. Removing an item from the queue is called a **queue
pop**. Looking up a node's neighbours and adding them to the queue is called **expanding** the node.

| Algorithm | Picks the next node with the lowest... | Uses the heuristic? | Theoretical guarantee | What our implementation and tests showed |
|---|---|---|---|---|
| **Uniform Cost Search (UCS)** | path cost so far, *g(n)* | No | Finds a cheapest route when all weights are non-negative | Cheapest route in all 12,258 test cases; explores the most nodes |
| **Greedy Best-First** | straight-line estimate, *h(n)* | Yes | Finds a route in a finite connected graph, but not necessarily the cheapest | More expensive route in 47.0% of synthetic and 27.8% of campus non-direct cases; explores the fewest nodes |
| **A\*** | *f(n) = g(n) + h(n)* | Yes | Finds a cheapest route if *h* never overestimates the true remaining cost (*admissible*) | Cheapest route in all 12,258 cases, exploring far fewer nodes than UCS. *h* can overestimate by up to 0.0079 here, so this result is specific to these files (see [Section 9](#9-limitations-and-next-steps)) |

Implementation notes:

- **Nodes explored.** The "Explored" number printed by `main.py` counts each node once, the first time
  it is removed from the queue, including the goal.
- **UCS** skips outdated queue entries (entries for a node that was later reached more cheaply).
- **A\*** has no skip check. It can expand the same node again, and it re-opens nodes when it finds a
  cheaper route. These repeat expansions are not included in the nodes-explored count.
- **Greedy** marks nodes as visited when they are added to the queue, so it never re-expands a node.

## 4. Project structure

Project files are inside `Downloads/New Folder With Items/Intro to Ai project Repo/`. That folder name
comes from how the project was uploaded.

```
Introtoaiprojectgrp09/
├── README.md                      Project documentation (this file)
└── Downloads/New Folder With Items/Intro to Ai project Repo/
    ├── graph_generator.py         Copy of group9_graphs/graph_generator.py
    └── group9_graphs/             Working folder: run all commands from here
        ├── main.py                Graph loading and the three search algorithms
        ├── visualization.py       Interactive route planner and graph visualization
        ├── graph_generator.py     Campus graph definition and synthetic graph generator
        ├── run_experiments_v2.py  All-pairs testing and evaluation script
        ├── analyze_results.py     Builds the result tables and charts
        ├── graphs/                16 graph files (JSON)
        │   ├── graph_otu_campus_real.json  OTU campus, 12 buildings, 21 paths
        │   └── graph_synthetic_{12,15,20,30,50}_{sparse,medium,dense}.json
        ├── graph_images/
        │   └── all_graphs.png     Drawing of the graphs (from the first version)
        └── testing_package/       Experiment results and detailed testing documentation
            ├── README.md          Full testing method, tables and findings
            ├── detailed_results.csv, summary_tables.csv,
            │   heuristic_check.csv, run_metadata.json
            └── charts/            Result charts (PNG)
```

**Graph files.** The synthetic graphs come from five node layouts (12, 15, 20, 30 and 50 nodes), each
with three edge densities (sparse, medium, dense). The densities of a layout share the same node
positions, and each denser graph keeps all the edges of the sparser one. The campus graph also stores
building names. [`all_graphs.png`](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/graph_images/all_graphs.png)
still shows the 13 graphs of the first version; it has not been regenerated for the updated set.

## 5. Setup and usage

### Requirements

- Python 3. The project was tested with Python 3.12.10 on Windows 11.
- `main.py` and `run_experiments_v2.py` use only the Python standard library, so no packages need to
  be installed. `analyze_results.py` needs `matplotlib`.
- `graph_generator.py`, when run directly, needs `matplotlib`. You do not need to run it: the graph
  files are already in `graphs/`, and running it rewrites the files in `graphs/` and `graph_images/`.

- visualization.py requires matplotlib and PyQt6 for interactive graph visualization. Install these dependencies using: python3 -m pip install matplotlib PyQt6

### Run the program

All commands must be run from the `group9_graphs` folder, because `main.py` looks for graphs in a
`graphs/` folder relative to where it is run.

```bash
git clone https://github.com/h10khxn/Introtoaiprojectgrp09.git
cd "Introtoaiprojectgrp09/Downloads/New Folder With Items/Intro to Ai project Repo/group9_graphs"
python main.py graph_otu_campus_real.json
```

On macOS or Linux, use `python3` if `python` is not available.

### Choose a graph

Pass a graph file name as the first argument. The `graphs/` prefix is optional.

```bash
python main.py graph_otu_campus_real.json        # OTU campus graph
python main.py graph_synthetic_12_sparse.json    # a synthetic graph
python main.py graphs/graph_synthetic_50_dense.json  # the prefix also works
python main.py                                   # no argument: uses graph_synthetic_20_sparse.json
```

Available graphs: `graph_otu_campus_real.json`, and `graph_synthetic_N_D.json` where N is 12, 15, 20,
30 or 50 and D is `sparse`, `medium` or `dense`. If the file is not found, the program prints
`Error: Could not find graph file at 'graphs/<name>'.`

### How the start and goal are chosen

You can pass the start and goal node IDs after the graph name:

```bash
python main.py graph_otu_campus_real.json 0 11
```

If you leave them out, `main.py` sorts the node IDs numerically and picks the first pair that is
**not** joined by a direct edge: it starts from the lowest ID and tries goals from the highest ID
down. For the campus graph this gives start `0` and goal `11`.

The main.py program displays its results in the terminal, while visualization.py provides an interactive route visualization. To compare the algorithms on
every start/goal pair, use the testing script described in [Section 10](#10-reproducing-the-experiments).

### Interactive route planner

To run the interactive route planner, open the terminal
in the `group9_graphs` folder and run:

```bash
python3 visualization.py
```

The interactive route planner allows users to:

- Select the Ontario Tech campus graph or a synthetic graph.
- Choose between 12, 15, 20, 30 and 50-node synthetic graphs.
- Select sparse, medium or dense graph connectivity.
- Choose a starting location and destination.
- Select UCS, Greedy Best-First Search or A* Search.
- View the selected route, path cost, nodes explored and execution time.
- Run multiple searches without restarting the program.

The graph uses the following colour scheme:

| Colour | Meaning |
|---|---|
| Green | Starting location |
| Blue | Destination |
| Red | Selected route |
| Orange | Explored nodes outside the selected route |
| Grey | Unexplored nodes |

The visualization uses Matplotlib with the QtAgg backend.
It was tested on macOS, including consecutive searches
without restarting the program.



## 6. Example output

Running `python main.py graph_otu_campus_real.json` searches from **U5 Building (0)** to **Campus
Field House (11)**:

```
Starting Node: '0' | Goal Node: '11'

Algorithm                | Cost       | Explored   | Time (ms)  | Found?
------------------------------------------------------------------------
Uniform Cost Search      | 1017.16    | 11         | 0.030      | True
Greedy Best-First Search | 1113.92    | 4          | 0.037      | True
A* Search                | 1017.16    | 5          | 0.017      | True
------------------------------------------------------------------------

 Final Paths
 ~ Uniform Cost Search     : 0 --> 3 --> 4 --> 5 --> 11
 ~ Greedy Best-First Search: 0 --> 3 --> 8 --> 11
 ~ A* Search               : 0 --> 3 --> 4 --> 5 --> 11

 Order of visited nodes
 ~ Uniform Cost Search     : 0, 3, 1, 2, 10, 4, 6, 8, 5, 7, 11
 ~ Greedy Best-First Search: 0, 3, 8, 11
 ~ A* Search               : 0, 3, 4, 5, 11

 The best algorithm for this dataset is A* Search
 Optimal Cost: 1017.16 | Nodes Explored: 5
```

The graph header and separator lines are omitted. **Time (ms)** comes from one run and changes every time.

What the output means:

- **UCS and A\*** both find the cheapest route, U5 → Library → Energy Research Centre → Business & IT →
  Field House, with cost 1017.16. A* explores 5 nodes and UCS explores 11, because A* is guided toward
  the goal.
- **Greedy** goes U5 → Library → Science Building → Field House after exploring only 4 nodes. That
  route costs 1113.92, which is 96.76 (9.5%) more than the cheapest route.
- **"Best algorithm"** is chosen by lowest cost, then fewest nodes explored. It describes this one
  start/goal pair only; it is not a general ranking.

![Campus graph with the Greedy route and the UCS/A* route](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/testing_package/charts/c5_campus_example.png)

*Figure 1. The campus graph at its real coordinates, showing Greedy's route (orange) and the
UCS/A\* route (blue). The extra cost of Greedy's route in this example equals the median of the 25
campus cases where Greedy missed the cheapest route.*

## 7. Testing and evaluation

`main.py` tests one start/goal pair per run, which is not enough to compare the algorithms fairly. To
evaluate them properly, we built
[`run_experiments_v2.py`](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/run_experiments_v2.py)
and [`analyze_results.py`](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/analyze_results.py).
They call the existing functions in `main.py` without changing them. The evaluation was re-run in
November 2026 on the updated set of 16 graphs.

| Part of the evaluation | What was done |
|---|---|
| **Coverage** | Every ordered start/goal pair (start ≠ goal) on all 16 graphs: 12,126 synthetic cases and 132 campus cases, a total of 12,258 cases and 36,774 algorithm runs (UCS, Greedy and A*). |
| **Independent validation** | True shortest-path costs were computed with the Floyd–Warshall algorithm using exact fractions, which shares no code with the algorithms being tested. Every returned path was checked: correct start and goal, only real edges, no repeated node, correct reported cost, and whether the cost is the true minimum. |
| **Direct vs non-direct cases** | A case is *direct* if an edge joins the start and goal. These cases are easy (2,672 synthetic cases, 22.0%), so results are reported separately for direct and *non-direct* cases. |
| **Nodes explored vs actual work** | Besides the "nodes explored" count from `main.py`, we counted every node expansion, without modifying the algorithms, by passing in an adjacency dictionary that records each neighbour lookup. This revealed repeated expansions in A*. |
| **Timing** | Each graph has warm-up runs first. Each algorithm is then timed in 7 repeats of 50 calls per case, in an order shuffled with a fixed seed (2026), with Python's garbage collector off. The median and interquartile range are recorded. |

The detailed method, all nine result tables and a description of every CSV column are in the
**[testing documentation](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/testing_package/README.md)**.

## 8. Key results

**Validation.** All 36,774 runs found a valid path, and every reported cost was correct. UCS and A*
returned the cheapest route in all 12,258 cases.

### Synthetic graphs (5 layouts × 3 densities)

Non-direct cases only (9,454 cases per algorithm):

| Algorithm | Cheapest route found | Mean nodes explored | Mean distinct nodes expanded |
|---|---|---|---|
| UCS | 100% | 25.06 | 24.06 |
| Greedy | 53.0% | 5.33 | 4.33 |
| A* | 100% | 7.19 | 6.19 |

In direct cases, Greedy and A* explored 2.00 nodes on average and UCS explored 6.21. Greedy missed the
cheapest route in 4 direct cases, by 0.01, because of weight rounding (see
[Section 9](#9-limitations-and-next-steps)).

![Mean nodes explored by case type](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/testing_package/charts/c1_queue_pops_by_case_type.png)

*Figure 2. Mean nodes explored on the synthetic graphs.*

### Campus graph

Non-direct cases only (90 cases per algorithm):

| Algorithm | Cheapest route found | Mean nodes explored | Mean distinct nodes expanded |
|---|---|---|---|
| UCS | 100% | 8.60 | 7.60 |
| Greedy | 72.2% | 3.49 | 2.49 |
| A* | 100% | 3.62 | 2.62 |

### How much Greedy loses

| Dataset (non-direct) | Cases where Greedy cost more | Median extra cost | Largest extra cost |
|---|---|---|---|
| Synthetic | 4,446 of 9,454 (47.0%) | 5.05% | 276.2% |
| Campus | 25 of 90 (27.8%) | 9.51% | 47.9% |

![Greedy higher-cost rate by density](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/testing_package/charts/c3_greedy_higher_cost_rate.png)

*Figure 3. Share of non-direct cases where Greedy returned a more expensive route.*

### What the results mean

- **A\* gave the best balance on these graphs.** It matched UCS's route cost in every case and explored
  71% fewer nodes than UCS on synthetic non-direct cases.
- **The gap grows with graph size.** From 12 to 50 nodes, UCS's mean nodes explored grew from 9.0 to
  29.7, while A*'s grew only from 4.8 to 8.3 (see the
  [testing documentation](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/testing_package/README.md#33-by-density-and-by-layout-size)).
- **Greedy is fast but unreliable.** It explored the fewest nodes but returned a more expensive route
  in almost half of the synthetic non-direct cases. Most misses cost a few percent more, but on sparse
  graphs it sometimes took long detours, up to 276% more than the cheapest route.
- **Run times agree with these patterns but are only indicative.** On synthetic non-direct cases the
  median time per call was UCS 19.0 µs, A* 10.8 µs and Greedy 7.1 µs, measured on one machine.

## 9. Limitations and next steps

### Limitations of the current results

- **Small dataset.** The graphs have 12 to 50 nodes.
- **Shared layouts.** The 15 synthetic graphs are only five node layouts, so they are not 15
  independent samples.
- **Very accurate heuristic.** Edge weights are almost exactly straight-line distances, so the
  heuristic is unusually accurate. Graphs with detours or varying speeds would make Greedy and A*
  look less favourable.
- **Heuristic rounding.** Edge weights are rounded to two decimals, but the heuristic is not. On 756 of
  1,357 edges, the stored weight is slightly shorter than the straight-line distance. Along a path
  these errors add up, and the heuristic overestimated the true remaining cost by up to 0.0079 on the
  50-node graphs. Strictly speaking, it is therefore neither admissible nor consistent on these files.

  A* still returned the cheapest route in every case because:
  - the error is below 0.01,
  - every path cost is a multiple of 0.01,
  - A* in `main.py` re-opens nodes when it finds a cheaper route.

  This explains the result on these files; it does not prove that A* is always optimal here. The same
  rounding makes one direct edge (229.97) slightly more expensive than a two-edge route (229.96) in
  the 50-node medium and dense graphs.
- **Repeated work in A\*.** A* expanded nodes a second time in 1,340 cases, mostly on the 50-node
  graphs, because it does not skip outdated queue entries. Results stayed correct, but the
  nodes-explored count does not show this extra work.
- **Timing.** Each call takes a few microseconds, and times come from one machine and one Python
  version, so they do not support general speed claims.

### Planned improvements

The following are future work and have not been done yet:

- Test more node layouts (more random seeds) and larger graphs.
- Add graphs where edge weights exceed straight-line distance, so the heuristic is less accurate.
- Discuss as a team whether to round edge weights up (or keep them unrounded) and add an
  outdated-entry check to A*, then re-run the same experiments.
- Regenerate `all_graphs.png` for the updated graph set.
- Repeat the timing on a second machine.

## 10. Reproducing the experiments

From the `group9_graphs` folder:

```bash
python run_experiments_v2.py
python analyze_results.py
```

`run_experiments_v2.py` uses only the standard library and takes about 15 minutes. It reruns all
12,258 cases and writes to `testing_package/`:

| Output | Contents |
|---|---|
| `detailed_results.csv` | One row per algorithm run (36,774 rows): path, costs, validation results, nodes explored, expansions and timing |
| `heuristic_check.csv` | How far the heuristic overestimates on each graph |
| `run_metadata.json` | Seed, timing settings, date, Python version and platform |

`analyze_results.py` (needs `matplotlib`) then rebuilds `summary_tables.csv` and the charts in
`testing_package/charts/` from those files.

Paths, costs, nodes explored and validation results are deterministic and match the committed files.
Timing columns and run metadata vary by machine; see the
[testing documentation](Downloads/New%20Folder%20With%20Items/Intro%20to%20Ai%20project%20Repo/group9_graphs/testing_package/README.md#reproducing-the-results)
for details.

The single-pair program (`python main.py <graph> [start] [goal]`) can still be run as shown in
[Section 5](#5-setup-and-usage).