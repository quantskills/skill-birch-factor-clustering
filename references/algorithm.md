# BIRCH factor-clustering algorithm notes

## Train-only embedding

The runtime orients Train curves, concatenates IC, layer-spread, and optional layers, standardizes features across factors, applies PCA, and row-normalizes the factor embedding. The complete embedding is held in memory.

## Two-stage clustering

For each threshold in the declared schedule, BIRCH builds a clustering-feature tree with the declared branching factor. The first attempt that yields at least the requested `K` occupied subclusters is accepted. Smaller thresholds generally yield more subclusters.

Occupied subcluster centers are then merged to `K` groups with Ward linkage:

```text
Delta(A,B) = |A||B| / (|A|+|B|) * ||mu_A - mu_B||^2
```

In this implementation each occupied BIRCH center has equal weight during Ward merging; original subcluster sizes are audited but not used as Ward weights. Final groups map back to original factors, and each group retains a real representative using 80% robust quality plus 20% embedding centrality.

## Failure, audit, and complexity

Thresholds must be unique, positive, and finite; branching factor must be at least two. The run fails if no threshold produces at least `K` subclusters. Outputs preserve the full threshold schedule, every attempt, chosen threshold, centers, factor-to-subcluster indices, subcluster sizes, Ward linkage, Train embedding, assignments, and hashes.

BIRCH reduces the number of points entering global Ward linkage, but this implementation is not fully streaming because the Train embedding remains in memory.

## Implementation map

| File | Responsibility |
|---|---|
| `scripts/run_birch.py` | CLI and BIRCH parameter routing |
| `scripts/hierarchical_methods.py` | Subclustering, threshold attempts, Ward merge |
| `scripts/curve_runtime.py` | Train embedding, representatives, outputs |
| `scripts/ranked_factor_output.py` | QuantSkills envelope |
