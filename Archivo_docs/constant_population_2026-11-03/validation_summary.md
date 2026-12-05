# Validaci?n num?rica completa

24 simulaciones: cuatro escenarios, dos modos y tres pasos. Desviaciones respecto al total inicial; no porcentajes de aceptaci?n.

| Escenario | Modo | h | max cambio Nf | max cambio Nm | max residuo F | max residuo M | Negativos | No finitos |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| tr4/0 | original | 0.1 | 6.995879e-02 | 9.896179e-02 | 4.007211e-16 | 1.040834e-17 | 0 | 0 |
| tr4/0 | original | 0.05 | 6.995878e-02 | 9.896179e-02 | 4.007211e-16 | 1.387779e-17 | 0 | 0 |
| tr4/0 | original | 0.025 | 6.995878e-02 | 9.896207e-02 | 4.475587e-16 | 1.387779e-17 | 0 | 0 |
| tr4/0 | constant_population | 0.1 | 6.661338e-16 | 7.771561e-16 | 2.005893e-16 | 1.387779e-17 | 0 | 0 |
| tr4/0 | constant_population | 0.05 | 4.440892e-16 | 4.440892e-16 | 3.502989e-16 | 8.510987e-18 | 0 | 0 |
| tr4/0 | constant_population | 0.025 | 9.992007e-16 | 8.881784e-16 | 4.814213e-16 | 1.387779e-17 | 0 | 0 |
| tr6/0 | original | 0.1 | 6.995686e-02 | 9.896179e-02 | 6.886852e-16 | 1.040834e-17 | 0 | 0 |
| tr6/0 | original | 0.05 | 6.995686e-02 | 9.896179e-02 | 2.307182e-16 | 1.214306e-17 | 0 | 0 |
| tr6/0 | original | 0.025 | 6.995686e-02 | 9.896207e-02 | 5.030698e-16 | 1.734723e-17 | 0 | 0 |
| tr6/0 | constant_population | 0.1 | 5.551115e-16 | 3.330669e-16 | 3.088570e-16 | 1.387779e-17 | 0 | 0 |
| tr6/0 | constant_population | 0.05 | 6.661338e-16 | 6.661338e-16 | 3.983139e-16 | 1.387779e-17 | 0 | 0 |
| tr6/0 | constant_population | 0.025 | 1.110223e-15 | 8.881784e-16 | 4.723987e-16 | 2.081668e-17 | 0 | 0 |
| tr8/0 | original | 0.1 | 6.995686e-02 | 9.896179e-02 | 6.886852e-16 | 1.040834e-17 | 0 | 0 |
| tr8/0 | original | 0.05 | 6.995686e-02 | 9.896179e-02 | 2.307182e-16 | 1.214306e-17 | 0 | 0 |
| tr8/0 | original | 0.025 | 6.995686e-02 | 9.896207e-02 | 5.030698e-16 | 1.734723e-17 | 0 | 0 |
| tr8/0 | constant_population | 0.1 | 5.551115e-16 | 3.330669e-16 | 3.088570e-16 | 1.387779e-17 | 0 | 0 |
| tr8/0 | constant_population | 0.05 | 6.661338e-16 | 6.661338e-16 | 3.983139e-16 | 1.387779e-17 | 0 | 0 |
| tr8/0 | constant_population | 0.025 | 1.110223e-15 | 8.881784e-16 | 4.723987e-16 | 2.081668e-17 | 0 | 0 |
| tr8/4 | original | 0.1 | 6.995709e-02 | 9.896179e-02 | 6.886852e-16 | 4.683753e-17 | 0 | 0 |
| tr8/4 | original | 0.05 | 6.995709e-02 | 9.896179e-02 | 2.307182e-16 | 4.645806e-17 | 0 | 0 |
| tr8/4 | original | 0.025 | 6.995709e-02 | 9.896207e-02 | 5.030698e-16 | 5.290907e-17 | 0 | 0 |
| tr8/4 | constant_population | 0.1 | 5.551115e-16 | 5.551115e-16 | 3.088570e-16 | 4.084732e-17 | 0 | 0 |
| tr8/4 | constant_population | 0.05 | 2.331468e-15 | 6.661338e-16 | 3.983139e-16 | 3.551694e-17 | 0 | 0 |
| tr8/4 | constant_population | 0.025 | 6.661338e-16 | 6.661338e-16 | 4.723987e-16 | 4.502150e-17 | 0 | 0 |

## Convergencia de compartimentos

| Escenario | Modo | max diferencia h=0.1/0.05 | max diferencia h=0.05/0.025 |
|---|---|---:|---:|
| tr4/0 | original | 1.095047e-04 | 5.818078e-06 |
| tr4/0 | constant_population | 1.097958e-04 | 5.833545e-06 |
| tr6/0 | original | 1.193652e-04 | 6.281290e-06 |
| tr6/0 | constant_population | 1.196748e-04 | 6.297582e-06 |
| tr8/0 | original | 1.193652e-04 | 6.281290e-06 |
| tr8/0 | constant_population | 1.196748e-04 | 6.297582e-06 |
| tr8/4 | original | 1.193652e-04 | 6.281290e-06 |
| tr8/4 | constant_population | 1.196748e-04 | 6.297582e-06 |
