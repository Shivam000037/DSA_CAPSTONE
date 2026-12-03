"""
shortest_path.py
----------------
Dijkstra's shortest path algorithm.

dijkstra_basic()  : original version, linear search for the minimum
                    distance  -> O(V^2 + E)
dijkstra()        : optimized version using a Min-Heap (heapq)
                    -> O((V + E) log V)

Both return (route_list, total_distance). If the destination cannot be
reached (disconnected graph) they return (None, float('inf')).
"""

import heapq

INF = float("inf")


def _build_path(previous, start, end):
    path, node = [], end
    while node is not None:
        path.append(node)
        node = previous[node]
    path.reverse()
    return path if path and path[0] == start else None


def dijkstra_basic(graph, start, end):
    """Original implementation (before optimization)."""
    g = graph.graph
    distances = {node: INF for node in g}
    previous = {node: None for node in g}
    distances[start] = 0
    visited = {node: False for node in g}
    count = 0

    while count < len(g):
        # Linear search (O(V)) for the unvisited node with smallest distance
        current, smallest = None, INF
        for node in g:
            if not visited[node] and distances[node] < smallest:
                smallest, current = distances[node], node
        if current is None:                        # remaining nodes unreachable
            break
        visited[current] = True
        count += 1
        if current == end:
            break
        for nb, w in g[current].items():
            if distances[current] + w < distances[nb]:
                distances[nb] = distances[current] + w
                previous[nb] = current

    if distances[end] == INF:
        return None, INF
    return _build_path(previous, start, end), distances[end]


def dijkstra(graph, start, end):
    """Optimized implementation using a Min-Heap priority queue."""
    g = graph.graph
    distances = {node: INF for node in g}
    previous = {node: None for node in g}
    distances[start] = 0
    heap = [(0, start)]
    visited = set()

    while heap:
        dist, current = heapq.heappop(heap)
        if current in visited:
            continue
        visited.add(current)
        if current == end:
            break
        for nb, w in g[current].items():
            new_dist = dist + w
            if new_dist < distances[nb]:
                distances[nb] = new_dist
                previous[nb] = current
                heapq.heappush(heap, (new_dist, nb))

    if distances[end] == INF:
        return None, INF
    return _build_path(previous, start, end), distances[end]


def dijkstra_all(graph, start):
    """Distances from start to every location (used for reports/visuals)."""
    g = graph.graph
    distances = {node: INF for node in g}
    distances[start] = 0
    heap = [(0, start)]
    while heap:
        dist, cur = heapq.heappop(heap)
        if dist > distances[cur]:
            continue
        for nb, w in g[cur].items():
            if dist + w < distances[nb]:
                distances[nb] = dist + w
                heapq.heappush(heap, (dist + w, nb))
    return distances


def format_distance(d):
    return f"{int(d)}" if float(d).is_integer() else f"{d:.2f}"


def print_route(start, end, route, distance):
    print("\nShortest Delivery Route:")
    print(f"Starting Location: {start}")
    print(f"Destination: {end}")
    if route is None:
        print(f"No route exists between {start} and {end} "
              f"(locations are in disconnected parts of the network).")
        return
    print("Route: " + " -> ".join(route))
    print(f"Total Distance: {format_distance(distance)} km")


if __name__ == "__main__":
    from graph import create_delivery_network
    net = create_delivery_network()
    net.display_graph()
    r, d = dijkstra(net, "Delhi", "Ghaziabad")
    print_route("Delhi", "Ghaziabad", r, d)
