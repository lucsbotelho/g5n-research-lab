#!/usr/bin/env python3
"""Contrato de comunicação (D-030, D-054, D-055): validação por JSON Schema (jsonschema, Draft 2020-12; D-036)
e triagem determinística da saída de subagentes. Requer `jsonschema` (use `.venv/`).

CLI: contract.py <delegation|result|proposal|patch|dsp_report|patch_report|audio_report|audio_comparison|integrity_report|source_registry> [arquivo|-]  → exit 0 válido · 1 inválido · 2 uso/E/S · 3 sem jsonschema.
"""
import json
import re
import sys
from pathlib import Path

SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"
KINDS = {"delegation": "delegation.schema.json", "result": "result.schema.json",
         "proposal": "knowledge-proposal.schema.json", "patch": "patch.schema.json",
         "dsp_report": "dsp-report.schema.json", "patch_report": "patch-report.schema.json",
         "audio_report": "audio-report.schema.json", "audio_comparison": "audio-comparison.schema.json",
         "integrity_report": "integrity-report.schema.json", "source_registry": "source-registry.schema.json"}
FENCE = re.compile(r"```(?:json)?\s*\n(.*?)\n```", re.S)
FINAL_OK = {"DONE", "CACHED"}


def _validator(kind):
    from jsonschema import Draft202012Validator  # import tardio: o restante do módulo funciona sem a lib
    schema = json.loads((SCHEMAS / KINDS[kind]).read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate(kind, obj):
    """Lista de erros (vazia = válido), ordenada e estável: 'caminho: mensagem'."""
    erros = [f"{'/'.join(str(p) for p in e.absolute_path) or '<raiz>'}: {e.message}" for e in _validator(kind).iter_errors(obj)]
    return sorted(erros)


def validate_research(obj):
    """Resultado do research-specialist: envelope `result` + cada `result.proposals[i]` (proposta de conhecimento).
    Curadoria sem Write: o agente propõe, o registro é de outra etapa. Lista de erros (vazia = válido)."""
    erros = validate("result", obj)
    corpo = obj.get("result") if isinstance(obj, dict) else None
    props = corpo.get("proposals") if isinstance(corpo, dict) else None
    if obj.get("done") in FINAL_OK and not props:
        erros.append("result.proposals: ausente ou vazio em resultado DONE/CACHED")
    for i, p in enumerate(props or []):
        erros += [f"result.proposals/{i}/{e}" for e in validate("proposal", p)]
    return sorted(erros)


def extract_json(text):
    """Objeto JSON único de uma mensagem: texto puro ou um bloco ```json```. None se ausente/ambíguo/ilegível."""
    if not isinstance(text, str) or not text.strip():
        return None
    candidatos = [text.strip()] if text.strip().startswith("{") else FENCE.findall(text)
    if len(candidatos) != 1:
        return None
    try:
        obj = json.loads(candidatos[0])
    except ValueError:
        return None
    return obj if isinstance(obj, dict) else None


def triage(text, research=False):
    """Classifica a saída de um subagente (nunca promove saída incompleta a DONE).
    Retorna {'status': 'valid'|'incomplete'|'invalid', 'result': obj|None, 'reason': str}.
    - invalid: sem saída, sem JSON único (inclui corte silencioso por maxTurns) ou fora do contrato.
    - research=True: valida também as propostas de conhecimento (`validate_research`).
    - incomplete: contrato válido, porém done ∉ {DONE, CACHED} (PARTIAL/BLOCKED/FAILED).
    """
    if not isinstance(text, str) or not text.strip():
        return {"status": "invalid", "result": None, "reason": "sem saída (interrupção silenciosa provável)"}
    obj = extract_json(text)
    if obj is None:
        return {"status": "invalid", "result": None, "reason": "sem JSON único (interrupção silenciosa provável)"}
    erros = validate_research(obj) if research else validate("result", obj)
    if erros:
        return {"status": "invalid", "result": obj, "reason": "contrato inválido: " + "; ".join(erros[:3])}
    if obj["done"] not in FINAL_OK:
        return {"status": "incomplete", "result": obj, "reason": f"done={obj['done']}"}
    return {"status": "valid", "result": obj, "reason": ""}


def main(argv):
    for f in (sys.stdin, sys.stderr, sys.stdout):
        f.reconfigure(encoding="utf-8")
    if len(argv) not in (2, 3) or argv[1] not in KINDS:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        src = argv[2] if len(argv) == 3 else "-"
        raw = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
        obj = json.loads(raw)
    except (OSError, ValueError) as e:
        print(f"entrada ilegível: {e}", file=sys.stderr)
        return 2
    try:
        erros = validate(argv[1], obj)
    except ImportError:
        print("jsonschema ausente: use .venv (requirements.txt)", file=sys.stderr)
        return 3
    for e in erros:
        print(e, file=sys.stderr)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
