#!/usr/bin/env python3
"""Consulta determinística do catálogo de efeitos (skill g5n-effect-catalog). Stdlib; offline; somente leitura.

Formato do catálogo: `g5n_fx_catalog/1` (herdado da v1; ver `RECOVERY_PLAN.md` §3), mais o bloco opcional `limites`.
O catálogo **não** é versionado com dados reais (D-061): informe `--catalog` ou a variável G5N_CATALOG.
Nada aqui lê o catálogo inteiro para o contexto do modelo: cada comando devolve só a consulta pedida.

CLI: g5n_catalog.py [--catalog F] [--limits F] {effect NOME | param NOME PARAM | search TEXTO | check | summary}
Saída: JSON em stdout. Exit 0 = executou · 1 = `check` achou erros · 2 = erro de uso/entrada.
Rótulo original da v1 preservado em `source_label`; `validation` é sempre "documental" (confirmação pelo documento-fonte, NÃO validação
experimental: nada foi testado na G5n). `class` (D-010) é mapeamento provisório do rótulo: CONFIRMADO → confirmado (documental), EVIDENCIADO → provável (D-079).
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

FORMAT = "g5n_fx_catalog/1"
ENV = "G5N_CATALOG"
CLASS_MAP = {"CONFIRMADO": "confirmado", "EVIDENCIADO": "provável"}
DEVICE_NOTE = "Não verificado na pedaleira: vale só o documento-fonte citado."
INTERPRETABLE = {"numerico", "discreto", "misto"}
ABSENT = object()  # firmware não informado (diferente de null explícito)


class InputError(Exception):
    """Entrada ou arquivo inválido (uso incorreto); a CLI traduz em exit 2."""


def to_class(label):
    """Rótulo da v1 → classe D-010. Ausente = 'desconhecido'; rótulo não reconhecido nunca é promovido."""
    if label is None:
        return "desconhecido"
    return CLASS_MAP.get(label, "hipótese")


def is_count(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def canon_firmware(firmware):
    """(canônico, estado): estado 'ausente' | 'informado'. '2.00', 'V2.0', 'ver.2.0' → '2.0'. Não string → InputError."""
    if firmware is ABSENT:
        return None, "ausente"
    if not isinstance(firmware, str):
        raise InputError("firmware deve ser texto (recebido: %s)" % type(firmware).__name__)
    s = firmware.strip()
    m = re.fullmatch(r"(?i)(?:ver\.?\s*|v)?(\d+)\.(\d+)", s)
    if m:
        return "%s.%s" % (int(m.group(1)), m.group(2).rstrip("0") or "0"), "informado"
    return s, "informado"


class Catalog:
    def __init__(self, data, sha256="", name=""):
        if not isinstance(data, dict) or not isinstance(data.get("efeitos"), list):
            raise InputError("catálogo inválido: falta a lista 'efeitos'")
        self.data, self.sha256, self.file = data, sha256, name
        self.by_name, self.loopers, self._fold = {}, {}, {}
        for ef in data["efeitos"]:
            if not isinstance(ef, dict) or not isinstance(ef.get("nome"), str):
                raise InputError("catálogo inválido: efeito sem 'nome'")
            self.by_name.setdefault(ef["nome"], ef)
        for ef in data["efeitos"]:
            for alt in (ef.get("fx_id"), ef.get("nome_chart")):
                if isinstance(alt, str):
                    self.by_name.setdefault(alt, ef)
        for it in data.get("looper_rhythm") or []:
            if isinstance(it, dict) and isinstance(it.get("nome"), str):
                self.loopers.setdefault(it["nome"], it)
        for n in list(self.by_name) + list(self.loopers):
            self._fold.setdefault(n.casefold(), n)

    @classmethod
    def load(cls, path=None, limits_path=None):
        path = path or os.environ.get(ENV)
        if not path:
            raise InputError("catálogo não informado: use --catalog ou a variável %s" % ENV)
        try:
            raw = Path(path).read_bytes()
            data = json.loads(raw.decode("utf-8"))
        except (OSError, ValueError) as exc:
            raise InputError("não foi possível ler o catálogo %s: %s" % (Path(path).name, exc))
        if limits_path:
            try:
                extra = json.loads(Path(limits_path).read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise InputError("não foi possível ler os limites %s: %s" % (Path(limits_path).name, exc))
            if not isinstance(data, dict) or not isinstance(extra, dict):
                raise InputError("limites inválidos: esperado um objeto JSON")
            data = dict(data, limites=extra)
        return cls(data, hashlib.sha256(raw).hexdigest(), Path(path).name)

    def effect(self, ref):
        return self.by_name.get(ref)

    def looper(self, ref):
        return self.loopers.get(ref)

    def suggestion(self, ref):
        """Sugestão só por diferença de maiúsculas (sem correção automática)."""
        found = self._fold.get(str(ref).casefold())
        return found if found is not None and found != ref else None

    def limits(self, fw_canon):
        """{'dsp': {...}|None, 'max_modules': {...}|None} para o firmware canônico; nunca extrapola entre firmwares."""
        lim = self.data.get("limites") or {}
        out = {}
        for key, dst in (("dsp", "dsp"), ("max_modulos", "max_modules")):
            e = (lim.get(key) or {}).get(fw_canon) if fw_canon else None
            ok = isinstance(e, dict) and is_count(e.get("valor"))
            out[dst] = {"value": e["valor"], "source": e.get("fonte")} if ok else None
        return out

    def provenance(self):
        d = self.data
        src = d.get("fontes")
        ids = sorted({v["id"] for v in src.values() if isinstance(v, dict) and "id" in v}) if isinstance(src, dict) else []
        return {"format": d.get("formato"), "file": self.file, "sha256": self.sha256,
                "scale": d.get("escala_dsp"), "source_ids": ids}


def dsp_view(ef):
    d = ef.get("dsp") if isinstance(ef.get("dsp"), dict) else {}
    v = d.get("valor")
    known = is_count(v)
    return {"status": "known" if known else "unknown", "value": v if known else None, "source": d.get("fonte"),
            "scale": d.get("escala"), "reason": None if known else (d.get("motivo_ausencia") or "valor ausente no catálogo")}


def param_view(p):
    typ = p.get("tipo")
    return {"name": p.get("nome"), "type": typ, "range": p.get("intervalo_literal"), "min": p.get("min"), "max": p.get("max"),
            "values": p.get("valores"), "ranges": p.get("faixas"), "unit": p.get("unidade"), "default": p.get("padrao"),
            "class": to_class(p.get("classificacao")), "source_label": p.get("classificacao"), "validation": "documental",
            "source": p.get("origem"),
            "interpretable": typ in INTERPRETABLE and p.get("intervalo_literal") is not None}


def effect_view(ef):
    return {"fx_id": ef.get("fx_id"), "name": ef["nome"], "chart_name": ef.get("nome_chart"), "category": ef.get("categoria"),
            "availability": ef.get("disponibilidade_doc2017"), "class": to_class(ef.get("classificacao")),
            "source_label": ef.get("classificacao"), "validation": "documental", "device_verified": False, "dsp": dsp_view(ef),
            "parameters": [param_view(p) for p in ef.get("parametros") or [] if isinstance(p, dict)]}


def lookup(cat, ref):
    if not isinstance(ref, str) or not ref.strip():
        raise InputError("nome de efeito inválido: %r" % (ref,))
    ef = cat.effect(ref)
    base = {"query": ref, "note": DEVICE_NOTE, "provenance": cat.provenance()}
    if ef is not None:
        return dict(base, status="found", effect=effect_view(ef))
    lp = cat.looper(ref)
    if lp is not None:
        return dict(base, status="outside_chain", reason="seção looper/rhythm, não é módulo da cadeia",
                    dsp=dsp_view(lp), source_label=lp.get("classificacao"), **{"class": to_class(lp.get("classificacao"))})
    return dict(base, status="not_found", suggestion=cat.suggestion(ref))


def lookup_param(cat, ref, pname):
    res = lookup(cat, ref)
    if res["status"] != "found":
        return res
    eff = res.pop("effect")
    found = [p for p in eff["parameters"] if p["name"] == pname]
    res["effect"] = {k: eff[k] for k in ("fx_id", "name", "class", "device_verified")}
    if found:
        res.update(status="found", parameter=found[0])
    else:
        fold = {p["name"].casefold(): p["name"] for p in eff["parameters"] if p["name"]}
        res.update(status="parameter_not_found", parameter_query=pname, suggestion=fold.get(str(pname).casefold()),
                   available=[p["name"] for p in eff["parameters"]])
    return res


def search(cat, text, limit=10):
    q = str(text).casefold().strip()
    if not q:
        raise InputError("texto de busca vazio")
    rows = []
    for ef in cat.data["efeitos"]:
        keys = [str(ef.get(k) or "").casefold() for k in ("nome", "nome_chart", "fx_id", "categoria")]
        rank = 0 if q in keys[:3] else 1 if any(k.startswith(q) for k in keys[:3]) else 2 if any(q in k for k in keys) else None
        if rank is not None:
            rows.append((rank, ef["nome"].casefold(), {"fx_id": ef.get("fx_id"), "name": ef["nome"], "category": ef.get("categoria"),
                                                      "dsp": dsp_view(ef)["status"], "class": to_class(ef.get("classificacao"))}))
    rows.sort(key=lambda r: r[:2])
    return {"query": text, "total": len(rows), "returned": min(len(rows), limit), "truncated": len(rows) > limit,
            "results": [r[2] for r in rows[:limit]], "provenance": cat.provenance()}


def check(cat):
    """Inconsistências do próprio catálogo (severidade error | warning | info). Não corrige nada."""
    data, issues = cat.data, []

    def add(sev, code, where, msg):
        issues.append({"severity": sev, "code": code, "where": where, "message": msg})

    effects = [e for e in data["efeitos"]]
    seen_names, seen_ids = {}, {}
    for i, ef in enumerate(effects):
        w = ef["nome"]
        if ef["nome"] in seen_names:
            add("error", "DUPLICATE_EFFECT_NAME", w, "nome de efeito repetido")
        seen_names[ef["nome"]] = i
        fid = ef.get("fx_id")
        if fid is not None and fid in seen_ids:
            add("error", "DUPLICATE_FX_ID", w, "fx_id %s repetido" % fid)
        seen_ids[fid] = i
        if ef["nome"] in cat.loopers:
            add("error", "LOOPER_NAME_IN_EFFECTS", w, "nome também consta em looper_rhythm")
        d = ef.get("dsp") if isinstance(ef.get("dsp"), dict) else {}
        v = d.get("valor")
        if v is None:
            if not d.get("motivo_ausencia"):
                add("warning", "DSP_UNKNOWN_NO_REASON", w, "custo DSP ausente sem motivo_ausencia")
        elif not is_count(v):
            add("error", "DSP_NOT_INTEGER", w, "custo DSP deve ser inteiro ≥ 0 (recebido %r)" % (v,))
        else:
            if not d.get("fonte"):
                add("error", "DSP_NO_SOURCE", w, "custo DSP sem fonte")
            if data.get("escala_dsp") and d.get("escala") != data["escala_dsp"]:
                add("warning", "DSP_SCALE_MISMATCH", w, "escala %r difere da escala do catálogo %r" % (d.get("escala"), data["escala_dsp"]))
        if ef.get("classificacao") not in CLASS_MAP:
            add("warning", "EFFECT_CLASS_UNKNOWN", w, "classificacao %r sem mapeamento D-010" % (ef.get("classificacao"),))
        pnames = set()
        for p in ef.get("parametros") or []:
            pw = "%s.%s" % (w, p.get("nome"))
            if p.get("nome") in pnames:
                add("error", "PARAM_DUPLICATE", pw, "parâmetro repetido no efeito")
            pnames.add(p.get("nome"))
            typ, lo, hi = p.get("tipo"), p.get("min"), p.get("max")
            if typ == "numerico":
                if lo is None or hi is None:
                    add("error", "PARAM_NUMERIC_NO_BOUNDS", pw, "numérico sem min/max")
                elif lo > hi:
                    add("error", "PARAM_RANGE_INVERTED", pw, "min %r > max %r" % (lo, hi))
                dflt = p.get("padrao")
                if isinstance(dflt, (int, float)) and not isinstance(dflt, bool) and lo is not None and hi is not None and not lo <= dflt <= hi:
                    add("error", "PARAM_DEFAULT_OUT_OF_RANGE", pw, "padrão %r fora de %r–%r" % (dflt, lo, hi))
            elif typ == "discreto":
                if not p.get("valores"):
                    add("error", "PARAM_DISCRETE_NO_VALUES", pw, "discreto sem valores")
            elif typ == "misto":
                if not p.get("faixas") and not p.get("valores"):
                    add("error", "PARAM_MIXED_EMPTY", pw, "misto sem faixas nem valores")
                for fx in p.get("faixas") or []:
                    if len(fx) != 2 or fx[0] > fx[1]:
                        add("error", "PARAM_RANGE_INVERTED", pw, "faixa inválida %r" % (fx,))
            elif typ == "nao_interpretado":
                add("info", "PARAM_UNINTERPRETED", pw, "intervalo %r não interpretado: valores não verificáveis" % p.get("intervalo_literal"))
            else:
                add("error", "PARAM_UNKNOWN_TYPE", pw, "tipo %r desconhecido" % (typ,))
            if p.get("classificacao") not in CLASS_MAP:
                add("warning", "PARAM_CLASS_UNKNOWN", pw, "classificacao %r sem mapeamento D-010" % (p.get("classificacao"),))
            if p.get("divergencia"):
                add("warning", "PARAM_DIVERGENCE_FLAG", pw, "marcado com divergência entre fontes")
    for ef in effects:
        for alt in (ef.get("nome_chart"), ef.get("fx_id")):
            if isinstance(alt, str) and alt != ef["nome"] and alt in seen_names:
                add("error", "ALIAS_COLLISION", alt, "alias de %s coincide com o nome de outro efeito" % ef["nome"])
    res = data.get("resumo") or {}
    n_par = sum(len(e.get("parametros") or []) for e in effects)
    for key, real in (("n_efeitos", len(effects)), ("n_parametros", n_par)):
        if key in res and res[key] != real:
            add("error", "SUMMARY_MISMATCH", "resumo." + key, "resumo diz %r, o catálogo tem %r" % (res[key], real))
    cats = {}
    for e in effects:
        cats[e.get("categoria")] = cats.get(e.get("categoria"), 0) + 1
    if isinstance(res.get("por_categoria"), dict) and res["por_categoria"] != cats:
        add("error", "SUMMARY_MISMATCH", "resumo.por_categoria", "contagem por categoria difere do conteúdo")
    if data.get("parametros_orfaos"):
        add("warning", "ORPHAN_PARAMETERS", "parametros_orfaos", "%d parâmetros sem efeito" % len(data["parametros_orfaos"]))
    if data.get("formato") != FORMAT:
        add("warning", "FORMAT_UNEXPECTED", "formato", "formato %r (esperado %s)" % (data.get("formato"), FORMAT))
    counts = {s: sum(1 for i in issues if i["severity"] == s) for s in ("error", "warning", "info")}
    return {"issues": issues, "counts": counts, "provenance": cat.provenance()}


def summary(cat):
    effects = cat.data["efeitos"]
    by = {}
    for key, fn in (("category", lambda e: e.get("categoria")), ("effect_class", lambda e: to_class(e.get("classificacao"))),
                    ("dsp", lambda e: dsp_view(e)["status"])):
        c = {}
        for e in effects:
            k = str(fn(e))
            c[k] = c.get(k, 0) + 1
        by[key] = dict(sorted(c.items()))
    params = [p for e in effects for p in e.get("parametros") or [] if isinstance(p, dict)]
    ptypes, pclass = {}, {}
    for p in params:
        ptypes[str(p.get("tipo"))] = ptypes.get(str(p.get("tipo")), 0) + 1
        k = to_class(p.get("classificacao"))
        pclass[k] = pclass.get(k, 0) + 1
    lim = cat.data.get("limites") or {}
    return {"n_effects": len(effects), "n_parameters": len(params), "n_looper_rhythm": len(cat.loopers), "effects_by": by,
            "parameters_by_type": dict(sorted(ptypes.items())), "parameters_by_class": dict(sorted(pclass.items())),
            "limits_documented_for": sorted(set((lim.get("dsp") or {}) ) | set(lim.get("max_modulos") or {})),
            "provenance": cat.provenance(), "note": DEVICE_NOTE}


def add_catalog_args(ap):
    ap.add_argument("--catalog", default=None, help="catálogo JSON (g5n_fx_catalog/1); senão a variável %s" % ENV)
    ap.add_argument("--limits", default=None, help="JSON opcional com o bloco `limites` (catálogos sem esse bloco)")


def emit(obj, out=None):
    text = json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if out:
        try:
            Path(out).write_text(text, encoding="utf-8", newline="\n")
        except OSError as exc:
            raise InputError("não foi possível gravar %s: %s" % (out, exc))
    else:
        sys.stdout.write(text)


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="g5n_catalog.py", description="Consulta direcionada do catálogo de efeitos (offline).")
    add_catalog_args(ap)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("effect").add_argument("name")
    p = sub.add_parser("param")
    p.add_argument("name")
    p.add_argument("parameter")
    s = sub.add_parser("search")
    s.add_argument("text")
    s.add_argument("--limit", type=int, default=10)
    sub.add_parser("check")
    sub.add_parser("summary")
    args = ap.parse_args(argv)
    try:
        cat = Catalog.load(args.catalog, args.limits)
        if args.cmd == "effect":
            emit(lookup(cat, args.name))
        elif args.cmd == "param":
            emit(lookup_param(cat, args.name, args.parameter))
        elif args.cmd == "search":
            emit(search(cat, args.text, max(1, args.limit)))
        elif args.cmd == "summary":
            emit(summary(cat))
        else:
            res = check(cat)
            emit(res)
            return 1 if res["counts"]["error"] else 0
    except InputError as exc:
        print("ERRO DE ENTRADA: %s" % exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
