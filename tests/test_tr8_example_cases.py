"""Compatibilidad del selector de casos del ejemplo Tr8 para HPV y CC."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


class Tr8ExampleCasesTests(unittest.TestCase):
    # Carga el ejemplo sin ejecutar simulaciones de HPV y CC al importar.
    @classmethod
    def setUpClass(cls):
        path=Path(__file__).resolve().parents[1]/"examples/tr8_deterministic.py"
        spec=importlib.util.spec_from_file_location("tr8_case_example",path)
        cls.example=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.example)

    # Conserva caso cero por defecto y permite seleccionar caso cuatro explicitamente.
    def test_default_and_explicit_case(self):
        args=["--omega-group","A16","--omega-alpha","0.01","--omega-variant","central","--omega-source","group"]
        for suffix,expected in (([],0),(["--case","4"],4)):
            with patch.object(self.example,"run") as run:
                self.example.main(args+suffix)
                self.assertEqual(run.call_args.kwargs["case"],expected)
                self.assertEqual(run.call_args.kwargs["omega_selection"].group,"A16")

    # Rechaza casos fuera de los siete escenarios de vacunacion HPV.
    def test_invalid_case(self):
        with patch.object(self.example,"run") as run:
            with self.assertRaises(SystemExit):self.example.main(["--case","7"])
            run.assert_not_called()
