"""
scalability_test.py
-------------------
Benchmarks the algorithms on simulated networks of different sizes.

- Graph algorithms : 10, 100, 500, 1000 locations (connected graphs)
- Original vs optimized Dijkstra on growing graphs
- Greedy scheduling : 10, 100, 1000 delivery requests (O(n^2) vs O(n log n))
- Disconnected network check
"""

import random
import time

from graph import Graph
from shortest_path import dijkstra, dijkstra_basic
from graph_traversal import bfs, dfs_iterative, bfs_basic
from delivery_scheduler import DeliveryScheduler

GRAPH_SIZES = [10, 100, 500, 1000]
SCHEDULE_SIZES = [10, 100, 1000]
RUNS = 100


def generate_network(n, extra_edges_per_node=2, seed=42, connected=True):
    """Random connected network: a spanning chain + random extra roads.
    If connected=False the network is split into two separate halves."""
    rnd = random.Random(seed)
    g = Graph()
    names = [f"Location_{i}" for i in range(n)]
    for name in names:
        g.graph[name] = {}                       # skip .title() for speed
    half = n // 2 if not connected else n

    def road(a, b):
        if a != b:
            w = rnd.randint(1, 50)
            g.graph[names[a]][names[b]] = w
            g.graph[names[b]][names[a]] = w

    for i in range(1, n):
        if not connected and i == half:
            continue                             # break the chain
        road(i - 1, i)
    for i in range(n):
        for _ in range(extra_edges_per_node):
            if connected:
                road(i, rnd.randrange(n))
            else:
                lo, hi = (0, half) if i < half else (half, n)
                road(i, rnd.randrange(lo, hi))
    return g


def generate_requests(n, seed=7):
    rnd = random.Random(seed)
    return [{"name": f"Order_{i}", "priority": rnd.randint(1, 3),
             "distance": rnd.randint(1, 100)} for i in range(n)]


def avg_ms(func, runs):
    start = time.perf_counter()
    for _ in range(runs):
        func()
    return (time.perf_counter() - start) * 1000 / runs


def run_scalability_test(sizes=GRAPH_SIZES, runs=RUNS, verbose=True):
    results = {}
    if verbose:
        print(f"\nScalability Test - Graph Algorithms (average of {runs} runs)")
        print("-" * 72)
        print(f"{'Locations':>9}{'Roads':>8}{'Dijkstra':>12}{'Dijk.Basic':>12}"
              f"{'BFS':>10}{'BFS Basic':>11}{'DFS':>10}")
        print("-" * 72)
    for n in sizes:
        g = generate_network(n)
        src, dst = "Location_0", f"Location_{n - 1}"
        # the original O(V^2)-with-list version is very slow on big graphs
        basic_runs = max(5, runs // 10) if n >= 500 else runs
        r = {
            "edges": g.edge_count(),
            "Dijkstra": avg_ms(lambda: dijkstra(g, src, dst), runs),
            "Dijkstra Basic": avg_ms(lambda: dijkstra_basic(g, src, dst), basic_runs),
            "BFS": avg_ms(lambda: bfs(g, src), runs),
            "BFS Basic": avg_ms(lambda: bfs_basic(g, src), basic_runs),
            "DFS": avg_ms(lambda: dfs_iterative(g, src), runs),
        }
        results[n] = r
        if verbose:
            print(f"{n:>9}{r['edges']:>8}{r['Dijkstra']:>12.4f}{r['Dijkstra Basic']:>12.4f}"
                  f"{r['BFS']:>10.4f}{r['BFS Basic']:>11.4f}{r['DFS']:>10.4f}")
    if verbose:
        print("-" * 72)
        print("Times in milliseconds. 'Basic' = original version before optimization.")
    return results


def run_scheduling_scalability(sizes=SCHEDULE_SIZES, runs=20, verbose=True):
    results = {}
    if verbose:
        print(f"\nScalability Test - Greedy Scheduling (average of {runs} runs)")
        print("-" * 55)
        print(f"{'Requests':>9}{'Greedy O(n^2)':>16}{'Greedy O(n log n)':>20}{'Speed-up':>10}")
        print("-" * 55)
    for n in sizes:
        req = generate_requests(n)
        basic = avg_ms(lambda: DeliveryScheduler.greedy_schedule(req), runs)
        opt = avg_ms(lambda: DeliveryScheduler.greedy_schedule_optimized(req), runs)
        results[n] = (basic, opt)
        if verbose:
            print(f"{n:>9}{basic:>16.4f}{opt:>20.4f}{basic / opt:>9.1f}x")
    if verbose:
        print("-" * 55)
    return results


def disconnected_network_check(n=20, verbose=True):
    g = generate_network(n, connected=False)
    comps = g.connected_components()
    route, dist = dijkstra(g, "Location_0", f"Location_{n - 1}")
    reached = len(bfs(g, "Location_0"))
    if verbose:
        print(f"\nDisconnected Network Check ({n} locations)")
        print(f"Connected components found : {len(comps)}")
        print(f"Locations reachable by BFS from Location_0 : {reached} of {n}")
        print("Dijkstra Location_0 -> Location_%d : %s" %
              (n - 1, "No route exists (handled correctly)" if route is None else route))
    return len(comps), route


if __name__ == "__main__":
    run_scalability_test()
    run_scheduling_scalability()
    disconnected_network_check()
