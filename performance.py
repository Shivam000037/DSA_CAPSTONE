"""
performance.py
--------------
Runtime performance analysis using time.perf_counter().

1. run_performance_analysis()   : average time of the 5 main operations
2. compare_before_after()        : original vs optimized algorithms
"""

import time

from graph import create_delivery_network
from shortest_path import dijkstra, dijkstra_basic
from graph_traversal import bfs, dfs, bfs_basic, dfs_basic
from delivery_scheduler import (DeliveryScheduler, sample_greedy_requests,
                                sample_priority_requests)

RUNS = 1000


def measure(func, runs=RUNS):
    """Average execution time of func() in milliseconds."""
    start = time.perf_counter()
    for _ in range(runs):
        func()
    return (time.perf_counter() - start) * 1000 / runs


def _priority_queue_ops():
    s = DeliveryScheduler()
    for name, p in sample_priority_requests():
        s.add_delivery(name, p)
    while not s.is_empty():
        s.process_delivery()


def run_performance_analysis(graph=None, runs=RUNS, verbose=True):
    graph = graph or create_delivery_network()
    requests = sample_greedy_requests()
    results = {
        "Dijkstra": measure(lambda: dijkstra(graph, "Delhi", "Ghaziabad"), runs),
        "BFS": measure(lambda: bfs(graph, "Delhi"), runs),
        "DFS": measure(lambda: dfs(graph, "Delhi"), runs),
        "Priority Queue": measure(_priority_queue_ops, runs),
        "Greedy Scheduling": measure(lambda: DeliveryScheduler.greedy_schedule(requests), runs),
    }
    if verbose:
        print(f"\nPerformance Analysis (average of {runs} runs)")
        print("-" * 45)
        print(f"{'Operation':<22}{'Avg Time (ms)':>15}")
        print("-" * 45)
        for op, t in results.items():
            print(f"{op:<22}{t:>15.6f}")
        print("-" * 45)
    return results


def compare_before_after(graph=None, runs=RUNS, verbose=True):
    graph = graph or create_delivery_network()
    requests = sample_greedy_requests()
    results = {
        "Dijkstra": (measure(lambda: dijkstra_basic(graph, "Delhi", "Ghaziabad"), runs),
                     measure(lambda: dijkstra(graph, "Delhi", "Ghaziabad"), runs)),
        "BFS": (measure(lambda: bfs_basic(graph, "Delhi"), runs),
                measure(lambda: bfs(graph, "Delhi"), runs)),
        "DFS": (measure(lambda: dfs_basic(graph, "Delhi"), runs),
                measure(lambda: dfs(graph, "Delhi"), runs)),
        "Greedy Scheduling": (
            measure(lambda: DeliveryScheduler.greedy_schedule(requests), runs),
            measure(lambda: DeliveryScheduler.greedy_schedule_optimized(requests), runs)),
    }
    if verbose:
        print(f"\nBefore vs After Optimization (average of {runs} runs)")
        print("-" * 60)
        print(f"{'Algorithm':<20}{'Before (ms)':>13}{'After (ms)':>13}{'Change':>12}")
        print("-" * 60)
        for alg, (b, a) in results.items():
            change = (a - b) / b * 100 if b else 0
            print(f"{alg:<20}{b:>13.6f}{a:>13.6f}{change:>+11.1f}%")
        print("-" * 60)
        print("Negative change = faster after optimization. On a 5-node network the")
        print("overhead of heap/set objects can hide the gain; see scalability test.")
    return results


if __name__ == "__main__":
    run_performance_analysis()
    compare_before_after()
