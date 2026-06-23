# Extension Features

This submission claims exactly the following five extension features.

## 1. Automatic Physical Result Validation

**What it does:** Checks that solver outputs exist and have the expected columns, contain no NaNs, satisfy positivity and near-zero-boundary expectations, place the maximum near the center, and show a normal FreeFEM++ termination. It emits both human-readable and machine-readable status and fails with a nonzero exit code if a check fails.

**Implemented by:** `scripts/validate_results.py`, producing `reports/validation_report.md` and `reports/validation_status.json`.

**Why it is distinct:** Basic result collection and visualization do not establish that the numerical field is physically consistent or that the solver completed normally. This adds automated quality gates.

**Run or verify:**

```bash
python scripts/validate_results.py
```

Inspect `reports/validation_report.md` for the individual checks and overall PASS/FAIL result.

## 2. Mesh Convergence Study

**What it does:** Runs the Poisson model at mesh resolutions 10, 20, 40, and 80, records mesh statistics and runtime, measures the change in maximum solution value, and checks a two-percent convergence criterion.

**Implemented by:** `scripts/convergence_test.py`, with the generated case in `cases/convergence_poisson2d.edp` and results under `reports/convergence_*`.

**Why it is distinct:** A basic workflow needs only one successful simulation. This feature executes a controlled multi-resolution numerical study and quantifies discretization stability.

**Run or verify:**

```bash
export FREEFEM_BIN="/path/to/FreeFem++"
python scripts/convergence_test.py
```

Inspect `reports/convergence_report.md`, `reports/convergence_status.json`, and both convergence plots.

## 3. Exact-Solution Error Estimation Using a Manufactured Poisson Benchmark

**What it does:** Solves a manufactured Poisson problem whose exact solution is `sin(pi*x) sin(pi*y)`. FreeFEM++ integrates the L2 error and H1 seminorm error against that exact field on four meshes, and the analysis calculates observed error orders.

**Implemented by:** `scripts/manufactured_solution_test.py`, with the generated case in `cases/manufactured_poisson2d.edp` and evidence under `reports/manufactured_solution_*`.

**Why it is distinct:** Physical plausibility checks cannot quantify discretization error because the true solution is unknown. The manufactured benchmark supplies an analytical reference and measures numerical accuracy directly.

**Run or verify:**

```bash
export FREEFEM_BIN="/path/to/FreeFem++"
python scripts/manufactured_solution_test.py
```

Inspect `reports/manufactured_solution_report.md`, `reports/manufactured_solution_results.csv`, and `reports/manufactured_solution_status.json`.

## 4. Reproducible Logging and Metadata Tracking

**What it does:** Captures FreeFEM++ standard output and error, the exact solver command, resolved task parameters, timestamps, generated case path, output paths, return code, and workflow status. Convergence runs also retain separate per-mesh logs.

**Implemented by:** `run_freefem` and `write_run_metadata` in `agent/freefem_agent.py`, plus logging in `scripts/convergence_test.py`. Artifacts are stored in `logs/`.

**Why it is distinct:** Producing plots does not preserve execution provenance. This feature records enough machine-readable context to audit and reproduce a run.

**Run or verify:** Run the Agent once, then inspect:

```bash
python -m json.tool logs/run_metadata.json
```

Also review `logs/freefem_stdout.txt` and `logs/freefem_stderr.txt`.

## 5. Automatic Parameter Sweep and Sensitivity Analysis

**What it does:** Runs four independent FreeFEM++ simulations with uniform source values 0.5, 1.0, 1.5, and 2.0 while holding mesh, geometry, and boundary conditions fixed. It compares maximum and domain-mean responses, fits the sensitivity of maximum solution value to source strength, and checks linearity using R-squared and response-ratio spread.

**Implemented by:** `scripts/parameter_sweep.py`, with the generated case in `cases/parameter_sweep_poisson2d.edp`, per-source logs under `logs/sweep_source_*`, and evidence under `reports/parameter_sweep_*`.

**Why it is distinct:** Generating one configurable case does not analyze parameter dependence. This feature executes a controlled ensemble, aggregates the runs, estimates a numerical sensitivity coefficient, and automatically tests the expected proportional response.

**Run or verify:**

```bash
export FREEFEM_BIN="/path/to/FreeFem++"
python scripts/parameter_sweep.py
```

Inspect `reports/parameter_sweep_report.md`, `reports/parameter_sweep_results.csv`, `reports/parameter_sweep_status.json`, and `reports/parameter_sweep_sensitivity.png`.
