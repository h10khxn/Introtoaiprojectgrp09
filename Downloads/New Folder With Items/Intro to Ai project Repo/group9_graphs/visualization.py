import matplotlib
matplotlib.use("QtAgg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from pathlib import Path

from graph_generator import load_graph
from main import (
    build_normalized_graph,
    uniform_cost_search,
    greedy_best_first_search,
    a_star_search
)


def choose_option(prompt, options):
    while True:
        choice = input(prompt).strip()

        if choice in options:
            return choice

        print("Invalid choice. Please try again.")


def select_graph():
    print("\n==============================")
    print("INTELLIGENT ROUTE PLANNER")
    print("==============================")

    print("\nSelect Graph:")
    print("1 - Ontario Tech Campus")
    print("2 - Synthetic Graph")

    choice = choose_option(
        "Choose graph: ", ["1", "2"]
    )

    if choice == "1":
        filename = "graph_otu_campus_real.json"
        graph_name = "Ontario Tech Campus"

    else:
        print("\nAvailable graph sizes:")
        print("12, 15, 20, 30, 50")

        size = choose_option(
            "Enter graph size: ",
            ["12", "15", "20", "30", "50"]
        )

        print("\nAvailable densities:")
        print("1 - Sparse")
        print("2 - Medium")
        print("3 - Dense")

        density_choice = choose_option(
            "Choose density: ", ["1", "2", "3"]
        )

        densities = {
            "1": "sparse",
            "2": "medium",
            "3": "dense"
        }

        density = densities[density_choice]

        filename = f"graph_synthetic_{size}_{density}.json"
        graph_name = f"{size} Nodes - {density.capitalize()}"

    graph_path = Path(__file__).resolve().parent / "graphs" / filename

    graph = load_graph(str(graph_path))

    return graph, graph_name


def select_locations(node_ids, labels):
    locations = {}

    print("\nAvailable Locations:")

    for i, node in enumerate(sorted(node_ids, key=int), start=1):
        label = labels.get(str(node), f"Node {node}")

        locations[str(i)] = node

        print(f"{i} - {label}")

    start_choice = choose_option(
        "\nSelect start location: ", locations
    )

    goal_choice = choose_option(
        "Select destination: ", locations
    )

    while start_choice == goal_choice:
        print("Start and destination must be different.")

        goal_choice = choose_option(
            "Select destination: ", locations
        )

    return locations[start_choice], locations[goal_choice]


def draw_route(
    graph_name, positions, adj, labels,
    path, algorithm_name, cost, explored,
    exec_time, explored_sequence,
    start_node, goal_node
):

    fig, ax = plt.subplots(figsize=(10, 7))

    path_nodes = set(path)
    explored_nodes = set(explored_sequence)

    for node, neighbors in adj.items():
        x1, y1 = positions[node]

        for neighbor, weight in neighbors:
            x2, y2 = positions[neighbor]

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="lightgray",
                linewidth=1,
                alpha=0.6,
                zorder=1
            )

    for i in range(len(path) - 1):
        current = path[i]
        next_node = path[i + 1]

        x1, y1 = positions[current]
        x2, y2 = positions[next_node]

        ax.plot(
            [x1, x2],
            [y1, y2],
            color="red",
            linewidth=4,
            zorder=2
        )

    node_size = 300 if len(positions) <= 20 else 130
    font_size = 8 if len(positions) <= 20 else 7

    for node, (x, y) in positions.items():

        if node == start_node:
            color = "green"

        elif node == goal_node:
            color = "royalblue"

        elif node in path_nodes:
            color = "red"

        elif node in explored_nodes:
            color = "orange"

        else:
            color = "lightgray"

        ax.scatter(
            x, y,
            s=node_size,
            color=color,
            edgecolors="black",
            linewidths=0.5,
            zorder=3
        )

        label = labels.get(str(node), str(node))

        ax.annotate(
            label,
            (x, y),
            xytext=(0, -12),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=font_size
        )

    legend_items = [
        Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor="green",
            markeredgecolor="black",
            markersize=9, label="Start"
        ),
        Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor="royalblue",
            markeredgecolor="black",
            markersize=9, label="Destination"
        ),
        Line2D(
            [0], [0], color="red",
            linewidth=4, label="Selected Route"
        ),
        Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor="orange",
            markeredgecolor="black",
            markersize=9, label="Explored Node"
        ),
        Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor="lightgray",
            markeredgecolor="black",
            markersize=9, label="Unexplored Node"
        )
    ]

    fig.legend(
        handles=legend_items,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.025),
        ncol=3,
        fontsize=9
    )

    cost_unit = " m" if graph_name == "Ontario Tech Campus" else ""

    ax.set_title(
        f"{graph_name}\n"
        f"{algorithm_name}\n"
        f"Cost: {cost:.2f}{cost_unit} | "
        f"Nodes Explored: {explored} | "
        f"Time: {exec_time:.4f} ms",
        fontsize=13
    )

    ax.set_aspect("equal")
    ax.axis("off")
    ax.margins(0.12)

    plt.tight_layout(rect=[0, 0.12, 1, 1])
    plt.show()
    plt.close(fig)


def main():

    while True:

        graph, graph_name = select_graph()

        node_ids, positions, adj = build_normalized_graph(graph)

        labels = graph.get("labels", {})

        print("\nGraph loaded successfully!")
        print("Graph:", graph_name)
        print("Number of nodes:", len(node_ids))

        start_node, goal_node = select_locations(
            node_ids, labels
        )

        print("\nAlgorithms:")
        print("1 - Uniform Cost Search")
        print("2 - Greedy Best-First Search")
        print("3 - A* Search")

        algorithm_choice = choose_option(
            "Choose algorithm: ", ["1", "2", "3"]
        )

        if algorithm_choice == "1":

            algorithm_name = "Uniform Cost Search"

            path, cost, explored, exec_time, explored_sequence = (
                uniform_cost_search(
                    node_ids, adj, start_node, goal_node
                )
            )

        elif algorithm_choice == "2":

            algorithm_name = "Greedy Best-First Search"

            path, cost, explored, exec_time, explored_sequence = (
                greedy_best_first_search(
                    positions, adj, start_node, goal_node
                )
            )

        else:

            algorithm_name = "A* Search"

            path, cost, explored, exec_time, explored_sequence = (
                a_star_search(
                    node_ids, positions, adj,
                    start_node, goal_node
                )
            )

        print("\n==============================")
        print("ROUTE RESULTS")
        print("==============================")

        print("Graph:", graph_name)
        print("Algorithm:", algorithm_name)
        print("Path:", path)
        print("Cost:", round(cost, 2))
        print("Nodes explored:", explored)
        print("Execution time:", round(exec_time, 4), "ms")
        print("Exploration order:", explored_sequence)

        if path:

            route_names = [
                labels.get(str(node), f"Node {node}")
                for node in path
            ]

            print("Route:", " -> ".join(route_names))

            draw_route(
                graph_name,
                positions,
                adj,
                labels,
                path,
                algorithm_name,
                cost,
                explored,
                exec_time,
                explored_sequence,
                start_node,
                goal_node
            )

        else:
            print("No route found.")

        print("\nWould you like to run another search?")
        print("1 - Yes")
        print("2 - Exit")

        again = choose_option(
            "Choose option: ", ["1", "2"]
        )

        if again == "2":
            print("Exiting Route Planner.")
            break


if __name__ == "__main__":
    main()