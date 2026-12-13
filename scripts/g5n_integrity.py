#!/usr/bin/env python3
"""Verificação de integridade de fontes e registros (skill g5n-source-integrity). Stdlib; offline; somente leitura.
Prepara a etapa 10: NÃO é a base de conhecimento; só confere um registro JSON (`schemas/source-registry.schema.json`).

Confere: hashes (formato, arquivo × sha256, duplicados), IDs duplicados/mal formados, referências ausentes (fonte citada,
contradição), registros inconsistentes (classe × fonte × contradição × lacuna, mesmas regras de `knowledge-proposal.schema.json`)
e proveniência (origem, licença, distribuição). Licença "pendente" gera aviso: nada com licença pendente é publicado (D-062).

CLI: g5n_integrity.py check REGISTRO.json [--root DIR] [--out F]   |   g5n_integrity.py hash ARQ...
Exit: 0 sem erros · 1 com erros (`check`) · 2 entrada inválida.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
KINDS = {"original", "transcription", "interpretation", "computation", "measurement", "secondary"}
CLASSES = {"confirmado", "provável", "hipótese", "refutado"}
STRONG = {"original", "measurement"}
DISTRIBUTION = {"publico", "privado", "pendente"}


class InputError(Exception):
    """Entrada inválida (exit 2)."""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def check(reg, root=None, reg_sha=None):
    if not isinstance(reg, dict) or not isinstance(reg.get("sources"), list) or not isinstance(reg.get("records"), list):
        raise InputError("registro inválido: esperado objeto com listas 'sources' e 'records'")
    issues = []

    def add(sev, code, where, msg):
        issues.append({"severity": sev, "code": code, "where": str(where), "message": msg})

    src, seen, hashes = {}, set(), {}
    for i, s in enumerate(reg["sources"]):
        if not isinstance(s, dict):
            add("error", "SOURCE_NOT_OBJECT", "sources[%d]" % i, "fonte deve ser objeto")
            continue
        sid = s.get("id")
        w = sid if isinstance(sid, str) else "sources[%d]" % i
        if not isinstance(sid, str) or not ID_RE.match(sid):
            add("error", "SOURCE_ID_FORMAT", w, "id ausente ou fora do padrão %s" % ID_RE.pattern)
        elif sid in seen:
            add("error", "SOURCE_ID_DUPLICATE", w, "id de fonte repetido")
        else:
            seen.add(sid)
            src[sid] = s
        if s.get("kind") not in KINDS:
            add("error", "SOURCE_KIND_INVALID", w, "kind %r fora de %s" % (s.get("kind"), sorted(KINDS)))
        prov = s.get("provenance")
        if not isinstance(prov, dict) or not str(prov.get("origin") or "").strip():
            add("error", "SOURCE_NO_PROVENANCE", w, "proveniência sem 'origin'")
        lic = s.get("license")
        if not isinstance(lic, str) or not lic.strip():
            add("error", "SOURCE_NO_LICENSE", w, "licença ausente (use 'pendente' explicitamente)")
        elif lic.strip().lower() == "pendente":
            add("warning", "SOURCE_LICENSE_PENDING", w, "licença pendente: não publicar (D-062)")
        dist = s.get("distribution")
        if dist not in DISTRIBUTION:
            add("error", "SOURCE_DISTRIBUTION_INVALID", w, "distribution deve ser %s (padrão: privado até decisão, D-061)" % sorted(DISTRIBUTION))
        elif dist != "publico":
            add("info", "SOURCE_NOT_PUBLIC", w, "distribuição %s: não publicar o conteúdo" % dist)
        h, f = s.get("sha256"), s.get("file")
        if h is None:
            add("warning", "SOURCE_HASH_MISSING", w, "sem sha256: integridade não verificável")
        elif not isinstance(h, str) or not HEX64.match(h):
            add("error", "SOURCE_HASH_FORMAT", w, "sha256 deve ter 64 hexadecimais minúsculos")
        else:
            hashes.setdefault(h, []).append(w)
        if f is not None:
            _file(add, w, f, h, root)
    for h, ids in hashes.items():
        if len(ids) > 1:
            add("warning", "SOURCE_HASH_DUPLICATE", ", ".join(ids), "mesmo conteúdo registrado sob %d ids" % len(ids))

    rec, rseen, cited = {}, set(), set()
    for i, rc in enumerate(reg["records"]):
        if not isinstance(rc, dict):
            add("error", "RECORD_NOT_OBJECT", "records[%d]" % i, "registro deve ser objeto")
            continue
        rid = rc.get("id")
        w = rid if isinstance(rid, str) else "records[%d]" % i
        if not isinstance(rid, str) or not ID_RE.match(rid):
            add("error", "RECORD_ID_FORMAT", w, "id ausente ou fora do padrão")
        elif rid in rseen:
            add("error", "RECORD_ID_DUPLICATE", w, "id de registro repetido")
        else:
            rseen.add(rid)
            rec[rid] = rc
    for rid, rc in rec.items():
        cls, srcs = rc.get("class"), rc.get("sources") if isinstance(rc.get("sources"), list) else []
        if not str(rc.get("claim") or "").strip():
            add("error", "RECORD_NO_CLAIM", rid, "afirmação vazia")
        if cls not in CLASSES:
            add("error", "RECORD_CLASS_INVALID", rid, "class %r fora de %s" % (cls, sorted(CLASSES)))
        sc = rc.get("scope")
        if not isinstance(sc, dict) or not sc.get("model") or not sc.get("firmware"):
            add("error", "RECORD_SCOPE_MISSING", rid, "scope exige model e firmware ('desconhecido' explícito, nunca omitido)")
        kinds = set()
        for j, ref in enumerate(srcs):
            rr = ref.get("ref") if isinstance(ref, dict) else None
            if rr not in src:
                add("error", "SOURCE_REF_MISSING", "%s.sources[%d]" % (rid, j), "fonte %r não existe no registro" % (rr,))
                continue
            cited.add(rr)
            kinds.add(ref.get("kind"))
            if not str(ref.get("locator") or "").strip():
                add("error", "RECORD_LOCATOR_MISSING", "%s.sources[%d]" % (rid, j), "localizador ausente")
            if ref.get("kind") != src[rr].get("kind"):
                add("warning", "SOURCE_KIND_MISMATCH", "%s.sources[%d]" % (rid, j), "kind %r difere do da fonte %r" % (ref.get("kind"), src[rr].get("kind")))
        contr = rc.get("contradictions") if isinstance(rc.get("contradictions"), list) else []
        if cls in ("confirmado", "provável", "refutado") and not srcs:
            add("error", "RECORD_NO_SOURCE", rid, "classe %s exige ao menos uma fonte" % cls)
        if cls == "confirmado":
            if not kinds & STRONG:
                add("error", "RECORD_CONFIRMED_WEAK_SOURCE", rid, "confirmado exige fonte original ou medição")
            if contr:
                add("error", "RECORD_CONFIRMED_WITH_CONTRADICTION", rid, "confirmado não pode ter contradição listada")
        if cls == "hipótese" and not rc.get("gaps"):
            add("error", "RECORD_HYPOTHESIS_NO_GAP", rid, "hipótese exige ao menos uma lacuna explícita")
        for j, c in enumerate(contr):
            other = c.get("with") if isinstance(c, dict) else None
            if other == rid:
                add("error", "CONTRADICTION_SELF", "%s.contradictions[%d]" % (rid, j), "registro contradiz a si mesmo")
            elif other not in rec:
                add("error", "CONTRADICTION_REF_MISSING", "%s.contradictions[%d]" % (rid, j), "registro %r não existe" % (other,))
            elif not any(isinstance(x, dict) and x.get("with") == rid for x in (rec[other].get("contradictions") or [])):
                add("warning", "CONTRADICTION_ASYMMETRIC", "%s.contradictions[%d]" % (rid, j), "%s não aponta de volta para %s" % (other, rid))
    for sid in src:
        if sid not in cited:
            add("info", "SOURCE_UNUSED", sid, "fonte não citada por nenhum registro")
    counts = {s: sum(1 for i in issues if i["severity"] == s) for s in ("error", "warning", "info")}
    return {"report_version": 1, "tool": "g5n_integrity", "ok": counts["error"] == 0, "counts": counts, "issues": issues,
            "summary": {"sources": len(reg["sources"]), "records": len(reg["records"]), "files_checked": root is not None},
            "registry_sha256": reg_sha, "limitations": ["confere consistência interna e arquivos informados; não valida o conteúdo científico nem a licença real"]}


def _file(add, w, f, h, root):
    if not isinstance(f, str) or not f.strip():
        add("error", "SOURCE_FILE_UNSAFE", w, "'file' deve ser texto não vazio")
        return
    p = Path(f)
    if p.is_absolute() or ".." in p.parts or re.match(r"^[A-Za-z]:", f):
        add("error", "SOURCE_FILE_UNSAFE", w, "'file' deve ser relativo e sem '..'")
        return
    if root is None:
        add("info", "SOURCE_FILE_UNCHECKED", w, "arquivo não conferido (sem --root)")
        return
    full = (Path(root) / p).resolve()
    try:
        full.relative_to(Path(root).resolve())
    except ValueError:
        add("error", "SOURCE_FILE_UNSAFE", w, "'file' sai do diretório raiz")
        return
    if not full.is_file():
        add("error", "SOURCE_FILE_MISSING", w, "arquivo não encontrado sob a raiz")
    elif h is not None and isinstance(h, str) and HEX64.match(h) and sha256_file(full) != h:
        add("error", "SOURCE_HASH_MISMATCH", w, "sha256 do arquivo difere do registrado")
    elif h is None:
        add("warning", "SOURCE_HASH_MISSING", w, "arquivo existe mas não há sha256 registrado (calculado: %s)" % sha256_file(full))


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except (AttributeError, OSError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="g5n_integrity.py", description="Integridade de fontes e registros (offline).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("registry")
    c.add_argument("--root", default=None, help="diretório base dos 'file' relativos (confere existência e sha256)")
    c.add_argument("--out", default=None)
    sub.add_parser("hash").add_argument("files", nargs="+")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "hash":
            out = []
            for f in args.files:
                try:
                    out.append({"name": Path(f).name, "size_bytes": Path(f).stat().st_size, "sha256": sha256_file(f)})
                except OSError as exc:
                    raise InputError("não foi possível ler %s: %s" % (Path(f).name, exc.strerror or exc))
            text, code = json.dumps({"files": out}, ensure_ascii=False, indent=2) + "\n", 0
        else:
            try:
                raw = Path(args.registry).read_bytes()
                reg = json.loads(raw.decode("utf-8"))
            except (OSError, ValueError) as exc:
                raise InputError("não foi possível ler o registro: %s" % exc)
            if args.root and not Path(args.root).is_dir():
                raise InputError("--root não é um diretório")
            rep = check(reg, args.root, hashlib.sha256(raw).hexdigest())
            text, code = json.dumps(rep, ensure_ascii=False, indent=2, sort_keys=True) + "\n", 0 if rep["ok"] else 1
            if args.out:
                try:
                    Path(args.out).write_text(text, encoding="utf-8", newline="\n")
                except OSError as exc:
                    raise InputError("não foi possível gravar %s: %s" % (args.out, exc))
                return code
        sys.stdout.write(text)
        return code
    except InputError as exc:
        print("ERRO DE ENTRADA: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
