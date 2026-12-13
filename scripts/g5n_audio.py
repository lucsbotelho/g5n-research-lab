#!/usr/bin/env python3
"""Analisador de áudio WAV e comparação A/B (skill g5n-audio-analyzer). Offline; somente leitura. Requer NumPy (D-082; use `.venv/`).

Formatos: WAV (RIFF) PCM inteiro 8/16/24/32 bits e IEEE float 32/64 bits, inclusive WAVE_FORMAT_EXTENSIBLE com esses subformatos.
Qualquer outro formato (ADPCM, A-law, µ-law, MP3, RF64…) é recusado com erro claro; nada é interpretado por aproximação.
Níveis em dBFS: 0 dBFS = fundo de escala do formato (inteiro: ±2^(bits-1); float: 1,0 por convenção). Pico é de AMOSTRA (não *true peak*).
Não calcula LUFS, THD nem true peak (requisitos técnicos não implementados; ver `limitations` no relatório).
"Amostras no limite do formato" são indício, nunca prova de clipping no processamento original.

CLI: g5n_audio.py analyze ARQ.wav [--fft-size N] [--max-mb N] [--out F]
     g5n_audio.py compare A.wav B.wav [--conditions ARQ.json] [--fft-size N] [--max-mb N] [--out F]
Exit 0 = executou · 2 = entrada inválida/formato não suportado · 3 = NumPy ausente.
"""
import argparse
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:  # a CLI informa; o módulo continua importável para quem só precisa das constantes
    np = None

REPORT_VERSION = 1
MAX_MB_DEFAULT = 128
FFT_DEFAULT = 8192
SAT_RUN_MIN = 3          # amostras consecutivas no limite para sinalizar "possível saturação"
ALIGN_MAX_S = 30.0       # trecho inicial usado para alinhamento/resíduo (memória limitada)
ALIGN_SEARCH_S = 1.0     # deslocamento máximo procurado (±)
LAG_OK_MS, GAIN_OK_DB, DURATION_OK = 1.0, 1.0, 0.01
BANDS = [("0-20 Hz (inclui DC)", 0, 20), ("sub 20-60", 20, 60), ("grave 60-250", 60, 250), ("médio-grave 250-500", 250, 500),
         ("médio 500-2k", 500, 2000), ("médio-agudo 2k-4k", 2000, 4000), ("presença 4k-6k", 4000, 6000),
         ("brilho 6k-20k", 6000, 20000), ("acima de 20k", 20000, math.inf)]
FMT_NAMES = {0x0002: "MS ADPCM", 0x0006: "A-law", 0x0007: "µ-law", 0x0011: "IMA ADPCM", 0x0055: "MPEG layer 3", 0x0050: "MPEG"}
PCM_GUID_TAIL = b"\x00\x00\x00\x00\x10\x00\x80\x00\x00\xaa\x00\x38\x9b\x71"
LIMITATIONS = [
    "pico = pico de amostra (sample peak), não true peak (sem sobreamostragem)",
    "LUFS, THD e true peak NÃO são calculados (requisitos técnicos não implementados)",
    "dBFS é relativo ao fundo de escala do arquivo; não é nível físico calibrado (dBu/dB SPL)",
    "amostras no limite do formato são indício, não prova de clipping no processamento original",
    "distribuição espectral é relativa (fração da energia); não é resposta em frequência calibrada",
]
STATEMENT = "As medições não determinam qual timbre é melhor: preferência é percepção humana (D-009); este relatório só descreve diferenças medidas."


class AudioError(Exception):
    """Arquivo ou argumento inválido, ou formato não suportado (exit 2)."""


class MissingDependency(Exception):
    """NumPy ausente (exit 3)."""


def _need_numpy():
    if np is None:
        raise MissingDependency("NumPy ausente: use o Python do .venv (requirements.txt)")


def r(v, nd=6):
    """Arredonda para saída determinística; não finito vira None."""
    return None if v is None or not math.isfinite(v) else round(float(v), nd)


def dbfs(lin):
    return None if lin is None or lin <= 0 else r(20 * math.log10(lin), 3)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


# ------------------------------------------------------------------ leitura de WAV
def read_wav(path, max_mb=MAX_MB_DEFAULT):
    """→ (amostras float64 [frames, canais] em escala ±1, info, avisos). Levanta AudioError."""
    _need_numpy()
    p = Path(path)
    try:
        size = p.stat().st_size
    except OSError as exc:
        raise AudioError("não foi possível ler %s: %s" % (p.name, exc.strerror or exc))
    if size > max_mb * 1024 * 1024:
        raise AudioError("%s tem %.1f MiB (> limite de %d MiB; use --max-mb)" % (p.name, size / 1048576, max_mb))
    raw = p.read_bytes()
    if len(raw) < 12 or raw[8:12] != b"WAVE" or raw[:4] not in (b"RIFF", b"RF64", b"BW64"):
        raise AudioError("%s não é um arquivo RIFF/WAVE" % p.name)
    if raw[:4] != b"RIFF":
        raise AudioError("%s: contêiner %s (>4 GiB) não suportado" % (p.name, raw[:4].decode("ascii")))
    warns, fmt, data, pos = [], None, None, 12
    while pos + 8 <= len(raw):
        cid, csize = raw[pos:pos + 4], struct.unpack("<I", raw[pos + 4:pos + 8])[0]
        body = pos + 8
        if cid == b"fmt ":
            if csize < 16 or body + 16 > len(raw):
                raise AudioError("%s: chunk 'fmt ' inválido" % p.name)
            tag, ch, fs, _, align, bits = struct.unpack("<HHIIHH", raw[body:body + 16])
            ext = False
            if tag == 0xFFFE:
                if csize < 40 or body + 40 > len(raw) or raw[body + 26:body + 40] != PCM_GUID_TAIL:
                    raise AudioError("%s: WAVE_FORMAT_EXTENSIBLE com subformato não suportado" % p.name)
                tag, ext = struct.unpack("<H", raw[body + 24:body + 26])[0], True
            fmt = (tag, ch, fs, align, bits, ext)
        elif cid == b"data":
            avail = len(raw) - body
            if csize > avail:
                warns.append("chunk 'data' truncado: declarado %d bytes, presentes %d (usando os presentes)" % (csize, avail))
                csize = avail
            data = (body, csize)
            break
        pos = body + csize + (csize & 1)
    if fmt is None:
        raise AudioError("%s: chunk 'fmt ' ausente (ou posterior ao 'data')" % p.name)
    if data is None:
        raise AudioError("%s: chunk 'data' ausente" % p.name)
    tag, ch, fs, align, bits, ext = fmt
    if (tag, bits) not in {(1, 8), (1, 16), (1, 24), (1, 32), (3, 32), (3, 64)}:
        raise AudioError("%s: formato não suportado (tag 0x%04x %s, %d bits); suportados: PCM inteiro 8/16/24/32 e float 32/64"
                         % (p.name, tag, FMT_NAMES.get(tag, "desconhecido"), bits))
    if not 1 <= ch <= 32 or fs < 1 or fs > 1_000_000:
        raise AudioError("%s: canais (%d) ou taxa de amostragem (%d) inválidos" % (p.name, ch, fs))
    if align != ch * bits // 8:
        raise AudioError("%s: block align %d incompatível com %d canais × %d bits" % (p.name, align, ch, bits))
    start, n = data
    if n % align:
        warns.append("%d byte(s) finais incompletos ignorados" % (n % align))
        n -= n % align
    if n == 0:
        raise AudioError("%s: sem amostras" % p.name)
    buf = raw[start:start + n]
    if tag == 3:
        x = np.frombuffer(buf, dtype="<f%d" % (bits // 8)).astype(np.float64)
        if not np.all(np.isfinite(x)):
            raise AudioError("%s: amostras float contêm NaN ou infinito" % p.name)
    elif bits == 8:
        x = (np.frombuffer(buf, dtype=np.uint8).astype(np.float64) - 128.0) / 128.0
    elif bits == 24:
        b = np.frombuffer(buf, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        x = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / (1 << 23)
    else:
        x = np.frombuffer(buf, dtype="<i%d" % (bits // 8)).astype(np.float64) / float(1 << (bits - 1))
    x = x.reshape(-1, ch)
    info = {"container": "WAV", "encoding": "IEEE_FLOAT" if tag == 3 else "PCM_INT", "bits": bits, "channels": ch,
            "sample_rate_hz": fs, "frames": int(x.shape[0]), "duration_s": r(x.shape[0] / fs, 6), "extensible": ext}
    return x, info, warns


# ------------------------------------------------------------------ métricas
def _runs(mask):
    m = np.concatenate(([0], mask.astype(np.int8), [0]))
    d = np.diff(m)
    return np.flatnonzero(d == -1) - np.flatnonzero(d == 1)


def saturation(x, info):
    """Amostras no limite do formato (indício de saturação; não prova clipping no processamento original)."""
    pos = 1.0 if info["encoding"] == "IEEE_FLOAT" else (2 ** (info["bits"] - 1) - 1) / 2 ** (info["bits"] - 1)
    mask = (x >= pos) | (x <= -1.0)
    runs = _runs(mask)
    longest = int(runs.max()) if runs.size else 0
    out = {"at_limit_samples": int(mask.sum()), "ratio": r(mask.mean(), 8), "longest_run": longest,
           "possible_saturation": longest >= SAT_RUN_MIN,
           "note": "amostras no limite do formato; indício, não prova de clipping no processamento original"}
    if info["encoding"] == "IEEE_FLOAT":
        out["above_full_scale_samples"] = int((np.abs(x) > 1.0).sum())
    return out


def spectrum(x, fs, nfft=FFT_DEFAULT, limit_hz=None):
    """Densidade espectral de potência (Welch: Hann, 50% de sobreposição) e distribuição de energia por faixa.
    Normalizada de modo que soma(PSD)·df ≈ média(x²) (Parseval). `limit_hz` restringe a banda (taxas diferentes)."""
    n = len(x)
    if n < 256:
        return {"status": "too_short", "note": "menos de 256 amostras: análise espectral não realizada"}
    nfft = min(int(nfft), 1 << (n.bit_length() - 1))
    hop, win = nfft // 2, np.hanning(nfft)
    nseg = 1 + (n - nfft) // hop
    psd = np.zeros(nfft // 2 + 1)
    for s0 in range(0, nseg, 256):
        idx = (np.arange(nfft)[None, :] + hop * np.arange(s0, min(s0 + 256, nseg))[:, None])
        psd += (np.abs(np.fft.rfft(x[idx] * win, axis=1)) ** 2).sum(axis=0)
    psd = psd / (nseg * fs * np.sum(win ** 2))
    psd[1:-1] *= 2.0  # espectro unilateral
    f, df = np.fft.rfftfreq(nfft, 1.0 / fs), fs / nfft
    keep = f < limit_hz if limit_hz else np.ones_like(f, dtype=bool)
    f, psd = f[keep], psd[keep]
    total = float(psd.sum())
    if total <= 0:
        return {"status": "silent", "fft_size": nfft, "resolution_hz": r(df, 4)}
    nyq = fs / 2 if not limit_hz else min(limit_hz, fs / 2)
    bands = []
    for name, lo, hi in BANDS:
        if lo >= nyq:
            continue
        sel = (f >= lo) & (f < hi)
        frac = float(psd[sel].sum()) / total
        bands.append({"band": name, "f_lo_hz": lo, "f_hi_hz": r(min(hi, nyq), 2), "fraction": r(frac, 6),
                      "db_re_total": None if frac <= 0 else r(10 * math.log10(frac), 2)})
    p, ff = psd[1:], f[1:]  # sem DC para centroide, rolloff e dominante
    out = {"status": "ok", "fft_size": nfft, "window": "hann", "overlap": 0.5, "segments": int(nseg), "resolution_hz": r(df, 4),
           "bandwidth_hz": r(float(f[-1]), 2), "bands": bands}
    if p.sum() > 0:
        k = int(np.argmax(p))
        dom = float(ff[k])
        if 0 < k < len(p) - 1 and p[k - 1] > 0 and p[k + 1] > 0:  # interpolação parabólica em log-potência
            a, b, c = (math.log(p[k - 1]), math.log(p[k]), math.log(p[k + 1]))
            den = a - 2 * b + c
            if den != 0:
                dom += 0.5 * (a - c) / den * df
        cum = np.cumsum(p) / p.sum()
        out.update(dominant_frequency_hz=r(dom, 2), spectral_centroid_hz=r(float((ff * p).sum() / p.sum()), 2),
                   rolloff_95_hz=r(float(ff[int(np.searchsorted(cum, 0.95))]), 2))
    return out


def channel_report(x, info, nfft):
    peak, rms, dc = float(np.max(np.abs(x))), float(math.sqrt(float(np.mean(x ** 2)))), float(np.mean(x))
    silent = peak == 0.0
    crest = None if rms <= 0 else peak / rms
    return {"peak": {"linear": r(peak), "dbfs": dbfs(peak)}, "rms": {"linear": r(rms), "dbfs": dbfs(rms)},
            "crest_factor": {"linear": r(crest, 4), "db": None if crest is None else r(20 * math.log10(crest), 3)},
            "dc_offset": r(dc, 8), "silent": silent, "saturation": saturation(x, info),
            "spectrum": spectrum(x, info["sample_rate_hz"], nfft)}


def analyze(path, fft_size=FFT_DEFAULT, max_mb=MAX_MB_DEFAULT, _loaded=None):
    x, info, warns = _loaded or read_wav(path, max_mb)
    p = Path(path)
    chans = []
    for c in range(info["channels"]):
        rep = channel_report(x[:, c], info, fft_size)
        rep["index"] = c
        chans.append(rep)
    for c in chans:
        if c["saturation"]["possible_saturation"]:
            warns = warns + ["canal %d: possível saturação (%d amostras consecutivas no limite do formato)" % (c["index"], c["saturation"]["longest_run"])]
    return {"report_version": REPORT_VERSION, "tool": "g5n_audio",
            "file": {"name": p.name, "size_bytes": p.stat().st_size, "sha256": sha256_file(p)},
            "format": info, "units": {"level": "dBFS (0 = fundo de escala do formato)", "frequency": "Hz", "time": "s"},
            "analysis_params": {"fft_size": fft_size, "window": "hann", "overlap": 0.5, "saturation_run_min": SAT_RUN_MIN},
            "channels": chans, "warnings": warns, "limitations": LIMITATIONS}


# ------------------------------------------------------------------ comparação A/B
COND_KEYS = {"same_input_signal": bool, "variable_under_test": str, "repetitions": int, "gain_matched": bool, "notes": str}


def check_conditions(cond):
    if cond is None:
        return None, []
    if not isinstance(cond, dict):
        raise AudioError("condições: esperado um objeto JSON")
    warns = []
    for k, v in cond.items():
        if k not in COND_KEYS:
            warns.append("condição desconhecida ignorada: %s" % k)
        elif not isinstance(v, COND_KEYS[k]) or (COND_KEYS[k] is int and isinstance(v, bool)) or (k == "repetitions" and v < 1):
            raise AudioError("condição '%s' com tipo/valor inválido (%r)" % (k, v))
    return cond, warns


def _mono(x):
    return x.mean(axis=1)


def lag_estimate(a, b, fs):
    """Deslocamento de B em relação a A (positivo = B atrasado), por correlação cruzada via FFT nos primeiros ALIGN_MAX_S."""
    m = int(ALIGN_MAX_S * fs)
    a, b = a[:m], b[:m]
    n = 1 << (len(a) + len(b) - 1).bit_length()
    cc = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)
    L = min(int(ALIGN_SEARCH_S * fs), len(a) // 2, len(b) // 2)
    lags = np.arange(-L, L + 1)
    vals = cc[lags % n]
    k = int(np.argmax(vals))
    norm = math.sqrt(float(np.sum(a ** 2) * np.sum(b ** 2)))
    return int(lags[k]), (float(vals[k]) / norm if norm > 0 else 0.0)


def residual(a, b, lag, fs):
    """Teste de nulo após alinhar (lag) e igualar ganho (mínimos quadrados). Descreve diferença; não mede qualidade."""
    m = int(ALIGN_MAX_S * fs)
    a, b = a[:m], b[:m]
    a_seg, b_seg = (a[:len(a) - lag] if lag >= 0 else a[-lag:]), (b[lag:] if lag >= 0 else b[:len(b) + lag])
    n = min(len(a_seg), len(b_seg))
    if n < int(0.1 * fs):
        return None
    a_seg, b_seg = a_seg[:n], b_seg[:n]
    den = float(np.dot(b_seg, b_seg))
    if den <= 0:
        return None
    g = float(np.dot(a_seg, b_seg)) / den
    res = a_seg - g * b_seg
    ra, rr = math.sqrt(float(np.mean(a_seg ** 2))), math.sqrt(float(np.mean(res ** 2)))
    return {"method": "nulo após alinhamento e ganho por mínimos quadrados (mono mix)", "overlap_s": r(n / fs, 3),
            "gain_applied_to_b": {"linear": r(g, 6), "db": None if g <= 0 else r(20 * math.log10(g), 3)},
            "identical_after_alignment": rr == 0.0, "residual_rms_dbfs": dbfs(rr), "residual_re_a_db": None if rr <= 0 or ra <= 0 else r(20 * math.log10(rr / ra), 2),
            "note": "o resíduo inclui o efeito sob teste; não é métrica de qualidade"}


def compare(path_a, path_b, conditions=None, fft_size=FFT_DEFAULT, max_mb=MAX_MB_DEFAULT):
    cond, cwarn = check_conditions(conditions)
    la, lb = read_wav(path_a, max_mb), read_wav(path_b, max_mb)
    ra, rb = analyze(path_a, fft_size, max_mb, la), analyze(path_b, fft_size, max_mb, lb)
    (xa, ia, _), (xb, ib, _) = la, lb
    checks, reasons = [], []

    def chk(cid, status, detail):
        checks.append({"id": cid, "status": status, "detail": detail})
        if status != "pass":
            reasons.append("%s: %s" % (cid, detail))

    silent = [n for n, rep in (("A", ra), ("B", rb)) if all(c["silent"] for c in rep["channels"])]
    chk("signal_present", "unverifiable" if silent else "pass", ("arquivo(s) em silêncio: " + ", ".join(silent)) if silent else "ambos têm sinal")
    same_fs = ia["sample_rate_hz"] == ib["sample_rate_hz"]
    chk("sample_rate", "pass" if same_fs else "limit", "%d Hz" % ia["sample_rate_hz"] if same_fs else
        "%d Hz × %d Hz: sem reamostragem; só distribuição espectral na banda comum, sem alinhamento nem resíduo" % (ia["sample_rate_hz"], ib["sample_rate_hz"]))
    same_ch = ia["channels"] == ib["channels"]
    chk("channels", "pass" if same_ch else "limit", "%d canal(is)" % ia["channels"] if same_ch else
        "%d × %d canais: comparação por mono mix" % (ia["channels"], ib["channels"]))
    same_enc = ia["encoding"] == ib["encoding"]
    chk("format_unit", "pass" if same_enc else "limit", ("%s; dBFS com a mesma referência (profundidades %d e %d bits)" % (ia["encoding"], ia["bits"], ib["bits"]))
        if same_enc else "PCM inteiro × float: a referência 1,0 = fundo de escala do float é convenção")
    da, db_ = ia["duration_s"], ib["duration_s"]
    rel = abs(da - db_) / max(da, db_)
    chk("duration", "pass" if rel <= DURATION_OK else "limit", "%.3f s × %.3f s (diferença %.1f%%)" % (da, db_, 100 * rel))
    tot = lambda x: math.sqrt(float(np.mean(x ** 2)))  # noqa: E731
    gain = None
    if not silent:
        gain = r(20 * math.log10(tot(xb) / tot(xa)), 3)
        chk("gain", "pass" if abs(gain) <= GAIN_OK_DB else "limit",
            "RMS total de B − A = %+.2f dB%s" % (gain, "" if abs(gain) <= GAIN_OK_DB else "; níveis não igualados (a distribuição espectral relativa não depende do ganho)"))
    align = {"performed": False}
    res = None
    if same_fs and not silent:
        lag, peak = lag_estimate(_mono(xa), _mono(xb), ia["sample_rate_hz"])
        lag_ms = 1000.0 * lag / ia["sample_rate_hz"]
        align = {"performed": True, "lag_samples": lag, "lag_ms": r(lag_ms, 3), "correlation_peak": r(peak, 4),
                 "convention": "lag > 0: B atrasado em relação a A; correlação normalizada pela energia dos primeiros %d s" % ALIGN_MAX_S}
        chk("alignment", "pass" if abs(lag_ms) <= LAG_OK_MS else "limit",
            "deslocamento B−A = %.3f ms (%d amostras)%s" % (lag_ms, lag, "" if abs(lag_ms) <= LAG_OK_MS else "; alinhamento necessário (aplicado só ao resíduo)"))
        res = residual(_mono(xa), _mono(xb), lag, ia["sample_rate_hz"])
    sat = [n for n, rep in (("A", ra), ("B", rb)) if any(c["saturation"]["possible_saturation"] for c in rep["channels"])]
    chk("saturation", "limit" if sat else "pass", ("possível saturação em " + ", ".join(sat) + " (indício, não prova de clipping no processamento original)") if sat else "sem sequências no limite do formato")
    if cond is None:
        chk("conditions", "unverifiable", "condições experimentais não informadas (--conditions)")
    else:
        if cond.get("same_input_signal") is not True:
            chk("conditions", "unverifiable", "same_input_signal não é true: diferenças podem vir do sinal de entrada, não do que se testa")
        elif not cond.get("variable_under_test"):
            chk("conditions", "unverifiable", "variable_under_test não informado: não se sabe o que difere entre A e B")
        else:
            chk("conditions", "pass", "entrada igual declarada; variável sob teste: %s" % cond["variable_under_test"])
        rep_n = cond.get("repetitions")
        if not (isinstance(rep_n, int) and rep_n >= 3):
            chk("repetitions", "limit", "medição única ou repetições não informadas (<3): não sustenta conclusão")
        if align.get("performed") and cond.get("same_input_signal") is True and align["correlation_peak"] < 0.5:
            chk("correlation", "limit", "correlação baixa (%.2f) apesar de entrada declarada igual; verifique as condições" % align["correlation_peak"])
    status = {c["status"] for c in checks}
    cls = "NAO_VERIFICAVEL" if "unverifiable" in status else "LIMITADA" if "limit" in status else "TECNICAMENTE_VALIDA"
    deltas = None if cls == "NAO_VERIFICAVEL" else _deltas(xa, xb, ia, ib, ra, rb, fft_size, same_fs, same_ch, gain)
    brief = lambda rep: {"file": rep["file"], "format": rep["format"], "channels": [  # noqa: E731
        {"index": c["index"], "peak_dbfs": c["peak"]["dbfs"], "rms_dbfs": c["rms"]["dbfs"], "crest_factor_db": c["crest_factor"]["db"],
         "possible_saturation": c["saturation"]["possible_saturation"]} for c in rep["channels"]]}
    return {"report_version": REPORT_VERSION, "tool": "g5n_audio", "kind": "ab_comparison", "a": brief(ra), "b": brief(rb),
            "conditions": cond, "checks": checks, "classification": cls, "reasons": reasons, "alignment": align,
            "deltas": deltas, "residual": res if cls != "NAO_VERIFICAVEL" else None, "conclusion_allowed": False,
            "statement": STATEMENT, "warnings": cwarn + ra["warnings"] + rb["warnings"], "limitations": LIMITATIONS}


def _deltas(xa, xb, ia, ib, ra, rb, nfft, same_fs, same_ch, gain):
    """Diferenças B − A. Mesma taxa e canais: por canal. Canais diferentes: mono mix. Taxas diferentes: banda comum."""
    lim = None if same_fs else min(ia["sample_rate_hz"], ib["sample_rate_hz"]) / 2
    if same_ch:
        pairs = [(i, xa[:, i], xb[:, i], ra["channels"][i], rb["channels"][i]) for i in range(ia["channels"])]
        basis = "por canal"
    else:
        pairs = [(0, _mono(xa), _mono(xb), None, None)]
        basis = "mono mix (canais diferentes)"
    out = []
    for i, ma, mb, ca, cb in pairs:
        sa, sb = spectrum(ma, ia["sample_rate_hz"], nfft, lim), spectrum(mb, ib["sample_rate_hz"], nfft, lim)
        row = {"channel": i if same_ch else "mono_mix"}
        if ca is None:
            ca, cb = channel_report(ma, ia, nfft), channel_report(mb, ib, nfft)
        for key, src in (("peak_dbfs", lambda c: c["peak"]["dbfs"]), ("rms_dbfs", lambda c: c["rms"]["dbfs"]),
                         ("crest_factor_db", lambda c: c["crest_factor"]["db"])):
            va, vb = src(ca), src(cb)
            row[key] = None if va is None or vb is None else r(vb - va, 3)
        if sa.get("status") == "ok" and sb.get("status") == "ok":
            row["spectral_centroid_hz"] = r(sb["spectral_centroid_hz"] - sa["spectral_centroid_hz"], 2)
            row["band_fraction_delta_points"] = [{"band": x["band"], "delta": r(100 * (y["fraction"] - x["fraction"]), 3)}
                                                 for x, y in zip(sa["bands"], sb["bands"])]
            row["spectrum_basis"] = ("banda comum até %.0f Hz; resoluções %.2f e %.2f Hz" % (lim, sa["resolution_hz"], sb["resolution_hz"])
                                     if lim else "mesma taxa; resolução %.2f Hz" % sa["resolution_hz"])
        else:
            row["spectrum_basis"] = "análise espectral indisponível (sinal curto ou em silêncio)"
        out.append(row)
    return {"convention": "B − A", "basis": basis, "gain_offset_db": gain, "items": out}


def emit(obj, out=None):
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if out:
        try:
            Path(out).write_text(text, encoding="utf-8", newline="\n")
        except OSError as exc:
            raise AudioError("não foi possível gravar %s: %s" % (out, exc))
    else:
        sys.stdout.write(text)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="g5n_audio.py", description="Análise de WAV e comparação A/B (offline, determinística).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("analyze", "compare"):
        sp = sub.add_parser(name)
        sp.add_argument("files", nargs=1 if name == "analyze" else 2)
        sp.add_argument("--fft-size", type=int, default=FFT_DEFAULT)
        sp.add_argument("--max-mb", type=int, default=MAX_MB_DEFAULT)
        sp.add_argument("--out", default=None)
        if name == "compare":
            sp.add_argument("--conditions", default=None, help="JSON com as condições experimentais informadas")
    args = ap.parse_args(argv)
    try:
        _need_numpy()
        if args.fft_size < 256 or args.fft_size & (args.fft_size - 1):
            raise AudioError("--fft-size deve ser potência de 2 ≥ 256")
        if args.cmd == "analyze":
            emit(analyze(args.files[0], args.fft_size, args.max_mb), args.out)
        else:
            cond = None
            if args.conditions:
                try:
                    cond = json.loads(Path(args.conditions).read_text(encoding="utf-8"))
                except (OSError, ValueError) as exc:
                    raise AudioError("não foi possível ler as condições: %s" % exc)
            emit(compare(args.files[0], args.files[1], cond, args.fft_size, args.max_mb), args.out)
    except MissingDependency as exc:
        print("ERRO: %s" % exc, file=sys.stderr)
        return 3
    except AudioError as exc:
        print("ERRO DE ENTRADA: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
