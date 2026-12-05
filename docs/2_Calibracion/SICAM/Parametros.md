# ¿Como se consideran los parametros?

## Calibrados

En F1 y G estimamos 14 parámetros:
Parámetros	Cantidad	Descripción
CI	2	\(I_{f0},L_0,H_0\) son tres CI estimadas
Transmisión	8	\(\beta_f\) y \(\beta_m\), cada una en cuatro bloques temporales
Progresión	12	\(PL,PH,PrC\), cada una en cuatro bloques temporales

Hay una precisión importante: la tabla anterior muestra las cantidades de valores por bloques, no 14 parámetros escalares independientes. No debemos confundir las variables epidemiológicas con los coeficientes efectivamente optimizados. Para identificar exactamente los 14 grados de libertad de F1/G debemos consultar su configuración científica.

## No calibramos
Se conservan los valores establecidos en la parametrización científica original.

Por ejemplo:
Parámetro	Comportamiento
\(e_V=0.93\)	Fijo
\(\gamma_f=0.72\)	Fijo
\(\gamma_m=1.36\)	Fijo
\(r_I=0.32\)	Fijo
\(r_L=0.22\)	Fijo
\(V_{f0}=0\)	CI fija
\(C_{f0}=0.000318\)	CI fija
\(I_{m0}=0.05\)	CI fija
Tasas demográficas	Predeterminadas, pero pueden variar por año
Vacunación femenina	Calendario histórico predeterminado
Vacunación masculina	Nula