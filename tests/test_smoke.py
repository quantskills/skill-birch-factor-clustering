from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_birch.py"


def prepare(tmp_path: Path) -> Path:
    curves = tmp_path / "curves.csv"
    subprocess.run(
        [sys.executable, str(ROOT / "examples/generate_smoke_curves.py"), "--output-file", str(curves)],
        check=True,
        text=True,
        capture_output=True,
    )
    return curves


def run_cli(tmp_path: Path, output_name: str, *extra_args: str) -> Path:
    curves = prepare(tmp_path)
    output = tmp_path / output_name
    command = [
        sys.executable,
        str(SCRIPT),
        "--curves",
        str(curves),
        "--output-dir",
        str(output),
        "--train-start",
        "2022-12-20",
        "--train-end",
        "2023-01-12",
        "--n-clusters",
        "3",
        "--random-state",
        "7",
        *extra_args,
    ]
    result = subprocess.run(command, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    return output


def test_smoke_is_deterministic_and_emits_ranked_envelope(tmp_path: Path) -> None:
    first = run_cli(tmp_path / "first", "out")
    second = run_cli(tmp_path / "second", "out")
    first_output = first / "."
    second_output = second / "."
    envelope_a = json.loads((first_output / "ranked_factor_set.json").read_text(encoding="utf-8"))
    envelope_b = json.loads((second_output / "ranked_factor_set.json").read_text(encoding="utf-8"))
    assert envelope_a["$contract"]["profile"] == "ranked-factor-set"
    stable_a = [
        {key: value for key, value in record.items() if key != "lineage"}
        for record in envelope_a["payload"]["records"]
    ]
    stable_b = [
        {key: value for key, value in record.items() if key != "lineage"}
        for record in envelope_b["payload"]["records"]
    ]
    assert stable_a == stable_b
    sha_a = envelope_a["payload"]["records"][0]["lineage"]["sources"][0]["sha256"]
    sha_b = envelope_b["payload"]["records"][0]["lineage"]["sources"][0]["sha256"]
    assert sha_a == sha_b
    assignments_a = pd.read_csv(first_output / "cluster_assignments.csv")
    assignments_b = pd.read_csv(second_output / "cluster_assignments.csv")
    pd.testing.assert_frame_equal(assignments_a, assignments_b)
    assert assignments_a["representative"].sum() == 3
    factor_order = json.loads((first_output / "factor_order.json").read_text(encoding="utf-8"))
    subcluster_indices = np.load(first_output / "subcluster_indices.npy", allow_pickle=False)
    subcluster_sizes = np.load(first_output / "subcluster_sizes.npy", allow_pickle=False)
    subcluster_centers = np.load(first_output / "subcluster_centers.npy", allow_pickle=False)
    assert len(subcluster_indices) == len(factor_order)
    assert subcluster_sizes.sum() == len(factor_order)
    assert len(subcluster_sizes) == len(subcluster_centers)
    assert len(subcluster_centers) >= 3
    metadata = json.loads((first_output / "method_metadata.json").read_text(encoding="utf-8"))
    parameters = metadata["parameters"]
    assert parameters["threshold_schedule"] == [0.5, 0.3, 0.2, 0.1, 0.05, 0.02]
    assert parameters["attempts"][-1]["occupied_subclusters"] == len(subcluster_centers)
    assert parameters["subcluster_weighting"] == "none"


def test_declared_threshold_schedule_is_audited(tmp_path: Path) -> None:
    output = run_cli(
        tmp_path,
        "custom",
        "--birch-threshold",
        "0.4",
        "--birch-threshold",
        "0.1",
        "--branching-factor",
        "20",
    )
    metadata = json.loads((output / "method_metadata.json").read_text(encoding="utf-8"))
    parameters = metadata["parameters"]
    assert parameters["threshold_schedule"] == [0.4, 0.1]
    assert parameters["branching_factor"] == 20
    assert [item["threshold"] for item in parameters["attempts"]] == [0.4, 0.1][:len(parameters["attempts"])]


def test_invalid_birch_parameters_fail_explicitly(tmp_path: Path) -> None:
    curves = prepare(tmp_path)
    cases = [
        ("threshold", ["--birch-threshold", "0"], "thresholds must be unique, positive, and finite"),
        ("duplicate", ["--birch-threshold", "0.2", "--birch-threshold", "0.2"],
         "thresholds must be unique, positive, and finite"),
        ("branching", ["--branching-factor", "1"], "branching-factor must be at least 2"),
    ]
    for name, options, message in cases:
        result = subprocess.run([
            sys.executable,
            str(SCRIPT),
            "--curves",
            str(curves),
            "--output-dir",
            str(tmp_path / name),
            "--train-start",
            "2022-12-20",
            "--train-end",
            "2023-01-12",
            "--n-clusters",
            "3",
            *options,
        ], text=True, capture_output=True)
        assert result.returncode == 2
        assert message in result.stderr
