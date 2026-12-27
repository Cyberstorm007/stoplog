# Cyberstorm007 | github.com/Cyberstorm007
import unittest
from stoplog import summarize


def at(h):
    return f"2026-01-01T{h:02d}:00Z"


def report(*ranges):
    rows = [("A", at(a), at(b)) for a, b in ranges]
    return summarize(rows, at(5), at(15), ["A"])["equipment"]["A"]


class Availability(unittest.TestCase):
    def test_overlaps(self):
        self.assertEqual(report((7, 10), (6, 8), (7, 8))["downtime_seconds"], 14400)

    def test_touching(self):
        self.assertEqual(report((5, 7), (7, 8))["outages"], 1)

    def test_window(self):
        self.assertEqual(report((1, 6), (14, 18))["availability_percent"], 80)

    def test_excluded(self):
        self.assertEqual(report((2, 5), (15, 18))["outages"], 0)

    def test_empty(self):
        self.assertEqual(report()["availability_percent"], 100)

    def test_offset(self):
        rows = [("A", at(5), "2026-01-01T11:30+05:30")]
        self.assertEqual(summarize(rows, at(5), at(6))["equipment"]["A"]["availability_percent"], 0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            report((10, 8))
        with self.assertRaises(ValueError):
            summarize([], at(5), at(5))


class AdditionalCoverage(unittest.TestCase):
    def test_overlap(self):
        from stoplog import concurrent
        rows = [("A",at(1),at(4)), ("A",at(1),at(3)), ("B",at(2),at(5))]
        result = summarize(rows, at(0), at(6))
        self.assertEqual(concurrent(result["equipment"], 2)["affected_seconds"], 7200)

    def test_touch(self):
        from stoplog import concurrent
        result = summarize([("A",at(1),at(2)), ("B",at(2),at(3))], at(0), at(4))
        self.assertEqual(concurrent(result["equipment"], 2)["peak_assets"], 1)
