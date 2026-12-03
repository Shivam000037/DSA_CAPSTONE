"""
test_all.py - automated checks for all 7 menu functions.
Run:  python test_all.py
"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main as app
from graph import Graph, create_delivery_network, load_network_from_csv
from shortest_path import dijkstra, dijkstra_basic
from graph_traversal import bfs, dfs, bfs_basic, dfs_basic, dfs_iterative
from delivery_scheduler import DeliveryScheduler, sample_greedy_requests
import performance
import scalability_test


def run_menu(inputs, argv=None):
    """Drive main() with scripted keyboard input; return everything printed."""
    buf = io.StringIO()
    feed = iter(inputs)

    def fake_input(prompt=""):
        try:
            return next(feed)
        except StopIteration:
            raise EOFError          # same as real stdin running out

    with patch("builtins.input", fake_input), redirect_stdout(buf):
        app.main(argv or [], pause=False)
    return buf.getvalue()


class T1_Display(unittest.TestCase):
    def test_display(self):
        out = run_menu(["1", "n", "8"])
        self.assertIn("Delivery Network:", out)
        self.assertIn("Delhi -> {'Gurgaon': 20, 'Noida': 15}", out)
        self.assertIn("Locations: 5 | Roads: 5 | Connected: Yes", out)

    def test_save_diagram(self):
        out = run_menu(["1", "y", "8"])
        self.assertIn("delivery_network.png", out)
        self.assertTrue(os.path.exists(os.path.join(app.visualization.OUTPUT_DIR, "delivery_network.png")))


class T2_Shortest(unittest.TestCase):
    def test_route(self):
        out = run_menu(["2", "Delhi", "Ghaziabad", "n", "8"])
        self.assertIn("Route: Delhi -> Noida -> Ghaziabad", out)
        self.assertIn("Total Distance: 27 km", out)

    def test_case_and_alias(self):
        out = run_menu(["2", "gurugram", "NEW DELHI", "n", "8"])
        self.assertIn("Route: Gurgaon -> Delhi", out)

    def test_invalid_then_retry(self):
        out = run_menu(["2", "Mumbai", "delhi", "noida", "n", "8"])
        self.assertIn("Invalid starting location: 'Mumbai'", out)
        self.assertIn("Route: Delhi -> Noida", out)

    def test_same_node_and_back(self):
        self.assertIn("Distance: 0 km", run_menu(["2", "Delhi", "Delhi", "8"]))
        self.assertIn("Returning to main menu", run_menu(["2", "", "8"]))

    def test_save_route_png(self):
        out = run_menu(["2", "Delhi", "Faridabad", "y", "8"])
        self.assertIn("optimized_route.png", out)

    def test_basic_equals_optimized(self):
        g = create_delivery_network()
        for a in g.get_locations():
            for b in g.get_locations():
                self.assertEqual(dijkstra(g, a, b)[1], dijkstra_basic(g, a, b)[1])

    def test_disconnected(self):
        g = Graph(); g.add_road("A", "B", 1); g.add_location("Z")
        self.assertEqual(dijkstra(g, "A", "Z"), (None, float("inf")))


class T3_T4_Traversal(unittest.TestCase):
    def test_bfs_menu(self):
        out = run_menu(["3", "Delhi", "8"])
        self.assertIn("Delhi -> Gurgaon -> Noida -> Faridabad -> Ghaziabad", out)

    def test_dfs_menu(self):
        out = run_menu(["4", "Delhi", "8"])
        self.assertIn("Delhi -> Gurgaon -> Noida -> Ghaziabad -> Faridabad", out)

    def test_variants_agree(self):
        g = create_delivery_network()
        for s in g.get_locations():
            self.assertEqual(bfs(g, s), bfs_basic(g, s))
            self.assertEqual(dfs(g, s), dfs_basic(g, s))
            self.assertEqual(dfs(g, s), dfs_iterative(g, s))

    def test_disconnected_reported(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("A,B,5\nIsland\n")
        try:
            out = run_menu(["3", "A", "8"], ["--network", f.name])
            self.assertIn("Unreachable locations (disconnected): Island", out)
        finally:
            os.remove(f.name)


class T5_Priority(unittest.TestCase):
    def test_flow(self):
        out = run_menu(["5", "1", "3", "4", "5", "6", "8"])
        self.assertIn("Delhi Express Delivery - Priority 1", out)
        self.assertIn("Processing: Delhi Express Delivery - Priority 1", out)
        self.assertIn("2. Processing: Gurgaon Delivery - Priority 3", out)

    def test_manual_add_order_and_fifo(self):
        out = run_menu(["5", "2", "A", "2", "2", "B", "2", "2", "C", "1", "3", "6", "8"])
        shown = out[out.index("Pending Deliveries:"):]
        self.assertLess(shown.index("C - Priority 1"), shown.index("A - Priority 2"))
        self.assertLess(shown.index("A - Priority 2"), shown.index("B - Priority 2"))

    def test_invalid(self):
        out = run_menu(["5", "2", "", "2", "X", "abc", "2", "X", "0", "4", "3", "9", "6", "8"])
        self.assertIn("Delivery name cannot be empty", out)
        self.assertIn("Please enter a whole number", out)
        self.assertIn("Value must be at least 1", out)
        self.assertIn("No pending deliveries.", out)
        self.assertIn("Invalid choice", out)

    def test_class(self):
        s = DeliveryScheduler()
        self.assertIsNone(s.process_delivery())
        s.add_delivery("b", 5); s.add_delivery("a", 1)
        self.assertEqual(s.process_delivery(), ("a", 1))
        with self.assertRaises(ValueError): s.add_delivery("x", 0)
        with self.assertRaises(ValueError): s.add_delivery("  ", 1)


class T6_Greedy(unittest.TestCase):
    def test_sample(self):
        out = run_menu(["6", "1", "8"])
        order = ["Faridabad Express", "Delhi Express", "Ghaziabad Standard",
                 "Noida Standard", "Gurgaon Regular"]
        pos = [out.index(f"{i}. {n} - Priority") for i, n in enumerate(order, 1)]
        self.assertEqual(pos, sorted(pos))

    def test_manual(self):
        out = run_menu(["6", "2", "2", "X", "2", "10", "Y", "1", "5.5", "8"])
        self.assertIn("1. Y - Priority 1 - 5.5 km", out)
        self.assertIn("2. X - Priority 2 - 10 km", out)

    def test_bad_values_rejected(self):
        out = run_menu(["6", "2", "1", "X", "1", "nan", "8"])
        self.assertIn("Delivery skipped", out)
        out = run_menu(["6", "2", "1", "X", "1", "inf", "8"])
        self.assertIn("Delivery skipped", out)

    def test_both_versions_match(self):
        import random
        r = scalability_test.generate_requests(200)
        self.assertEqual(DeliveryScheduler.greedy_schedule(r),
                         DeliveryScheduler.greedy_schedule_optimized(r))


class T7_Performance(unittest.TestCase):
    def test_runtime(self):
        with patch.object(performance, "RUNS", 20):
            res = performance.run_performance_analysis(runs=20, verbose=False)
        self.assertEqual(set(res), {"Dijkstra", "BFS", "DFS", "Priority Queue", "Greedy Scheduling"})
        self.assertTrue(all(v > 0 for v in res.values()))

    def test_before_after(self):
        res = performance.compare_before_after(runs=20, verbose=False)
        self.assertEqual(set(res), {"Dijkstra", "BFS", "DFS", "Greedy Scheduling"})

    def test_scalability(self):
        res = scalability_test.run_scalability_test(sizes=[10, 100], runs=3, verbose=False)
        self.assertEqual(set(res), {10, 100})

    def test_sched_scalability(self):
        res = scalability_test.run_scheduling_scalability(sizes=[10, 100], runs=2, verbose=False)
        self.assertEqual(set(res), {10, 100})

    def test_disconnected(self):
        comps, route = scalability_test.disconnected_network_check(verbose=False)
        self.assertEqual(comps, 2)
        self.assertIsNone(route)

    def test_menu_each_option(self):
        out = run_menu(["7", "5", "7", "8"])
        self.assertIn("Disconnected Network Check", out)
        self.assertIn("Invalid choice", run_menu(["7", "99", "7", "8"]))

    def test_menu_all_and_charts(self):
        with patch.object(performance, "RUNS", 5), \
             patch.object(scalability_test, "GRAPH_SIZES", [10, 50]), \
             patch.object(scalability_test, "SCHEDULE_SIZES", [10, 50]):
            # shrink defaults captured at def-time
            with patch.object(performance.run_performance_analysis, "__defaults__", (None, 5, True)), \
                 patch.object(performance.compare_before_after, "__defaults__", (None, 5, True)), \
                 patch.object(scalability_test.run_scalability_test, "__defaults__", ([10, 50], 3, True)), \
                 patch.object(scalability_test.run_scheduling_scalability, "__defaults__", ([10, 50], 2, True)):
                out = run_menu(["7", "6", "7", "8"])
        for f in ("performance_analysis.png", "before_after_optimization.png",
                  "scalability_analysis.png", "optimized_route.png"):
            self.assertIn(f, out)


class Robustness(unittest.TestCase):
    def test_graph_rules(self):
        g = Graph()
        for bad in (0, -1, float("nan"), float("inf"), None):
            with self.assertRaises(ValueError): g.add_road("A", "B", bad)
        with self.assertRaises(ValueError): g.add_road("A", "A", 1)
        g.add_road("Gurugram", "Delhi", 5)
        self.assertEqual(g.get_locations(), ["Gurgaon", "Delhi"])

    def test_csv_bad_rows(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("source,destination,distance\nA,B,5\nBad,Row\nX,Y,abc\nP,Q,inf\n")
        try:
            with redirect_stdout(io.StringIO()) as o:
                g = load_network_from_csv(f.name)
            self.assertEqual(g.edge_count(), 1)
            self.assertIn("expected: source,destination,distance", o.getvalue())
        finally:
            os.remove(f.name)

    def test_menu_invalid_choice_and_eof(self):
        self.assertIn("Invalid choice. Please select between 1 and 8.", run_menu(["x", "8"]))
        run_menu([])                      # EOF at the prompt exits cleanly
        out = run_menu(["2", "Delhi"])    # EOF in the middle of an action
        self.assertIn("Thank you", out)

    def test_ctrl_c_at_menu(self):
        with patch("builtins.input", side_effect=KeyboardInterrupt), redirect_stdout(io.StringIO()) as o:
            app.main([], pause=False)
        self.assertIn("Thank you", o.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=1)
