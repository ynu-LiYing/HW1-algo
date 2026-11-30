"""独立研究①：减治（decrease-and-conquer）与分治的区别，并实测量级差异。

运行：
    python src/20_research_decrease_vs_divide.py

结论先行：
- 分治：把问题切成两个（或多个）子问题，分别求解，再把答案“合并”（合并排序）。
- 减治：每步只保留一个子问题，直接丢掉其余部分，不需要合并步骤（二分查找）。
- 二分查找属于减治（每次砍掉一半，只解决剩下的一半）。
"""
from __future__ import annotations

import random
import sys

from binary_search import binary_search, sequential_search
from common import OUT_DIR, ROOT, dump_json, savefig, setup_style

SIZES = [16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192]


def measure(n: int, rng: random.Random, trials: int = 100):
    values = [2 * i for i in range(n)]          # 严格升序、无重复
    present = [rng.choice(values) for _ in range(trials)]
    absent = [2 * rng.randrange(n) + 1 for _ in range(trials)]  # 奇数一定不在表内

    def mean_bin(targets):
        total = 0
        for t in targets:
            s = {"comparisons": 0}
            binary_search(values, t, s)
            total += s["comparisons"]
        return total / len(targets)

    def mean_seq(targets):
        total = 0
        for t in targets:
            s = {"comparisons": 0}
            sequential_search(values, t, s)
            total += s["comparisons"]
        return total / len(targets)

    return {
        "n": n,
        "binary_present": round(mean_bin(present), 2),
        "sequential_present": round(mean_seq(present), 2),
        "binary_absent": round(mean_bin(absent), 2),
        "sequential_absent": round(mean_seq(absent), 2),
    }


def draw(rows) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    setup_style()
    n = np.array([r["n"] for r in rows])
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.loglog(n, [r["sequential_present"] for r in rows], "o-", color="#C0392B", linewidth=2, label="顺序查找（命中）")
    ax.loglog(n, [r["binary_present"] for r in rows], "s-", color="#1F6FB2", linewidth=2, label="二分查找（命中）")
    ax.loglog(n, n / 2, ":", color="#C0392B", alpha=0.5, label="≈n/2 参考线")
    ax.loglog(n, np.log2(n), ":", color="#1F6FB2", alpha=0.5, label="≈log2(n) 参考线")
    ax.set_xlabel("数据规模 n（对数轴）")
    ax.set_ylabel("平均比较次数（对数轴）")
    ax.set_title("减治的威力：顺序查找 O(n) vs 二分查找 O(log n)（教学演示虚构数据）")
    ax.legend(fontsize=8.5)
    savefig(fig, "fig_search_comparisons.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("独立研究①：减治 vs 分治（附顺序查找 / 二分查找实测量级对比）")
    print("=" * 72)

    print("\n一句话区别：")
    print("  分治 = 切成多个子问题 → 分别解决 → 合并答案（合并排序，T(n)=2T(n/2)+O(n)）；")
    print("  减治 = 每步丢掉一部分，只留一个子问题 → 不需要合并（二分查找，T(n)=T(n/2)+O(1)）。")
    print("  判定：二分查找只有“分解/缩小”，没有“合并”，所以属于减治（减半治之）。")

    rng = random.Random(7)
    rows = [measure(n, rng) for n in SIZES]

    print(f"\n{'n':>6} | {'顺序(命中)':>10} | {'二分(命中)':>10} | {'顺序(未命中)':>12} | {'二分(未命中)':>12} | {'提速':>7}")
    print("-" * 82)
    for r in rows:
        print(
            f"{r['n']:>6} | {r['sequential_present']:>10.1f} | {r['binary_present']:>10.2f} | "
            f"{r['sequential_absent']:>12.1f} | {r['binary_absent']:>12.2f} | "
            f"{r['sequential_present'] / r['binary_present']:>6.1f}x"
        )

    last = rows[-1]
    print(
        f"\nn=8192 时：二分平均 {last['binary_present']:.2f} 次，顺序平均 {last['sequential_present']:.1f} 次，"
        f"相差 {last['sequential_present'] / last['binary_present']:.0f} 倍；"
        f"n 再翻倍，二分只多 1 次，顺序查找要多约 n/2 次。"
    )

    draw(rows)
    dump_json({"rows": rows}, "research_decrease_vs_divide.json")


if __name__ == "__main__":
    sys.exit(main())
