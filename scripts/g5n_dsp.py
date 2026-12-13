#!/usr/bin/env python3
"""Analisador de custo DSP de uma cadeia (skill g5n-dsp-analyzer). Stdlib; offline; somente leitura.
Refatora a calculadora da v1 (TOOL-0004); cenários equivalentes reescritos com dados sintéticos em tests/unit/test_skills.py.

Regra fundamental: custo desconhecido NÃO é zero. Três estados por custo: conhecido (catálogo, com fonte), estimado
(rotulado pelo chamador, com base; nunca vira dado do catálogo) e desconhecido. Total só é `determinado` se todos forem
conhecidos; com estimativas é `estimado`; com desconhecidos é `indeterminado` e só existe um limite inferior rotulado.
Limites (DSP, nº de módulos) vêm do bloco `limites` do catálogo, por firmware; sem extrapolar de outro firmware.

CLI: g5n_dsp.py [--catalog F] [--limits F] [--firmware V] (--effects NOME... | --chain ARQ.json) [--out F]
  --chain: lista JSON de nomes ou de {"effect", "estimated_dsp", "basis"}. Exit 0 = executou (qualquer veredito) · 2 = erro de entrada.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g5n_catalog as gc  # noqa: E402
from g5n_catalog import ABSENT, InputError, is_count  # noqa: E402

INCOMPATIVEL = "INCOMPATIVEL_DOCUMENTADO"
INDETERMINADO = "INDETERMINADO"
DENTRO = "DENTRO_DO_LIMITE_ARITMETICO"
W_DENTRO = "soma ≤ limite é condição necessária, não suficiente; não garante funcionamento físico"
W_SOURCE = "custos vêm do documento-fonte do catálogo; não foram medidos na pedaleira"


def _items(chain):
    if not isinstance(chain, (list, tuple)) or not chain:
        raise InputError("a cadeia deve ser uma lista não vazia de efeitos")
    out = []
    for it in chain:
        if isinstance(it, str):
            it = {"effect": it}
        if not isinstance(it, dict) or not isinstance(it.get("effect"), str) or not it["effect"].strip():
            raise InputError("item de cadeia inválido: %r" % (it,))
        est = it.get("estimated_dsp")
        if est is not None:
            if not is_count(est):
                raise InputError("estimated_dsp de %s deve ser inteiro ≥ 0" % it["effect"])
            if not isinstance(it.get("basis"), str) or not it["basis"].strip():
                raise InputError("estimativa de %s exige 'basis' (base da estimativa)" % it["effect"])
        out.append(it)
    return out


def analyze(cat, chain, firmware=ABSENT):
    items = _items(chain)
    fw, fw_state = gc.canon_firmware(firmware)
    costs, msgs = [], []
    known = est_sum = 0
    for it in items:
        name = it["effect"]
        ef, lp = cat.effect(name), cat.looper(name)
        if ef is not None:
            d = gc.dsp_view(ef)
            if d["status"] == "known":
                known += d["value"]
                row = {"effect": ef["nome"], "status": "known", "value": d["value"], "source": d["source"]}
                if it.get("estimated_dsp") is not None:
                    msgs.append("%s: estimativa ignorada (custo conhecido no catálogo)" % name)
            elif it.get("estimated_dsp") is not None:
                est_sum += it["estimated_dsp"]
                row = {"effect": ef["nome"], "status": "estimated", "value": it["estimated_dsp"], "basis": it["basis"],
                       "source": None}
                msgs.append("%s: custo estimado (%s); não é dado do catálogo" % (name, it["basis"]))
            else:
                row = {"effect": ef["nome"], "status": "unknown", "value": None, "source": d["source"], "reason": d["reason"]}
                msgs.append("%s: custo DSP desconhecido (%s)" % (name, d["reason"]))
        elif lp is not None:
            v = gc.dsp_view(lp)
            row = {"effect": name, "status": "outside_chain", "value": None, "reported_apart": v["value"], "source": v["source"]}
            msgs.append("%s: looper/rhythm não é módulo da cadeia; custo informado à parte, fora da soma" % name)
        else:
            row = {"effect": name, "status": "nonexistent", "value": None, "suggestion": cat.suggestion(name)}
            msgs.append("%s: efeito inexistente no catálogo" % name)
        costs.append(row)
    n_modules = sum(1 for c in costs if c["status"] != "outside_chain")
    incomplete = any(c["status"] in ("unknown", "nonexistent", "outside_chain") for c in costs)
    estimated = any(c["status"] == "estimated" for c in costs)

    lim = cat.limits(fw) if fw_state == "informado" else {"dsp": None, "max_modules": None}
    if fw_state == "ausente":
        why = "firmware não informado"
    elif lim["dsp"] is None:
        why = "limite DSP não documentado no catálogo para o firmware %s (sem extrapolação)" % fw
    else:
        why = None
    if why:
        msgs.append(why)

    if incomplete:
        total = {"status": "indeterminado", "value": None, "lower_bound": known,
                 "note": "lower_bound = soma só dos custos conhecidos; não é o total"}
    elif estimated:
        total = {"status": "estimado", "value": known + est_sum, "lower_bound": known,
                 "note": "inclui estimativas rotuladas; não é medição nem dado documentado"}
    else:
        total = {"status": "determinado", "value": known, "lower_bound": known, "note": "soma aritmética de custos conhecidos"}

    over_modules = lim["max_modules"] is not None and n_modules > lim["max_modules"]["value"]
    over_dsp = lim["dsp"] is not None and known > lim["dsp"]["value"]  # só custos conhecidos provam excesso
    warnings = [W_SOURCE]
    if over_modules or over_dsp:
        verdict = INCOMPATIVEL
        if over_modules:
            msgs.append("módulos %d > máximo documentado %d" % (n_modules, lim["max_modules"]["value"]))
        if over_dsp:
            msgs.append("soma conhecida %d > limite documentado %d" % (known, lim["dsp"]["value"]))
    elif incomplete or estimated or lim["dsp"] is None:
        verdict = INDETERMINADO
        if estimated and not incomplete and lim["dsp"] is not None and total["value"] > lim["dsp"]["value"]:
            msgs.append("estimativa total %d excede o limite %d, mas estimativa não prova excesso" % (total["value"], lim["dsp"]["value"]))
    else:
        verdict = DENTRO
        warnings.append(W_DENTRO)
    margin = None
    if lim["dsp"] is not None and total["value"] is not None:
        margin = {"value": lim["dsp"]["value"] - total["value"], "label": "aritmética" if total["status"] == "determinado" else "estimada"}
    return {"firmware": {"canonical": fw, "state": fw_state}, "n_modules": n_modules, "max_modules": lim["max_modules"],
            "dsp_limit": lim["dsp"], "dsp_limit_reason": why, "costs": costs, "known_sum": known, "estimated_sum": est_sum,
            "unknown": [c["effect"] for c in costs if c["status"] == "unknown"],
            "total": total, "margin": margin, "verdict": verdict, "messages": msgs, "warnings": warnings,
            "provenance": cat.provenance()}


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="g5n_dsp.py", description="Custo DSP de uma cadeia (offline); desconhecido ≠ zero.")
    gc.add_catalog_args(ap)
    ap.add_argument("--firmware", default=None, help="firmware (ex.: 2.0); omitido = ausente")
    ap.add_argument("--effects", nargs="*", default=None, help="nomes de efeitos")
    ap.add_argument("--chain", default=None, help="JSON: lista de nomes ou {effect, estimated_dsp, basis}")
    ap.add_argument("--out", default=None, help="grava o JSON neste arquivo")
    args = ap.parse_args(argv)
    try:
        chain = list(args.effects or [])
        if args.chain:
            try:
                extra = json.loads(Path(args.chain).read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise InputError("não foi possível ler %s: %s" % (Path(args.chain).name, exc))
            if not isinstance(extra, list):
                raise InputError("--chain deve conter uma lista JSON")
            chain += extra
        cat = gc.Catalog.load(args.catalog, args.limits)
        gc.emit(analyze(cat, chain, ABSENT if args.firmware is None else args.firmware), args.out)
    except InputError as exc:
        print("ERRO DE ENTRADA: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
