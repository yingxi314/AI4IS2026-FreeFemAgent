from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_PATHS = [
    "README.md",
    "EXTENSIONS.md",
    "agent/freefem_agent.py",
    "cases",
    "outputs",
    "reports",
    "logs",
    "requirements.txt",
    "scripts/run_demo.sh",
    "reports/poisson2d_report.md",
    "reports/validation_report.md",
    "reports/convergence_report.md",
    "reports/manufactured_solution_report.md",
    "reports/manufactured_solution_results.csv",
    "reports/manufactured_solution_status.json",
    "reports/parameter_sweep_report.md",
    "reports/parameter_sweep_results.csv",
    "reports/parameter_sweep_status.json",
    "scripts/manufactured_solution_test.py",
    "scripts/parameter_sweep.py",
]


def main() -> int:
    missing = []
    print("Submission file check")
    for relative_path in REQUIRED_PATHS:
        exists = (ROOT / relative_path).exists()
        print(f"[{'PASS' if exists else 'FAIL'}] {relative_path}")
        if not exists:
            missing.append(relative_path)

    if missing:
        print(f"\nFAILED: {len(missing)} required path(s) missing.")
        return 1

    print(f"\nPASS: all {len(REQUIRED_PATHS)} required paths exist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
