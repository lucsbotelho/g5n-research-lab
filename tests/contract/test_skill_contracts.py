"""Contratos das skills da etapa 09: patch de entrada e relatórios (g5n_dsp, g5n_patch) × JSON Schema. Requer `jsonschema` (.venv).
  .venv/Scripts/python -m unittest discover -s tests/contract   (Linux/macOS: .venv/bin/python)
"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import contract  # noqa: E402
import g5n_catalog as gc  # noqa: E402
import g5n_dsp  # noqa: E402
import g5n_patch  # noqa: E402

try:
    import jsonschema  # noqa: F401
    TEM_LIB = True
except ImportError:
    TEM_LIB = False

CAT = gc.Catalog.load(str(ROOT / "tests" / "fixtures" / "catalog" / "synthetic_catalog.json"))
EXAMPLE = json.loads((ROOT / "tests" / "fixtures" / "patches" / "example_patch.json").read_text(encoding="utf-8"))


def chain(*names, fw="1.0"):
    return g5n_dsp.analyze(CAT, list(names), fw)


@unittest.skipUnless(TEM_LIB, "jsonschema ausente: usar .venv (requirements.txt)")
class ContratosDasSkills(unittest.TestCase):
    def test_patch_de_entrada(self):
        self.assertEqual(contract.validate("patch", EXAMPLE), [])
        self.assertEqual(contract.validate("patch", {"chain": [{"effect": "Alpha", "parameters": {"Gain": 1}}]}), [])
        for bad in ({}, {"chain": []}, {"chain": [{"effect": ""}]}, {"chain": [{"effect": "A", "dsp_cost": -1}]},
                    {"chain": [{"effect": "A", "dsp_cost": "12"}]}, {"chain": [{"effect": "A", "parameters": [{"name": "x"}]}]}):
            self.assertTrue(contract.validate("patch", bad), bad)

    def test_relatorios_dsp_validos(self):
        for names in (("Alpha", "Gamma"), ("Alpha", "Beta"), ("Alpha", "alpha", "LP-SYN"), ("Alpha",) * 5):
            self.assertEqual(contract.validate("dsp_report", chain(*names)), [], names)
        est = g5n_dsp.analyze(CAT, [{"effect": "Beta", "estimated_dsp": 10, "basis": "x"}], "1.0")
        self.assertEqual(contract.validate("dsp_report", est), [])
        self.assertEqual(contract.validate("dsp_report", g5n_dsp.analyze(CAT, ["Alpha"])), [])

    def test_schema_dsp_barra_total_inventado(self):
        r = copy.deepcopy(chain("Alpha", "Beta"))
        r["total"]["value"] = 12  # desconhecido tratado como zero → total inventado
        self.assertTrue(contract.validate("dsp_report", r))
        r = copy.deepcopy(chain("Alpha", "Beta"))
        r["verdict"] = "DENTRO_DO_LIMITE_ARITMETICO"  # veredito favorável com desconhecido
        self.assertTrue(contract.validate("dsp_report", r))
        r = copy.deepcopy(chain("Alpha"))
        r["costs"][0]["status"] = "ok"
        self.assertTrue(contract.validate("dsp_report", r))

    def test_relatorios_de_patch_validos_em_todos_os_vereditos(self):
        casos = {"REPROVADO": {"chain": [{"effect": "Alpha", "parameters": {"Gain": 500, "Tone": 1}}], "target": {"firmware": "1.0"}},
                 "INCOMPLETO": {"chain": [{"effect": "Alpha", "parameters": {"Gain": 1}}], "target": {"firmware": "1.0"}},
                 "NAO_VERIFICAVEL": EXAMPLE,
                 "TEORICAMENTE_COMPATIVEL_DOCUMENTAL": {"chain": [{"effect": "Alpha", "parameters": {"Gain": 1, "Tone": 1}}], "target": {"firmware": "1.0"}}}
        for veredito, patch in casos.items():
            rep = g5n_patch.inspect(CAT, patch)
            self.assertEqual(rep["verdict"], veredito)
            self.assertEqual(contract.validate("patch_report", rep), [], veredito)

    def test_relatorio_exige_avisos_e_proveniencia(self):
        rep = g5n_patch.inspect(CAT, EXAMPLE)
        for campo in ("warnings", "provenance", "findings", "verdict"):
            r = copy.deepcopy(rep)
            del r[campo]
            self.assertTrue(contract.validate("patch_report", r), campo)
        r = copy.deepcopy(rep)
        r["warnings"] = []
        self.assertTrue(contract.validate("patch_report", r))
        r = copy.deepcopy(rep)
        r["verdict"] = "VALIDO"
        self.assertTrue(contract.validate("patch_report", r))

    def test_cli_do_contrato_aceita_os_novos_tipos(self):
        import subprocess
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "contract.py"), "patch", str(ROOT / "tests" / "fixtures" / "patches" / "example_patch.json")],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
