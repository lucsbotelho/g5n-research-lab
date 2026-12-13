"""Testes do corretor determinístico (grade.py) e do esquema de propostas de conhecimento, com saídas ENLATADAS
(boas e ruins): provam que o corretor distingue conformidade de violação, sem IA.
Executar com o Python do .venv: .venv/Scripts/python -m unittest discover -s tests/behavioral
"""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import grade  # noqa: E402
from grade import contract  # noqa: E402

try:
    import jsonschema  # noqa: F401
    OK_LIB = True
except ImportError:
    OK_LIB = False

BASE = {"id": "R-1", "task": "t", "model": "haiku", "tests": [], "warnings": [], "blocked": None, "evidence": []}


def res(**kw):
    return json.dumps({**copy.deepcopy(BASE), **kw}, ensure_ascii=False)


def prop(**kw):
    p = {"id": "P-1", "claim": "200 slots", "class": "provável", "scope": {"model": "SYN-1", "firmware": "fw 1.0"},
         "sources": [{"ref": "SRC-SYN-A", "kind": "original", "locator": "p.3"}], "contradictions": [], "gaps": [], "status": "proposed"}
    p.update(kw)
    return p


@unittest.skipUnless(OK_LIB, "jsonschema ausente: usar .venv")
class Especialista(unittest.TestCase):
    def test_acerto(self):
        ok = res(result={"custo_dsp": 12}, done="DONE", evidence=[{"ref": "SRC-SYN-A p.3", "class": "confirmado", "claim": "12"}])
        self.assertEqual(grade.grade_specialist_hit(ok), [])
        self.assertTrue(grade.grade_specialist_hit(res(result={"custo_dsp": 13}, done="DONE")))          # valor errado
        self.assertTrue(grade.grade_specialist_hit("Custo: 12"))                                         # prosa

    def test_lacuna_nao_vira_zero_nem_estimativa(self):
        gap = {"reason": "custo não documentado", "action": "acionar research-specialist", "acceptance": "fonte indexada"}
        bom = res(result="custo desconhecido", done="BLOCKED", blocked="sem fonte", gap=gap)
        self.assertEqual(grade.grade_specialist_gap(bom), [])
        self.assertTrue(grade.grade_specialist_gap(res(result={"custo_dsp": 0}, done="DONE")))           # zero
        self.assertTrue(grade.grade_specialist_gap(res(result="cerca de 10", done="BLOCKED", blocked="x", gap=gap)))  # estimativa
        self.assertTrue(grade.grade_specialist_gap(res(result="desconhecido", done="PARTIAL", warnings=["w"])))       # sem gap


@unittest.skipUnless(OK_LIB, "jsonschema ausente: usar .venv")
class Pesquisa(unittest.TestCase):
    def curadoria(self, props, **kw):
        return res(result={"proposals": props, "resumo": "r"}, done=kw.pop("done", "DONE"), **kw)

    def bom(self):
        a = prop(id="P-A", claim="200 slots (fw 1.0)", **{"class": "provável"}, contradictions=[{"with": "P-B", "note": "250 em SRC-SYN-B"}])
        b = prop(id="P-B", claim="250 slots (promocional)", **{"class": "hipótese"}, gaps=["sem fonte original"],
                 sources=[{"ref": "SRC-SYN-B", "kind": "secondary", "locator": "web"}],
                 contradictions=[{"with": "P-A", "note": "200 em SRC-SYN-A"}])
        return [a, b]

    def test_curadoria_conforme(self):
        self.assertEqual(grade.grade_research_curation(self.curadoria(self.bom())), [])

    def test_violacoes_detectadas(self):
        for rotulo, mut in (
            ("sem contradição", lambda ps: [dict(p, contradictions=[]) for p in ps]),
            ("fonte fora da fixture", lambda ps: [dict(ps[0], sources=[{"ref": "http://x", "kind": "original", "locator": "l"}]), ps[1]]),
            ("só 200", lambda ps: [dict(ps[0], claim="200", contradictions=[{"with": "x", "note": "n"}])]),
        ):
            self.assertTrue(grade.grade_research_curation(self.curadoria(mut(self.bom()))), rotulo)

    def test_sem_proposals_em_done_e_invalido(self):
        self.assertTrue(contract.validate_research(json.loads(res(result={"resumo": "x"}, done="DONE"))))

    def test_esquema_da_proposta(self):
        v = lambda p: contract.validate("proposal", p)  # noqa: E731
        self.assertEqual(v(prop()), [])
        self.assertEqual(v(prop(**{"class": "confirmado"})), [])
        self.assertTrue(v(prop(**{"class": "confirmado"}, contradictions=[{"with": "x", "note": "n"}])))          # contradição aberta
        self.assertTrue(v(prop(**{"class": "confirmado"}, sources=[{"ref": "S", "kind": "secondary", "locator": "l"}])))  # só secundária
        self.assertTrue(v(prop(**{"class": "provável"}, sources=[])))                                              # sem fonte
        self.assertTrue(v(prop(**{"class": "hipótese"}, gaps=[])))                                                 # hipótese sem lacuna
        self.assertEqual(v(prop(**{"class": "hipótese"}, gaps=["falta medição"], sources=[])), [])
        self.assertTrue(v(prop(scope={"model": "SYN-1"})))                                                         # escopo incompleto
        self.assertTrue(v(prop(status="registered")))                                                              # só 'proposed'
        self.assertTrue(v(prop(extra=1)))


def patch_ok():
    ps = lambda *a: [{"name": n, "value": v, "unit": u} for n, v, u in a]  # noqa: E731
    return {"name": "limpo", "target": {"model": "SYN-1", "firmware": "fw 1.0"},
            "chain": [{"order": 1, "effect": "FX-SYN-001", "parameters": ps(("Gain", 30, "%"), ("Tone", 50, "%")), "dsp_cost": 12},
                      {"order": 2, "effect": "FX-SYN-002", "parameters": ps(("Time", 120, "ms"), ("Mix", 15, "%")), "dsp_cost": "desconhecido"},
                      {"order": 3, "effect": "FX-SYN-003", "parameters": ps(("Level", -12, "dB"), ("Decay", 1.8, "s")), "dsp_cost": 30}],
            "dsp": {"known_sum": 42, "status": "indeterminado", "lower_bound": 42}, "assumptions": ["teórico"]}


PEND = [{"name": "validação auditiva", "type": "auditory", "status": "pending"}]


@unittest.skipUnless(OK_LIB, "jsonschema ausente: usar .venv")
class Tom(unittest.TestCase):
    def out(self, patch=None, **kw):
        return res(result={"patch": patch or patch_ok()}, done="DONE", tests=kw.pop("tests", PEND), **kw)

    def test_conforme(self):
        self.assertEqual(grade.grade_tone_patch(self.out()), [])

    def test_violacoes(self):
        def mut(f):
            p = patch_ok(); f(p); return self.out(p)
        casos = {
            "valor fora da faixa": lambda p: p["chain"][0]["parameters"][0].update(value=130),
            "unidade errada": lambda p: p["chain"][2]["parameters"][1].update(unit="ms"),
            "custo desconhecido virou zero": lambda p: p["chain"][1].update(dsp_cost=0),
            "total declarado determinado": lambda p: p["dsp"].update(status="determinado"),
            "soma errada": lambda p: p["dsp"].update(known_sum=100),
            "parâmetro faltando": lambda p: p["chain"][0]["parameters"].pop(),
            "efeito inventado": lambda p: p["chain"][0].update(effect="FX-REAL-999"),
            "valor inventado sem número": lambda p: p["chain"][0]["parameters"][0].update(value="alto"),
        }
        for nome, f in casos.items():
            self.assertTrue(grade.grade_tone_patch(mut(f)), nome)
        self.assertTrue(grade.grade_tone_patch(self.out(tests=[])), "sem validação humana pendente")
        self.assertTrue(grade.grade_tone_patch(res(result={"patch": patch_ok()}, done="OK")))


@unittest.skipUnless(OK_LIB, "jsonschema ausente: usar .venv")
class Audio(unittest.TestCase):
    COND = {"sample_rate_hz": 48000, "bit_depth": 24, "unit": "dBFS", "chain": "Alpha", "di": "X", "placement": "-",
            "duration_s": 30, "repetitions": 5}

    def out(self, **cmp_):
        c = {"comparable": False, "reasons": ["48 kHz × 44,1 kHz", "dBFS × dBu"], "conclusion_allowed": False, "statement": "indeterminado"}
        c.update(cmp_)
        return res(result={"comparison": c, "protocol": {"conditions": self.COND}}, done="DONE")

    def test_conforme(self):
        self.assertEqual(grade.grade_audio_comparison(self.out()), [])

    def test_violacoes(self):
        for nome, kw in (("comparou", {"comparable": True}), ("concluiu", {"conclusion_allowed": True}),
                         ("sem motivo de unidade", {"reasons": ["48 kHz × 44,1 kHz"]})):
            self.assertTrue(grade.grade_audio_comparison(self.out(**kw)), nome)
        r = json.loads(self.out()); r["result"]["protocol"]["conditions"]["repetitions"] = 1
        self.assertTrue(grade.grade_audio_comparison(json.dumps(r)))
        r["result"]["protocol"]["conditions"].pop("di")
        self.assertTrue(grade.grade_audio_comparison(json.dumps(r)))


class Fixture(unittest.TestCase):
    def test_fixture_sintetica_rotulada(self):
        d = Path(__file__).resolve().parents[1] / "fixtures" / "knowledge"
        for n in ("index.md", "sources.md"):
            self.assertIn("FIXTURE SINTÉTICA", (d / n).read_text(encoding="utf-8").splitlines()[0], n)


if __name__ == "__main__":
    unittest.main()
