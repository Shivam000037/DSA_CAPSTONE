"""
visualization.py
----------------
Saves PNG images of the delivery network, the optimized route and the
performance / scalability charts into the  output/  folder.
Requires matplotlib  (pip install matplotlib).
"""

import math
import os

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

# Approximate map positions of the default NCR locations
DEFAULT_POSITIONS = {
    "Delhi": (0.0, 0.0),
    "Gurgaon": (-1.6, -1.3),
    "Noida": (1.3, -0.6),
    "Faridabad": (0.2, -2.6),
    "Ghaziabad": (2.4, 0.7),
}


def _plt():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt
    except ImportError:
        print("matplotlib is not installed. Run: pip install matplotlib")
        return None


def _save(fig, plt, filename):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.abspath(os.path.join(OUTPUT_DIR, filename))
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path}")
    return path


def _positions(graph):
    locs = graph.get_locations()
    if all(l in DEFAULT_POSITIONS for l in locs):
        return DEFAULT_POSITIONS
    n = len(locs)
    return {l: (math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n))
            for i, l in enumerate(locs)}


def plot_route(graph, route=None, distance=None, filename="optimized_route.png"):
    """Draw the network and highlight the optimized route."""
    plt = _plt()
    if plt is None:
        return None
    pos = _positions(graph)
    fig, ax = plt.subplots(figsize=(8, 6))
    route_edges = set()
    if route:
        route_edges = {frozenset(p) for p in zip(route, route[1:])}

    drawn = set()
    for a, nbs in graph.graph.items():
        for b, w in nbs.items():
            key = frozenset((a, b))
            if key in drawn:
                continue
            drawn.add(key)
            (x1, y1), (x2, y2) = pos[a], pos[b]
            on_route = key in route_edges
            ax.plot([x1, x2], [y1, y2],
                    color="#d9480f" if on_route else "#adb5bd",
                    linewidth=4 if on_route else 1.5, zorder=1)
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{w:g} km", fontsize=9,
                    ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none"), zorder=3)

    for loc, (x, y) in pos.items():
        if route and loc == route[0]:
            color = "#2b8a3e"
        elif route and loc == route[-1]:
            color = "#c92a2a"
        elif route and loc in route:
            color = "#f08c00"
        else:
            color = "#1c7ed6"
        ax.scatter(x, y, s=700, color=color, zorder=4, edgecolors="white", linewidths=2)
        ax.text(x, y - 0.32, loc, ha="center", va="top", fontsize=10, fontweight="bold")

    if route:
        title = f"Optimized Route: {' -> '.join(route)}  ({distance:g} km)"
    else:
        title = "Smart Delivery Network"
    ax.set_title(title, fontsize=12)
    ax.axis("off")
    ax.margins(0.2)
    return _save(fig, plt, filename)


def plot_performance(results, filename="performance_analysis.png"):
    plt = _plt()
    if plt is None:
        return None
    fig, ax = plt.subplots(figsize=(8, 4.5))
    names, vals = list(results), list(results.values())
    bars = ax.bar(names, vals, color="#1c7ed6")
    ax.bar_label(bars, fmt="%.4f", fontsize=8)
    ax.set_ylabel("Average time (ms)")
    ax.set_title("Runtime Performance Analysis (5-location network)")
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, plt, filename)


def plot_before_after(results, filename="before_after_optimization.png"):
    plt = _plt()
    if plt is None:
        return None
    fig, ax = plt.subplots(figsize=(8, 4.5))
    names = list(results)
    x = range(len(names))
    before = [results[n][0] for n in names]
    after = [results[n][1] for n in names]
    ax.bar([i - 0.2 for i in x], before, width=0.4, label="Before", color="#adb5bd")
    ax.bar([i + 0.2 for i in x], after, width=0.4, label="After", color="#1c7ed6")
    ax.set_xticks(list(x))
    ax.set_xticklabels(names)
    ax.set_ylabel("Average time (ms)")
    ax.set_title("Before vs After Optimization")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, plt, filename)


def plot_scalability(results, filename="scalability_analysis.png"):
    plt = _plt()
    if plt is None:
        return None
    sizes = list(results)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for key, color, style in [("Dijkstra Basic", "#adb5bd", "--"),
                              ("Dijkstra", "#1c7ed6", "-"),
                              ("BFS", "#2b8a3e", "-"),
                              ("DFS", "#f08c00", "-")]:
        ax.plot(sizes, [results[n][key] for n in sizes], style, marker="o",
                color=color, label=key)
    ax.set_xlabel("Number of locations")
    ax.set_yscale("log")
    ax.set_ylabel("Average time (ms, log scale)")
    ax.set_title("Scalability: Execution Time vs Network Size")
    ax.legend(frameon=False)
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    return _save(fig, plt, filename)


if __name__ == "__main__":
    from graph import create_delivery_network
    from shortest_path import dijkstra
    g = create_delivery_network()
    r, d = dijkstra(g, "Delhi", "Ghaziabad")
    plot_route(g, r, d)
