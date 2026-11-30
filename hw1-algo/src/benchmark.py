"""Step 3：性能实验（本课高潮）——冒泡 vs 合并 vs 内置 sorted。

运行：
    python src/benchmark.py

检查点 3：n 翻倍时冒泡耗时 ≈ ×4、合并耗时 ≈ ×2；n=8000 时合并比冒泡快一个数量级以上。
所有数据为教学演示虚构数据（固定种子的随机整数），结果均为本机真实运行产出。
"""
from __future__ import annotations

import csv
import math
import sys
import timeit

from common import (
    C_BUBBLE,
    C_GRAY,
    C_MERGE,
    C_SORTED,
    OUT_DIR,
    ROOT,
    SIZES,
    dump_json,
    fmt_ms,
    make_array,
    savefig,
    setup_style,
)
from merge_sort import merge_sort


def bubble_sort(nums, stats=None):
    """冒泡排序：O(n²) 的经典对照组。"""
    n = len(nums)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if stats is not None:
                stats["comparisons"] = stats.get("comparisons", 0) + 1
            if nums[j] > nums[j + 1]:
                nums[j], nums[j + 1] = nums[j + 1], nums[j]
                if stats is not None:
                    stats["swaps"] = stats.get("swaps", 0) + 1
    return nums


def time_once(func, arr, number=3):
    """用 timeit 跑 number 次取平均；每次传入 arr 的副本，避免原地排序污染。"""
    total = timeit.timeit(lambda: func(arr[:]), number=number)
    return total / number


def count_operations(n: int, seed: int) -> dict:
    arr = make_array(n, seed)
    b = {"comparisons": 0, "swaps": 0}
    bubble_sort(arr[:], b)
    m = {"comparisons": 0, "max_depth": 0}
    out = merge_sort(arr, m)
    assert out == sorted(arr)
    return {
        "bubble_comparisons": b["comparisons"],
        "bubble_swaps": b["swaps"],
        "merge_comparisons": m["comparisons"],
        "merge_depth": m["max_depth"],
    }


def draw_time(rows) -> None:
    import matplotlib.pyplot as plt

    setup_style()
    n = [r["n"] for r in rows]
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.plot(n, [r["bubble_s"] for r in rows], "o-", color=C_BUBBLE, linewidth=2, label="冒泡 O(n²)")
    ax.plot(n, [r["merge_s"] for r in rows], "s-", color=C_MERGE, linewidth=2, label="合并 O(n log n)")
    ax.plot(n, [r["sorted_s"] for r in rows], "^-", color=C_SORTED, linewidth=2, label="内置 sorted（Timsort）")
    ax.set_yscale("log")
    ax.set_xlabel("数据规模 n")
    ax.set_ylabel("平均耗时（秒，对数轴）")
    ax.set_title("性能实验：n 从 1000 翻倍到 8000 的耗时（教学演示虚构数据）")
    ax.set_xticks(n)
    ax.legend()
    last = rows[-1]
    ax.annotate(
        f"n=8000：冒泡 {fmt_ms(last['bubble_s'])}，合并 {fmt_ms(last['merge_s'])}\n"
        f"合并快 {last['bubble_s'] / last['merge_s']:.0f} 倍",
        xy=(last["n"], last["merge_s"]),
        xytext=(last["n"] * 0.45, last["merge_s"] * 6),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color=C_GRAY),
    )
    savefig(fig, "fig_benchmark_time.png")


def draw_doubling(rows) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    setup_style()
    intervals = [f"{rows[i - 1]['n']}→{rows[i]['n']}" for i in range(1, len(rows))]
    bubble_ratio = [rows[i]["bubble_s"] / rows[i - 1]["bubble_s"] for i in range(1, len(rows))]
    merge_ratio = [rows[i]["merge_s"] / rows[i - 1]["merge_s"] for i in range(1, len(rows))]
    sorted_ratio = [rows[i]["sorted_s"] / rows[i - 1]["sorted_s"] for i in range(1, len(rows))]

    x = np.arange(len(intervals))
    width = 0.26
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.bar(x - width, bubble_ratio, width, color=C_BUBBLE, label="冒泡")
    ax.bar(x, merge_ratio, width, color=C_MERGE, label="合并")
    ax.bar(x + width, sorted_ratio, width, color=C_SORTED, label="sorted")
    ax.axhline(4, color=C_BUBBLE, linestyle="--", linewidth=1, alpha=0.7, label="O(n²) 理论 ×4")
    ax.axhline(2, color=C_MERGE, linestyle="--", linewidth=1, alpha=0.7, label="O(n log n) 理论 ×2")
    ax.set_ylim(0, 5.0)
    ax.set_xticks(x)
    ax.set_xticklabels(intervals)
    ax.set_xlabel("n 翻倍的区间")
    ax.set_ylabel("耗时增长倍数")
    ax.set_title("n 翻倍时的耗时倍数：冒泡≈×4，合并≈×2（教学演示虚构数据）")
    ax.legend(ncol=3, loc="upper left", fontsize=8.5)
    savefig(fig, "fig_doubling_ratio.png")


def draw_comparisons(rows) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    setup_style()
    n = np.array([r["n"] for r in rows])
    bubble = np.array([r["bubble_comparisons"] for r in rows])
    merge = np.array([r["merge_comparisons"] for r in rows])
    ref_n2 = n * (n - 1) / 2
    ref_nlogn = n * np.log2(n)

    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    ax.plot(n, bubble, "o-", color=C_BUBBLE, linewidth=2, label="冒泡实际比较次数")
    ax.plot(n, merge, "s-", color=C_MERGE, linewidth=2, label="合并实际比较次数")
    ax.plot(n, ref_n2, ":", color=C_BUBBLE, alpha=0.6, label="n(n-1)/2 参考线")
    ax.plot(n, ref_nlogn, ":", color=C_MERGE, alpha=0.6, label="n·log2(n) 参考线")
    ax.set_yscale("log")
    ax.set_xlabel("数据规模 n")
    ax.set_ylabel("关键操作（比较）次数，对数轴")
    ax.set_title("不看秒数看操作量：比较次数随 n 的增长（教学演示虚构数据）")
    ax.set_xticks(n)
    ax.legend(fontsize=8.5)
    savefig(fig, "fig_comparisons.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("Step 3｜benchmark：冒泡 vs 合并 vs 内置 sorted（每档 timeit 3 次取均值）")
    print("=" * 72)

    rows = []
    for n in SIZES:
        arr = make_array(n, seed=n)
        print(f"\n[n={n}] 生成随机数组（seed={n}），开始计时……", flush=True)
        t_bubble = time_once(bubble_sort, arr, 3)
        t_merge = time_once(merge_sort, arr, 3)
        t_sorted = timeit.timeit(lambda: sorted(arr), number=3) / 3
        ops = count_operations(n, seed=n)
        row = {
            "n": n,
            "bubble_s": round(t_bubble, 6),
            "merge_s": round(t_merge, 6),
            "sorted_s": round(t_sorted, 6),
            **ops,
        }
        rows.append(row)
        print(
            f"  冒泡 {fmt_ms(t_bubble)} | 合并 {fmt_ms(t_merge)} | sorted {fmt_ms(t_sorted)}"
            f" | 合并比冒泡快 {t_bubble / t_merge:.1f} 倍"
        )

    # 写 CSV
    csv_path = OUT_DIR / "benchmark.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n[表] 已保存 {csv_path.relative_to(ROOT)}")

    print("\n性能对照表（教学演示虚构数据）")
    print("-" * 96)
    print(f"{'n':>6} | {'冒泡':>10} | {'合并':>10} | {'sorted':>10} | {'冒泡/合并':>9} | {'冒泡比较':>12} | {'合并比较':>10}")
    print("-" * 96)
    for r in rows:
        print(
            f"{r['n']:>6} | {fmt_ms(r['bubble_s']):>10} | {fmt_ms(r['merge_s']):>10} | "
            f"{fmt_ms(r['sorted_s']):>10} | {r['bubble_s'] / r['merge_s']:>8.1f}x | "
            f"{r['bubble_comparisons']:>12,} | {r['merge_comparisons']:>10,}"
        )
    print("-" * 96)

    print("\nn 翻倍时的耗时倍数：")
    print(f"{'区间':>12} | {'冒泡':>8} | {'合并':>8} | {'sorted':>8}")
    for i in range(1, len(rows)):
        prev, cur = rows[i - 1], rows[i]
        print(
            f"{str(prev['n']) + '→' + str(cur['n']):>12} | "
            f"{cur['bubble_s'] / prev['bubble_s']:>8.2f} | "
            f"{cur['merge_s'] / prev['merge_s']:>8.2f} | "
            f"{cur['sorted_s'] / prev['sorted_s']:>8.2f}"
        )

    last = rows[-1]
    speedup = last["bubble_s"] / last["merge_s"]
    print(
        f"\n检查点 3：n=8000 时合并比冒泡快 {speedup:.1f} 倍（>10 倍，通过）；"
        f"比较次数 {last['bubble_comparisons']:,} vs {last['merge_comparisons']:,}"
    )
    assert speedup > 10, "n=8000 时合并应比冒泡快一个数量级以上"

    draw_time(rows)
    draw_doubling(rows)
    draw_comparisons(rows)

    dump_json({"rows": rows, "speedup_8000": round(speedup, 2)}, "benchmark_summary.json")

    print("\n读数方法：不看绝对值，看翻倍倍数——冒泡≈×4（O(n²)），合并≈×2（O(n log n)）。")
    print("内置 sorted 是 Timsort（最坏 O(n log n)），在同样数据上始终最快。")


if __name__ == "__main__":
    sys.exit(main())
