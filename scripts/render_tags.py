#!/usr/bin/env python3
"""Renderizador determinístico JSON → tags (D-030, FUNCTIONAL_SPEC §8). Sem IA, sem segunda chamada.
Função pura: o mesmo JSON gera sempre o mesmo texto. Só tags pertinentes (campos vazios são omitidos).

CLI: render_tags.py [arquivo|-] [--no-validate]  → exit 0 · 1 contrato inválido · 2 uso/E/S · 3 sem jsonschema.
`lint(texto)` verifica um texto já escrito (p.ex. a resposta do diretor) contra o vocabulário.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

VOCAB = ("TASK", "PREV", "RESULT", "EVIDENCE", "TEST", "REGRESSION", "WARNING", "BLOCKED", "DECISION", "MODEL",
         "HANDOFF", "GAP", "REASON", "ACTION", "ACCEPTANCE", "NEXT", "DONE")
TAG_RE = re.compile(r"^\[([A-Z]+)\]", re.M)


def _vazio(v):
    return v is None or v == "" or v == [] or v == {}


def _txt(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _bloco(tag, v):
    if _vazio(v):
        return []
    if isinstance(v, list):
        return [f"[{tag}]"] + [f"- {i}" for i in v]
    return [f"[{tag}] {_txt(v)}"]


def render(r):
    """Resultado estruturado (dict já validado) → tags. Ordem fixa: VOCAB."""
    ev = [f"{e['ref']} ({e['class']})" + (f": {e['claim']}" if e.get("claim") else "") for e in r.get("evidence", [])]
    ts = [f"{t['name']} [{t['type']}] {t['status']}" for t in r.get("tests", [])]
    gap = r.get("gap") or {}
    out = []
    for tag, v in (("TASK", r.get("task")), ("PREV", r.get("prev")), ("RESULT", r.get("result")), ("EVIDENCE", ev),
                   ("TEST", ts), ("REGRESSION", r.get("regression")), ("WARNING", r.get("warnings")),
                   ("BLOCKED", r.get("blocked")), ("DECISION", r.get("decision")), ("MODEL", r.get("model")),
                   ("HANDOFF", r.get("handoff")), ("GAP", gap and "lacuna identificada"), ("REASON", gap.get("reason")),
                   ("ACTION", gap.get("action")), ("ACCEPTANCE", gap.get("acceptance")), ("NEXT", r.get("next")),
                   ("DONE", r.get("done"))):
        out += _bloco(tag, v)
    return "\n".join(out) + "\n"


def lint(texto):
    """Problemas de um texto em tags: tag fora do vocabulário, repetida ou fora de ordem. [] = conforme."""
    tags = TAG_RE.findall(texto)
    erros = [f"tag fora do vocabulário: [{t}]" for t in tags if t not in VOCAB]
    erros += [f"tag repetida: [{t}]" for t in sorted({t for t in tags if tags.count(t) > 1})]
    pos = [VOCAB.index(t) for t in tags if t in VOCAB]
    if pos != sorted(pos):
        erros.append("tags fora da ordem do vocabulário")
    return erros


def main(argv):
    for f in (sys.stdin, sys.stderr, sys.stdout):
        f.reconfigure(encoding="utf-8")
    args = [a for a in argv[1:] if a != "--no-validate"]
    if len(args) > 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        raw = sys.stdin.read() if not args or args[0] == "-" else Path(args[0]).read_text(encoding="utf-8")
        r = json.loads(raw)
    except (OSError, ValueError) as e:
        print(f"entrada ilegível: {e}", file=sys.stderr)
        return 2
    if "--no-validate" not in argv:
        try:
            import contract
            erros = contract.validate("result", r)
        except ImportError:
            print("jsonschema ausente: use .venv ou --no-validate", file=sys.stderr)
            return 3
        if erros:
            print("\n".join(erros), file=sys.stderr)
            return 1
    sys.stdout.write(render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
