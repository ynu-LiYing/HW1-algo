"""自主实践①：给 merge_sort 加递归深度打印，观察 8000 元素的递归树深度。

运行：
    python src/11_recursion_depth.py

预期：8000 元素的递归深度 ≈ 13，因为 ceil(log₂8000) ≈ 13，而不是 8000。
"""
from __future__ import annotations

import csv
import math
import sys
import time

from common import OUT_DIR, ROOT, dump_json, make_array, savefig, setup_style
from merge_sort import merge_sort_count

SIZES = [100, 500, 1000, 2000, 4000, 8000, 16000, 32000, 64000, 100_000]


def draw(rows) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    setup_style()
    n = np.array([r["n"] for r in rows])
    depth = np.array([r["depth"] for r in rows])

    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.plot(n, depth, "o-", color="#1F6FB2", linewidth=2, label="实测最大递归深度")
    ax.plot(n, np.ceil(np.log2(n)), "--", color="#E08A1E", linewidth=1.4, label="ceil(log2(n)) 参考线")
    ax.set_xscale("log", base=2)
    ax.set_xticks(n)
    ax.set_xticklabels([str(x) for x in n], rotation=35, fontsize=8)
    ax.set_xlabel("数据规模 n（对数轴）")
    ax.set_ylabel("最大递归深度（层）")
    ax.set_title("合并排序的递归深度只随 log2(n) 增长（教学演示虚构数据）")
    ax.legend()
    target = [r for r in rows if r["n"] == 8000][0]
    ax.annotate(
        f"n=8000 → {target['depth']} 层\nlog2(8000) ≈ 12.97",
        xy=(8000, target["depth"]),
        xytext=(1200, 15.6),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="#6B7280"),
    )
    savefig(fig, "fig_recursion_depth.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("自主实践①：合并排序的递归深度（n=100 ~ 100000）")
    print("=" * 72)

    rows = []
    for n in SIZES:
        arr = make_array(n, seed=n)
        start = time.perf_counter()
        out, comparisons, depth = merge_sort_count(arr)
        elapsed = time.perf_counter() - start
        assert out == sorted(arr)
        expect = math.ceil(math.log2(n))
        rows.append(
            {
                "n": n,
                "depth": depth,
                "ceil_log2": expect,
                "comparisons": comparisons,
                "seconds": round(elapsed, 4),
            }
        )
        print(
            f"n={n:>6}  最大深度={depth:>2} 层  ceil(log₂n)={expect:>2}  "
            f"比较次数={comparisons:>9,}  用时={elapsed:>6.3f}s"
        )
        assert depth == expect, f"n={n} 深度 {depth} != {expect}"

    csv_path = OUT_DIR / "recursion_depth.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\n[表] 已保存 {csv_path.relative_to(ROOT)}")

    target = [r for r in rows if r["n"] == 8000][0]
    print(f"\n检查点：8000 元素的递归深度 = {target['depth']}（≈13，通过）")
    print("为什么：每切一刀规模减半，8000→4000→2000→1000→500→250→125→63→32→16→8→4→2→1，")
    print("        一共 13 层；递归深度是“树高”，不是“元素个数”。")

    draw(rows)
    dump_json({"rows": rows, "depth_8000": target["depth"]}, "recursion_depth_summary.json")


if __name__ == "__main__":
    sys.exit(main())
