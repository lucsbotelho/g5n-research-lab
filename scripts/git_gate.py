#!/usr/bin/env python3
"""Gate de commit/push (07.10): hook PreToolUse do Claude Code. Só inspeciona; nunca altera o repositório.

Entrada: JSON do hook em stdin (tool_name, tool_input.command, cwd).
Saída: só quando intervém, JSON hookSpecificOutput.permissionDecision = ask | deny, exit 0.
Silêncio (exit 0, sem saída) = fluxo normal de permissões; o gate nunca retorna allow.
- git commit/push que passa nas verificações: ask (confirmação humana nativa; sem arquivo de autorização,
  que um agente poderia criar). Regras `allow` de settings não anulam um `ask` do hook.
- identidade de autor/committer diferente de `g5n.expectedEmail` (git config local, não versionado): deny.
- commit: padrões sensíveis no staged diff. push: autor/committer e padrões nos commits `@{upstream}..HEAD`.
Não é barreira absoluta: ver EFFICIENCY.md §10.
"""
import json
import re
import subprocess
import sys

SHELLS = {"Bash", "PowerShell"}
SPLIT = re.compile(r"&&|\|\||[;|\n]")
GIT_OP = re.compile(r"(?:^|\s)git(?:\s+(?:-C\s+\S+|-c\s+\S+|--[\w-]+(?:=\S+)?))*\s+(commit|push)\b")
OVERRIDE = re.compile(r"-c\s+(?:user|author|committer)\.(?:name|email)\s*=|--author\b|--reset-author\b|"
                      r"GIT_(?:AUTHOR|COMMITTER)_(?:NAME|EMAIL)\s*=|GIT_CONFIG_\w*\s*=|expectedEmail", re.I)
SENSIVEL = [re.compile(p) for p in (
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bAKIA[0-9A-Z]{16}\b", r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
    r"\bsk-[A-Za-z0-9_-]{20,}", r"(?i)\b(?:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"\s]{8,}")]
ARQ_SENSIVEL = re.compile(r"(^|/)(\.env(\..*)?|id_rsa.*|id_ed25519.*|.*\.(pem|key|p12|pfx|kdbx)|credentials.*\.json)$")


def git(cwd, *args):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else None


def operacoes(cmd):
    return {m.group(1) for seg in SPLIT.split(cmd) if (m := GIT_OP.search(seg))}


def emails(cwd, *args):
    return {e.strip().lower() for e in (git(cwd, *args) or "").splitlines() if e.strip()}


def identidade_ok(cwd, cmd, saida=None):
    """(None|'ask'|'deny', motivo). Cobre autor e committer efetivos (config + env do próprio gate)."""
    esperado = git(cwd, "config", "--local", "--get", "g5n.expectedEmail")
    if not esperado:
        return "ask", "identidade esperada não configurada (git config --local g5n.expectedEmail)"
    if OVERRIDE.search(cmd):
        return "deny", "comando sobrescreve identidade/configuração Git"
    if saida:
        efetivos = emails(cwd, "log", "--format=%ae%n%ce", saida)
    else:
        efetivos = {m.group(1).lower() for v in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT")
                    if (m := re.search(r"<([^>]*)>", git(cwd, "var", v) or ""))}
    if not efetivos or efetivos != {esperado.lower()}:
        return "deny", "identidade de autor/committer difere da esperada pelo projeto"
    return None, ""


def varrer(cwd, *diff):
    achados = [f"arquivo {n}" for n in (git(cwd, "diff", *diff, "--name-only") or "").splitlines()
               if ARQ_SENSIVEL.search(n)]
    for l in (git(cwd, "diff", *diff, "-U0") or "").splitlines():
        if l.startswith("+") and not l.startswith("+++") and any(p.search(l) for p in SENSIVEL):
            achados.append("padrão sensível em linha adicionada")
            break
    return achados


def decidir(payload):
    """Retorna (decisão, motivo): allow só significa 'gate sem intervenção'."""
    if payload.get("tool_name") not in SHELLS:
        return "allow", ""
    cmd = (payload.get("tool_input") or {}).get("command", "")
    ops = operacoes(cmd)
    if not ops:
        return "allow", ""
    cwd = payload.get("cwd") or "."
    if git(cwd, "rev-parse", "--git-dir") is None:
        return "ask", "não foi possível confirmar o repositório Git"
    nota = ""
    if "commit" in ops:
        d, why = identidade_ok(cwd, cmd)
        achados = varrer(cwd, "--cached")
        if d == "deny" or achados:
            return "deny", why if d == "deny" else "possíveis dados sensíveis (staged): " + "; ".join(achados)
        nota = why
    if "push" in ops:
        up = git(cwd, "rev-parse", "--abbrev-ref", "@{upstream}")
        saida = f"{up}..HEAD" if up else None
        d, why = identidade_ok(cwd, cmd, saida) if saida else identidade_ok(cwd, cmd)
        achados = varrer(cwd, saida) if saida else []
        if d == "deny" or achados:
            return "deny", why if d == "deny" else "possíveis dados sensíveis (commits a enviar): " + "; ".join(achados)
        nota = nota or why or ("" if saida else "commits de saída NÃO inspecionados (sem upstream)")
    return "ask", "commit/push exige confirmação humana" + (f"; {nota}" if nota else "")


def main():
    try:
        d, why = decidir(json.load(sys.stdin))
    except Exception as e:  # falha do gate nunca bloqueia: degrada para ask
        d, why = "ask", f"gate falhou ({type(e).__name__}); confirmar manualmente"
    if d != "allow":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
              "permissionDecision": d, "permissionDecisionReason": "g5n-gate: " + why}}))


if __name__ == "__main__":
    main()
