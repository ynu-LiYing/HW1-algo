"""一键复现 HW1 全部实验（按依赖顺序运行所有脚本）。

运行（仓库根目录）：
    python run_all.py
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = [
    "src/00_make_data.py",
    "src/merge_sort.py",
    "src/binary_search.py",
    "src/benchmark.py",
    "src/10_unsorted_experiment.py",
    "src/11_recursion_depth.py",
    "src/12_rate_mortgage.py",
    "src/20_research_decrease_vs_divide.py",
    "src/21_research_recursion_limit.py",
    "src/22_research_random_vs_reverse.py",
]


def main() -> int:
    overall = time.perf_counter()
    for i, script in enumerate(SCRIPTS, 1):
        print("\n" + "#" * 78)
        print(f"# [{i}/{len(SCRIPTS)}] 运行 {script}")
        print("#" * 78, flush=True)
        started = time.perf_counter()
        result = subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT)
        if result.returncode != 0:
            print(f"\n[失败] {script}（退出码 {result.returncode}）")
            return result.returncode
        print(f"[完成] {script}（{time.perf_counter() - started:.1f}s）")

    print("\n" + "=" * 78)
    print(f"全部 {len(SCRIPTS)} 个脚本运行成功，总耗时 {time.perf_counter() - overall:.1f}s")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
