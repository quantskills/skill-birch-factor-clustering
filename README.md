# BIRCH Factor Clustering

简体中文 | [English](README.en.md)

`skill-birch-factor-clustering` 在训练期 PCA embedding 上使用 BIRCH 构建紧凑子簇，再以无权重 Ward 合并到目标簇数，并从每个最终簇选择可追溯的真实代表因子。

## 适用边界

- 适合先压缩较大因子池、再进行全局合并的去冗余任务。
- embedding、阈值尝试、Ward 合并和代表选择只允许使用 Train。
- 当前实现保存完整 Train embedding，并非端到端流式或常数内存算法。

## 技术流程与输入契约

```mermaid
flowchart LR
 A[Train 因子曲线] --> B[校验与方向统一]
 B --> C[标准化 + PCA + 行归一化]
 C --> D[BIRCH CF 子簇]
 D --> E[子簇中心无权重 Ward]
 E --> F[映射回原始因子]
 F --> G[真实代表因子与审计产物]
```

输入为 CSV/Parquet 长表，必需列为 `date`、`factor`、`ic`、`layer_spread`，可选 `layer_N` 用于质量评分。默认拒绝非法日期、重复键、非有限值和不完整曲线；manifest 可冻结候选池，`--impute-missing` 显式允许 Train 中位数填补。

## 方法原理

BIRCH 按声明顺序尝试阈值，默认：

```text
0.5 -> 0.3 -> 0.2 -> 0.1 -> 0.05 -> 0.02
```

采用第一个能够生成至少 `K` 个占用子簇的阈值。阈值越小通常产生更多子簇。之后对子簇中心执行 Ward：

```text
Delta(A,B) = |A||B| / (|A|+|B|) * ||mu_A - mu_B||²
```

当前 Ward 将每个占用子簇中心视作等权样本；原始子簇规模会保存用于审计，但不参与合并权重。

## 代表因子与复现

最终 Ward 分组映射回所有原始因子，每簇按 `0.80 × Train 稳健质量 + 0.20 × embedding 中心性` 选择真实代表。阈值序列、每次尝试的占用子簇数、最终阈值、子簇规模、linkage 和输入输出哈希全部保存。

## 参数与输出

| 参数 | 含义 |
|---|---|
| `--n-clusters` | 冻结最终簇数，可重复传入 |
| `--birch-threshold` | 可重复传入，声明有序阈值序列 |
| `--branching-factor` | CF tree 分支因子，默认 50 |
| `--manifest` | 可选冻结候选清单 |
| `--impute-missing` | 启用 Train 中位数填补 |
| `--random-state` | PCA 和通用复现种子 |

| 产物 | 用途 |
|---|---|
| `ranked_factor_set.json` | QuantSkills 标准主结果 |
| `cluster_assignments.csv` | 最终簇与代表标记 |
| `subcluster_centers.npy` | 占用子簇中心 |
| `subcluster_indices.npy` | 原始因子到子簇的映射 |
| `subcluster_sizes.npy` | 每个占用子簇规模 |
| `subcluster_linkage.npy` | 中心的无权重 Ward 树 |
| `train_embedding.npy` | 完整 Train embedding |
| `method_metadata.json` | 阈值尝试、选择和权重策略 |

## 适用场景与限制

- BIRCH 可减少进入全局 Ward 的点数，适合较大的候选池。
- 阈值敏感；无法产生至少 K 个子簇时会失败。
- 无权重中心合并可能高估小子簇、低估大子簇的影响。
- 当前仍需 `O(ND)` embedding 内存，Ward 成本取决于占用子簇数。

完整算法与限制见 [算法说明](references/algorithm.md)。

## 研究披露

- 数据来源：仅使用公开数据、用户提供的本地数据或用户有权使用的材料，并记录数据血缘。
- 假设：明确时间语义、候选池、因子方向、缺失值和标签可用性。
- 参数：保存阈值序列、分支因子、目标簇数、随机种子、时间边界和预处理。
- 限制：披露阈值敏感性、无权重 Ward、内存边界和未覆盖市场环境。
- 风险边界：所有产物仅用于量化研究与教育。

## 可运行实现

```bash
python -m pip install -r requirements.txt
python scripts/run_birch.py \
  --curves /path/to/train_curves.csv \
  --n-clusters 20 \
  --output-dir /path/to/output \
  --train-start 2020-01-01 \
  --train-end 2023-12-31
python -m pytest -q
```

## 入口与状态

- `SKILL.md`：权威 Skill 指令和 QuantSkills frontmatter。
- `references/algorithm.md`：embedding、CF 子簇、Ward 合并和实现映射。
- `references/protocol.md`：时间边界、输入审计和输出验收。
- Catalog：`02.factor-selection`
- Validation：`runnable`
- License：`GPL-3.0-only`

本项目仅用于量化研究与教育，不构成投资建议、收益保证或生产上线批准。

