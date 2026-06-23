# Manufactured Poisson Benchmark Report

## Overall Status

**PASS**

## Manufactured Problem

The exact solution is `u(x,y) = sin(pi*x) sin(pi*y)` on the unit square with zero Dirichlet boundary conditions. Applying `-Delta` gives the source `f(x,y) = 2*pi^2 sin(pi*x) sin(pi*y)`.

The benchmark computes the finite-element L2 error and H1 seminorm error directly by FreeFEM++ integration. For P1 elements, the expected asymptotic orders are two in L2 and one in H1.

## Results

| mesh_n | vertices | L2 error | relative L2 error | L2 order | H1 error | H1 order | normal_end |
|---:|---:|---:|---:|---:|---:|---:|---|
| 10 | 121 | 1.36397000e-02 | 2.72794000e-02 | - | 3.46689000e-01 | - | True |
| 20 | 441 | 3.44902000e-03 | 6.89804000e-03 | 1.9836 | 1.74188000e-01 | 0.9930 | True |
| 40 | 1681 | 8.64751000e-04 | 1.72950000e-03 | 1.9958 | 8.72003000e-02 | 0.9982 | True |
| 80 | 6561 | 2.16345000e-04 | 4.32689000e-04 | 1.9990 | 4.36135000e-02 | 0.9996 | True |

## Acceptance Criteria

- Every FreeFEM++ run ends normally.
- L2 and H1 errors decrease under refinement.
- Finest-grid observed order is greater than 1.8 in L2 and 0.8 in H1.
