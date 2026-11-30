"""Step 1：合并排序（分治三步完整样板）。

运行：
    python src/merge_sort.py

检查点 1：对 [8,3,5,1,9,2] 输出 [1, 2, 3, 5, 8, 9]，并指出哪几行是分解、哪几行是合并。
"""
from __future__ import annotations

import random
import sys

from common import OUT_DIR, ROOT, dump_json, make_array, savefig, setup_style


# ======================================================================
# 合并排序：严格按“分解 - 解决 - 合并”三段结构
# ======================================================================
def merge_sort(nums, stats=None, _depth=0):
    """合并排序。stats 用于统计比较次数与递归深度，不传则纯排序。"""
    if stats is not None:
        stats["calls"] = stats.get("calls", 0) + 1
        stats["max_depth"] = max(stats.get("max_depth", 0), _depth)

    # 基准情形：0 或 1 个元素天然有序，直接返回（递归的“刹车”）
    if len(nums) <= 1:
        return list(nums)

    # ---- 分解（Divide）：从中间切成两半 ----
    mid = len(nums) // 2
    left, right = nums[:mid], nums[mid:]

    # ---- 解决（Conquer）：递归排序两个小段 ----
    left_sorted = merge_sort(left, stats, _depth + 1)
    right_sorted = merge_sort(right, stats, _depth + 1)

    # ---- 合并（Combine）：两个有序段拼成一个有序段 ----
    return merge(left_sorted, right_sorted, stats)


def merge(a, b, stats=None):
    """双指针合并两个有序数组，时间 O(len(a)+len(b))。"""
    result = []
    i = j = 0
    while i < len(a) and j < len(b):
        if stats is not None:
            stats["comparisons"] = stats.get("comparisons", 0) + 1
        if a[i] <= b[j]:          # 取较小者入结果
            result.append(a[i])
            i += 1
        else:
            result.append(b[j])
            j += 1
    result.extend(a[i:])          # 残段必有序，直接接上
    result.extend(b[j:])
    return result


def merge_sort_count(nums) -> tuple[list[int], int, int]:
    """返回 (排序结果, 比较次数, 最大递归深度)。"""
    stats = {"comparisons": 0, "max_depth": 0, "calls": 0}
    out = merge_sort(nums, stats)
    return out, stats["comparisons"], stats["max_depth"]


def hand_trace_demo() -> list[str]:
    """为 [8,3,5,1,9,2] 打印每一次 merge 的输入与输出，便于人工核对。"""
    lines = []

    def _sort(arr, depth=0):
        if len(arr) <= 1:
            return list(arr)
        mid = len(arr) // 2
        left = _sort(arr[:mid], depth + 1)
        right = _sort(arr[mid:], depth + 1)
        merged = merge(left, right)
        lines.append(f"  合并 {left} + {right} -> {merged}")
        return merged

    result = _sort([8, 3, 5, 1, 9, 2])
    lines.append(f"  最终结果 -> {result}")
    return lines


def draw_merge_tree() -> None:
    """画出 [8,3,5,1,9,2] 的分解下行 / 合并上行示意图。"""
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    setup_style()
    demo = [8, 3, 5, 1, 9, 2]
    leaves = [[x] for x in demo]
    nodes = []  # (level, start, end, values)

    def build(start, end, level):
        values = demo[start:end]
        nodes.append((level, start, end, values))
        if end - start <= 1:
            return
        mid = (start + end) // 2
        build(start, mid, level + 1)
        build(mid, end, level + 1)

    build(0, len(demo), 0)
    max_level = max(n[0] for n in nodes)

    # 叶子节点等距排布，父节点居中于子节点
    leaf_width = 1.0
    leaf_x = [i * leaf_width for i in range(len(leaves))]
    pos = {}

    def center(level, start, end):
        return sum(leaf_x[start:end]) / (end - start)

    for level, start, end, values in nodes:
        pos[(level, start, end)] = center(level, start, end)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6))
    for ax, upward in zip(axes, (False, True)):
        ax.set_xlim(-0.8, len(leaves) - 0.2)
        ax.set_ylim(-max_level - 0.8, 0.8)
        ax.axis("off")
        for level, start, end, values in nodes:
            x = pos[(level, start, end)]
            y = -level
            width = max(0.55, (end - start) * 0.72)
            color = "#EAF2FA" if level == 0 else ("#F4F7FB" if level < max_level else "#E8F5EF")
            box = FancyBboxPatch(
                (x - width / 2, y - 0.22),
                width,
                0.44,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                linewidth=1.0,
                edgecolor="#3C6E9F" if not upward else "#2A9D8F",
                facecolor=color,
                zorder=2,
            )
            ax.add_patch(box)
            ax.text(
                x,
                y,
                "[" + ",".join(map(str, values)) + "]",
                ha="center",
                va="center",
                fontsize=8.2,
                zorder=3,
            )
            if end - start > 1:
                mid = (start + end) // 2
                for child in ((start, mid), (mid, end)):
                    cx = pos[(level + 1, child[0], child[1])]
                    if upward:
                        arrow = FancyArrowPatch(
                            (cx, -(level + 1) + 0.24),
                            (x, y - 0.26),
                            arrowstyle="-|>",
                            mutation_scale=8,
                            linewidth=1.0,
                            color="#2A9D8F",
                            zorder=1,
                        )
                    else:
                        arrow = FancyArrowPatch(
                            (x, y - 0.24),
                            (cx, -(level + 1) + 0.26),
                            arrowstyle="-|>",
                            mutation_scale=8,
                            linewidth=1.0,
                            color="#3C6E9F",
                            zorder=1,
                        )
                    ax.add_patch(arrow)
        ax.set_title("分解（Divide + Conquer 下行）" if not upward else "合并（Combine 上行）", fontsize=11)

    fig.suptitle("合并排序的分解-合并树：以 [8,3,5,1,9,2] 为例（教学演示）", fontsize=12)
    fig.tight_layout()
    savefig(fig, "fig_merge_tree.png")


def main() -> None:
    setup_style()
    print("=" * 72)
    print("Step 1｜合并排序：分治三步 + 检查点 1")
    print("=" * 72)

    demo = [8, 3, 5, 1, 9, 2]
    result = merge_sort(demo)
    expected = [1, 2, 3, 5, 8, 9]
    print(f"输入      : {demo}")
    print(f"merge_sort: {result}")
    assert result == expected, f"检查点 1 失败：{result} != {expected}"
    print("检查点 1：通过（输出 [1, 2, 3, 5, 8, 9]）")

    print("\n分解-合并过程（每次 merge 的实际输入/输出）：")
    for line in hand_trace_demo():
        print(line)

    print("\n边界用例：")
    cases = [
        ([], []),
        ([7], [7]),
        ([2, 2, 1, 1], [1, 1, 2, 2]),
        ([-3, 5, -10, 0], [-10, -3, 0, 5]),
    ]
    for raw, want in cases:
        got = merge_sort(raw)
        assert got == want, (raw, got, want)
        print(f"  {raw} -> {got}  ✓")
    print("边界用例：全部通过（空数组 / 单元素 / 重复值 / 负数）")

    # 用内置 sorted 交叉验证：2000 组随机数组
    rng = random.Random(20261113)
    for t in range(2000):
        n = rng.randint(0, 60)
        arr = [rng.randint(-50, 50) for _ in range(n)]
        assert merge_sort(arr) == sorted(arr), f"第 {t} 组随机用例不一致：{arr}"
    print("随机交叉验证：2000 组随机数组与 sorted() 结果完全一致")

    # 递归深度：8000 元素应约 13 层
    stats = {"comparisons": 0, "max_depth": 0}
    arr = make_array(8000, seed=8000)
    out = merge_sort(arr, stats)
    assert out == sorted(arr)
    print(
        f"\n8000 元素：最大递归深度 = {stats['max_depth']} 层，"
        f"比较次数 = {stats['comparisons']:,}，log2(8000) = {__import__('math').log2(8000):.2f}"
    )
    assert stats["max_depth"] == 13, "8000 元素的递归深度应为 13"

    draw_merge_tree()
    dump_json(
        {
            "checkpoint1_result": result,
            "demo": demo,
            "depth_8000": stats["max_depth"],
            "comparisons_8000": stats["comparisons"],
            "random_crosscheck_cases": 2000,
        },
        "merge_sort_summary.json",
    )

    print("\n结论：merge_sort 的递归调用只出现在“解决”段，merge 用双指针合并两个有序段，")
    print("      没有调用 Python 内置 sort/sorted——是真分治，不是“假分治”。")


if __name__ == "__main__":
    sys.exit(main())
