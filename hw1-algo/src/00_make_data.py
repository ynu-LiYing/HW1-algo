"""生成 HW1 使用的两份教学演示虚构数据（可复现）。

1) data/rates_1024.csv   1024 档模拟利率表：2.2500% 起，每档 +0.0025%，
                         第 600 档（下标从 0 起）正好是 3.7500%，用于检查点 2。
2) data/rates_100.csv    100 档模拟房贷利率表：2.50% 起，每档 +0.03%，用于月供二分。
3) data/SHA256SUMS.txt   两份数据文件的哈希，证明数据未被改动。

注意：这些利率是教学演示用虚构数据，不是任何银行的真实报价。
"""
from __future__ import annotations

import csv
import hashlib

from common import DATA_DIR, ROOT


def rate_1024() -> list[float]:
    # 2.25 + 0.0025 * 600 = 3.75，确保目标值精确落在表内
    return [round(2.25 + 0.0025 * i, 4) for i in range(1024)]


def monthly_payment(principal: float, annual_rate_percent: float, years: int) -> float:
    """等额本息月供。annual_rate_percent=3.75 表示年利率 3.75%。"""
    r = annual_rate_percent / 100 / 12
    n = years * 12
    if r == 0:
        return principal / n
    return principal * r * (1 + r) ** n / ((1 + r) ** n - 1)


def rates_100() -> list[dict]:
    rows = []
    for i in range(100):
        rate = round(2.50 + 0.03 * i, 4)  # 2.50% ~ 5.47%
        rows.append(
            {
                "index": i,
                "rate_percent": rate,
                "monthly_payment": round(monthly_payment(1_000_000, rate, 30), 2),
            }
        )
    return rows


def write_csv(path, fieldnames, rows) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def sha256(path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def main() -> None:
    r1024 = DATA_DIR / "rates_1024.csv"
    write_csv(
        r1024,
        ["index", "rate_percent"],
        [{"index": i, "rate_percent": r} for i, r in enumerate(rate_1024())],
    )

    r100 = DATA_DIR / "rates_100.csv"
    write_csv(
        r100,
        ["index", "rate_percent", "monthly_payment"],
        rates_100(),
    )

    lines = []
    for p in (r1024, r100):
        lines.append(f"{sha256(p)}  {p.name}")
    (DATA_DIR / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("已生成教学演示虚构数据：")
    print(f"  {r1024.relative_to(ROOT)}：1024 档，2.2500%~4.8075%，第 600 档=3.7500%")
    print(f"  {r100.relative_to(ROOT)}：100 档，2.50%~5.47%（100 万、30 年等额本息月供）")
    print(f"  {DATA_DIR.joinpath('SHA256SUMS.txt').relative_to(ROOT)}：SHA256 校验")
    print("\n校验值：")
    for line in lines:
        print("  " + line)


if __name__ == "__main__":
    main()
