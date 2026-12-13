"""Testes contratuais (D-031): schemas × corpus, triagem de subagentes, renderizador de tags.
Requer `jsonschema` (D-036): executar com o Python do `.venv/`.
  .venv/Scripts/python -m unittest discover -s tests/contract   (Linux/macOS: .venv/bin/python)
"""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import contract  # noqa: E402
import render_tags  # noqa: E402

try:
    import jsonschema  # noqa: F401
    TEM_LIB = True
except ImportError:
    TEM_LIB = False

CORPUS = json.loads((Path(__file__).parent / "corpus.json").read_text(encoding="utf-8"))
OK = next(c["doc"] for c in CORPUS if c["name"] == "result DONE")
PY = sys.executable


@unittest.skipUnless(TEM_LIB, "jsonschema ausente: usar .venv (requirements.txt)")
class Schemas(unittest.TestCase):
    def test_schemas_sao_draft_2020_12_validos(self):
        for k in contract.KINDS:
            contract._validator(k)  # check_schema levanta se inválido

    def test_corpus(self):
        for c in CORPUS:
            erros = contract.validate(c["kind"], c["doc"])
            self.assertEqual(not erros, c["valid"], f"{c['name']}: {erros}")

    def test_erros_sao_estaveis(self):
        bad = {"id": "x"}
        self.assertEqual(contract.validate("result", bad), contract.validate("result", copy.deepcopy(bad)))

    def test_delegation_do_diretor_cobre_todos_os_campos_do_schema(self):
        props = json.loads((ROOT / "schemas" / "delegation.schema.json").read_text(encoding="utf-8"))["properties"]
        completo = next(c["doc"] for c in CORPUS if c["name"] == "delegation completa")
        self.assertEqual(set(props), set(completo))


@unittest.skipUnless(TEM_LIB, "jsonschema ausente")
class Triagem(unittest.TestCase):
    def test_valido(self):
        t = contract.triage(json.dumps(OK))
        self.assertEqual((t["status"], t["result"]["id"]), ("valid", "R-001"))

    def test_json_em_bloco_markdown(self):
        self.assertEqual(contract.triage("segue:\n```json\n" + json.dumps(OK) + "\n```")["status"], "valid")

    def test_silencio_e_corte_silencioso_nunca_viram_done(self):
        for txt in (None, "", "   \n", "Ainda estou lendo o arquivo f2.txt...", "ok, feito"):
            t = contract.triage(txt)
            self.assertEqual((t["status"], t["result"]), ("invalid", None), repr(txt))

    def test_json_ambiguo_ou_ilegivel(self):
        bloco = "```json\n" + json.dumps(OK) + "\n```"
        for txt in (bloco + "\n" + bloco, "{quebrado", "[1, 2]", "```json\n{x}\n```"):
            self.assertEqual(contract.triage(txt)["status"], "invalid", txt[:30])

    def test_fora_do_contrato(self):
        bad = {**OK, "done": "OK"}
        t = contract.triage(json.dumps(bad))
        self.assertEqual(t["status"], "invalid")
        self.assertIn("contrato inválido", t["reason"])

    def test_incompleto_exige_nao_promover(self):
        parcial = next(c["doc"] for c in CORPUS if c["name"] == "result PARTIAL com aviso e gap")
        t = contract.triage(json.dumps(parcial))
        self.assertEqual((t["status"], t["reason"]), ("incomplete", "done=PARTIAL"))


class Tags(unittest.TestCase):
    def test_render_exemplo_e_ordem(self):
        txt = render_tags.render(OK)
        self.assertEqual(txt.splitlines()[0], "[TASK] Listar efeitos")
        self.assertIn("- SRC-0001 (confirmado): lista oficial", txt)
        self.assertIn("[RESULT] " + json.dumps({"efeitos": ["A", "B"]}, ensure_ascii=False, separators=(",", ":")), txt)
        self.assertTrue(txt.rstrip().endswith("[DONE] DONE"))
        self.assertEqual(render_tags.lint(txt), [])

    def test_idempotente_e_so_tags_pertinentes(self):
        self.assertEqual(render_tags.render(OK), render_tags.render(copy.deepcopy(OK)))
        txt = render_tags.render(OK)
        for ausente in ("[WARNING]", "[BLOCKED]", "[GAP]", "[DECISION]", "[HANDOFF]", "[REGRESSION]"):
            self.assertNotIn(ausente, txt)

    def test_complementacao_gap(self):
        r = {**OK, "done": "PARTIAL", "warnings": ["w"], "next": ["R-9"],
             "gap": {"reason": "falta fonte", "action": "pesquisar", "acceptance": "fonte classificada"}}
        txt = render_tags.render(r)
        pos = [txt.index(t) for t in ("[GAP]", "[REASON]", "[ACTION]", "[ACCEPTANCE]", "[NEXT]")]
        self.assertEqual(pos, sorted(pos))
        self.assertEqual(render_tags.lint(txt), [])

    def test_lint(self):
        self.assertEqual(render_tags.lint("[TASK] a\n[RESULT] b\n[DONE] DONE"), [])
        self.assertTrue(render_tags.lint("[RESULT] b\n[TASK] a"))            # ordem
        self.assertTrue(render_tags.lint("[TASK] a\n[TASK] b"))              # repetida
        self.assertTrue(render_tags.lint("[TASK] a\n[FOO] x"))               # fora do vocabulário

    @unittest.skipUnless(TEM_LIB, "jsonschema ausente")
    def test_cli_exit_codes(self):
        def run(args, stdin):
            return subprocess.run([PY, str(ROOT / "scripts" / args[0]), *args[1:]], input=stdin, capture_output=True,
                                  text=True, encoding="utf-8")
        r = run(["render_tags.py"], json.dumps(OK))
        self.assertEqual((r.returncode, r.stdout.splitlines()[0]), (0, "[TASK] Listar efeitos"))
        self.assertEqual(run(["render_tags.py"], json.dumps({"id": "x"})).returncode, 1)   # contrato inválido
        self.assertEqual(run(["render_tags.py"], "não é json").returncode, 2)              # entrada ilegível
        self.assertEqual(run(["contract.py", "result"], json.dumps(OK)).returncode, 0)
        self.assertEqual(run(["contract.py", "result"], "{}").returncode, 1)
        self.assertEqual(run(["contract.py", "foo"], "{}").returncode, 2)


if __name__ == "__main__":
    unittest.main()
