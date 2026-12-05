# Revisión final de demography.py

Revisión solicitada antes de transmisión. Las fórmulas del módulo no se modificaron.

## 1. Los 309 valores no se cargan desde MATLAB

Hay 12 vectores calculados en Python, cada uno de 25 elementos (300 valores):
pf.Af, pf.Af_100mil, pf.Of, pf.mf, pf.mfAs, pf.df, pf.d;
pm.Am, pm.Am_100mil, pm.Om, pm.mm, pm.dm.

Los nueve escalares restantes se distribuyen así:
- Calculados: N0F, N0M, mC, mCAs, muC y CI_Vf (6).
- Prescritos por el original: N0F_100mil, N0M_100mil y CI_Vm (3).

Por tanto, 306 valores se obtienen mediante operaciones y tres son condiciones
fijas originales. No es preciso llamar «calculados» a esos tres escalares fijos.
Los datos de población y defunciones se transcriben del script, no de los .mat.

Importaciones del módulo:
- from dataclasses import dataclass
- import numpy as np
- from numpy.typing import NDArray

Las referencias .mat sólo se leen en pruebas. Una prueba adicional bloquea
builtins.open, Path.open y scipy.io.loadmat mientras se recalculan las tasas
con denominadores modificados: todos los efectos esperados se verificaron.

## 2. Fórmulas, unidades y condiciones iniciales

- A_z = (P15_19_z / 5) / N_z: fracción de población/año.
- A_z_100mil = A_z * 100000: presentación.
- O_z = (P45_49_z / 5) / N_z: año^-1.
- m_z = defunciones / población: año^-1; se conserva el grupo de edad.
- mC y mCAs: sumas de defunciones / sumas de población 2017–2023.
- muC = 4967/40434, sin revisar su interpretación epidemiológica.
- dm = Om + mm; df = Of + mf - mC; d = (mfAs - mCAs) + muC.
- N0F = N0M = 100000/100000.
- CI_Vf = ((P15_19_f[0]/5)/Nf_datos[0])*0.83, R521; CI_Vm = 0.

Se confirman sólo las condiciones iniciales incluidas en demography (vacunación
y poblaciones iniciales). No se afirmó haber migrado todo el vector de estados.

## 3. Versión de las referencias

Fuente actual, BD_Rev_2016a2040.mat y BD_Rev_A2.mat coinciden byte a byte
con las referencias congeladas. SHA-256 comprobados en esta revisión:
- main_BD_ParamRev2016_2040.m.txt: 9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209
- BD_Rev_2016a2040.mat: 65bdb24adaf35a3cf4baaeeefccddbe7412f8726b9d6f17fbd2a8599a3e08879
- BD_Rev_A2.mat: 230ae6fe52c345232cd7805959bef28cd588e4d3137509e96f9fdf5c65a1c66a

Los 309 valores del subconjunto demográfico siguen coincidiendo; error máximo 0.
Esto acredita correspondencia numérica y ausencia de cambios desde la captura.
No es una nueva ejecución de MATLAB ni acredita por sí solo cómo se generó
cada archivo. Se conserva esa limitación en lugar de inferirla de sus fechas.

## 4. Cobertura

Las pruebas recorren todos los 21 campos: no muestrean años. También cubren
los 12 vectores de entrada, dos conteos GLOBOCAN, los nueve campos de
presentación, los 15 campos demográficos A2, los ejes, independencia de datos
y ausencia de lecturas de referencias durante el cálculo.

Resultado de la suite tras añadir transmisión: 18 pruebas aprobadas
(10 de demografía, 8 de transmisión), sin omisiones en este workspace.

## Decisión

La revisión permite continuar únicamente con transmisión histórica, como
autorizó el usuario. No se aplicó ninguna corrección científica a demography.
