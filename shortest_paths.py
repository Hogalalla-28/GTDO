import heapq
from dataclasses import dataclass
import matplotlib.pyplot as plt
from data import CHARGING_POINTS, LOCATIONS


@dataclass
class DijkstraResult:
    distances: dict[str, float]
    previous: dict[str, str]
    source: str

    def path(self, target: str) -> list[str] | None:
        if self.distances.get(target, float("inf")) == float("inf"):
            return None
        route = []
        current = target
        while current != self.source:
            route.append(current)
            current = self.previous[current]
        route.append(self.source)
        route.reverse()
        return route


def create_graph(locations: dict[str, str], distances: dict[str, dict[str, int]]) -> dict[str, dict[str, int]]:
    graph = {node: {} for node in locations}
    for source, neighbors in distances.items():
        for destination, distance in neighbors.items():
            graph[source][destination] = distance
            graph[destination][source] = distance
    return graph


def dijkstra(graph: dict[str, dict[str, int]], source: str, destination: str | None = None) -> DijkstraResult:
    priority_queue = [(0, source)]
    shortest_distance = {node: float("inf") for node in graph}
    shortest_distance[source] = 0
    previous: dict[str, str] = {}

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if current_distance > shortest_distance[current_node]:
            continue

        if destination is not None and current_node == destination:
            break

        for neighbour, weight in graph[current_node].items():
            new_distance = current_distance + weight
            if new_distance < shortest_distance[neighbour]:
                shortest_distance[neighbour] = new_distance
                previous[neighbour] = current_node
                heapq.heappush(priority_queue, (new_distance, neighbour))

    return DijkstraResult(distances=shortest_distance, previous=previous, source=source)


def draw_graph(
    graph: dict[str, dict[str, int]],
    route: list[str],
    source: str,
    target: str,
    filename: str = "ev_route_graph.png",
) -> None:
    # Circular/octagonal coordinates matching the K8 network layout
    positions = {
        "A": (0.8, 2.6),
        "E": (2.2, 3.0),
        "F": (3.6, 2.6),
        "G": (4.0, 1.5),
        "H": (3.6, 0.4),
        "D": (2.2, 0.0),
        "C": (0.8, 0.4),
        "B": (0.4, 1.5),
    }

    # Collect unique undirected edges from the constructed graph
    edges = []
    seen = set()
    for u in graph:
        for v, weight in graph[u].items():
            edge_key = frozenset((u, v))
            if edge_key not in seen:
                seen.add(edge_key)
                edges.append((u, v, weight))

    # Edges belonging to the optimal shortest route
    route_edges = {frozenset((route[i], route[i + 1])) for i in range(len(route) - 1)}

    fig, axes = plt.subplots(1, 2, figsize=(15, 6.5))

    for ax, highlight_route in [(axes[0], False), (axes[1], True)]:
        ax.set_title(
            f"Shortest Path: {source} -> {target} ({LOCATIONS[source]} to {LOCATIONS[target]})"
            if highlight_route
            else "Original EV Road Network (Complete Graph K8)",
            fontsize=12,
            fontweight="bold",
            pad=12,
        )

        for u, v, weight in edges:
            x1, y1 = positions[u]
            x2, y2 = positions[v]
            is_selected = frozenset((u, v)) in route_edges

            if highlight_route and is_selected:
                color, width, style, alpha, z = "#0d9488", 3.5, "-", 1.0, 3
            elif highlight_route:
                color, width, style, alpha, z = "#cbd5e1", 1.0, "--", 0.55, 1
            else:
                color, width, style, alpha, z = "#64748b", 1.3, "-", 0.75, 1

            ax.plot([x1, x2], [y1, y2], color=color, linewidth=width, linestyle=style, alpha=alpha, zorder=z)

            # Show weight labels on all edges in left plot, and only selected edges in right plot
            if not highlight_route or is_selected:
                mid_x = (x1 + x2) / 2
                mid_y = (y1 + y2) / 2
                ax.text(
                    mid_x,
                    mid_y,
                    f"{weight}m",
                    fontsize=7.5 if not highlight_route else 9,
                    fontweight="bold" if is_selected and highlight_route else "normal",
                    color="#0f172a",
                    ha="center",
                    va="center",
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2),
                    zorder=4,
                )

        for node, (x, y) in positions.items():
            has_charger = CHARGING_POINTS[node]
            node_color = "#bbf7d0" if has_charger else "#e2e8f0"
            edge_color = "#15803d" if has_charger else "#475569"
            if highlight_route and node in route:
                edge_color = "#0f766e"

            ax.scatter(x, y, s=1150, color=node_color, edgecolors=edge_color, linewidths=2.2, zorder=5)
            ax.text(x, y + 0.05, node, ha="center", va="center", fontsize=11, fontweight="bold", color="#0f172a", zorder=6)
            ax.text(
                x,
                y - 0.12,
                "EV" if has_charger else "No EV",
                ha="center",
                va="center",
                fontsize=7,
                fontweight="bold",
                color="#166534" if has_charger else "#475569",
                zorder=6,
            )
            # Outer zone label
            offset_y = 0.28 if y >= 2.5 else (-0.28 if y <= 0.5 else 0.0)
            offset_x = -0.35 if x <= 0.5 else (0.35 if x >= 3.9 else 0.0)
            ax.text(
                x + offset_x,
                y + offset_y,
                LOCATIONS[node],
                ha="center",
                va="center",
                fontsize=8.5,
                fontweight="bold",
                color="#1e293b",
                zorder=6,
            )

        ax.set_xlim(-0.3, 4.7)
        ax.set_ylim(-0.5, 3.5)
        ax.axis("off")

    fig.suptitle("EV Charging Route Finder — Graph & Shortest-Path Visualization", fontsize=14, fontweight="bold")
    fig.text(
        0.5,
        0.02,
        "Green nodes = Active EV Charging Stations (A, C, D, E, G)  |  Teal solid edges = Dijkstra Optimal Shortest Path",
        ha="center",
        fontsize=9.5,
    )
    plt.tight_layout(rect=[0, 0.05, 1, 0.93])
    plt.savefig(filename, dpi=200, bbox_inches="tight")
    print(f"\nGraph saved as {filename}")
    plt.show()