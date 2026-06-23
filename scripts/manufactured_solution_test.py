from pathlib import Path
import json
import math
import os
import re
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
CASES_DIR = ROOT / "cases"
REPORT_DIR = ROOT / "reports"
LOG_DIR = ROOT / "logs"
DEFAULT_FREEFEM = "/Applications/FreeFem++.app/Contents/ff-4.15/bin/FreeFem++"


def generate_case(mesh_n: int) -> Path:
    CASES_DIR.mkdir(exist_ok=True)
    path = CASES_DIR / "manufactured_poisson2d.edp"
    path.write_text(
        f"""// Manufactured Poisson benchmark with a known exact solution.
int nMesh = {mesh_n};
mesh Th = square(nMesh, nMesh);
fespace Vh(Th, P1);
Vh u, v;

func uExact = sin(pi*x)*sin(pi*y);
func sourceTerm = 2.0*pi*pi*sin(pi*x)*sin(pi*y);
func dxExact = pi*cos(pi*x)*sin(pi*y);
func dyExact = pi*sin(pi*x)*cos(pi*y);

solve Poisson(u, v)
    = int2d(Th)(dx(u)*dx(v) + dy(u)*dy(v))
    - int2d(Th)(sourceTerm*v)
    + on(1, 2, 3, 4, u=0.0);

real l2Error = sqrt(int2d(Th)((u-uExact)^2));
real h1Error = sqrt(int2d(Th)((dx(u)-dxExact)^2 + (dy(u)-dyExact)^2));
real exactL2Norm = sqrt(int2d(Th)(uExact^2));

cout << "mesh_n = " << nMesh << endl;
cout << "vertices = " << Th.nv << endl;
cout << "triangles = " << Th.nt << endl;
cout << "l2_error = " << l2Error << endl;
cout << "relative_l2_error = " << l2Error/exactL2Norm << endl;
cout << "h1_seminorm_error = " << h1Error << endl;
""",
        encoding="utf-8",
    )
    return path


def extract(name: str, stdout: str) -> float:
    match = re.search(rf"{name} =\s*([0-9eE+\-.]+)", stdout)
    if match is None:
        raise RuntimeError(f"FreeFEM++ output did not contain {name}")
    return float(match.group(1))


def run_case(mesh_n: int) -> dict:
    freefem_bin = Path(os.environ.get("FREEFEM_BIN", DEFAULT_FREEFEM))
    if not freefem_bin.exists():
        raise FileNotFoundError("FreeFEM++ executable not found. Please set FREEFEM_BIN.")

    case_path = generate_case(mesh_n)
    command = [str(freefem_bin), str(case_path), "-nw"]
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)

    LOG_DIR.mkdir(exist_ok=True)
    (LOG_DIR / f"manufactured_mesh_{mesh_n}_stdout.txt").write_text(
        result.stdout, encoding="utf-8"
    )
    (LOG_DIR / f"manufactured_mesh_{mesh_n}_stderr.txt").write_text(
        result.stderr, encoding="utf-8"
    )
    if result.returncode != 0:
        raise RuntimeError(f"FreeFEM++ failed for manufactured mesh_n={mesh_n}")

    return {
        "mesh_n": mesh_n,
        "vertices": int(extract("vertices", result.stdout)),
        "triangles": int(extract("triangles", result.stdout)),
        "l2_error": extract("l2_error", result.stdout),
        "relative_l2_error": extract("relative_l2_error", result.stdout),
        "h1_seminorm_error": extract("h1_seminorm_error", result.stdout),
        "normal_end": "Normal End" in result.stdout,
    }


def observed_orders(errors: pd.Series) -> list[float]:
    orders = [math.nan]
    for previous, current in zip(errors.iloc[:-1], errors.iloc[1:]):
        orders.append(math.log(previous / current, 2.0))
    return orders


def write_outputs(df: pd.DataFrame) -> bool:
    REPORT_DIR.mkdir(exist_ok=True)
    df = df.copy()
    df["l2_observed_order"] = observed_orders(df["l2_error"])
    df["h1_observed_order"] = observed_orders(df["h1_seminorm_error"])

    l2_decreases = bool(df["l2_error"].is_monotonic_decreasing)
    h1_decreases = bool(df["h1_seminorm_error"].is_monotonic_decreasing)
    all_runs_normal = bool(df["normal_end"].all())
    finest_l2_order = float(df["l2_observed_order"].iloc[-1])
    finest_h1_order = float(df["h1_observed_order"].iloc[-1])
    passed = (
        all_runs_normal
        and l2_decreases
        and h1_decreases
        and finest_l2_order > 1.8
        and finest_h1_order > 0.8
    )

    df.to_csv(REPORT_DIR / "manufactured_solution_results.csv", index=False)
    status = {
        "overall_passed": passed,
        "exact_solution": "sin(pi*x)*sin(pi*y)",
        "source": "2*pi^2*sin(pi*x)*sin(pi*y)",
        "all_runs_normal": all_runs_normal,
        "l2_error_decreases": l2_decreases,
        "h1_error_decreases": h1_decreases,
        "finest_l2_observed_order": finest_l2_order,
        "finest_h1_observed_order": finest_h1_order,
    }
    (REPORT_DIR / "manufactured_solution_status.json").write_text(
        json.dumps(status, indent=2), encoding="utf-8"
    )

    plt.figure()
    plt.loglog(df["mesh_n"], df["l2_error"], marker="o", label="L2 error")
    plt.loglog(
        df["mesh_n"], df["h1_seminorm_error"], marker="s", label="H1 seminorm error"
    )
    plt.xlabel("mesh_n")
    plt.ylabel("error norm")
    plt.title("Manufactured-solution error")
    plt.grid(True, which="both")
    plt.legend()
    plt.savefig(REPORT_DIR / "manufactured_solution_errors.png", dpi=200, bbox_inches="tight")
    plt.close()

    rows = []
    for _, row in df.iterrows():
        l2_order = "-" if pd.isna(row["l2_observed_order"]) else f"{row['l2_observed_order']:.4f}"
        h1_order = "-" if pd.isna(row["h1_observed_order"]) else f"{row['h1_observed_order']:.4f}"
        rows.append(
            f"| {int(row['mesh_n'])} | {int(row['vertices'])} | {row['l2_error']:.8e} | "
            f"{row['relative_l2_error']:.8e} | {l2_order} | "
            f"{row['h1_seminorm_error']:.8e} | {h1_order} | {bool(row['normal_end'])} |"
        )

    report = f"""# Manufactured Poisson Benchmark Report

## Overall Status

**{'PASS' if passed else 'FAIL'}**

## Manufactured Problem

The exact solution is `u(x,y) = sin(pi*x) sin(pi*y)` on the unit square with zero Dirichlet boundary conditions. Applying `-Delta` gives the source `f(x,y) = 2*pi^2 sin(pi*x) sin(pi*y)`.

The benchmark computes the finite-element L2 error and H1 seminorm error directly by FreeFEM++ integration. For P1 elements, the expected asymptotic orders are two in L2 and one in H1.

## Results

| mesh_n | vertices | L2 error | relative L2 error | L2 order | H1 error | H1 order | normal_end |
|---:|---:|---:|---:|---:|---:|---:|---|
{chr(10).join(rows)}

## Acceptance Criteria

- Every FreeFEM++ run ends normally.
- L2 and H1 errors decrease under refinement.
- Finest-grid observed order is greater than 1.8 in L2 and 0.8 in H1.
"""
    (REPORT_DIR / "manufactured_solution_report.md").write_text(report, encoding="utf-8")
    return passed


def main() -> int:
    mesh_values = [10, 20, 40, 80]
    print("========== Manufactured Poisson benchmark ==========")
    rows = []
    for mesh_n in mesh_values:
        print(f"Running mesh_n = {mesh_n}")
        rows.append(run_case(mesh_n))
    passed = write_outputs(pd.DataFrame(rows))
    print(f"Overall status: {'PASS' if passed else 'FAIL'}")
    print("Generated: reports/manufactured_solution_report.md")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
