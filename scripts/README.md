# Scripts

Install dependencies with `python -m pip install -r requirements.txt`. Run `run_birch.py` from the repository root:

```bash
python scripts/run_birch.py \
  --curves /path/to/train_curves.csv \
  --n-clusters 20 \
  --output-dir /path/to/output \
  --train-start 2020-01-01 \
  --train-end 2023-12-31
```

The command writes a registered ranked factor set together with cluster assignments, method metadata and audit receipts. Subcluster centers, indices, sizes, the unweighted Ward linkage, and the Train embedding are saved as NPY arrays. Threshold attempts and weighting policy are recorded in method metadata. Outputs belong outside the repository or under an ignored output directory.
