"""
graph.py
--------
Graph representation of the delivery network.

Data structure : Adjacency list built with a Python dictionary (hashing).
    graph = { location : { neighbour : distance_km, ... }, ... }

Every location is a vertex, every road is an undirected weighted edge.
"""

import math
from collections import deque


# Other common names / spellings accepted for the same location
ALIASES = {
    "Gurugram": "Gurgaon",
    "New Delhi": "Delhi",
    "Ncr Delhi": "Delhi",
}


class Graph:
    def __init__(self):
        # Hash map: location name -> dict of neighbours and distances
        self.graph = {}

    # ------------------------------------------------------------------
    # Basic operations
    # ------------------------------------------------------------------
    @staticmethod
    def _clean(location):
        """Trim, Title-Case and resolve aliases; raise on empty names."""
        location = " ".join(str(location).split()).title()
        if not location:
            raise ValueError("Location name cannot be empty.")
        return ALIASES.get(location, location)

    def add_location(self, location):
        """Add a new delivery location (vertex). O(1) average."""
        location = self._clean(location)             # Gurugram -> Gurgaon, etc.
        if location not in self.graph:
            self.graph[location] = {}
        return location

    def add_road(self, source, destination, distance):
        """Create a two-way road (undirected weighted edge). O(1) average."""
        if (distance is None or not math.isfinite(distance)
                or isinstance(distance, bool) or distance <= 0):
            raise ValueError("Distance must be a positive number.")
        source = self._clean(source)
        destination = self._clean(destination)
        if source == destination:
            raise ValueError("A road cannot connect a location to itself.")
        source = self.add_location(source)
        destination = self.add_location(destination)
        self.graph[source][destination] = distance
        self.graph[destination][source] = distance

    def remove_road(self, source, destination):
        source, destination = self.normalize(source), self.normalize(destination)
        if source is None or destination is None:
            return
        self.graph.get(source, {}).pop(destination, None)
        self.graph.get(destination, {}).pop(source, None)

    def display_graph(self):
        """Print every location with its neighbours. O(V + E)."""
        print("\nDelivery Network:")
        for location, neighbours in self.graph.items():
            print(f"{location} -> {neighbours}")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def normalize(self, name):
        """Case-insensitive lookup: delhi / DELHI / Delhi -> Delhi."""
        if name is None:
            return None
        name = " ".join(name.split()).title()
        name = ALIASES.get(name, name)
        return name if name in self.graph else None

    def has_location(self, name):
        return self.normalize(name) is not None

    def get_locations(self):
        return list(self.graph.keys())

    def get_neighbours(self, location):
        return self.graph.get(location, {})

    def vertex_count(self):
        return len(self.graph)

    def edge_count(self):
        return sum(len(n) for n in self.graph.values()) // 2

    def connected_components(self):
        """Return list of connected components (each a list). O(V + E)."""
        seen, components = set(), []
        for start in self.graph:
            if start in seen:
                continue
            comp, queue = [], deque([start])
            seen.add(start)
            while queue:
                node = queue.popleft()
                comp.append(node)
                for nb in self.graph[node]:
                    if nb not in seen:
                        seen.add(nb)
                        queue.append(nb)
            components.append(comp)
        return components

    def is_connected(self):
        return len(self.connected_components()) <= 1


def create_delivery_network():
    """Default simulated delivery network used throughout the project."""
    g = Graph()
    for city in ["Delhi", "Gurgaon", "Noida", "Faridabad", "Ghaziabad"]:
        g.add_location(city)
    g.add_road("Delhi", "Gurgaon", 20)
    g.add_road("Delhi", "Noida", 15)
    g.add_road("Gurgaon", "Noida", 25)
    g.add_road("Gurgaon", "Faridabad", 30)
    g.add_road("Noida", "Ghaziabad", 12)
    return g


def load_network_from_csv(path):
    """Load a network from a CSV file with rows: source,destination,distance
    Lines starting with '#' are ignored. A row with only a location name
    adds an isolated location (useful to test disconnected graphs)."""
    g = Graph()
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#") or line.lower().startswith("source"):
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) == 1 or (len(parts) >= 2 and not parts[1]):
                g.add_location(parts[0])
                continue
            try:
                d = float(parts[2])
                g.add_road(parts[0], parts[1], int(d) if d.is_integer() else d)
            except IndexError:
                print(f"  Skipping invalid row {line_no}: '{line}' "
                      f"(expected: source,destination,distance)")
            except ValueError as e:
                print(f"  Skipping invalid row {line_no}: '{line}' ({e})")
    return g


if __name__ == "__main__":
    network = create_delivery_network()
    network.display_graph()
