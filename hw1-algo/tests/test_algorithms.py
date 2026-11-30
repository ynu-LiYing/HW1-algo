"""HW1 单元测试：验证三大算法在边界与随机用例上的正确性。

运行（仓库根目录）：
    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import pathlib
import random
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from benchmark import bubble_sort  # noqa: E402
from binary_search import binary_search  # noqa: E402
from common import load_rates  # noqa: E402
from merge_sort import merge_sort, merge_sort_count  # noqa: E402


class TestMergeSort(unittest.TestCase):
    def test_edge_cases(self):
        cases = [
            ([], []),
            ([1], [1]),
            ([2, 1], [1, 2]),
            ([2, 2, 1, 1, 0], [0, 1, 1, 2, 2]),
            ([-5, 3, -1, 0], [-5, -1, 0, 3]),
        ]
        for raw, want in cases:
            self.assertEqual(merge_sort(raw), want)

    def test_random_against_builtin(self):
        rng = random.Random(12345)
        for _ in range(500):
            n = rng.randint(0, 80)
            arr = [rng.randint(-30, 30) for _ in range(n)]
            self.assertEqual(merge_sort(arr), sorted(arr))

    def test_input_not_mutated(self):
        arr = [5, 1, 4]
        merge_sort(arr)
        self.assertEqual(arr, [5, 1, 4])

    def test_depth_8000(self):
        _, _, depth = merge_sort_count(list(range(8000, 0, -1)))
        self.assertEqual(depth, 13)


class TestBubbleSort(unittest.TestCase):
    def test_random_against_builtin(self):
        rng = random.Random(999)
        for _ in range(50):
            arr = [rng.randint(-10, 10) for _ in range(rng.randint(0, 30))]
            self.assertEqual(bubble_sort(arr[:]), sorted(arr))


class TestBinarySearch(unittest.TestCase):
    def test_all_rates_found(self):
        rates = load_rates("rates_1024.csv")
        for value in rates:
            stats = {"comparisons": 0}
            idx = binary_search(rates, value, stats)
            self.assertGreaterEqual(idx, 0)
            self.assertEqual(rates[idx], value)
            self.assertLessEqual(stats["comparisons"], 11)

    def test_checkpoint_375(self):
        rates = load_rates("rates_1024.csv")
        stats = {"comparisons": 0}
        idx = binary_search(rates, 3.75, stats)
        self.assertEqual(idx, 600)
        self.assertEqual(stats["comparisons"], 10)

    def test_absent_value(self):
        rates = load_rates("rates_1024.csv")
        self.assertEqual(binary_search(rates, 3.3333), -1)

    def test_empty(self):
        self.assertEqual(binary_search([], 1.0), -1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
