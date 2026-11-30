"""Step 2：二分查找（减治）与 1024 档利率表检查点。

运行：
    python src/binary_search.py

检查点 2：在 1024 档模拟利率表中找 3.75%，返回正确档位，比较次数 ≤ 10。
"""
from __future__ import annotations

import sys

from common import DATA_DIR, OUT_DIR, ROOT, dump_json, load_rates, savefig, setup_style


def binary_search(rates, target, stats=None):
    """在升序数组 rates 中查找 target，返回下标；找不到返回 -1。

    前提：rates 必须按升序排好。二分只保证在“有序”前提下正确，
    传入未排序数组时结果不可预测（见 10_unsorted_experiment.py）。
    """
    low, high = 0, len(rates) - 1
    while low <= high:
        if stats is not None:
            stats["comparisons"] = stats.get("comparisons", 0) + 1
        mid = (low + high) // 2
        if rates[mid] == target:
            return mid
        if rates[mid] < target:
            low = mid + 1       # 中间偏小：左半整体砍掉
        else:
            high = mid - 1      # 中间偏大：右半整体砍掉
    return -1


def binary_search_closest(values, target, stats=None):
    """在单调递增数组 values 中找“值最接近 target”的下标。

    二分先定位插入点，再比较插入点两侧，返回更接近的一侧。
    用于“月供最接近 5000 的利率”——月供随利率单调递增，因此可二分。
    """
    if not values:
        raise ValueError("values 不能为空")
    low, high = 0, len(values) - 1
    while low < high:
        if stats is not None:
            stats["comparisons"] = stats.get("comparisons", 0) + 1
        mid = (low + high) // 2
        if values[mid] < target:
            low = mid + 1
        else:
            high = mid
    best = low
    for cand in (low - 1, low + 1):
        if 0 <= cand < len(values):
            if stats is not None:
                stats["neighbor_checks"] = stats.get("neighbor_checks", 0) + 1
            if abs(values[cand] - target) < abs(values[best] - target):
                best = cand
    return best


def sequential_search(rates, target, stats=None):
    """顺序查找：只为对照，最坏/平均 O(n)。"""
    for i, value in enumerate(rates):
        if stats is not None:
            stats["comparisons"] = stats.get("comparisons", 0) + 1
        if value == target:
            return i
    return -1


def draw_halving() -> None:
    """画出二分查找每轮剩余候选档数（1024 → 512 → … → 1）。"""
    import matplotlib.pyplot as plt

    setup_style()
    remaining = [1024]
    while remaining[-1] > 1:
        remaining.append(max(1, remaining[-1] // 2))
    steps = list(range(len(remaining)))

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    bars = ax.bar(steps, remaining, color="#1F6FB2", width=0.6)
    for s, r in zip(steps, remaining):
        ax.text(s, r + 18, str(r), ha="center", fontsize=8.5)
    bars[-1].set_color("#2A9D8F")
    ax.set_xticks(steps)
    ax.set_xlabel("第 k 次比较（砍一刀）")
    ax.set_ylabel("剩余候选档数")
    ax.set_title("二分查找：1024 档在 10 次比较内锁定（教学演示）")
    ax.annotate(
        "10 次 = log2(1024)\n顺序查找最多 1024 次",
        xy=(len(steps) - 1, 1),
        xytext=(len(steps) - 4.2, 420),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="#C0392B"),
        color="#C0392B",
    )
    savefig(fig, "fig_binary_search_1024.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("Step 2｜二分查找：1024 档模拟利率表（检查点 2）")
    print("=" * 72)

    rates = load_rates("rates_1024.csv")
    assert len(rates) == 1024 and all(rates[i] < rates[i + 1] for i in range(len(rates) - 1))
    print(f"利率表：{len(rates)} 档，{rates[0]:.4f}% ~ {rates[-1]:.4f}%，严格升序 ✓")

    target = 3.75
    stats = {"comparisons": 0}
    idx = binary_search(rates, target, stats)
    print(f"查找目标：{target:.4f}%")
    print(f"返回下标：{idx}（表中第 {idx + 1} 档），比较次数：{stats['comparisons']}")
    assert idx == 600, f"3.75% 应在下标 600，实际 {idx}"
    assert rates[idx] == target
    assert stats["comparisons"] <= 10, f"比较次数应 ≤10，实际 {stats['comparisons']}"
    print("检查点 2：通过（下标 600，共 10 次比较，≤10）")

    # 顺序查找对照
    seq_stats = {"comparisons": 0}
    seq_idx = sequential_search(rates, target, seq_stats)
    assert seq_idx == idx
    print(
        f"\n顺序查找对照：也定位到下标 {seq_idx}，但需要 {seq_stats['comparisons']} 次比较，"
        f"是二分的 {seq_stats['comparisons'] / stats['comparisons']:.1f} 倍"
    )

    # 全表逐个查找，统计二分比较次数的最大/平均
    counts = []
    for value in rates:
        s = {"comparisons": 0}
        pos = binary_search(rates, value, s)
        assert pos >= 0 and rates[pos] == value
        counts.append(s["comparisons"])
    print(f"\n对表内全部 1024 档逐一查找：最多 {max(counts)} 次，平均 {sum(counts) / len(counts):.2f} 次")

    # 找不到的情况
    s = {"comparisons": 0}
    miss = binary_search(rates, 3.3333, s)
    print(f"查找表外值 3.3333%：返回 {miss}（-1 表示未找到），比较 {s['comparisons']} 次")
    assert miss == -1

    draw_halving()
    dump_json(
        {
            "checkpoint2_index": idx,
            "checkpoint2_comparisons": stats["comparisons"],
            "sequential_comparisons": seq_stats["comparisons"],
            "max_comparisons_all": max(counts),
            "mean_comparisons_all": round(sum(counts) / len(counts), 4),
        },
        "binary_search_summary.json",
    )

    print("\n结论：二分查找每比较一次就砍掉一半候选，比较次数是 ⌈log₂n⌉ 量级；")
    print("      但它只在“有序”前提下成立，未排序数组会翻车（见 10_unsorted_experiment.py）。")


if __name__ == "__main__":
    sys.exit(main())
