"""Read-only numerical interpretation of saved results; no solver or optimizer.

Creates new supplementary artifacts and a copy of the final scientific report.
Run once from the workspace root after the bounded experiment has finished.
"""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import shutil


root = Path.cwd()
out = Path(__file__).resolve().parent


def save_json(name, value):
    with (out/name).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)


def read_json(name):
    return json.loads((out/name).read_text(encoding="utf-8"))


with (out/"annual_predictions_2016_2023.csv").open(encoding="utf-8", newline="") as handle:
    rows = list(csv.DictReader(handle))
lookup = {(int(row["year"]), row["indicator"]): row for row in rows}
changes = []
for indicator in ("HPV_f", "LSIL", "HSIL", "CC"):
    for year in range(2017, 2024):
        before, after = lookup[year-1, indicator], lookup[year, indicator]
        if not before["observed"] or not after["observed"]:
            continue
        observed = float(after["observed"])-float(before["observed"])
        predicted = float(after["predicted"])-float(before["predicted"])
        period = "training" if year <= 2021 else "validation_crossing" if year == 2022 else "validation_internal"
        changes.append([indicator, year-1, year, period, observed, predicted,
                        100*observed/float(before["observed"]),
                        100*predicted/float(before["predicted"]), observed*predicted > 0])
with (out/"temporal_changes.csv").open("x", encoding="utf-8", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["indicator", "year_from", "year_to", "period", "observed_change_cases",
                     "predicted_change_cases", "observed_change_percent", "predicted_change_percent",
                     "direction_agrees"])
    writer.writerows(changes)
summary = {}
for period in ("training", "validation_crossing", "validation_internal"):
    subset = [row for row in changes if row[3] == period]
    summary[period] = {"comparisons": len(subset), "same_direction": sum(row[-1] for row in subset)}
save_json("temporal_summary.json", summary)

# Archive executable sources and protocol without changing the code used to fit.
archive = out/"reproduction_sources"
archive.mkdir(exist_ok=False)
for path in (root/"src").rglob("*.py"):
    target = archive/path.relative_to(root)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
for name in ("docs/tr4_joint_calibration_protocol.md", "docs/tr4_joint_calibration_results.md",
             "tests/test_tr4_joint_temporal_calibration.py", "pyproject.toml"):
    target = archive/name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root/name, target)
with (out/"reproduction_README.md").open("x", encoding="utf-8") as handle:
    handle.write("# Reproducción del primer experimento\n\n"
                 "Fuentes Python y protocolo archivados en `reproduction_sources`. "
                 "Las versiones y semillas están en `configuration.json`; la ejecución "
                 "original utilizó Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1 y Matplotlib 3.11.2.\n\n"
                 "Desde la raíz del proyecto, ejecutar en un destino nuevo:\n\n"
                 "```powershell\n"
                 ".venv/Scripts/python.exe -B -m unittest discover -s tests -p test_tr4_joint_temporal_calibration.py -v\n"
                 ".venv/Scripts/python.exe -B -m hpv.models.tr4.joint_temporal_calibration --output results/tr4_joint_calibration/otra_ejecucion\n"
                 "```\n\n"
                 "No reutilizar esta carpeta de resultados. El generador produce tablas y figuras "
                 "desde los artefactos; la interpretación científica final incluye una revisión "
                 "experta posterior que no modifica la selección congelada. El límite de reloj "
                 "puede afectar reproducibilidad de finales si otra máquina agota el presupuesto; "
                 "en la ejecución original se alcanzaron los seis inicios antes del límite.\n")

with (out/"scientific_results_final.md").open("x", encoding="utf-8") as handle:
    handle.write((root/"docs/tr4_joint_calibration_results.md").read_text(encoding="utf-8"))
frozen = read_json("selection_freeze_manifest.json")
freeze_checks = {name: hashlib.sha256((out/name).read_bytes()).hexdigest() == expected
                 for name, expected in frozen.items()}
source_checks = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() == expected
                 for name, expected in read_json("source_hashes.json").items()}
save_json("delivery_integrity.json", {"frozen_files": freeze_checks, "source_files": source_checks,
          "all_frozen_unchanged": all(freeze_checks.values()), "all_fit_sources_unchanged": all(source_checks.values()),
          "checked_utc": datetime.now(timezone.utc).isoformat()})
assert all(freeze_checks.values()) and all(source_checks.values())

before = read_json("preservation_before.json")
changed, missing = [], []
for i, (name, expected) in enumerate(before.items(), 1):
    path = root/name
    if not path.exists():
        missing.append(name)
    elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        changed.append(name)
    if i % 500 == 0:
        print("PRESERVATION_PROGRESS", i, "/", len(before), flush=True)
save_json("preservation_after.json", {"protected_files": len(before), "changed": changed,
          "missing": missing, "passed": not changed and not missing,
          "authorized_changes": ["docs/tr4_joint_calibration_protocol.md", "docs/tr4_joint_calibration_results.md"],
          "new_modules": ["src/hpv/models/tr4/joint_temporal_calibration.py",
                          "src/hpv/models/tr4/joint_temporal_report.py",
                          "tests/test_tr4_joint_temporal_calibration.py"]})
assert not changed and not missing
print(json.dumps({"temporal_summary": summary, "protected_files": len(before), "preserved": True}), flush=True)
