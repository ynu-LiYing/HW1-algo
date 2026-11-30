# hw1-algo · 算法实验报告

> 人工智能程序设计与实践（2026 秋）· 平时大作业 HW1
> 从 8000 条流水看 O(n²) 与 O(n log n)：合并排序、二分查找与基准测试

| 项目 | 内容 |
|---|---|
| 学号 / 姓名 | 20251030211 / 李颖 |
| 仓库 | `hw1-algo`（GitHub/Gitee） |
| 报告 | [hw1-report.md](hw1-report.md) ｜ Word/PDF 附件：`hw1-report.docx` / `hw1-report.pdf` |
| AI 使用记录 | [ai_usage.md](ai_usage.md) |
| 运行环境 | Windows 11 · Python 3.14.7 · matplotlib 3.11.2 |
| 数据性质 | 全部为**教学演示虚构数据**，不含真实客户信息与真实报价 |

---

## 一、这个仓库做了什么

按实践指南五 §十二 与 HW1 要求，完成并真实运行了：

| 模块 | 内容 | 对应要求 |
|---|---|---|
| `src/merge_sort.py` | 合并排序（严格分解-解决-合并）、检查点 1、合并树图 | 必做 Step 1 |
| `src/binary_search.py` | 二分查找（减治）、1024 档找 3.75%、砍半图 | 必做 Step 2 |
| `src/benchmark.py` | 冒泡 vs 合并 vs 内置 `sorted`，n=1000~8000 | 必做 Step 3（检查点 3） |
| `src/10_unsorted_experiment.py` | 二分“未排序翻车”实验（200 次 × 三种表） | 必做记录 |
| `src/11_recursion_depth.py` | 递归深度打印（8000 → 13 层） | 自主实践① |
| `src/12_rate_mortgage.py` | 100 档利率表找“月供最接近 5000”的利率 | 自主实践③ |
| `src/20_research_decrease_vs_divide.py` | 减治 vs 分治 + 顺序/二分实测量级 | 独立研究① |
| `src/21_research_recursion_limit.py` | `sys.setrecursionlimit` 与 10 万元素 | 独立研究② |
| `src/22_research_random_vs_reverse.py` | 随机 vs 逆序：耗时为何同一量级 | 独立研究③ |
| `tests/test_algorithms.py` | 9 项正确性测试 | 可复现 |
| `run_all.py` | 一键复现全部实验 | 可复现 |

---

## 二、结果速览

### 检查点 1：排序结果

`[8,3,5,1,9,2]` → **`[1,2,3,5,8,9]`**；2000 组随机数组与 `sorted()` 完全一致。

### 检查点 2：1024 档利率表找 3.75%

| 档位 | 比较次数 | 顺序查找对照 |
|---:|---:|---:|
| 下标 600（第 601 档） | **10 次**（≤10 ✅） | 601 次 |

### 检查点 3：benchmark（真实运行，非估算）

| n | 冒泡 | 合并 | sorted | 合并比冒泡快 |
|---:|---:|---:|---:|---:|
| 1,000 | 24.6 ms | 1.0 ms | 0.05 ms | 23.7× |
| 2,000 | 103.8 ms | 2.3 ms | 0.15 ms | 45.3× |
| 4,000 | 426.7 ms | 4.7 ms | 0.26 ms | 90.7× |
| 8,000 | **1,744.6 ms** | **10.3 ms** | 0.58 ms | **168.9×** |

n 翻倍时：冒泡 **×4.22 / ×4.11 / ×4.09**，合并 **×2.21 / ×2.05 / ×2.20**——分别对应 O(n²) 与 O(n log n)。

### 加分实验

- 二分未排序：命中率从 **100%** 掉到 **1.5%**（打乱）/ **0%**（降序），比较次数却没变多；
- 递归深度：8000 → **13 层**，10 万 → **17 层**；
- 100 档月供：二分 7 次定位到 **4.39%**，月供 5,001.70 元，与 5000 相差 1.70 元；
- 顺序 vs 二分（n=8192）：4,116 次 vs 11.75 次，**350×**。

> 完整表格、10 张图与逐条解读见 [hw1-report.md](hw1-report.md)。

---

## 三、目录结构

```
hw1-algo/
├── data/                        # 教学演示虚构数据（只读）
│   ├── rates_1024.csv           # 1024 档利率表（第 600 档 = 3.75%）
│   ├── rates_100.csv            # 100 档房贷利率表
│   └── SHA256SUMS.txt           # 数据哈希
├── outputs/                     # 运行产物：10 张图 + CSV/JSON
├── src/                         # 全部实验脚本（见上表）
├── tests/test_algorithms.py     # 9 项单元测试
├── run_all.py                   # 一键复现
├── hw1-report.md                # 实验报告（六段结构）
├── hw1-report.docx              # 报告 Word 附件版
├── hw1-report.pdf               # 报告 PDF 版
└── ai_usage.md                  # AI 使用记录（指令 + 验证）
```

---

## 四、快速开始

```bash
# 1. 安装依赖（仅需 matplotlib）
pip install -r requirements.txt

# 2. 一键复现全部实验（约 1 分钟）
python run_all.py

# 3. 运行正确性测试
python -m unittest discover -s tests -v
```

也可以单独运行某个脚本，例如：

```bash
python src/00_make_data.py      # 先生成数据
python src/merge_sort.py        # 检查点 1
python src/binary_search.py     # 检查点 2
python src/benchmark.py         # 检查点 3（较慢，约 20 秒）
```

---

## 五、数据说明

- 所有数据由固定种子生成，**可完全复现**；
- 两份利率表是自制的**教学演示虚构数据**，不是任何银行的真实报价；
- `data/SHA256SUMS.txt` 记录两份 CSV 的 SHA256，脚本只读不改；
- 报告与图表中的每个数值都来自 `outputs/` 下的 CSV/JSON 与终端输出。

校验数据未被改动：

```bash
cd data
sha256sum -c SHA256SUMS.txt     # Windows PowerShell 可用 Get-FileHash 手工核对
```

---

## 六、提交到 GitHub / Gitee

本仓库已按“每次大作业一个独立仓库”的要求组织，仓库名固定为 `hw1-algo`。
若本机尚未初始化远程仓库，执行：

```bash
git init
git add .
git commit -m "feat: HW1 算法实验报告（merge_sort / binary_search / benchmark + 独立研究）"
git branch -M main
git remote add origin https://github.com/<你的用户名>/hw1-algo.git   # 或 Gitee 地址
git push -u origin main
```

提交后把仓库地址填到雨课堂 HW1 第 2 题（填空题）。

---

## 七、AI 使用与学术诚信

- 本作业使用 TRAE CODE 辅助生成代码骨架、图表与文字整理；
- 每一条 AI 指令、AI 产出、我的验证方式与结论，均记录在 [ai_usage.md](ai_usage.md)；
- 其中“随机 vs 逆序”的初版结论“耗时几乎不变”被实测数据推翻，已更正为“同一量级、常数因子有别”；
- 报告中的算法思想均用自己的话复述，所有数值真实运行产出，可现场复跑。

签名：李颖　　学号：20251030211　　日期：2026年11月13日
