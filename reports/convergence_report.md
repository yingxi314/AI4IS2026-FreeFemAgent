# Mesh Convergence Report

## Overall Status

**PASS**

## Convergence Criterion

The mesh convergence check uses the relative change of the maximum solution value between the two finest meshes.

Criterion:

relative change < 2 percent

Final relative change:

**3.69252657e-04**

## Results

| mesh_n | vertices | triangles | u_min | u_max | relative_u_max_change | runtime_seconds | normal_end |
|---:|---:|---:|---:|---:|---:|---:|---|
| 10 | 121 | 200 | 1.28131000e-62 | 7.30984000e-02 | - | 0.068764 | True |
| 20 | 441 | 800 | 4.31126000e-63 | 7.35267000e-02 | 5.82509483e-03 | 0.028533 | True |
| 40 | 1681 | 3200 | 1.35392000e-63 | 7.36351000e-02 | 1.47212403e-03 | 0.031578 | True |
| 80 | 6561 | 12800 | 4.07448000e-64 | 7.36623000e-02 | 3.69252657e-04 | 0.045991 | True |

## Generated Files

- reports/convergence_results.csv
- reports/convergence_status.json
- reports/convergence_umax.png
- reports/convergence_runtime.png
