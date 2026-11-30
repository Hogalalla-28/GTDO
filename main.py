import argparse
from data import CHARGING_POINTS, DISTANCES, LOCATIONS
from shortest_paths import create_graph, dijkstra, draw_graph


def display_charging_points(route: list[str]) -> None:
    print("\nEV Charging Stations on Your Route:")
    found = False
    for node in route:
        if CHARGING_POINTS[node]:
            print(f"-> {LOCATIONS[node]} (Charging Station Available)")
            found = True
    if not found:
        print("No charging stations available on this route.")


def print_route_summary(graph: dict[str, dict[str, int]], source: str, target: str, plot: bool = True) -> None:
    result = dijkstra(graph, source, target)
    route = result.path(target)
    if route is None:
        print(f"No route from {source} to {target}.")
        return

    route_names = " -> ".join(LOCATIONS[node] for node in route)
    print(f"\nShortest Route: {route_names}")
    print(f"Total Distance: {int(result.distances[target])} metres")
    display_charging_points(route)

    if plot:
        draw_graph(graph, route, source, target)


def main() -> None:
    parser = argparse.ArgumentParser(description="EV Charging Route Finder (K8 Shortest Path)")
    parser.add_argument("--route", nargs=2, metavar=("SOURCE", "TARGET"), help="Source and destination codes (A-H)")
    args = parser.parse_args()

    graph = create_graph(LOCATIONS, DISTANCES)

    if args.route:
        source, target = args.route[0].upper(), args.route[1].upper()
        if source not in LOCATIONS or target not in LOCATIONS:
            parser.error(f"location codes must be one of: {', '.join(LOCATIONS.keys())}")
        if source == target:
            parser.error("source and destination cannot be the same")
        print_route_summary(graph, source, target)
        return

    print("====================================")
    print("      EV CHARGING ROUTE FINDER")
    print("====================================")
    print("\nConstructed Graph Representation (Adjacency List for K8):")
    for node, neighbors in graph.items():
        print(f"  {node} ({LOCATIONS[node]}): {neighbors}")

    print("\nAvailable Locations:")
    for code, name in LOCATIONS.items():
        status = "Available" if CHARGING_POINTS[code] else "Not Available"
        print(f"  {code} - {name} | Charging: {status}")

    source = input("\nEnter Source Location Code (A-H): ").strip().upper()
    target = input("Enter Destination Location Code (A-H): ").strip().upper()

    if source not in LOCATIONS or target not in LOCATIONS:
        print("\nInvalid location code! Please enter A to H.")
    elif source == target:
        print("\nSource and destination cannot be the same.")
    else:
        print_route_summary(graph, source, target)


if __name__ == "__main__":
    main()