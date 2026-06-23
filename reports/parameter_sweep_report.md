# Parameter Sweep and Sensitivity Report

## Overall Status

**PASS**

## Study Design

The sweep holds the mesh (`mesh_n = 40`), unit-square geometry, and zero Dirichlet boundary fixed. It runs four independent FreeFEM++ solves with uniform source values 0.5, 1.0, 1.5, and 2.0, then compares maximum and domain-mean responses.

## Results

| source | u_min | u_max | domain mean | u_max/source | runtime_seconds | normal_end |
|---:|---:|---:|---:|---:|---:|---|
| 0.50 | 6.76960000e-64 | 3.68176000e-02 | 1.75365000e-02 | 7.36352000e-02 | 0.078044 | True |
| 1.00 | 1.35392000e-63 | 7.36351000e-02 | 3.50730000e-02 | 7.36351000e-02 | 0.027715 | True |
| 1.50 | 2.03088000e-63 | 1.10453000e-01 | 5.26095000e-02 | 7.36353333e-02 | 0.025735 | True |
| 2.00 | 2.70784000e-63 | 1.47270000e-01 | 7.01460000e-02 | 7.36350000e-02 | 0.028702 | True |

## Sensitivity Analysis

- Fitted sensitivity `d(u_max)/d(source)`: **7.36350200e-02**
- Fitted intercept: **1.50000000e-07**
- Linear-fit R-squared: **0.999999999978**
- Relative spread of `u_max/source`: **4.52682307e-06**

The Poisson model is linear for fixed geometry and boundary conditions, so proportional response is expected. The automated criterion requires R-squared above 0.999 and response-ratio spread below one percent.
