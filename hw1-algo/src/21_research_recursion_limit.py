"""独立研究②：sys.setrecursionlimit 是干什么的？合并排序 10 万元素会撞上限吗？

运行：
    python src/21_research_recursion_limit.py

结论：递归上限限制的是“调用栈帧数”，合并排序的栈深只有 ceil(log₂n)；
      10 万元素只需 17 层，远低于默认 1000，不会撞上限。
      真正会撞上限的是“线性递归”（如未优化的斐波那契），不是归并排序。
"""
from __future__ import annotations

import math
import sys
import time

from common import dump_json, make_array, setup_style
from merge_sort import merge_sort_count


def try_sort(n: int):
    arr = make_array(n, seed=n)
    start = time.perf_counter()
    out, comparisons, depth = merge_sort_count(arr)
    elapsed = time.perf_counter() - start
    assert out == sorted(arr)
    return {"n": n, "depth": depth, "comparisons": comparisons, "seconds": round(elapsed, 4), "error": None}


def main() -> None:
    setup_style()
    print("=" * 72)
    print("独立研究②：sys.setrecursionlimit 与 10 万元素合并排序")
    print("=" * 72)

    original = sys.getrecursionlimit()
    print(f"当前递归上限 sys.getrecursionlimit() = {original}")
    print(f"Python 版本：{sys.version.split()[0]}")

    result = try_sort(100_000)
    print(f"\n默认上限下排序 100,000 个元素：成功")
    print(f"  最大递归深度 = {result['depth']} 层，ceil(log₂100000) = {math.ceil(math.log2(100_000))}")
    print(f"  比较次数 = {result['comparisons']:,}，用时 = {result['seconds']:.3f}s")
    print("  结论：10 万元素不会撞上限（17 层 << 1000 层）")

    # 把上限故意调低，验证“上限约束的是栈深，不是数据量”
    low_limit = 15
    print(f"\n故意把上限调到 {low_limit}，再排序 8000 个元素：", end="")
    sys.setrecursionlimit(low_limit)
    low_result = "未触发（意外）"
    try:
        try_sort(8000)
    except RecursionError:
        low_result = "触发 RecursionError"
        print(low_result)
    finally:
        sys.setrecursionlimit(original)
    assert low_result == "触发 RecursionError"

    # 上限 100：仍然可以排 10 万元素，因为只需要 17 层
    print("\n把上限调到 100，再排序 100,000 个元素：", end="")
    sys.setrecursionlimit(100)
    try:
        r100 = try_sort(100_000)
        print(f"成功（深度 {r100['depth']} 层 < 100）")
    finally:
        sys.setrecursionlimit(original)

    print(f"\n已恢复递归上限为 {sys.getrecursionlimit()}")
    print("\n一句话结论：setrecursionlimit 改的是“允许压多少层栈帧”，")
    print("合并排序的层数是 log₂n（10 万元素 17 层），所以撞不到默认上限；")
    print("只有“每层只减少 1 个元素”的线性递归才会需要 O(n) 层栈。")

    dump_json(
        {
            "python_version": sys.version.split()[0],
            "default_limit": original,
            "n_100k": result,
            "low_limit": low_limit,
            "low_limit_result": low_result,
            "limit_100_n_100k": r100,
        },
        "research_recursion_limit.json",
    )


if __name__ == "__main__":
    sys.exit(main())
