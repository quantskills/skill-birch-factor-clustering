# BIRCH Factor Clustering

[Simplified Chinese](README.md) | English

`skill-birch-factor-clustering` builds BIRCH subclusters on a Train-only PCA embedding, merges occupied centers to a target count with unweighted Ward linkage, and selects traceable real representatives.

## Scope

- Use to compress a larger factor pool before a global merge.
- Embedding, threshold attempts, Ward merging, and representatives are Train-only.
- The complete Train embedding remains in memory; this is not an end-to-end streaming implementation.

## Pipeline and input contract

```mermaid
flowchart LR
 A[Train curves] --> B[Validate and orient]
 B --> C[Standardize + PCA + row normalize]
 C --> D[BIRCH CF subclusters]
 D --> E[Unweighted Ward on centers]
 E --> F[Map back to factors]
 F --> G[Real representatives and audit artifacts]
```

Long-form CSV/Parquet input requires `date`, `factor`, `ic`, and `layer_spread`; optional `layer_N` columns contribute to quality. Invalid dates, duplicate keys, non-finite values, and incomplete curves fail by default. A manifest freezes candidates and `--impute-missing` enables explicit Train-median imputation.

## Method

The default ordered threshold schedule is `0.5, 0.3, 0.2, 0.1, 0.05, 0.02`. The first attempt producing at least K occupied subclusters is accepted. Smaller thresholds generally create more subclusters. Occupied centers are merged with Ward:

```text
Delta(A,B) = |A||B| / (|A|+|B|) * ||mu_A - mu_B||²
```

Each occupied center has equal Ward weight. Original subcluster sizes are audited but do not weight the merge.

## Representatives and reproducibility

Ward groups map back to original factors. Each group retains a real factor using 80% robust Train quality plus 20% embedding centrality. The schedule, attempts, chosen threshold, sizes, linkage, factor mapping, parameters, and hashes are persisted.

## Parameters and outputs

| Parameter | Meaning |
|---|---|
| `--n-clusters` | Frozen final count; repeatable |
| `--birch-threshold` | Repeatable ordered threshold schedule |
| `--branching-factor` | CF-tree branching factor, default 50 |
| `--manifest` | Optional frozen candidate list |
| `--impute-missing` | Explicit Train-median imputation |
| `--random-state` | PCA and audit seed |

Artifacts include `ranked_factor_set.json`, `cluster_assignments.csv`, `subcluster_centers.npy`, `subcluster_indices.npy`, `subcluster_sizes.npy`, `subcluster_linkage.npy`, `train_embedding.npy`, `method_metadata.json`, and `audit_receipt.json`.

## Uses and limitations

- BIRCH can reduce the points entering the global Ward stage.
- Results are threshold-sensitive and fail if fewer than K subclusters are available.
- Equal-weight center merging may over-weight small subclusters relative to large ones.
- Embedding memory is `O(ND)`; Ward cost depends on occupied subcluster count.

See [algorithm details](references/algorithm.md).

## Research disclosure

- Data source: use public, user-provided, or otherwise authorized data and record provenance.
- Assumptions: state time semantics, candidate universe, factor direction, missingness, and label availability.
- Parameters: persist threshold schedule, branching factor, target count, seed, Train bounds, and preprocessing.
- Limitations: disclose threshold sensitivity, unweighted Ward, memory bounds, and untested regimes.
- Risk boundary: artifacts are for quantitative research and education only.

## Runnable implementation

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

## Entrypoints and status

- `SKILL.md`: canonical instructions and QuantSkills frontmatter.
- `references/algorithm.md`: embedding, CF subclusters, Ward merge, and implementation map.
- `references/protocol.md`: temporal, input-audit, and output contract.
- Catalog `02.factor-selection`; validation `runnable`; license `GPL-3.0-only`.

For quantitative research and education only. Not investment advice, a return guarantee, or production approval.

