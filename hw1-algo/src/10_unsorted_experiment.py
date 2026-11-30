"""自主实践 / 必做记录：二分查找“未排序翻车”实验。

运行：
    python src/10_unsorted_experiment.py

做法：在 1024 档有序利率表上随机抽 200 个表内目标，分别在
  ① 有序表（正常前提）② 完全打乱表 ③ 只交换首尾两档的“轻微扰动”表
上做二分查找，统计“找对 / 找错档位 / 没找到”的比例。
"""
from __future__ import annotations

import random
import sys

from binary_search import binary_search
from common import OUT_DIR, ROOT, dump_json, load_rates, savefig, setup_style


def evaluate(table, targets, label):
    """对一组目标执行二分，返回统计与明细。"""
    correct = wrong = missing = 0
    comparisons = 0
    details = []
    for t in targets:
        stats = {"comparisons": 0}
        idx = binary_search(table, t, stats)
        comparisons += stats["comparisons"]
        if idx < 0:
            missing += 1
            verdict = "未找到"
        elif table[idx] == t:
            correct += 1
            verdict = "正确"
        else:
            wrong += 1
            verdict = "找错档位"
        details.append(
            {
                "target": t,
                "index": idx,
                "value_at_index": table[idx] if idx >= 0 else None,
                "verdict": verdict,
                "comparisons": stats["comparisons"],
            }
        )
    total = len(targets)
    return {
        "label": label,
        "correct": correct,
        "wrong": wrong,
        "missing": missing,
        "hit_rate": correct / total,
        "mean_comparisons": comparisons / total,
        "details": details,
    }


def draw(results, demo_targets) -> None:
    import matplotlib.pyplot as plt
    import numpy as np

    setup_style()
    labels = [r["label"] for r in results]
    correct = [r["correct"] for r in results]
    wrong = [r["wrong"] for r in results]
    missing = [r["missing"] for r in results]

    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.bar(x, correct, 0.55, color="#2A9D8F", label="找对")
    ax.bar(x, wrong, 0.55, bottom=correct, color="#E08A1E", label="找错档位")
    ax.bar(x, missing, 0.55, bottom=np.array(correct) + np.array(wrong), color="#C0392B", label="没找到")
    for i, r in enumerate(results):
        ax.text(i, 205, f"命中率 {r['hit_rate'] * 100:.1f}%", ha="center", fontsize=10, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 235)
    ax.set_ylabel("200 次查询的结果数")
    ax.set_title("二分查找的前提实验：表有序才可靠（教学演示虚构数据）")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False, fontsize=9)
    savefig(fig, "fig_unsorted_fail.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("二分查找“未排序翻车”实验（200 次查询 × 三种表状态）")
    print("=" * 72)

    rates = load_rates("rates_1024.csv")
    rng = random.Random(42)
    targets = [rng.choice(rates) for _ in range(200)]

    shuffled = rates[:]
    rng2 = random.Random(2026)
    rng2.shuffle(shuffled)
    assert sorted(shuffled) == rates and shuffled != rates

    swapped = rates[::-1]  # 排反了：降序表

    results = [
        evaluate(rates, targets, "有序表（正常前提）"),
        evaluate(shuffled, targets, "完全打乱"),
        evaluate(swapped, targets, "降序表（排反了）"),
    ]

    print(f"\n{'表状态':<18} | {'找对':>4} | {'找错':>4} | {'没找到':>5} | {'命中率':>7} | {'平均比较次数':>10}")
    print("-" * 74)
    for r in results:
        print(
            f"{r['label']:<18} | {r['correct']:>4} | {r['wrong']:>4} | {r['missing']:>5} | "
            f"{r['hit_rate'] * 100:>6.1f}% | {r['mean_comparisons']:>10.2f}"
        )

    demo_targets = [2.25, 3.00, 3.75, 3.90, 4.25, 4.8075, 3.3333]
    print("\n逐条明细（教学演示虚构数据）：")
    print(f"{'目标利率':>9} | {'有序表下标':>9} | {'有序结果':>8} | {'打乱表下标':>9} | {'打乱表该位置的值':>14} | {'结论':>10}")
    print("-" * 88)
    demo_rows = []
    for t in demo_targets:
        s_sorted = {"comparisons": 0}
        s_shuffle = {"comparisons": 0}
        i1 = binary_search(rates, t, s_sorted)
        i2 = binary_search(shuffled, t, s_shuffle)
        if i1 < 0:
            r1 = "未找到"
        else:
            r1 = "正确" if rates[i1] == t else "错误"
        if i2 < 0:
            r2, val2 = "未找到", "—"
        else:
            val2 = f"{shuffled[i2]:.4f}%"
            r2 = "碰巧正确" if shuffled[i2] == t else "找错"
        print(f"{t:>8.4f}% | {i1:>9} | {r1:>8} | {i2:>9} | {val2:>14} | {r2:>10}")
        demo_rows.append(
            {
                "target": t,
                "sorted_index": i1,
                "sorted_verdict": r1,
                "shuffled_index": i2,
                "shuffled_value": val2,
                "shuffled_verdict": r2,
            }
        )

    print("\n读数说明：未排序时比较次数并没有变多（仍是 ~9.5 次），但结果大面积为错——")
    print("“跑得快”不等于“算得对”，二分的正确性完全依赖“有序”这个前提。")

    draw(results, demo_targets)
    dump_json(
        {
            "trials": 200,
            "results": [{k: v for k, v in r.items() if k != "details"} for r in results],
            "demo_rows": demo_rows,
        },
        "unsorted_experiment.json",
    )

    assert results[0]["hit_rate"] == 1.0
    assert results[1]["hit_rate"] < 0.5, "打乱后应大量出错"
    assert results[2]["hit_rate"] < 0.5, "降序表也应大量出错"


if __name__ == "__main__":
    sys.exit(main())
