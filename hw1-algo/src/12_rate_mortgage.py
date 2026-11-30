"""自主实践③：用二分查找在自制 100 档利率表中找“月供最接近 5000 的利率”。

运行：
    python src/12_rate_mortgage.py

场景：贷款 100 万元、30 年、等额本息。月供随利率单调递增，
因此“月供数组”本身就是一个有序表，可以对它做二分。
数据为教学演示虚构数据，不是真实银行报价。
"""
from __future__ import annotations

import sys

from binary_search import binary_search_closest
from common import dump_json, load_mortgage_table, savefig, setup_style


def monthly_payment(principal: float, annual_rate_percent: float, years: int) -> float:
    r = annual_rate_percent / 100 / 12
    n = years * 12
    if r == 0:
        return principal / n
    return principal * r * (1 + r) ** n / ((1 + r) ** n - 1)


def sequential_closest(values, target):
    """顺序扫描找最接近值的下标（对照用）。"""
    best = 0
    comparisons = 0
    for i, value in enumerate(values):
        comparisons += 1
        if abs(value - target) < abs(values[best] - target):
            best = i
    return best, comparisons


def draw(rows, chosen, target=5000.0) -> None:
    import matplotlib.pyplot as plt

    setup_style()
    rates = [r["rate_percent"] for r in rows]
    payments = [r["monthly_payment"] for r in rows]

    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.plot(rates, payments, color="#1F6FB2", linewidth=2, label="月供（100 万 / 30 年 / 等额本息）")
    ax.axhline(target, color="#C0392B", linestyle="--", linewidth=1.2, label="目标月供 5000 元")
    ax.scatter(
        [chosen["rate_percent"]],
        [chosen["monthly_payment"]],
        s=90,
        color="#E08A1E",
        zorder=5,
        label=f"最接近：{chosen['rate_percent']:.2f}% → {chosen['monthly_payment']:.2f} 元",
    )
    ax.annotate(
        f"{chosen['rate_percent']:.2f}% → {chosen['monthly_payment']:.2f} 元\n"
        f"与 5000 相差 {abs(chosen['monthly_payment'] - target):.2f} 元",
        xy=(chosen["rate_percent"], chosen["monthly_payment"]),
        xytext=(chosen["rate_percent"] - 1.6, chosen["monthly_payment"] + 180),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="#6B7280"),
    )
    ax.set_xlabel("年利率（%）")
    ax.set_ylabel("月供（元）")
    ax.set_title("月供随利率单调递增：对“月供数组”做二分（教学演示虚构数据）")
    ax.legend(fontsize=8.4, loc="upper left")
    savefig(fig, "fig_mortgage_rate.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("自主实践③：100 档利率表找“月供最接近 5000”的利率")
    print("=" * 72)

    rows = load_mortgage_table("rates_100.csv")
    assert len(rows) == 100
    print(f"利率表：{len(rows)} 档，{rows[0]['rate_percent']:.2f}% ~ {rows[-1]['rate_percent']:.2f}%")

    # 复核 CSV 中的月供与公式一致（防止维护数据时写错）
    for r in rows:
        calc = monthly_payment(1_000_000, r["rate_percent"], 30)
        assert abs(calc - r["monthly_payment"]) < 0.01, (r, calc)
    print("月供复核：100 档全部与等额本息公式一致（误差 < 0.01 元）✓")

    payments = [r["monthly_payment"] for r in rows]
    assert all(payments[i] < payments[i + 1] for i in range(len(payments) - 1))
    print("单调性检查：月供随利率严格递增，可安全二分 ✓")

    stats = {"comparisons": 0, "neighbor_checks": 0}
    idx = binary_search_closest(payments, 5000.0, stats)
    seq_idx, seq_count = sequential_closest(payments, 5000.0)
    assert idx == seq_idx, (idx, seq_idx)

    chosen = rows[idx]
    print(f"\n二分结果：第 {idx + 1} 档，年利率 {chosen['rate_percent']:.2f}%，"
          f"月供 {chosen['monthly_payment']:.2f} 元，与 5000 元相差 "
          f"{abs(chosen['monthly_payment'] - 5000):.2f} 元")
    print(f"二分定位比较次数：{stats['comparisons']}（≤7，log2(100)≈6.64）；"
          f"另加 {stats['neighbor_checks']} 次邻档核对")
    assert stats["comparisons"] <= 7
    print(f"顺序扫描对照：同样得到第 {seq_idx + 1} 档，但需要 {seq_count} 次比较")

    print("\n选中档位附近（教学演示虚构数据）：")
    print(f"{'档位':>4} | {'年利率':>7} | {'月供(元)':>10} | {'与5000相差':>10}")
    for i in range(max(0, idx - 2), min(len(rows), idx + 3)):
        mark = " ←" if i == idx else ""
        print(
            f"{i + 1:>4} | {rows[i]['rate_percent']:>6.2f}% | {rows[i]['monthly_payment']:>10.2f} | "
            f"{abs(rows[i]['monthly_payment'] - 5000):>10.2f}{mark}"
        )

    # 校验：相邻档位的月供都比选中档离 5000 更远
    for j in (idx - 1, idx + 1):
        if 0 <= j < len(rows):
            assert abs(rows[j]["monthly_payment"] - 5000) >= abs(chosen["monthly_payment"] - 5000)

    draw(rows, chosen)
    dump_json(
        {
            "selected_index": idx,
            "selected_rate_percent": chosen["rate_percent"],
            "selected_payment": chosen["monthly_payment"],
            "gap_to_5000": round(abs(chosen["monthly_payment"] - 5000), 2),
            "binary_comparisons": stats["comparisons"],
            "neighbor_checks": stats["neighbor_checks"],
            "sequential_comparisons": seq_count,
            "rows": rows,
        },
        "mortgage_summary.json",
    )

    print("\n结论：二分的“有序”不限于数字本身——只要目标函数单调（月供随利率递增），")
    print("      就能对函数值二分：7 次定位 + 2 次邻档核对，替代最多 100 次顺序扫描。")


if __name__ == "__main__":
    sys.exit(main())
