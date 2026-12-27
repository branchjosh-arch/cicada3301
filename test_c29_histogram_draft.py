"""Synthetic C29 controls. Draft only; do not run before preregistration."""
import unittest
from c29_histogram_draft import compare_histograms

class HistogramControls(unittest.TestCase):
	def test_classification(self):
		cases = [
			({"0": 2, "1": 2}, [2, 2, 0, 0], "exact", []),
			({"0": 2, "1": 2}, [1, 3, 0, 0], "bounded", [(0, -1), (1, 1)]),
			({"0": 2, "1": 2}, [3, 1, 0, 0], "bounded", [(0, 1), (1, -1)]),
			({"0": 2, "1": 2}, [1, 2, 1, 0], "different", [(0, -1), (2, 1)]),
			({"0": 2, "1": 2}, [0, 4, 0, 0], "different", [(0, -2), (1, 2)]),
			({"0": 1, "2": 1}, [0, 1, 0, 1], "different", [(0, -1), (1, 1), (2, -1), (3, 1)]),
		]
		for report, replay, status, deltas in cases:
			with self.subTest(report=report, replay=replay):
				self.assertEqual(compare_histograms(report, replay, 4, sum(replay)), (status, deltas))

	def test_invalid_reports(self):
		reports = [{"00": 4}, {"4": 4}, {"-1": 4}, {"0": True}, {"0": 4.0}, {"0": -1}, [], {0: 4}]
		for report in reports:
			with self.subTest(report=report):
				self.assertRaises(ValueError, compare_histograms, report, [4, 0, 0, 0], 4, 4)

	def test_invalid_replays_and_totals(self):
		cases = [([4, 0, 0], 4, 4), ([4, 0, 0, 0], 4, 5),
			([True, 3, 0, 0], 4, 4), ([5, -1, 0, 0], 4, 4),
			((4, 0, 0, 0), 4, 4), ([4, 0, 0, 0], True, 4),
			([4, 0, 0, 0], 4, True)]
		for replay, bins, total in cases:
			with self.subTest(replay=replay, bins=bins, total=total):
				self.assertRaises(ValueError, compare_histograms, {"0": 4}, replay, bins, total)
