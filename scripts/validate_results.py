from pathlib import Path
import json
import pandas as pd
import numpy as np


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = ROOT / "outputs"
REPORT_DIR = ROOT / "reports"
LOG_DIR = ROOT / "logs"

CSV_PATH = OUTPUT_DIR / "poisson2d_solution.csv"
SUMMARY_PATH = OUTPUT_DIR / "poisson2d_summary.txt"
STDOUT_LOG = LOG_DIR / "freefem_stdout.txt"

VALIDATION_REPORT = REPORT_DIR / "validation_report.md"
VALIDATION_JSON = REPORT_DIR / "validation_status.json"


def add_check(checks, name, passed, detail):
    checks.append(
        {
            "name": name,
            "passed": bool(passed),
            "detail": detail,
        }
    )


def main():
    REPORT_DIR.mkdir(exist_ok=True)

    checks = []

    add_check(
        checks,
        "CSV output exists",
        CSV_PATH.exists(),
        str(CSV_PATH),
    )

    add_check(
        checks,
        "Summary output exists",
        SUMMARY_PATH.exists(),
        str(SUMMARY_PATH),
    )

    add_check(
        checks,
        "FreeFEM++ stdout log exists",
        STDOUT_LOG.exists(),
        str(STDOUT_LOG),
    )

    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Missing CSV output: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)

    required_columns = {"x", "y", "u"}

    add_check(
        checks,
        "CSV columns are valid",
        required_columns.issubset(df.columns),
        f"columns = {df.columns.tolist()}",
    )

    x = df["x"].to_numpy()
    y = df["y"].to_numpy()
    u = df["u"].to_numpy()

    nan_count = int(np.isnan(u).sum())

    add_check(
        checks,
        "No NaN values in solution",
        nan_count == 0,
        f"number of NaN values = {nan_count}",
    )

    u_min = float(np.min(u))
    u_max = float(np.max(u))
    u_mean = float(np.mean(u))

    add_check(
        checks,
        "Maximum solution value is positive",
        u_max > 0.0,
        f"u_max = {u_max:.8e}",
    )

    add_check(
        checks,
        "Minimum solution value is close to zero",
        abs(u_min) < 1e-10,
        f"u_min = {u_min:.8e}",
    )

    max_index = int(np.argmax(u))
    x_max = float(x[max_index])
    y_max = float(y[max_index])

    add_check(
        checks,
        "Maximum is located near the center",
        abs(x_max - 0.5) <= 0.05 and abs(y_max - 0.5) <= 0.05,
        f"max location = ({x_max:.4f}, {y_max:.4f})",
    )

    boundary_mask = (
        np.isclose(x, 0.0)
        | np.isclose(x, 1.0)
        | np.isclose(y, 0.0)
        | np.isclose(y, 1.0)
    )

    boundary_max_abs = float(np.max(np.abs(u[boundary_mask])))

    add_check(
        checks,
        "Boundary values are close to zero",
        boundary_max_abs < 1e-8,
        f"max absolute boundary value = {boundary_max_abs:.8e}",
    )

    if STDOUT_LOG.exists():
        stdout_text = STDOUT_LOG.read_text(encoding="utf-8")
        normal_end = "Normal End" in stdout_text

        add_check(
            checks,
            "FreeFEM++ finished normally",
            normal_end,
            "Expected phrase: Normal End",
        )

    passed_count = sum(1 for check in checks if check["passed"])
    total_count = len(checks)
    overall_passed = passed_count == total_count

    validation_data = {
        "overall_passed": overall_passed,
        "passed_count": passed_count,
        "total_count": total_count,
        "u_min": u_min,
        "u_max": u_max,
        "u_mean": u_mean,
        "max_location": {
            "x": x_max,
            "y": y_max,
        },
        "boundary_max_abs": boundary_max_abs,
        "checks": checks,
    }

    VALIDATION_JSON.write_text(
        json.dumps(validation_data, indent=2),
        encoding="utf-8",
    )

    rows = []

    for check in checks:
        status = "PASS" if check["passed"] else "FAIL"
        rows.append(f"| {check['name']} | {status} | {check['detail']} |")

    report = f"""# Validation Report

## Overall Status

**{"PASS" if overall_passed else "FAIL"}**

## Key Values

| Quantity | Value |
|---|---:|
| u_min | {u_min:.8e} |
| u_max | {u_max:.8e} |
| u_mean | {u_mean:.8e} |
| max location x | {x_max:.4f} |
| max location y | {y_max:.4f} |
| max absolute boundary value | {boundary_max_abs:.8e} |

## Checks

| Check | Status | Detail |
|---|---|---|
{chr(10).join(rows)}
"""

    VALIDATION_REPORT.write_text(report, encoding="utf-8")

    print("Validation finished.")
    print(f"Overall status: {'PASS' if overall_passed else 'FAIL'}")
    print(f"Generated: {VALIDATION_REPORT}")
    print(f"Generated: {VALIDATION_JSON}")

    if not overall_passed:
        raise RuntimeError("Validation failed. Please check the validation report.")


if __name__ == "__main__":
    main()
