from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = ROOT / "outputs"
REPORT_DIR = ROOT / "reports"

CSV_PATH = OUTPUT_DIR / "poisson2d_solution.csv"
SUMMARY_PATH = OUTPUT_DIR / "poisson2d_summary.txt"

HEATMAP_PATH = REPORT_DIR / "poisson2d_heatmap.png"
CENTERLINE_PATH = REPORT_DIR / "poisson2d_centerline.png"
REPORT_PATH = REPORT_DIR / "poisson2d_report.md"


def main():
    REPORT_DIR.mkdir(exist_ok=True)

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Cannot find {CSV_PATH}. Please run the FreeFEM++ simulation first."
        )

    df = pd.read_csv(CSV_PATH)

    required_columns = {"x", "y", "u"}
    if not required_columns.issubset(df.columns):
        raise ValueError(
            f"CSV file must contain columns {required_columns}, got {df.columns.tolist()}."
        )

    xs = np.sort(df["x"].unique())
    ys = np.sort(df["y"].unique())

    U = (
        df.pivot(index="y", columns="x", values="u")
        .reindex(index=ys, columns=xs)
        .values
    )

    u_min = float(df["u"].min())
    u_max = float(df["u"].max())
    u_mean = float(df["u"].mean())

    max_row = df.loc[df["u"].idxmax()]
    x_max = float(max_row["x"])
    y_max = float(max_row["y"])

    # Figure 1: solution field
    plt.figure(figsize=(6, 5))
    plt.pcolormesh(xs, ys, U, shading="auto")
    plt.colorbar(label="u(x, y)")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.title("FreeFEM++ 2D Poisson Solution")
    plt.tight_layout()
    plt.savefig(HEATMAP_PATH, dpi=200)
    plt.close()

    # Figure 2: centerline profile
    center_y_index = int(np.argmin(np.abs(ys - 0.5)))
    center_y = ys[center_y_index]
    u_center = U[center_y_index, :]

    plt.figure(figsize=(6, 4))
    plt.plot(xs, u_center, marker="o", markersize=2)
    plt.xlabel("x")
    plt.ylabel(f"u(x, y={center_y:.3f})")
    plt.title("Centerline Profile")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(CENTERLINE_PATH, dpi=200)
    plt.close()

    summary_text = ""
    if SUMMARY_PATH.exists():
        summary_text = SUMMARY_PATH.read_text(encoding="utf-8")

    report = f"""# FreeFEM++ 2D Poisson Simulation Report

## 1. Problem Description

This demo solves the 2D Poisson equation on the unit square:

```text
-Delta u = 1,  (x, y) in [0, 1] x [0, 1]
u = 0,        on the boundary
```

This problem can also be interpreted as a steady-state heat conduction problem:

- the square plate has a uniform internal heat source;
- the boundary temperature is fixed to zero;
- the goal is to compute the steady-state temperature distribution.

## 2. Numerical Results

| Quantity | Value |
|---|---:|
| u_min | {u_min:.8e} |
| u_max | {u_max:.8e} |
| u_mean | {u_mean:.8e} |
| x location of maximum | {x_max:.4f} |
| y location of maximum | {y_max:.4f} |
| sampled grid size | {len(xs)} x {len(ys)} |

## 3. Generated Files

- `outputs/poisson2d_solution.csv`
- `outputs/poisson2d_summary.txt`
- `reports/poisson2d_heatmap.png`
- `reports/poisson2d_centerline.png`
- `reports/poisson2d_report.md`

## 4. FreeFEM++ Summary

```text
{summary_text}
```

## 5. Workflow

```text
FreeFEM++ simulation
↓
CSV result export
↓
Python post-processing
↓
Figure generation
↓
Markdown report generation
```
"""

    REPORT_PATH.write_text(report, encoding="utf-8")

    print("Post-processing finished.")
    print(f"Generated: {HEATMAP_PATH}")
    print(f"Generated: {CENTERLINE_PATH}")
    print(f"Generated: {REPORT_PATH}")


if __name__ == "__main__":
    main()
