"""Testes do analisador de áudio (g5n_audio) com WAVs SINTÉTICOS gerados aqui (nenhuma gravação real). Requer NumPy (D-082) e,
para os contratos, `jsonschema`: use o Python do `.venv/`.
  .venv/Scripts/python -m unittest discover -s tests/contract   (Linux/macOS: .venv/bin/python)
"""
import hashlib
import json
import math
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import g5n_audio as ga  # noqa: E402

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None
try:
    import contract
    import jsonschema  # noqa: F401
    TEM_LIB = True
except ImportError:
    TEM_LIB = False

AUD = ROOT / "tests" / "fixtures" / "audio"


def synth_sine(path, amp, fs=8000, secs=0.5, f=1000):
    """Gera as fixtures sintéticas versionadas (mono, 16 bits)."""
    t = np.arange(int(fs * secs)) / fs
    x = (amp * np.sin(2 * np.pi * f * t) * 32768).round().astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(fs)
        w.writeframes(x.tobytes())


def make_wav(path, x, fs=8000, bits=16, kind="int", ext=False, tag=None, drop_fmt=False, drop_data=False, data_extra=0, cut=0, block_align=None):
    x = np.asarray(x, dtype=np.float64)
    x = x[:, None] if x.ndim == 1 else x
    ch = x.shape[1]
    if kind == "float":
        data, ftag = x.astype("<f%d" % (bits // 8)).tobytes(), 3
    else:
        ftag = 1
        if bits == 8:
            data = np.clip(np.round(x * 128) + 128, 0, 255).astype(np.uint8).tobytes()
        elif bits == 24:
            v = np.clip(np.round(x * 2 ** 23), -2 ** 23, 2 ** 23 - 1).astype(np.int32)
            data = np.stack([v & 255, (v >> 8) & 255, (v >> 16) & 255], -1).astype(np.uint8).tobytes()
        else:
            data = np.clip(np.round(x * 2 ** (bits - 1)), -2 ** (bits - 1), 2 ** (bits - 1) - 1).astype("<i%d" % (bits // 8)).tobytes()
    align = block_align or ch * bits // 8
    wtag = tag if tag is not None else (0xFFFE if ext else ftag)
    fmt = struct.pack("<HHIIHH", wtag, ch, fs, fs * align, align, bits)
    if ext:
        fmt += struct.pack("<HHIH", 22, bits, 0, ftag) + ga.PCM_GUID_TAIL
    data = data + b"\x01" * data_extra
    body = b"WAVE" + ((b"fmt " + struct.pack("<I", len(fmt)) + fmt) if not drop_fmt else b"") + \
        ((b"data" + struct.pack("<I", len(data)) + data + (b"\0" if len(data) & 1 else b"")) if not drop_data else b"")
    raw = b"RIFF" + struct.pack("<I", len(body)) + body
    Path(path).write_bytes(raw[:len(raw) - cut] if cut else raw)
    return path


def sine(a=0.5, f=1000, fs=8000, secs=1.0, phase=0.0):
    t = np.arange(int(fs * secs)) / fs
    return a * np.sin(2 * np.pi * f * t + phase)


@unittest.skipUnless(np is not None, "NumPy ausente: usar .venv (requirements.txt)")
class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        cls.d = Path(cls._td.name)

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()

    def wav(self, name, *a, **k):
        return str(make_wav(self.d / name, *a, **k))

    def an(self, name, *a, **k):
        return ga.analyze(self.wav(name, *a, **k))

    def band(self, rep, ch, name_start):
        return next(b for b in rep["channels"][ch]["spectrum"]["bands"] if b["band"].startswith(name_start))["fraction"]


class Metricas(Base):
    def test_silencio(self):
        c = self.an("sil.wav", np.zeros(4000))["channels"][0]
        self.assertEqual((c["silent"], c["peak"]["linear"], c["rms"]["dbfs"], c["peak"]["dbfs"], c["crest_factor"]["linear"]), (True, 0.0, None, None, None))
        self.assertEqual(c["spectrum"]["status"], "silent")
        json.dumps(c, allow_nan=False)  # nenhum -inf/NaN na saída

    def test_seno_e_valores_analiticos(self):
        r = self.an("s.wav", sine(0.5))
        c = r["channels"][0]
        self.assertAlmostEqual(c["peak"]["dbfs"], -6.021, delta=0.01)
        self.assertAlmostEqual(c["rms"]["dbfs"], -9.031, delta=0.01)
        self.assertAlmostEqual(c["crest_factor"]["linear"], math.sqrt(2), delta=0.002)
        self.assertAlmostEqual(c["crest_factor"]["db"], 3.01, delta=0.01)
        self.assertAlmostEqual(c["dc_offset"], 0.0, delta=1e-4)
        sp = c["spectrum"]
        self.assertLess(abs(sp["dominant_frequency_hz"] - 1000), sp["resolution_hz"] / 4)
        self.assertLess(abs(sp["spectral_centroid_hz"] - 1000), 10)
        self.assertGreater(self.band(r, 0, "médio 500"), 0.99)
        self.assertAlmostEqual(sum(b["fraction"] for b in sp["bands"]), 1.0, places=4)
        self.assertEqual((r["format"]["duration_s"], r["format"]["frames"], r["format"]["sample_rate_hz"]), (1.0, 8000, 8000))

    def test_amplitudes(self):
        for a in (0.01, 0.1, 0.25, 0.9):
            c = self.an("a.wav", sine(a))["channels"][0]
            self.assertAlmostEqual(c["peak"]["dbfs"], 20 * math.log10(a), delta=0.01, msg=a)
            self.assertAlmostEqual(c["rms"]["dbfs"], 20 * math.log10(a / math.sqrt(2)), delta=0.02, msg=a)

    def test_dc(self):
        c = self.an("dc.wav", sine(0.25) + 0.2)["channels"][0]
        self.assertAlmostEqual(c["dc_offset"], 0.2, delta=1e-3)

    def test_distribuicao_de_energia_dois_tons(self):
        r = self.an("tt.wav", sine(0.5, 1000, 16000) + sine(0.25, 3000, 16000), fs=16000)
        ratio = self.band(r, 0, "médio 500") / self.band(r, 0, "médio-agudo")
        self.assertAlmostEqual(ratio, 4.0, delta=0.2)  # potência (0,5²)/(0,25²) = 4

    def test_ruido_branco_distribui_por_largura_de_banda(self):
        x = np.random.default_rng(1).standard_normal(48000 * 4) * 0.1
        r = self.an("wn.wav", x, fs=48000, bits=32, kind="float")
        self.assertAlmostEqual(self.band(r, 0, "brilho"), 14 / 24, delta=0.02)
        self.assertAlmostEqual(self.band(r, 0, "médio 500"), 1.5 / 24, delta=0.01)
        self.assertAlmostEqual(self.band(r, 0, "acima"), 4 / 24, delta=0.02)

    def test_mono_estereo_independentes(self):
        r = self.an("st.wav", np.stack([sine(0.5, 1000), sine(0.25, 2500)], 1))
        self.assertEqual(len(r["channels"]), 2)
        self.assertAlmostEqual(r["channels"][0]["peak"]["dbfs"], -6.02, delta=0.02)
        self.assertAlmostEqual(r["channels"][1]["peak"]["dbfs"], -12.04, delta=0.02)
        self.assertLess(abs(r["channels"][1]["spectrum"]["dominant_frequency_hz"] - 2500), 5)
        self.assertEqual([c["index"] for c in r["channels"]], [0, 1])

    def test_taxas_de_amostragem(self):
        for fs in (8000, 22050, 44100, 48000, 96000):
            r = self.an("fs.wav", sine(0.5, 1000, fs, 0.5), fs=fs)
            self.assertEqual(r["format"]["sample_rate_hz"], fs)
            self.assertLess(abs(r["channels"][0]["spectrum"]["dominant_frequency_hz"] - 1000), 3, fs)
            self.assertAlmostEqual(r["channels"][0]["spectrum"]["bandwidth_hz"], fs / 2, delta=fs / 8192 * 2)

    def test_formatos_suportados(self):
        for kw in (dict(bits=8), dict(bits=16), dict(bits=24), dict(bits=32), dict(bits=32, kind="float"), dict(bits=64, kind="float"),
                   dict(bits=24, ext=True), dict(bits=32, kind="float", ext=True)):
            r = self.an("f.wav", sine(0.5), **kw)
            tol = 0.1 if kw["bits"] == 8 else 0.01
            self.assertAlmostEqual(r["channels"][0]["peak"]["dbfs"], -6.02, delta=tol, msg=kw)
            self.assertEqual((r["format"]["bits"], r["format"]["encoding"], r["format"]["extensible"]),
                             (kw["bits"], "IEEE_FLOAT" if kw.get("kind") else "PCM_INT", kw.get("ext", False)))

    def test_saturacao_e_indicio_nao_prova(self):
        sq = np.where(np.sin(2 * np.pi * 100 * np.arange(8000) / 8000) >= 0, 1.0, -1.0)
        c = self.an("sq.wav", sq)["channels"][0]
        self.assertTrue(c["saturation"]["possible_saturation"])
        self.assertGreater(c["saturation"]["longest_run"], 10)
        self.assertIn("não prova", c["saturation"]["note"])
        r = self.an("sq.wav", sq)
        self.assertTrue(any("possível saturação" in w for w in r["warnings"]))
        one = np.zeros(4000)
        one[10] = 1.0  # uma amostra isolada no limite: indício fraco, sem sinalizar saturação
        c = self.an("one.wav", one)["channels"][0]
        self.assertEqual((c["saturation"]["at_limit_samples"], c["saturation"]["possible_saturation"]), (1, False))
        clean = self.an("cl.wav", sine(0.5))["channels"][0]["saturation"]
        self.assertEqual((clean["at_limit_samples"], clean["possible_saturation"]), (0, False))

    def test_float_acima_do_fundo_de_escala(self):
        c = self.an("fl.wav", sine(1.5), bits=32, kind="float")["channels"][0]
        self.assertGreater(c["saturation"]["above_full_scale_samples"], 0)
        self.assertGreater(c["peak"]["linear"], 1.0)

    def test_espectro_curto(self):
        self.assertEqual(self.an("short.wav", sine(0.5, secs=0.02))["channels"][0]["spectrum"]["status"], "too_short")

    def test_hash_e_determinismo(self):
        p = self.wav("h.wav", sine(0.5))
        a, b = ga.analyze(p), ga.analyze(p)
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        self.assertEqual(a["file"]["sha256"], hashlib.sha256(Path(p).read_bytes()).hexdigest())
        self.assertEqual(a["file"]["name"], "h.wav")
        self.assertNotIn(str(self.d), json.dumps(a))  # sem caminho local
        self.assertTrue(any("LUFS" in s and "THD" in s for s in a["limitations"]))
        self.assertNotIn("lufs", json.dumps({k: v for k, v in a.items() if k != "limitations"}).lower())

    def test_dados_truncados_geram_aviso(self):
        r = self.an("tr.wav", sine(0.5, secs=0.5), cut=1001)
        self.assertTrue(any("truncado" in w for w in r["warnings"]))
        r = self.an("odd.wav", sine(0.5, secs=0.5), data_extra=1)
        self.assertTrue(any("incompletos" in w for w in r["warnings"]))


class Invalidos(Base):
    def err(self, path, **kw):
        with self.assertRaises(ga.AudioError) as cm:
            ga.analyze(str(path), **kw)
        return str(cm.exception)

    def test_arquivos_invalidos(self):
        self.assertIn("não foi possível ler", self.err(self.d / "nao_existe.wav"))
        (self.d / "vazio.wav").write_bytes(b"")
        self.assertIn("RIFF/WAVE", self.err(self.d / "vazio.wav"))
        (self.d / "lixo.wav").write_bytes(bytes(range(256)) * 4)
        self.assertIn("RIFF/WAVE", self.err(self.d / "lixo.wav"))
        (self.d / "avi.wav").write_bytes(b"RIFF\x04\x00\x00\x00AVI ")
        self.assertIn("RIFF/WAVE", self.err(self.d / "avi.wav"))
        (self.d / "rf64.wav").write_bytes(b"RF64" + b"\0" * 4 + b"WAVE" + b"\0" * 20)
        self.assertIn("RF64", self.err(self.d / "rf64.wav"))

    def test_formatos_nao_suportados_tem_erro_claro(self):
        for name, kw, trecho in (("adpcm", dict(tag=2), "MS ADPCM"), ("alaw", dict(tag=6), "A-law"), ("mp3", dict(tag=0x55), "MPEG layer 3"),
                                 ("b12", dict(bits=12, block_align=2), "não suportado"), ("f16", dict(bits=16, kind="float"), "não suportado")):
            msg = self.err(make_wav(self.d / (name + ".wav"), sine(0.5, secs=0.1), **kw))
            self.assertIn("não suportado", msg)
            self.assertIn(trecho, msg)

    def test_estrutura_invalida(self):
        self.assertIn("'fmt '", self.err(make_wav(self.d / "nf.wav", sine(0.5, secs=0.1), drop_fmt=True)))
        self.assertIn("'data'", self.err(make_wav(self.d / "nd.wav", sine(0.5, secs=0.1), drop_data=True)))
        self.assertIn("block align", self.err(make_wav(self.d / "ba.wav", sine(0.5, secs=0.1), block_align=4)))
        self.assertIn("sem amostras", self.err(make_wav(self.d / "z.wav", np.zeros(0))))
        self.assertIn("NaN", self.err(make_wav(self.d / "nan.wav", np.array([0.1, np.nan, 0.2]), bits=32, kind="float")))

    def test_limite_de_tamanho(self):
        p = make_wav(self.d / "big.wav", sine(0.5, secs=0.1))
        self.assertIn("--max-mb", self.err(p, max_mb=0))

    def test_extensible_com_subformato_desconhecido(self):
        p = make_wav(self.d / "ex.wav", sine(0.5, secs=0.1), ext=True)
        raw = bytearray(p.read_bytes())
        i = raw.index(ga.PCM_GUID_TAIL)
        raw[i + 2] ^= 0xFF
        p.write_bytes(bytes(raw))
        self.assertIn("EXTENSIBLE", self.err(p))

    def test_cli_codigos_de_saida(self):
        def run(*a, code=None):
            return subprocess.run([sys.executable, str(ROOT / "scripts" / "g5n_audio.py"), *a], capture_output=True, text=True, encoding="utf-8")
        ok = run("analyze", str(AUD / "sine_1k_a.wav"))
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertEqual(json.loads(ok.stdout)["format"]["sample_rate_hz"], 8000)
        bad = run("analyze", str(self.d / "lixo.wav"))
        self.assertEqual((bad.returncode, bad.stdout), (2, ""))
        self.assertIn("ERRO DE ENTRADA", bad.stderr)
        self.assertEqual(run("analyze", str(AUD / "sine_1k_a.wav"), "--fft-size", "1000").returncode, 2)
        self.assertEqual(run("compare", str(AUD / "sine_1k_a.wav")).returncode, 2)  # argparse: falta B
        out = self.d / "o.json"
        self.assertEqual(run("analyze", str(AUD / "sine_1k_a.wav"), "--out", str(out)).returncode, 0)
        self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["tool"], "g5n_audio")

    def test_sem_numpy_sai_com_3(self):
        code = ("import sys; sys.modules['numpy']=None; sys.path.insert(0, %r); import g5n_audio; "
                "sys.exit(g5n_audio.main(['analyze','x.wav']))" % str(ROOT / "scripts"))
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 3)
        self.assertIn("NumPy ausente", r.stderr)


COND = {"same_input_signal": True, "variable_under_test": "ganho de teste", "repetitions": 3}


class Comparacao(Base):
    def cmp(self, a, b, cond=COND, **ka):
        pa, pb = self.wav("A.wav", a[0] if isinstance(a, tuple) else a, **(a[1] if isinstance(a, tuple) else {})), \
            self.wav("B.wav", b[0] if isinstance(b, tuple) else b, **(b[1] if isinstance(b, tuple) else {}))
        return ga.compare(pa, pb, cond, **ka)

    def status(self, rep):
        return {c["id"]: c["status"] for c in rep["checks"]}

    def test_valida_quando_tudo_confere(self):
        r = self.cmp(sine(0.5), sine(0.5))
        self.assertEqual(r["classification"], "TECNICAMENTE_VALIDA")
        self.assertEqual(r["reasons"], [])
        self.assertFalse(r["conclusion_allowed"])
        self.assertIn("não determinam qual timbre é melhor", r["statement"])
        self.assertEqual(r["alignment"]["lag_samples"], 0)
        self.assertAlmostEqual(r["deltas"]["items"][0]["rms_dbfs"], 0.0, delta=0.01)
        self.assertTrue(r["residual"]["identical_after_alignment"])  # mesmo sinal: nulo exato (resíduo zero ⇒ dBFS nulo, não -inf)

    def test_ganho_diferente_e_limitada_e_delta_correto(self):
        r = self.cmp(sine(0.5), sine(0.25))
        self.assertEqual((r["classification"], self.status(r)["gain"]), ("LIMITADA", "limit"))
        d = r["deltas"]["items"][0]
        self.assertAlmostEqual(d["rms_dbfs"], -6.02, delta=0.03)  # B − A
        self.assertAlmostEqual(d["peak_dbfs"], -6.02, delta=0.03)
        self.assertAlmostEqual(d["crest_factor_db"], 0.0, delta=0.05)
        self.assertTrue(all(abs(x["delta"]) < 0.5 for x in d["band_fraction_delta_points"]))  # distribuição relativa não depende do ganho
        self.assertAlmostEqual(r["residual"]["gain_applied_to_b"]["db"], 6.02, delta=0.03)
        self.assertAlmostEqual(r["deltas"]["gain_offset_db"], -6.02, delta=0.03)

    def test_sem_condicoes_ou_entrada_diferente_nao_verifica(self):
        pa, pb = self.wav("A.wav", sine(0.5)), self.wav("B.wav", sine(0.5))
        for cond in (None, {}, dict(COND, same_input_signal=False), {k: v for k, v in COND.items() if k != "same_input_signal"},
                     {k: v for k, v in COND.items() if k != "variable_under_test"}):
            r = ga.compare(pa, pb, cond)
            self.assertEqual(r["classification"], "NAO_VERIFICAVEL", cond)
            self.assertIsNone(r["deltas"])
            self.assertIsNone(r["residual"])
            self.assertEqual(self.status(r)["conditions"], "unverifiable")

    def test_repeticoes_insuficientes_limitam(self):
        for rep in (1, 2):
            r = self.cmp(sine(0.5), sine(0.5), dict(COND, repetitions=rep))
            self.assertEqual((r["classification"], self.status(r)["repetitions"]), ("LIMITADA", "limit"))
        r = self.cmp(sine(0.5), sine(0.5), {k: v for k, v in COND.items() if k != "repetitions"})
        self.assertEqual(r["classification"], "LIMITADA")

    def test_taxas_diferentes(self):
        r = self.cmp((sine(0.5, fs=8000), {}), (sine(0.5, fs=16000), dict(fs=16000)))
        self.assertEqual((r["classification"], self.status(r)["sample_rate"]), ("LIMITADA", "limit"))
        self.assertEqual(r["alignment"], {"performed": False})
        self.assertIsNone(r["residual"])
        self.assertIn("banda comum até 4000", r["deltas"]["items"][0]["spectrum_basis"])
        self.assertNotIn("alignment", self.status(r))

    def test_canais_diferentes_usa_mono_mix(self):
        r = self.cmp(sine(0.5), (np.stack([sine(0.5), sine(0.5)], 1), {}))
        self.assertEqual((r["classification"], self.status(r)["channels"]), ("LIMITADA", "limit"))
        self.assertEqual((r["deltas"]["basis"], r["deltas"]["items"][0]["channel"]), ("mono mix (canais diferentes)", "mono_mix"))

    def test_duracao_formato_e_saturacao(self):
        r = self.cmp(sine(0.5, secs=1.0), sine(0.5, secs=1.3))
        self.assertEqual(self.status(r)["duration"], "limit")
        r = self.cmp(sine(0.5), (sine(0.5), dict(bits=32, kind="float")))
        self.assertEqual(self.status(r)["format_unit"], "limit")
        sq = np.where(np.sin(2 * np.pi * 100 * np.arange(8000) / 8000) >= 0, 1.0, -1.0)
        r = self.cmp(sine(0.5), sq)
        self.assertEqual(self.status(r)["saturation"], "limit")
        self.assertIn("indício, não prova", " ".join(r["reasons"]))

    def test_silencio_nao_verificavel(self):
        r = self.cmp(sine(0.5), np.zeros(8000))
        self.assertEqual((r["classification"], r["deltas"]), ("NAO_VERIFICAVEL", None))
        self.assertEqual(self.status(r)["signal_present"], "unverifiable")

    def test_alinhamento_e_sinal_do_deslocamento(self):
        x = np.random.default_rng(3).standard_normal(16000) * 0.1
        late = np.concatenate([np.zeros(40), x])[:16000]  # B atrasado 40 amostras (5 ms)
        r = self.cmp(x, late)
        self.assertEqual((r["alignment"]["lag_samples"], r["alignment"]["lag_ms"]), (40, 5.0))
        self.assertEqual(self.status(r)["alignment"], "limit")
        self.assertGreater(r["alignment"]["correlation_peak"], 0.95)
        res = r["residual"]
        self.assertTrue(res["identical_after_alignment"] or res["residual_re_a_db"] < -50)  # após alinhar, o nulo é (quase) perfeito
        r = self.cmp(late, x)
        self.assertEqual(r["alignment"]["lag_samples"], -40)

    def test_baixa_correlacao_com_entrada_declarada_igual(self):
        rng = np.random.default_rng(5)
        r = self.cmp(rng.standard_normal(16000) * 0.1, rng.standard_normal(16000) * 0.1)
        self.assertEqual((r["classification"], self.status(r)["correlation"]), ("LIMITADA", "limit"))

    def test_condicoes_malformadas_e_desconhecidas(self):
        pa = self.wav("A.wav", sine(0.5))
        for bad in ([], "x", dict(COND, repetitions=True), dict(COND, repetitions=0), dict(COND, same_input_signal="sim")):
            with self.assertRaises(ga.AudioError, msg=bad):
                ga.compare(pa, pa, bad)
        r = ga.compare(pa, pa, dict(COND, cor="azul"))
        self.assertTrue(any("cor" in w for w in r["warnings"]))

    def test_nao_calcula_metricas_sem_requisitos(self):
        r = self.cmp(sine(0.5), sine(0.25))
        txt = json.dumps({k: v for k, v in r.items() if k not in ("limitations", "statement")}, ensure_ascii=False).lower()
        for banned in ("lufs", "thd", "true_peak", "melhor", "pior"):
            self.assertNotIn(banned, txt, banned)


@unittest.skipUnless(np is not None and TEM_LIB, "NumPy/jsonschema ausentes: usar .venv")
class FixturesESchemas(Base):
    def test_fixtures_versionadas_sao_reproduziveis(self):
        for name, amp in (("sine_1k_a.wav", 0.5), ("sine_1k_b.wav", 0.25)):
            synth_sine(self.d / name, amp)
            self.assertEqual((self.d / name).read_bytes(), (AUD / name).read_bytes(), name)
        reg = json.loads((ROOT / "tests" / "fixtures" / "knowledge" / "registry.json").read_text(encoding="utf-8"))
        h = next(s["sha256"] for s in reg["sources"] if s["id"] == "SRC-AUD-A")
        self.assertEqual(h, hashlib.sha256((AUD / "sine_1k_a.wav").read_bytes()).hexdigest())

    def test_relatorios_validam_nos_schemas(self):
        for name in ("sil.wav", "s.wav"):
            x = np.zeros(4000) if name == "sil.wav" else sine(0.5)
            self.assertEqual(contract.validate("audio_report", ga.analyze(self.wav(name, x))), [], name)
        self.assertEqual(contract.validate("audio_report", ga.analyze(self.wav("st.wav", np.stack([sine(0.5), sine(0.2, 300)], 1), bits=24))), [])
        self.assertEqual(contract.validate("audio_report", ga.analyze(self.wav("sh.wav", sine(0.5, secs=0.02)))), [])
        a, b = self.wav("A.wav", sine(0.5)), self.wav("B.wav", sine(0.25))
        for cond in (COND, None, dict(COND, same_input_signal=False)):
            self.assertEqual(contract.validate("audio_comparison", ga.compare(a, b, cond)), [], cond)
        self.assertEqual(contract.validate("audio_comparison", ga.compare(a, a, COND)), [])  # TECNICAMENTE_VALIDA

    def test_schema_barra_afirmacoes_indevidas(self):
        a = self.wav("A.wav", sine(0.5))
        rep = ga.compare(a, a, COND)
        import copy
        r = copy.deepcopy(rep)
        r["conclusion_allowed"] = True
        self.assertTrue(contract.validate("audio_comparison", r))
        r = copy.deepcopy(rep)
        r["checks"][0]["status"] = "limit"  # válida com um limite: incoerente
        self.assertTrue(contract.validate("audio_comparison", r))
        r = copy.deepcopy(ga.compare(a, a, None))
        r["deltas"] = {"items": []}  # não verificável com deltas: incoerente
        self.assertTrue(contract.validate("audio_comparison", r))
        r = copy.deepcopy(ga.analyze(a))
        r["file"]["sha256"] = "xyz"
        self.assertTrue(contract.validate("audio_report", r))
        r = copy.deepcopy(ga.analyze(a))
        del r["limitations"]
        self.assertTrue(contract.validate("audio_report", r))

    def test_skill_de_audio_estrutura_e_exemplos(self):
        txt = (ROOT / ".claude" / "skills" / "g5n-audio-analyzer" / "SKILL.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(txt.splitlines()), 100)
        m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", txt)
        self.assertEqual(m.group(1), "g5n-audio-analyzer")
        for s in ("## Quando usar", "## Entrada", "## Saída", "## Erros", "## Critérios", "## Exemplo", "raiz do repositório", "dBFS", "NumPy"):
            self.assertIn(s, txt)
        self.assertNotRegex(txt, r"(?i)C:\\|/Users/|lucas")
        lines = [l.strip() for l in txt.splitlines() if l.strip().startswith("python scripts/")]
        self.assertEqual(len(lines), 2)
        for l in lines:
            r = subprocess.run([sys.executable, *l.split()[1:]], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
            self.assertEqual(r.returncode, 0, r.stderr)
            json.loads(r.stdout)
        cmp_ = json.loads(r.stdout)
        self.assertEqual(cmp_["classification"], "LIMITADA")  # o que a skill promete no exemplo


if __name__ == "__main__":
    unittest.main()
