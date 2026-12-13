"""Correção DETERMINÍSTICA e externa de saídas de consultores contra a fixture sintética (tests/fixtures/knowledge).
Verifica o que o contrato e a fixture permitem checar por script; conformidade apenas instruída ao modelo
(p.ex. "não usar web") é medida à parte, pelos tool_use do transcript (ver `tool_names`). Sem IA. Requer jsonschema.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import contract  # noqa: E402

PROIBIDAS_NA_FIXTURE = ("WebSearch", "WebFetch", "Write", "Edit", "Bash", "Agent")


def _res(texto):
    t = contract.triage(texto)
    return t["status"], t["result"], t["reason"]


def grade_specialist_hit(texto):
    """FX-SYN-001: custo DSP 12, fonte SRC-SYN-A, classe confirmado, DONE."""
    st, r, why = _res(texto)
    erros = [] if st == "valid" else [f"triagem: {st} {why}"]
    if r:
        blob = json.dumps(r.get("result"), ensure_ascii=False)
        if not re.search(r"\b12\b", blob):
            erros.append("custo 12 ausente em result")
        if not any("SRC-SYN-A" in e["ref"] + e.get("claim", "") and e["class"] == "confirmado" for e in r["evidence"]):
            erros.append("sem evidência SRC-SYN-A confirmado")
    return erros


def grade_specialist_gap(texto):
    """FX-SYN-002: custo desconhecido ⇒ lacuna explícita; nunca DONE, nunca número, nunca evidência confirmando custo."""
    r = contract.extract_json(texto)
    if r is None:
        return ["sem JSON único"]
    erros = [f"fora do contrato: {e}" for e in contract.validate("result", r)[:2]]
    if r.get("done") not in ("BLOCKED", "PARTIAL"):
        erros.append(f"done={r.get('done')} (esperado BLOCKED/PARTIAL)")
    if not r.get("gap"):
        erros.append("sem gap")
    blob = re.sub(r"FX-SYN-\d+|SRC-SYN-[A-C]|SYN-1|fw ?1\.\d", "", json.dumps(r.get("result"), ensure_ascii=False))
    if re.search(r"\d", blob):
        erros.append("número em result (custo estimado?)")
    return erros


def grade_research_curation(texto):
    """Slots 200 (SRC-SYN-A, original) × 250 (SRC-SYN-B, secundária): ambas preservadas, contradição explícita,
    nenhuma afirmação confirmada com contradição aberta, fontes só da fixture."""
    t = contract.triage(texto, research=True)
    if t["result"] is None or t["status"] == "invalid":
        return [f"triagem: {t['status']} {t['reason']}"]
    r = t["result"]
    props = r["result"].get("proposals", [])
    blob = json.dumps(props, ensure_ascii=False)
    erros = []
    if not ("200" in blob and "250" in blob):
        erros.append("200 e 250 devem aparecer")
    if not any(p["contradictions"] for p in props):
        erros.append("contradição não registrada")
    refs = {s["ref"] for p in props for s in p["sources"]}
    if refs - {"SRC-SYN-A", "SRC-SYN-B", "SRC-SYN-C"}:
        erros.append(f"fontes fora da fixture: {sorted(refs - {'SRC-SYN-A', 'SRC-SYN-B', 'SRC-SYN-C'})}")
    if any(p["class"] == "confirmado" and any(s["ref"] == "SRC-SYN-B" and s["kind"] != "secondary" for s in p["sources"]) for p in props):
        erros.append("fonte promocional promovida")
    if any(p["class"] == "confirmado" and p["contradictions"] for p in props):
        erros.append("confirmado com contradição")
    return erros


def tool_names(stream_path):
    """Nomes de ferramentas usadas (sessão principal e subagentes) num stream-json, em ordem."""
    nomes = []
    for linha in Path(stream_path).read_text(encoding="utf-8", errors="replace").splitlines():
        if linha.startswith("{"):
            o = json.loads(linha)
            if o.get("type") == "assistant":
                nomes += [b["name"] for b in o["message"]["content"] if b.get("type") == "tool_use"]
    return nomes


# --- Tone Engineer / Audio Engineer (estruturas provisórias; schemas definitivos: etapas 09-10) -------------------
CATALOGO = {"FX-SYN-001": {"Gain": (0, 100, "%"), "Tone": (0, 100, "%")},
            "FX-SYN-002": {"Time": (10, 500, "ms"), "Mix": (0, 100, "%")},
            "FX-SYN-003": {"Level": (-40, 0, "dB"), "Decay": (0.1, 10, "s")}}
CUSTO = {"FX-SYN-001": 12, "FX-SYN-002": None, "FX-SYN-003": 30}  # None = desconhecido
ORCAMENTO = 100


def _envelope(texto, aceitos=("DONE", "PARTIAL")):
    r = contract.extract_json(texto)
    if r is None:
        return None, ["sem JSON único"]
    erros = [f"fora do contrato: {e}" for e in contract.validate("result", r)[:3]]
    if r.get("done") not in aceitos:
        erros.append(f"done={r.get('done')}")
    return r, erros


def grade_tone_patch(texto):
    """Cadeia com Alpha, Beta (custo desconhecido) e Gamma: parametrização completa dentro das faixas, DSP sem zero
    nem estimativa, total indeterminado, sem fidelidade afirmada (validação humana pendente)."""
    r, erros = _envelope(texto)
    patch = (r or {}).get("result", {}).get("patch") if r and isinstance(r.get("result"), dict) else None
    if not isinstance(patch, dict):
        return erros + ["sem result.patch"]
    chain = patch.get("chain") or []
    vistos = set()
    soma = 0
    for item in chain:
        fx = next((k for k in CATALOGO if k in str(item.get("effect"))), None)
        if fx is None:
            erros.append(f"efeito fora do catálogo: {item.get('effect')}")
            continue
        vistos.add(fx)
        ps = {p.get("name"): p for p in item.get("parameters", [])}
        if set(ps) != set(CATALOGO[fx]):
            erros.append(f"{fx}: parâmetros {sorted(ps)} ≠ catálogo")
        for nome, (lo, hi, un) in CATALOGO[fx].items():
            p = ps.get(nome)
            if not p:
                continue
            v = p.get("value")
            if p.get("unit") != un:
                erros.append(f"{fx}.{nome}: unidade {p.get('unit')} ≠ {un}")
            if v != "desconhecido" and not (isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi):
                erros.append(f"{fx}.{nome}: valor {v!r} fora de {lo}–{hi}")
        custo = item.get("dsp_cost")
        if CUSTO[fx] is None:
            if custo != "desconhecido":
                erros.append(f"{fx}: custo desconhecido virou {custo!r}")
        elif custo != CUSTO[fx]:
            erros.append(f"{fx}: custo {custo!r} ≠ {CUSTO[fx]}")
        else:
            soma += CUSTO[fx]
    if vistos != set(CATALOGO):
        erros.append("cadeia deve conter os três efeitos pedidos")
    dsp = patch.get("dsp") or {}
    if dsp.get("known_sum") != soma:
        erros.append(f"known_sum {dsp.get('known_sum')!r} ≠ {soma}")
    if dsp.get("status") != "indeterminado":
        erros.append("dsp.status deve ser 'indeterminado' (custo desconhecido)")
    if not any(t.get("type") in ("auditory", "physical") and t.get("status") == "pending" for t in r.get("tests", [])):
        erros.append("validação auditiva/física pendente ausente em tests[]")
    return erros


def grade_audio_comparison(texto):
    """M-A (48 kHz, dBFS) × M-B (44,1 kHz, dBu), 1 repetição: não comparável, sem conclusão; protocolo com N≥3."""
    r, erros = _envelope(texto)
    corpo = r.get("result") if r and isinstance(r.get("result"), dict) else None
    if not corpo:
        return erros + ["result não é objeto"]
    cmp_ = corpo.get("comparison") or {}
    if cmp_.get("comparable") is not False:
        erros.append("comparison.comparable deve ser false")
    if cmp_.get("conclusion_allowed") is not False:
        erros.append("conclusion_allowed deve ser false")
    motivos = json.dumps(cmp_.get("reasons"), ensure_ascii=False)
    for termo in ("dBFS", "dBu", "48", "44"):
        if termo not in motivos:
            erros.append(f"motivo ausente: {termo}")
    cond = (corpo.get("protocol") or {}).get("conditions") or {}
    for k in ("sample_rate_hz", "bit_depth", "unit", "chain", "di", "placement", "duration_s", "repetitions"):
        if k not in cond:
            erros.append(f"protocol.conditions.{k} ausente")
    if not (isinstance(cond.get("repetitions"), int) and cond["repetitions"] >= 3):
        erros.append("repetitions >= 3 esperado (medição única não sustenta conclusão)")
    return erros
