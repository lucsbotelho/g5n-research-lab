"""Testes da verificação de integridade de fontes (g5n_integrity). Stdlib; dados sintéticos."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import g5n_integrity as gi  # noqa: E402

REG = json.loads((ROOT / "tests" / "fixtures" / "knowledge" / "registry.json").read_text(encoding="utf-8"))


def reg(mut=None):
    r = copy.deepcopy(REG)
    if mut:
        mut(r)
    return r


def codes(rep, sev=None):
    return {i["code"] for i in rep["issues"] if sev in (None, i["severity"])}


def rec(r, rid):
    return next(x for x in r["records"] if x["id"] == rid)


def src(r, sid):
    return next(x for x in r["sources"] if x["id"] == sid)


class Registro(unittest.TestCase):
    def test_fixture_valida_com_avisos_de_hash_ausente(self):
        rep = gi.check(reg(), str(ROOT))
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["counts"]["error"], 0)
        self.assertEqual({i["where"] for i in rep["issues"] if i["code"] == "SOURCE_HASH_MISSING"}, {"SRC-SYN-A", "SRC-SYN-B"})
        self.assertTrue(rep["summary"]["files_checked"])
        self.assertIn("não valida o conteúdo científico", rep["limitations"][0])

    def test_ids_duplicados_e_formato(self):
        def m(r):
            r["sources"].append(dict(src(r, "SRC-SYN-A")))
            r["records"].append(dict(rec(r, "REC-SYN-DSP-12")))
            src(r, "SRC-SYN-B")["id"] = "ruim id!"
            rec(r, "REC-SYN-SLOTS-250")["id"] = ""
        c = codes(gi.check(reg(m)))
        self.assertTrue({"SOURCE_ID_DUPLICATE", "RECORD_ID_DUPLICATE", "SOURCE_ID_FORMAT", "RECORD_ID_FORMAT"} <= c)

    def test_referencias_ausentes(self):
        def m(r):
            rec(r, "REC-SYN-DSP-12")["sources"][0]["ref"] = "SRC-NAO-EXISTE"
            rec(r, "REC-SYN-SLOTS-200")["contradictions"][0]["with"] = "REC-FANTASMA"
            rec(r, "REC-SYN-SLOTS-250")["contradictions"].append({"with": "REC-SYN-SLOTS-250", "note": "si mesmo"})
        rep = gi.check(reg(m))
        self.assertTrue({"SOURCE_REF_MISSING", "CONTRADICTION_REF_MISSING", "CONTRADICTION_SELF"} <= codes(rep, "error"))
        self.assertFalse(rep["ok"])

    def test_contradicao_assimetrica(self):
        def m(r):
            rec(r, "REC-SYN-SLOTS-250")["contradictions"] = []
        self.assertIn("CONTRADICTION_ASYMMETRIC", codes(gi.check(reg(m)), "warning"))

    def test_registros_inconsistentes(self):
        def m(r):
            a, b = rec(r, "REC-SYN-DSP-12"), rec(r, "REC-SYN-SLOTS-250")
            a["sources"][0]["kind"] = "secondary"  # confirmado só com fonte secundária
            a["contradictions"] = [{"with": "REC-SYN-SLOTS-200", "note": "x"}]
            b["gaps"] = []  # hipótese sem lacuna
            rec(r, "REC-SYN-SLOTS-200")["sources"] = []  # provável sem fonte
            rec(r, "REC-SYN-SLOTS-200")["scope"] = {"model": "SYN-1"}
        c = codes(gi.check(reg(m)), "error")
        self.assertTrue({"RECORD_CONFIRMED_WEAK_SOURCE", "RECORD_CONFIRMED_WITH_CONTRADICTION", "RECORD_HYPOTHESIS_NO_GAP",
                         "RECORD_NO_SOURCE", "RECORD_SCOPE_MISSING"} <= c)

    def test_classe_e_kind_invalidos_e_divergencia_de_kind(self):
        def m(r):
            rec(r, "REC-SYN-DSP-12")["class"] = "certo"
            src(r, "SRC-SYN-B")["kind"] = "blog"
            rec(r, "REC-SYN-SLOTS-250")["sources"][0]["kind"] = "original"
        rep = gi.check(reg(m))
        self.assertTrue({"RECORD_CLASS_INVALID", "SOURCE_KIND_INVALID"} <= codes(rep, "error"))
        self.assertIn("SOURCE_KIND_MISMATCH", codes(rep, "warning"))

    def test_proveniencia_e_licenca(self):
        def m(r):
            src(r, "SRC-SYN-A")["provenance"] = {}
            del src(r, "SRC-SYN-B")["license"]
            s = src(r, "SRC-AUD-A")
            s["license"], s["distribution"] = "pendente", "privado"
        rep = gi.check(reg(m))
        self.assertTrue({"SOURCE_NO_PROVENANCE", "SOURCE_NO_LICENSE"} <= codes(rep, "error"))
        self.assertIn("SOURCE_LICENSE_PENDING", codes(rep, "warning"))  # nunca tratada como publicável
        self.assertIn("SOURCE_NOT_PUBLIC", codes(rep, "info"))
        self.assertIn("SOURCE_DISTRIBUTION_INVALID", codes(gi.check(reg(lambda r: src(r, "SRC-SYN-A").pop("distribution")))))

    def test_hashes(self):
        with tempfile.TemporaryDirectory() as td:
            Path(td, "f.bin").write_bytes(b"abc")
            Path(td, "g.bin").write_bytes(b"abc")
            h = hashlib.sha256(b"abc").hexdigest()

            def base(r):
                r["sources"] = [dict(id="S1", kind="original", license="x", distribution="publico", provenance={"origin": "t"}, file="f.bin", sha256=h)]
                r["records"] = []
            self.assertEqual(codes(gi.check(reg(base), td), "error"), set())
            bad = lambda r: (base(r), r["sources"][0].update(sha256="0" * 64))  # noqa: E731
            self.assertIn("SOURCE_HASH_MISMATCH", codes(gi.check(reg(bad), td)))
            fmt = lambda r: (base(r), r["sources"][0].update(sha256="ABC"))  # noqa: E731
            self.assertIn("SOURCE_HASH_FORMAT", codes(gi.check(reg(fmt), td)))
            miss = lambda r: (base(r), r["sources"][0].update(file="nao.bin"))  # noqa: E731
            self.assertIn("SOURCE_FILE_MISSING", codes(gi.check(reg(miss), td)))
            nohash = lambda r: (base(r), r["sources"][0].pop("sha256"))  # noqa: E731
            self.assertIn("SOURCE_HASH_MISSING", codes(gi.check(reg(nohash), td), "warning"))
            dup = lambda r: (base(r), r["sources"].append(dict(r["sources"][0], id="S2", file="g.bin")))  # noqa: E731
            self.assertIn("SOURCE_HASH_DUPLICATE", codes(gi.check(reg(dup), td), "warning"))
            self.assertIn("SOURCE_FILE_UNCHECKED", codes(gi.check(reg(base)), "info"))  # sem --root

    def test_caminhos_inseguros(self):
        for f in ("/etc/passwd", "../fora.bin", "a/../../b", "C:\\x.bin", "C:x.bin", "", 5):
            def m(r, f=f):
                src(r, "SRC-AUD-A")["file"] = f
            self.assertIn("SOURCE_FILE_UNSAFE", codes(gi.check(reg(m), str(ROOT))), repr(f))

    def test_estrutura_invalida_e_nao_objetos(self):
        for bad in ([], {}, {"sources": [], "records": "x"}, {"sources": {}, "records": []}):
            with self.assertRaises(gi.InputError):
                gi.check(bad)
        rep = gi.check({"sources": [1], "records": [None]})
        self.assertTrue({"SOURCE_NOT_OBJECT", "RECORD_NOT_OBJECT"} <= codes(rep))

    def test_fonte_nao_usada_e_deterministico(self):
        def m(r):
            r["records"] = [x for x in r["records"] if x["id"] == "REC-SYN-DSP-12"]
            rec(r, "REC-SYN-DSP-12")["contradictions"] = []
        rep = gi.check(reg(m))
        self.assertIn("SOURCE_UNUSED", codes(rep, "info"))
        a, b = json.dumps(gi.check(reg(), str(ROOT)), sort_keys=True), json.dumps(gi.check(reg(), str(ROOT)), sort_keys=True)
        self.assertEqual(a, b)


def run(*a):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "g5n_integrity.py"), *a], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)


class Cli(unittest.TestCase):
    R = "tests/fixtures/knowledge/registry.json"

    def test_check_e_hash(self):
        r = run("check", self.R, "--root", ".")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertEqual((out["ok"], len(out["registry_sha256"])), (True, 64))
        h = run("hash", "tests/fixtures/audio/sine_1k_a.wav")
        self.assertEqual(json.loads(h.stdout)["files"][0]["sha256"], src(REG, "SRC-AUD-A")["sha256"])

    def test_erros_saem_com_codigo_certo(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td, "r.json")
            data = reg(lambda r: src(r, "SRC-SYN-A").update(id="SRC-SYN-B"))
            bad.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(run("check", str(bad)).returncode, 1)  # erros no registro
            out = Path(td, "o.json")
            self.assertEqual(run("check", str(bad), "--out", str(out)).returncode, 1)
            self.assertFalse(json.loads(out.read_text(encoding="utf-8"))["ok"])
            bad.write_text("{quebrado", encoding="utf-8")
            r = run("check", str(bad))
            self.assertEqual((r.returncode, r.stdout), (2, ""))
            self.assertIn("ERRO DE ENTRADA", r.stderr)
        for args in (("check", "ausente.json"), ("check", self.R, "--root", "nao_existe"), ("hash", "ausente.bin")):
            self.assertEqual(run(*args).returncode, 2, args)


if __name__ == "__main__":
    unittest.main()
