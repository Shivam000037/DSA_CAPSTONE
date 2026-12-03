"""
main.py
-------
Smart Delivery Route Optimizer - menu-driven application that connects
all modules into one program.

Run:
    python main.py                                   (default 5-city network)
    python main.py --network my_network.csv        (CSV: source,destination,distance)
"""

import math
import sys

from graph import create_delivery_network, load_network_from_csv
from shortest_path import dijkstra, print_route
from graph_traversal import bfs, dfs, dfs_iterative, unreachable_locations
from delivery_scheduler import (DeliveryScheduler, print_schedule,
                                sample_greedy_requests, sample_priority_requests)
import performance
import scalability_test
import visualization


# ----------------------------------------------------------------------
# Input helpers (validation)
# ----------------------------------------------------------------------
def ask(prompt):
    return input(prompt).strip()       # EOFError is handled in main()


def ask_location(graph, prompt, kind):
    """Keep asking until a valid location is entered.
    Pressing Enter on an empty line returns to the main menu."""
    while True:
        text = ask(prompt)
        if text == "":
            print("Returning to main menu.")
            return None
        name = graph.normalize(text)
        if name is not None:
            return name
        print(f"Invalid {kind} location: '{text}'")
        print("Available locations: " + ", ".join(graph.get_locations()))
        print("Please try again (or press Enter to go back to the menu).")


def ask_int(prompt, minimum=None):
    value = ask(prompt)
    try:
        number = int(value)
    except ValueError:
        print("Invalid input. Please enter a whole number.")
        return None
    if minimum is not None and number < minimum:
        print(f"Invalid input. Value must be at least {minimum}.")
        return None
    return number


def ask_float(prompt):
    value = ask(prompt)
    try:
        number = float(value)
        if number < 0 or not math.isfinite(number):
            raise ValueError
        return number
    except ValueError:
        print("Invalid input. Please enter a non-negative number.")
        return None


def yes(prompt):
    return ask(prompt).lower() in ("y", "yes")


# ----------------------------------------------------------------------
# Menu actions
# ----------------------------------------------------------------------
def display_network(graph):
    graph.display_graph()
    comps = graph.connected_components()
    print(f"\nLocations: {graph.vertex_count()} | Roads: {graph.edge_count()} | "
          f"Connected: {'Yes' if len(comps) <= 1 else 'No'}")
    if len(comps) > 1:
        for i, c in enumerate(comps, 1):
            print(f"  Component {i}: {', '.join(c)}")
    if yes("Save network diagram? (y/n): "):
        visualization.plot_route(graph, filename="delivery_network.png")


def find_shortest_route(graph):
    print("Available locations: " + ", ".join(graph.get_locations()))
    start = ask_location(graph, "Enter starting location: ", "starting")
    if start is None:
        return
    end = ask_location(graph, "Enter destination: ", "destination")
    if end is None:
        return
    if start == end:
        print("Starting location and destination are the same. Distance: 0 km")
        return
    route, distance = dijkstra(graph, start, end)
    print_route(start, end, route, distance)
    if route and yes("Save route visualization? (y/n): "):
        visualization.plot_route(graph, route, distance)


def run_traversal(graph, method):
    print("Available locations: " + ", ".join(graph.get_locations()))
    start = ask_location(graph, "Enter starting location: ", "starting")
    if start is None:
        return
    if method == "BFS":
        order = bfs(graph, start)
    else:
        try:
            order = dfs(graph, start)
        except RecursionError:             # huge / very deep network
            order = dfs_iterative(graph, start)
    title = "Breadth-First Search" if method == "BFS" else "Depth-First Search"
    print(f"\n{title} Traversal:")
    print(" -> ".join(order))
    missing = unreachable_locations(graph, order)
    if missing:
        print(f"Unreachable locations (disconnected): {', '.join(missing)}")


def manage_priority_deliveries(scheduler):
    while True:
        print("\n--- Priority Delivery Manager ---")
        print("1. Load sample delivery requests")
        print("2. Add delivery request")
        print("3. Display pending deliveries")
        print("4. Process next delivery")
        print("5. Process all deliveries")
        print("6. Back to main menu")
        choice = ask("Enter your choice (1-6): ")
        if choice == "1":
            for name, p in sample_priority_requests():
                scheduler.add_delivery(name, p)
            print("Sample delivery requests added.")
        elif choice == "2":
            name = ask("Enter delivery name: ")
            if not name:
                print("Invalid input. Delivery name cannot be empty.")
                continue
            p = ask_int("Enter priority (1 = highest): ", minimum=1)
            if p is not None:
                scheduler.add_delivery(name, p)
                print(f"Added: {name} - Priority {p}")
        elif choice == "3":
            scheduler.display_deliveries()
        elif choice == "4":
            item = scheduler.process_delivery()
            print("No pending deliveries." if item is None
                  else f"Processing: {item[0]} - Priority {item[1]}")
        elif choice == "5":
            if scheduler.is_empty():
                print("No pending deliveries.")
            print_n = 1
            while not scheduler.is_empty():
                name, p = scheduler.process_delivery()
                print(f"{print_n}. Processing: {name} - Priority {p}")
                print_n += 1
        elif choice == "6":
            return
        else:
            print("Invalid choice. Please select between 1 and 6.")


def greedy_scheduling(graph):
    print("\n1. Use sample delivery requests")
    print("2. Enter delivery requests manually")
    choice = ask("Enter your choice (1-2): ")
    if choice == "1":
        requests = sample_greedy_requests()
    elif choice == "2":
        count = ask_int("How many deliveries? ", minimum=1)
        if count is None:
            return
        requests = []
        for i in range(1, count + 1):
            print(f"\nDelivery {i}")
            name = ask("  Name: ") or f"Delivery {i}"
            p = ask_int("  Priority (1 = highest): ", minimum=1)
            d = ask_float("  Distance (km): ")
            if p is None or d is None:
                print("Delivery skipped due to invalid input.")
                continue
            requests.append({"name": name, "priority": p, "distance": d})
        if not requests:
            print("No valid deliveries to schedule.")
            return
    else:
        print("Invalid choice. Please select 1 or 2.")
        return
    print("\nDelivery Requests:")
    print(f"{'Delivery':<22}{'Priority':>8}{'Distance':>10}")
    for r in requests:
        print(f"{r['name']:<22}{r['priority']:>8}{r['distance']:>8g} km")
    print_schedule(DeliveryScheduler.greedy_schedule_optimized(requests))


def performance_menu(graph):
    while True:
        print("\n--- Performance Analysis ---")
        print("1. Runtime performance analysis")
        print("2. Before vs after optimization")
        print("3. Scalability test (10 / 100 / 500 / 1000 locations)")
        print("4. Greedy scheduling scalability")
        print("5. Disconnected network check")
        print("6. Run all and save charts")
        print("7. Back to main menu")
        choice = ask("Enter your choice (1-7): ")
        if choice == "1":
            performance.run_performance_analysis()
        elif choice == "2":
            performance.compare_before_after()
        elif choice == "3":
            scalability_test.run_scalability_test()
        elif choice == "4":
            scalability_test.run_scheduling_scalability()
        elif choice == "5":
            scalability_test.disconnected_network_check()
        elif choice == "6":
            base = create_delivery_network()
            visualization.plot_performance(performance.run_performance_analysis(base))
            visualization.plot_before_after(performance.compare_before_after(base))
            visualization.plot_scalability(scalability_test.run_scalability_test())
            scalability_test.run_scheduling_scalability()
            route, dist = dijkstra(base, "Delhi", "Ghaziabad")
            visualization.plot_route(base, route, dist)
        elif choice == "7":
            return
        else:
            print("Invalid choice. Please select between 1 and 7.")


# ----------------------------------------------------------------------
# Main menu
# ----------------------------------------------------------------------
def show_menu():
    print("\n" + "=" * 36)
    print("     SMART DELIVERY ROUTE OPTIMIZER")
    print("=" * 36)
    print("1. Display Delivery Network")
    print("2. Find Shortest Route")
    print("3. Explore Network using BFS")
    print("4. Explore Network using DFS")
    print("5. Manage Priority Deliveries")
    print("6. Greedy Delivery Scheduling")
    print("7. Performance Analysis")
    print("8. Exit")
    print("=" * 36)


def load_graph_from_args(argv):
    if "--network" in argv:
        idx = argv.index("--network")
        if idx + 1 < len(argv):
            try:
                g = load_network_from_csv(argv[idx + 1])
                print(f"Loaded network from {argv[idx + 1]}")
                return g
            except OSError as e:
                print(f"Could not load network file ({e}). Using default network.")
    return create_delivery_network()


def main(argv=None, pause=None):
    """pause=True waits for Enter after each action so results stay visible.
    Default: pause only when running in an interactive terminal."""
    if pause is None:
        pause = sys.stdin.isatty()
    graph = load_graph_from_args(argv if argv is not None else sys.argv[1:])
    scheduler = DeliveryScheduler()
    actions = {
        "1": lambda: display_network(graph),
        "2": lambda: find_shortest_route(graph),
        "3": lambda: run_traversal(graph, "BFS"),
        "4": lambda: run_traversal(graph, "DFS"),
        "5": lambda: manage_priority_deliveries(scheduler),
        "6": lambda: greedy_scheduling(graph),
        "7": lambda: performance_menu(graph),
    }
    while True:
        show_menu()
        try:
            choice = ask("Enter your choice (1-8): ")
        except (EOFError, KeyboardInterrupt):
            print()
            choice = "8"
        if choice == "8":
            print("Thank you for using Smart Delivery Route Optimizer!")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid choice. Please select between 1 and 8.")
            continue
        try:
            action()
            if pause and choice in ("1", "2", "3", "4", "6"):
                ask("\nPress Enter to return to the main menu...")
        except EOFError:
            print("\nInput ended.")
            print("Thank you for using Smart Delivery Route Optimizer!")
            break
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
        except ValueError as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
