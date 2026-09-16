from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
REP = ROOT / "reproducibility"
S3 = REP / "S3_gate_hyperparameters" / "S3_gate_hyperparameters_and_fitted_coefficients.json"
S4 = REP / "S4_material_dispersion" / "S4_THz_TDS_material_dispersion_parameters.xlsx"
S6 = REP / "S6_independent_blind_test"
S7 = REP / "S7_fdtd_model_settings" / "S7_FDTD_model_and_mesh_settings_public.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def mixed_tolerance(y: np.ndarray, abs_tol: float) -> np.ndarray:
    return np.maximum(abs_tol, 0.05 * y)


def main() -> None:
    gate = json.loads(S3.read_text(encoding="utf-8"))
    required_gate_keys = {"formula", "gate_features", "optimization", "radius_gate", "thickness_gate"}
    missing_gate_keys = sorted(required_gate_keys - set(gate))
    if missing_gate_keys:
        raise KeyError(f"Missing gate-parameter keys: {missing_gate_keys}")

    model_settings = json.loads(S7.read_text(encoding="utf-8"))
    local_model_key = "model_file" + "_read_only"
    if local_model_key in model_settings:
        raise ValueError("Public S7 settings must not contain a local model path.")

    xls = pd.ExcelFile(S4)
    predictions = pd.read_csv(S6 / "S6_blind_test_PI_GRSA_predictions.csv")
    metrics = pd.read_csv(S6 / "S6_blind_test_model_metrics.csv")
    severity = json.loads((S6 / "S6_blind_test_field_severity_summary.json").read_text(encoding="utf-8"))
    integrity = pd.read_csv(S6 / "S6_blind_test_waveform_integrity_check.csv")

    r_true = predictions["R_true_mm"].to_numpy(float)
    h_true = predictions["H_true_mm"].to_numpy(float)
    r_pred = predictions["R_pred_mm"].to_numpy(float)
    h_pred = predictions["H_pred_mm"].to_numpy(float)

    r_rmse = float(np.sqrt(np.mean((r_pred - r_true) ** 2)))
    h_rmse = float(np.sqrt(np.mean((h_pred - h_true) ** 2)))
    joint = float(np.mean((np.abs(r_pred - r_true) <= mixed_tolerance(r_true, 0.06)) &
                          (np.abs(h_pred - h_true) <= mixed_tolerance(h_true, 0.03))) * 100.0)

    waveform_dir = S6 / "S6_blind_test_waveforms"
    bad_hashes = []
    for row in integrity.itertuples(index=False):
        f = waveform_dir / row.File
        if not f.exists() or sha256(f) != row.SHA256:
            bad_hashes.append(row.File)
    if bad_hashes:
        raise ValueError(f"Waveform checksum mismatch: {bad_hashes[:5]}")

    print("Material workbook sheets:", ", ".join(xls.sheet_names))
    print("Blind-test sample count:", len(predictions))
    print(f"Adaptive PI-GRSA recomputed RMSE: R={r_rmse:.6f} mm, H={h_rmse:.6f} mm")
    print(f"Adaptive PI-GRSA recomputed joint tolerance hit rate: {joint:.2f}%")
    print("Severity agreement (%):", severity.get("accuracy_pct"))
    print("Model-comparison table rows:", len(metrics))
    print("Waveform checksum verification: passed")


if __name__ == "__main__":
    main()
