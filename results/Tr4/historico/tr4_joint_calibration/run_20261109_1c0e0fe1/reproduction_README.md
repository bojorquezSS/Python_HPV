# Reproducción del primer experimento

Fuentes Python y protocolo archivados en `reproduction_sources`. Las versiones y semillas están en `configuration.json`; la ejecución original utilizó Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1 y Matplotlib 3.11.2.

Desde la raíz del proyecto, ejecutar en un destino nuevo:

```powershell
.venv/Scripts/python.exe -B -m unittest discover -s tests -p test_tr4_joint_temporal_calibration.py -v
.venv/Scripts/python.exe -B -m hpv.models.tr4.joint_temporal_calibration --output results/tr4_joint_calibration/otra_ejecucion
```

No reutilizar esta carpeta de resultados. El generador produce tablas y figuras desde los artefactos; la interpretación científica final incluye una revisión experta posterior que no modifica la selección congelada. El límite de reloj puede afectar reproducibilidad de finales si otra máquina agota el presupuesto; en la ejecución original se alcanzaron los seis inicios antes del límite.
