"""
delivery_scheduler.py
---------------------
Priority Queue (Min-Heap) and Greedy delivery scheduling.

Priority rule : smaller number = more urgent (1 = Express).
Greedy rule   : pick the most urgent delivery; on a tie pick the one with
                the shorter distance.

greedy_schedule()            : original selection version  -> O(n^2)
greedy_schedule_optimized()  : sort by (priority, distance) -> O(n log n)
"""

import heapq
import itertools
import math


class DeliveryScheduler:
    def __init__(self):
        self.heap = []                       # Min-Heap of (priority, seq, name)
        self._counter = itertools.count()    # keeps FIFO order for equal priority

    # ------------------------- Priority queue -------------------------
    def add_delivery(self, name, priority):
        """Insert a delivery request. O(log n)."""
        if isinstance(priority, bool) or not isinstance(priority, int) or priority < 1:
            raise ValueError("Priority must be a positive integer (1 = highest).")
        if not str(name).strip():
            raise ValueError("Delivery name cannot be empty.")
        heapq.heappush(self.heap, (priority, next(self._counter), str(name).strip()))

    def process_delivery(self):
        """Remove and return the most urgent delivery. O(log n)."""
        if not self.heap:
            return None
        priority, _, name = heapq.heappop(self.heap)
        return name, priority

    def display_deliveries(self):
        """Show pending deliveries in priority order. O(n log n)."""
        if not self.heap:
            print("No pending deliveries.")
            return
        print("\nPending Deliveries:")
        for priority, _, name in sorted(self.heap):
            print(f"{name} - Priority {priority}")

    def is_empty(self):
        return not self.heap

    def size(self):
        return len(self.heap)

    # ------------------------- Greedy scheduling ----------------------
    @staticmethod
    def _validate(deliveries):
        for d in deliveries:
            if (d["priority"] < 1 or not math.isfinite(d["distance"])
                    or d["distance"] < 0):
                raise ValueError(f"Invalid delivery data: {d}")

    @staticmethod
    def greedy_schedule(deliveries):
        """Original greedy: repeatedly select the best remaining request."""
        DeliveryScheduler._validate(deliveries)
        remaining = list(deliveries)
        schedule = []
        while remaining:
            best = remaining[0]
            for d in remaining[1:]:
                if (d["priority"] < best["priority"] or
                        (d["priority"] == best["priority"] and d["distance"] < best["distance"])):
                    best = d
            schedule.append(best)
            remaining.remove(best)
        return schedule

    @staticmethod
    def greedy_schedule_optimized(deliveries):
        """Optimized greedy: one sort on the (priority, distance) key."""
        DeliveryScheduler._validate(deliveries)
        return sorted(deliveries, key=lambda d: (d["priority"], d["distance"]))


def sample_priority_requests():
    return [("Delhi Express Delivery", 1), ("Noida Delivery", 2), ("Gurgaon Delivery", 3)]


def sample_greedy_requests():
    return [
        {"name": "Delhi Express", "priority": 1, "distance": 15},
        {"name": "Noida Standard", "priority": 2, "distance": 12},
        {"name": "Gurgaon Regular", "priority": 3, "distance": 20},
        {"name": "Faridabad Express", "priority": 1, "distance": 10},
        {"name": "Ghaziabad Standard", "priority": 2, "distance": 8},
    ]


def print_schedule(schedule):
    print("\nGreedy Delivery Schedule:")
    for i, d in enumerate(schedule, 1):
        dist = int(d["distance"]) if float(d["distance"]).is_integer() else d["distance"]
        print(f"{i}. {d['name']} - Priority {d['priority']} - {dist} km")


if __name__ == "__main__":
    s = DeliveryScheduler()
    for n, p in sample_priority_requests():
        s.add_delivery(n, p)
    s.display_deliveries()
    print_schedule(DeliveryScheduler.greedy_schedule(sample_greedy_requests()))
