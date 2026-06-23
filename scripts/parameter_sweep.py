from pathlib import Path
import json
import os
import re
import subprocess
import time

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CASES_DIR = ROOT / "cases"
REPORT_DIR = ROOT / "reports"
LOG_DIR = ROOT / "logs"
DEFAULT_FREEFEM = "/Applications/FreeFem++.app/Contents/ff-4.15/bin/FreeFem++"
SOURCE_VALUES = [0.5, 1.0, 1.5, 2.0]


def generate_case(source_value: float, mesh_n: int = 40) -> Path:
    CASES_DIR.mkdir(exist_ok=True)
    path = CASES_DIR / "parameter_sweep_poisson2d.edp"
    path.write_text(
        f"""// Poisson source-value parameter sweep case.
int nMesh = {mesh_n};
real sourceValue = {source_value};
mesh Th = square(nMesh, nMesh);
fespace Vh(Th, P1);
Vh u, v;

solve Poisson(u, v)
    = int2d(Th)(dx(u)*dx(v) + dy(u)*dy(v))
    - int2d(Th)(sourceValue*v)
    + on(1, 2, 3, 4, u=0.0);

cout << "source_value = " << sourceValue << endl;
cout << "vertices = " << Th.nv << endl;
cout << "u_min = " << u[].min << endl;
cout << "u_max = " << u[].max << endl;
cout << "domain_mean = " << int2d(Th)(u) << endl;
""",
        encoding="utf-8",
    )
    return path


def extract(name: str, stdout: str) -> float:
    match = re.search(rf"{name} =\s*([0-9eE+\-.]+)", stdout)
    if match is None:
        raise RuntimeError(f"FreeFEM++ output did not contain {name}")
    return float(match.group(1))


def source_label(source_value: float) -> str:
    return f"{source_value:g}".replace("-", "minus_").replace(".", "p")


def run_case(source_value: float) -> dict:
    freefem_bin = Path(os.environ.get("FREEFEM_BIN", DEFAULT_FREEFEM))
    if not freefem_bin.exists():
        raise FileNotFoundError("FreeFEM++ executable not found. Please set FREEFEM_BIN.")

    case_path = generate_case(source_value)
    command = [str(freefem_bin), str(case_path), "-nw"]
    start = time.perf_counter()
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    runtime = time.perf_counter() - start

    LOG_DIR.mkdir(exist_ok=True)
    label = source_label(source_value)
    (LOG_DIR / f"sweep_source_{label}_stdout.txt").write_text(result.stdout, encoding="utf-8")
    (LOG_DIR / f"sweep_source_{label}_stderr.txt").write_text(result.stderr, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(f"FreeFEM++ failed for source={source_value}")

    return {
        "source_value": source_value,
        "mesh_n": 40,
        "vertices": int(extract("vertices", result.stdout)),
        "u_min": extract("u_min", result.stdout),
        "u_max": extract("u_max", result.stdout),
        "domain_mean": extract("domain_mean", result.stdout),
        "runtime_seconds": runtime,
        "normal_end": "Normal End" in result.stdout,
    }


def write_outputs(df: pd.DataFrame) -> bool:
    REPORT_DIR.mkdir(exist_ok=True)
    df = df.copy()
    df["u_max_per_source"] = df["u_max"] / df["source_value"]
    df["mean_per_source"] = df["domain_mean"] / df["source_value"]

    slope, intercept = np.polyfit(df["source_value"], df["u_max"], 1)
    predicted = slope * df["source_value"] + intercept
    residual_sum = float(((df["u_max"] - predicted) ** 2).sum())
    total_sum = float(((df["u_max"] - df["u_max"].mean()) ** 2).sum())
    r_squared = 1.0 - residual_sum / total_sum
    ratio_spread = float(
        (df["u_max_per_source"].max() - df["u_max_per_source"].min())
        / df["u_max_per_source"].mean()
    )
    all_runs_normal = bool(df["normal_end"].all())
    passed = all_runs_normal and r_squared > 0.999 and ratio_spread < 0.01

    df.to_csv(REPORT_DIR / "parameter_sweep_results.csv", index=False)
    status = {
        "overall_passed": passed,
        "parameter": "uniform source value",
        "source_values": SOURCE_VALUES,
        "all_runs_normal": all_runs_normal,
        "u_max_sensitivity_slope": float(slope),
        "u_max_sensitivity_intercept": float(intercept),
        "u_max_linear_fit_r_squared": r_squared,
        "u_max_per_source_relative_spread": ratio_spread,
        "criterion": "R^2 > 0.999 and relative response-ratio spread < 1 percent",
    }
    (REPORT_DIR / "parameter_sweep_status.json").write_text(
        json.dumps(status, indent=2), encoding="utf-8"
    )

    plt.figure()
    plt.plot(df["source_value"], df["u_max"], marker="o", label="FreeFEM++ result")
    plt.plot(df["source_value"], predicted, linestyle="--", label="linear fit")
    plt.xlabel("uniform source value")
    plt.ylabel("maximum solution value")
    plt.title("Poisson source sensitivity")
    plt.grid(True)
    plt.legend()
    plt.savefig(REPORT_DIR / "parameter_sweep_sensitivity.png", dpi=200, bbox_inches="tight")
    plt.close()

    rows = []
    for _, row in df.iterrows():
        rows.append(
            f"| {row['source_value']:.2f} | {row['u_min']:.8e} | {row['u_max']:.8e} | "
            f"{row['domain_mean']:.8e} | {row['u_max_per_source']:.8e} | "
            f"{row['runtime_seconds']:.6f} | {bool(row['normal_end'])} |"
        )

    report = f"""# Parameter Sweep and Sensitivity Report

## Overall Status

**{'PASS' if passed else 'FAIL'}**

## Study Design

The sweep holds the mesh (`mesh_n = 40`), unit-square geometry, and zero Dirichlet boundary fixed. It runs four independent FreeFEM++ solves with uniform source values 0.5, 1.0, 1.5, and 2.0, then compares maximum and domain-mean responses.

## Results

| source | u_min | u_max | domain mean | u_max/source | runtime_seconds | normal_end |
|---:|---:|---:|---:|---:|---:|---|
{chr(10).join(rows)}

## Sensitivity Analysis

- Fitted sensitivity `d(u_max)/d(source)`: **{slope:.8e}**
- Fitted intercept: **{intercept:.8e}**
- Linear-fit R-squared: **{r_squared:.12f}**
- Relative spread of `u_max/source`: **{ratio_spread:.8e}**

The Poisson model is linear for fixed geometry and boundary conditions, so proportional response is expected. The automated criterion requires R-squared above 0.999 and response-ratio spread below one percent.
"""
    (REPORT_DIR / "parameter_sweep_report.md").write_text(report, encoding="utf-8")
    return passed


def main() -> int:
    print("========== Source parameter sweep ==========")
    rows = []
    for source_value in SOURCE_VALUES:
        print(f"Running source = {source_value:g}")
        rows.append(run_case(source_value))
    passed = write_outputs(pd.DataFrame(rows))
    print(f"Overall status: {'PASS' if passed else 'FAIL'}")
    print("Generated: reports/parameter_sweep_report.md")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
