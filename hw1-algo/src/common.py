"""HW1 公共工具：路径、中文字体、计时、数据读写。

所有实验数据均为教学演示用虚构数据（随机整数、模拟利率表），
不含任何真实客户或真实利率信息。
"""
from __future__ import annotations

import csv
import json
import math
import random
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
for _d in (DATA_DIR, OUT_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# 统一的配色：红=O(n²)，蓝=O(n log n)，绿=参考线/内置实现
C_BUBBLE = "#C0392B"
C_MERGE = "#1F6FB2"
C_SORTED = "#2A9D8F"
C_GRAY = "#6B7280"
C_ORANGE = "#E08A1E"

SIZES = [1000, 2000, 4000, 8000]


def setup_style() -> None:
    """设置中文字体与统一的图表风格。"""
    plt.rcParams.update(
        {
            "font.sans-serif": ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"],
            "axes.unicode_minus": False,
            "figure.dpi": 150,
            "savefig.dpi": 150,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": "--",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.size": 10,
        }
    )


def savefig(fig, name: str) -> Path:
    path = OUT_DIR / name
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[图] 已保存 {path.relative_to(ROOT)}")
    return path


def make_array(n: int, seed: int, low: int = 0, high: int = 100_000) -> list[int]:
    """生成可复现的随机整数数组（教学演示虚构数据）。"""
    rng = random.Random(seed)
    return [rng.randint(low, high) for _ in range(n)]


def is_sorted(nums) -> bool:
    return all(nums[i] <= nums[i + 1] for i in range(len(nums) - 1))


def load_rates(name: str) -> list[float]:
    """读取 data/ 下的利率表（百分数，如 3.75 表示 3.75%）。"""
    path = DATA_DIR / name
    with path.open(encoding="utf-8", newline="") as f:
        return [float(row["rate_percent"]) for row in csv.DictReader(f)]


def load_mortgage_table(name: str) -> list[dict]:
    path = DATA_DIR / name
    with path.open(encoding="utf-8", newline="") as f:
        return [
            {
                "rate_percent": float(row["rate_percent"]),
                "monthly_payment": float(row["monthly_payment"]),
            }
            for row in csv.DictReader(f)
        ]


def dump_json(obj, name: str) -> Path:
    path = OUT_DIR / name
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def fmt_ms(seconds: float) -> str:
    """把秒格式化为毫秒/秒，便于阅读。"""
    if seconds < 1:
        return f"{seconds * 1000:.1f} ms"
    return f"{seconds:.3f} s"


def log2(x: float) -> float:
    return math.log2(x)
