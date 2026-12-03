"""
graph_traversal.py
------------------
Breadth-First Search and Depth-First Search on the delivery network.

bfs_basic / dfs_basic : original versions (list queue, list visited)
bfs / dfs             : optimized versions (deque + set)  -> O(V + E)
"""

import sys
from collections import deque


# ---------------------------- Original versions ----------------------------
def bfs_basic(graph, start):
    visited = [start]
    queue = [start]                       # list.pop(0) is O(n)
    order = []
    while queue:
        node = queue.pop(0)
        order.append(node)
        for nb in graph.graph[node]:
            if nb not in visited:         # O(n) membership check
                visited.append(nb)
                queue.append(nb)
    return order


def dfs_basic(graph, start, visited=None):
    if visited is None:
        visited = []
    visited.append(start)
    for nb in graph.graph[start]:
        if nb not in visited:
            dfs_basic(graph, nb, visited)
    return visited


# ---------------------------- Optimized versions ---------------------------
def bfs(graph, start):
    visited = {start}
    queue = deque([start])                # O(1) popleft
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nb in graph.graph[node]:
            if nb not in visited:         # O(1) set lookup
                visited.add(nb)
                queue.append(nb)
    return order


def dfs(graph, start, visited=None, order=None):
    if visited is None:
        visited, order = set(), []
    visited.add(start)
    order.append(start)
    for nb in graph.graph[start]:
        if nb not in visited:
            dfs(graph, nb, visited, order)
    return order


def dfs_iterative(graph, start):
    """Stack-based DFS (same order as recursive). Safe for very large graphs."""
    visited, order, stack = set(), [], [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        order.append(node)
        for nb in reversed(list(graph.graph[node])):
            if nb not in visited:
                stack.append(nb)
    return order


def unreachable_locations(graph, order):
    seen = set(order)
    return [loc for loc in graph.graph if loc not in seen]


sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))


if __name__ == "__main__":
    from graph import create_delivery_network
    net = create_delivery_network()
    print("BFS:", " -> ".join(bfs(net, "Delhi")))
    print("DFS:", " -> ".join(dfs(net, "Delhi")))
