# FreeFEM++ 2D Poisson Simulation Report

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
| u_min | -3.05328000e-18 |
| u_max | 7.36351000e-02 |
| u_mean | 3.42123345e-02 |
| x location of maximum | 0.5000 |
| y location of maximum | 0.5000 |
| sampled grid size | 81 x 81 |

## 3. Generated Files

- `outputs/poisson2d_solution.csv`
- `outputs/poisson2d_summary.txt`
- `reports/poisson2d_heatmap.png`
- `reports/poisson2d_centerline.png`
- `reports/poisson2d_report.md`

## 4. FreeFEM++ Summary

```text
FreeFEM++ 2D Poisson simulation
Equation: -Delta u = source_value on [0,1]x[0,1]
Boundary condition: u = boundary_value on all boundaries
Mesh vertices = 1681
Mesh triangles = 3200
source_value = 1
boundary_value = 0
u_min = 1.35392e-63
u_max = 0.0736351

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
