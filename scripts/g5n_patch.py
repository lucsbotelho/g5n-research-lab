#!/usr/bin/env python3
"""Inspetor de patch (skill g5n-patch-inspector). Stdlib; offline; somente leitura: NUNCA grava na pedaleira.
Refatora o validador da v1 (TOOL-0005); cenários equivalentes reescritos com dados sintéticos em tests/unit/test_skills.py.

Entrada: patch estruturado (schemas/patch.schema.json) — o formato provisório `result.patch` do g5n-tone-engineer:
{name, target{model,firmware}, chain[{order, effect, parameters[{name,value,unit}] | {nome: valor}, dsp_cost}],
 dsp{known_sum,status,lower_bound}, declarations{}}. `effect` aceita nome, fx_id ou nome do chart.
Saída: relatório JSON determinístico (schemas/patch-report.schema.json) com proveniência (sha256 do catálogo).
Veredito (precedência): REPROVADO > INCOMPLETO > NAO_VERIFICAVEL > TEORICAMENTE_COMPATIVEL_DOCUMENTAL.
Nenhum veredito afirma teste físico nem fidelidade sonora. Valor "desconhecido" é preservado como lacuna, não como zero.

CLI: g5n_patch.py [--catalog F] [--limits F] --patch ARQ.json|- [--out F]   Exit 0 = executou (qualquer veredito) · 2 = erro de entrada.
"""
import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g5n_catalog as gc  # noqa: E402
import g5n_dsp  # noqa: E402
from g5n_catalog import ABSENT, InputError  # noqa: E402

V_REPROVADO, V_INCOMPLETO, V_NAO_VERIFICAVEL, V_OK = "REPROVADO", "INCOMPLETO", "NAO_VERIFICAVEL", "TEORICAMENTE_COMPATIVEL_DOCUMENTAL"
LEVEL_TO_VERDICT = {"reprovado": V_REPROVADO, "incompleto": V_INCOMPLETO, "nao_verificavel": V_NAO_VERIFICAVEL}
W_FIXED = "não testado na pedaleira; nenhuma transferência ou gravação foi feita"
UNKNOWN_WORDS = {"desconhecido", "unknown"}
CLAIM_MARKS = ("testad", "tested", "garantid", "guarant", "funciona", "works", "compativel", "compatible", "fiel",
               "fidelity", "soa_como", "sounds_like", "validad")
NEGATIVE = {"", "false", "falso", "nao", "não", "no", "0", "none", "null", "pendente", "pending", "nunca"}


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _is_int(v):
    return isinstance(v, int) or (isinstance(v, float) and v == int(v))


def _truthy(v):
    if v is True:
        return True
    if isinstance(v, str):
        return v.strip().lower() not in NEGATIVE
    return _is_num(v) and v != 0


def check_value(p, value):
    """Valor × parâmetro do catálogo → (status, [(nível, código, mensagem)]). status: ok | out_of_range | invalid_type |
    invalid_value | not_verifiable."""
    typ, lit = p.get("tipo"), p.get("intervalo_literal")
    if isinstance(value, float) and not math.isfinite(value):
        return "invalid_type", [("reprovado", "TIPO_VALOR", "valor não finito")]
    if typ not in gc.INTERPRETABLE or lit is None:
        return "not_verifiable", [("nao_verificavel", "INTERVALO_NAO_INTERPRETADO", "intervalo %r não interpretado" % (lit,))]
    if typ == "numerico":
        if not _is_num(value):
            return "invalid_type", [("reprovado", "TIPO_VALOR", "valor deve ser numérico (recebido %r)" % (value,))]
        return _range(value, [(p.get("min"), p.get("max"))], lit)
    values = [str(v) for v in p.get("valores") or []]
    if typ == "discreto":
        if isinstance(value, bool) or not isinstance(value, (str, int)):
            return "invalid_type", [("reprovado", "TIPO_VALOR", "valor discreto deve ser texto ou inteiro (recebido %r)" % (value,))]
        if str(value) in values:
            return "ok", []
        hint = next((" (diferença só de maiúsculas: use %r)" % v for v in values if v.casefold() == str(value).casefold()), "")
        return "invalid_value", [("reprovado", "VALOR_DISCRETO_INVALIDO", "%r fora dos valores declarados %s%s" % (value, values, hint))]
    if isinstance(value, bool) or value is None or not (isinstance(value, str) or _is_num(value)):  # misto
        return "invalid_type", [("reprovado", "TIPO_VALOR", "tipo de valor inválido (%r)" % (value,))]
    if str(value) in values or (_is_num(value) and _is_int(value) and str(int(value)) in values):
        return "ok", []
    if isinstance(value, str):
        return "invalid_value", [("reprovado", "VALOR_FORA_DO_DECLARADO", "%r fora dos valores/faixas declarados (%s)" % (value, lit))]
    return _range(value, [tuple(f) for f in p.get("faixas") or []], lit)


def _range(value, ranges, lit):
    inside = [(a, b) for a, b in ranges if a is not None and b is not None and a <= value <= b]
    if not inside:
        return "out_of_range", [("reprovado", "VALOR_FORA_DA_FAIXA", "%r fora do intervalo declarado (%s)" % (value, lit))]
    if not _is_int(value) and all(isinstance(a, int) and isinstance(b, int) for a, b in inside):
        return "ok", [("nao_verificavel", "PASSO_NAO_DECLARADO", "valor não inteiro %r em limites inteiros (%s): passo não declarado" % (value, lit))]
    return "ok", []


def normalize(patch):
    if not isinstance(patch, dict):
        raise InputError("patch deve ser um objeto JSON")
    chain = patch.get("chain")
    if not isinstance(chain, list) or not chain:
        raise InputError("patch.chain deve ser uma lista não vazia")
    target = patch.get("target") if isinstance(patch.get("target"), dict) else {}
    items = []
    for i, it in enumerate(chain):
        if not isinstance(it, dict) or not isinstance(it.get("effect"), str) or not it["effect"].strip():
            raise InputError("chain[%d]: 'effect' obrigatório (texto)" % i)
        raw = it.get("parameters", [])
        if isinstance(raw, dict):
            raw = [{"name": k, "value": v} for k, v in raw.items()]
        if not isinstance(raw, list) or not all(isinstance(x, dict) and isinstance(x.get("name"), str) and "value" in x for x in raw):
            raise InputError("chain[%d].parameters: lista de {name, value} ou objeto nome→valor" % i)
        items.append({"order": it.get("order"), "effect": it["effect"], "parameters": raw,
                      "has_cost": "dsp_cost" in it, "dsp_cost": it.get("dsp_cost")})
    return patch, target, items


def inspect(cat, raw_patch):
    patch, target, items = normalize(raw_patch)
    findings, unknowns = [], []

    def add(level, code, where, msg):
        findings.append({"level": level, "code": code, "where": where, "message": msg})

    orders = [it["order"] for it in items]
    if any(o is not None for o in orders):
        if all(isinstance(o, int) and not isinstance(o, bool) for o in orders) and len(set(orders)) == len(orders):
            items.sort(key=lambda it: it["order"])
        else:
            add("reprovado", "ORDEM_INVALIDA", "chain", "'order' deve ser inteiro, presente em todos os itens e sem repetição")
    fw_in = target.get("firmware", ABSENT)
    if fw_in is not ABSENT and not isinstance(fw_in, str):
        raise InputError("target.firmware deve ser texto")
    model = cat.data.get("modelo")
    if model and target.get("model") not in (None, model):
        add("nao_verificavel", "ESCOPO_MODELO", "target.model", "catálogo é do modelo %r; patch declara %r" % (model, target.get("model")))

    chain_out = []
    for pos, it in enumerate(items, 1):
        where = "chain[%d]:%s" % (pos, it["effect"])
        ef = cat.effect(it["effect"])
        row = {"order": pos, "effect": it["effect"], "status": "not_found", "fx_id": None, "class": None, "parameters": [], "missing_parameters": []}
        chain_out.append(row)
        if ef is None:
            lp = cat.looper(it["effect"])
            if lp is not None:
                row["status"] = "outside_chain"
                add("nao_verificavel", "FORA_DA_CADEIA", where, "looper/rhythm não é módulo de cadeia; parâmetros não verificados")
            else:
                sug = cat.suggestion(it["effect"])
                add("reprovado", "EFEITO_INEXISTENTE", where, "efeito inexistente no catálogo" + (" (diferença só de maiúsculas: use %r)" % sug if sug else ""))
            unknowns.append("%s: efeito sem dados no catálogo" % it["effect"])
            continue
        row.update(status="found", fx_id=ef.get("fx_id"), **{"class": gc.to_class(ef.get("classificacao"))})
        if ef.get("disponibilidade_doc2017") == "so_baixavel":
            add("aviso", "SO_BAIXAVEL", where, "efeito só baixável (Guitar Lab); dados limitados")
        cparams = {p["nome"]: p for p in ef.get("parametros") or [] if isinstance(p, dict) and "nome" in p}
        seen = set()
        for prm in it["parameters"]:
            name, val = prm["name"], prm["value"]
            pw = "%s.%s" % (where, name)
            cp = cparams.get(name)
            prow = {"name": name, "value": val, "status": "ok", "expected": None, "class": None, "source": None}
            row["parameters"].append(prow)
            if name in seen:
                add("reprovado", "PARAMETRO_DUPLICADO", pw, "parâmetro repetido no patch")
                prow["status"] = "invalid_value"
                continue
            seen.add(name)
            if cp is None:
                fold = {k.casefold(): k for k in cparams}.get(name.casefold())
                add("reprovado", "PARAMETRO_INEXISTENTE", pw, "parâmetro inexistente no efeito" + (" (use %r)" % fold if fold else ""))
                prow["status"] = "unknown_parameter"
                continue
            prow.update(expected=cp.get("intervalo_literal"), **{"class": gc.to_class(cp.get("classificacao"))}, source=cp.get("origem"))
            if isinstance(val, str) and val.strip().casefold() in UNKNOWN_WORDS:
                add("incompleto", "PARAMETRO_DESCONHECIDO", pw, "valor ainda desconhecido (lacuna preservada, não é zero)")
                unknowns.append("%s: valor desconhecido" % pw)
                prow["status"] = "unknown_value"
                continue
            status, msgs = check_value(cp, val)
            prow["status"] = status
            for lvl, code, msg in msgs:
                add(lvl, code, pw, msg)
            unit, cunit = prm.get("unit"), cp.get("unidade")
            if unit is not None and cunit is not None and unit != cunit:
                add("reprovado", "UNIDADE_DIVERGENTE", pw, "unidade %r difere da documentada %r" % (unit, cunit))
            elif unit is not None and cunit is None:
                add("aviso", "UNIDADE_NAO_DOCUMENTADA", pw, "catálogo não documenta unidade; %r não verificada" % (unit,))
            if status == "not_verifiable":
                unknowns.append("%s: intervalo não interpretado" % pw)
        row["missing_parameters"] = [n for n in cparams if n not in seen]
        if row["missing_parameters"]:
            add("incompleto", "PARAMETROS_AUSENTES", where, "parâmetros não especificados: %s" % ", ".join(row["missing_parameters"]))

    dsp = g5n_dsp.analyze(cat, [it["effect"] for it in items], fw_in)
    for it, cost, row in zip(items, dsp["costs"], chain_out):
        w, claim = "chain[%d]:%s" % (row["order"], it["effect"]), it["dsp_cost"]
        row["dsp"] = {"status": cost["status"], "value": cost["value"]}
        if cost["status"] == "unknown":
            unknowns.append("%s: custo DSP desconhecido" % it["effect"])
        if not it["has_cost"] or (isinstance(claim, str) and claim.strip().casefold() in UNKNOWN_WORDS):
            continue
        if not gc.is_count(claim):
            add("reprovado", "TIPO_DECLARACAO", w + ".dsp_cost", "dsp_cost deve ser inteiro ≥ 0 ou 'desconhecido' (recebido %r)" % (claim,))
        elif cost["status"] == "known":
            if claim != cost["value"]:
                add("reprovado", "DSP_DECLARADO_DIVERGE", w + ".dsp_cost", "declarado %d; catálogo %d" % (claim, cost["value"]))
        else:
            add("nao_verificavel", "DSP_DECLARADO_SEM_FONTE", w + ".dsp_cost", "custo declarado %d sem fonte no catálogo; não aceito como conhecido" % claim)
    if dsp["dsp_limit"] is None:
        add("nao_verificavel", "LIMITE_NAO_DOCUMENTADO", "dsp", dsp["dsp_limit_reason"])
    if dsp["verdict"] == g5n_dsp.INCOMPATIVEL:
        add("reprovado", "DSP_INCOMPATIVEL", "dsp", "; ".join(m for m in dsp["messages"] if "máximo" in m or "limite documentado" in m))
    elif dsp["total"]["status"] != "determinado":
        add("nao_verificavel", "DSP_INDETERMINADO", "dsp", "custo total %s: %s" % (dsp["total"]["status"], dsp["total"]["note"]))
    _claims(patch, dsp, len(items), dsp["firmware"]["canonical"], add)

    present = {f["level"] for f in findings}
    verdict = next((LEVEL_TO_VERDICT[l] for l in ("reprovado", "incompleto", "nao_verificavel") if l in present), V_OK)
    counts = {l: sum(1 for f in findings if f["level"] == l) for l in ("reprovado", "incompleto", "nao_verificavel", "aviso")}
    return {"report_version": 1, "patch": {"name": patch.get("name") if isinstance(patch.get("name"), str) else None,
                                           "target": {"model": target.get("model"), "firmware": target.get("firmware")},
                                           "n_effects": len(items)},
            "verdict": verdict, "counts": counts, "chain": chain_out, "dsp": dsp, "findings": findings,
            "unknowns": sorted(set(unknowns)), "warnings": [W_FIXED, "veredito documental: não afirma fidelidade sonora nem funcionamento físico"],
            "provenance": cat.provenance()}


def _claims(patch, dsp, n, fw_calc, add):
    """Afirmações do patch × cálculo: contradição → reprovado; excesso de confiança → reprovado; o resto → não verificável."""
    pd = patch.get("dsp")
    if isinstance(pd, dict):
        if "known_sum" in pd and pd["known_sum"] != dsp["known_sum"]:
            add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "dsp.known_sum", "declarado %r; calculado %d" % (pd["known_sum"], dsp["known_sum"]))
        if "lower_bound" in pd and gc.is_count(pd["lower_bound"]) and pd["lower_bound"] != dsp["total"]["lower_bound"]:
            add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "dsp.lower_bound", "declarado %r; calculado %d" % (pd["lower_bound"], dsp["total"]["lower_bound"]))
        st = pd.get("status")
        if isinstance(st, str) and st.strip().casefold() == "determinado" and dsp["total"]["status"] != "determinado":
            add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "dsp.status", "declarado 'determinado'; calculado %r" % dsp["total"]["status"])
    decl = patch.get("declarations")
    if decl is None:
        return
    if not isinstance(decl, dict):
        add("reprovado", "TIPO_DECLARACOES", "declarations", "'declarations' deve ser objeto")
        return
    for key, val in decl.items():
        k = re.sub(r"[^a-z0-9.]+", "_", str(key).lower())
        if any(m in k for m in CLAIM_MARKS):
            if _truthy(val):
                add("reprovado", "DECLARACAO_SEM_EVIDENCIA", "declarations." + str(key),
                    "declaração recusada: sem evidência (nenhum teste físico ou auditivo registrado)")
        elif k == "dsp_total":
            if not _is_num(val):
                add("reprovado", "TIPO_DECLARACAO", "declarations.dsp_total", "deve ser numérico")
            elif dsp["total"]["status"] == "determinado":
                if val != dsp["total"]["value"]:
                    add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "declarations.dsp_total", "declarado %r; calculado %d" % (val, dsp["total"]["value"]))
            elif val < dsp["total"]["lower_bound"]:
                add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "declarations.dsp_total", "declarado %r < limite inferior calculado %d" % (val, dsp["total"]["lower_bound"]))
            else:
                add("nao_verificavel", "DECLARACAO_NAO_VERIFICAVEL", "declarations.dsp_total", "total %r não verificável: custo %s" % (val, dsp["total"]["status"]))
        elif k == "n_modules":
            if not _is_num(val) or val != dsp["n_modules"]:
                add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "declarations.n_modules", "declarado %r; cadeia tem %d" % (val, dsp["n_modules"]))
        elif k == "firmware":
            if not isinstance(val, str) or (fw_calc is not None and gc.canon_firmware(val)[0] != fw_calc):
                add("reprovado", "DECLARACAO_CONTRADIZ_CALCULO", "declarations.firmware", "declarado %r; target.firmware é %r" % (val, fw_calc))
        else:
            add("aviso", "DECLARACAO_DESCONHECIDA", "declarations." + str(key), "chave desconhecida (ignorada)")


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="g5n_patch.py", description="Inspeção offline de um patch contra o catálogo (nunca grava na pedaleira).")
    gc.add_catalog_args(ap)
    ap.add_argument("--patch", required=True, help="patch JSON ('-' = stdin)")
    ap.add_argument("--out", default=None, help="grava o relatório neste arquivo")
    args = ap.parse_args(argv)
    try:
        try:
            text = sys.stdin.read() if args.patch == "-" else Path(args.patch).read_text(encoding="utf-8")
            patch = json.loads(text)
        except (OSError, ValueError) as exc:
            raise InputError("não foi possível ler o patch: %s" % exc)
        gc.emit(inspect(gc.Catalog.load(args.catalog, args.limits), patch), args.out)
    except InputError as exc:
        print("ERRO DE ENTRADA: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
