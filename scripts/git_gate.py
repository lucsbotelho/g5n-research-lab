#!/usr/bin/env python3
"""Gate de commit/push (07.10): hook PreToolUse do Claude Code. Só inspeciona; nunca altera o repositório.

Entrada: JSON do hook em stdin (tool_name, tool_input.command, cwd).
Saída: só quando intervém, JSON hookSpecificOutput.permissionDecision = ask | deny, exit 0.
Silêncio (exit 0, sem saída) = fluxo normal de permissões; o gate nunca retorna allow.
- git commit/push que passa nas verificações: ask (confirmação humana nativa; sem arquivo de autorização,
  que um agente poderia criar). Regras `allow` de settings não anulam um `ask` do hook.
- identidade de autor/committer diferente de `g5n.expectedEmail` (git config local, não versionado): deny.
- commit: padrões sensíveis no staged diff. push: autor/committer e padrões nos commits `@{upstream}..HEAD`.
Reconhece git/git.exe/caminho, opções globais, aliases e `sh -c '...'`; ignora corpos de heredoc/here-string
(exceto se alimentam um interpretador). Não é barreira absoluta: ver EFFICIENCY.md §10 e §13.
"""
import json
import re
import subprocess
import sys

SHELLS = {"Bash", "PowerShell"}
ARG = r"""(?:"[^"\n]*"|'[^'\n]*'|\S+)"""
EXE = r"""(?:"[^"\n]*[\\/]git(?:\.exe)?"|'[^'\n]*[\\/]git(?:\.exe)?'|(?:[^\s"'=;&|()]*[\\/])?git(?:\.exe)?)"""
OPT = rf"(?:-[Cc]\s+{ARG}|-[pP]\b|--(?:git-dir|work-tree|namespace|config-env)\s+{ARG}|--[\w-]+(?:={ARG})?)"
# executável Git (nome, .exe ou caminho, inclusive entre aspas/em `bash -c '...'`), opções globais e subcomando
GIT_SUB = re.compile(rf"(?<![\w.\-]){EXE}(?:\s+{OPT})*\s+([\w-]+)", re.I)
ALIAS_OP = re.compile(r"(?<![\w-])(commit|push)(?![\w-])")
INTERPRETE = re.compile(r"\b(?:ba|z|da|k)?sh\b|\bpwsh\b|\bpowershell(?:\.exe)?\b|\bcmd(?:\.exe)?\b|\biex\b|"
                        r"Invoke-Expression|\beval\b|\bsource\b", re.I)
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_]\w*)\1")
HERESTRING_PS = re.compile(r"@(['\"])[ \t]*\n.*?\n\1@", re.S)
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


def sem_corpos(cmd):
    """Remove corpos de heredoc/here-string (texto, não comando), exceto se alimentam um interpretador."""
    cmd = cmd.replace("\r\n", "\n")
    linhas, saida, i = cmd.split("\n"), [], 0
    while i < len(linhas):
        saida.append(linhas[i])
        m = list(HEREDOC.finditer(linhas[i]))
        if m and not INTERPRETE.search(linhas[i][:m[0].start()]):
            for h in m:
                i += 1
                while i < len(linhas) and linhas[i].strip() != h.group(2):
                    i += 1
        i += 1
    cmd = "\n".join(saida)
    return HERESTRING_PS.sub(lambda m: m.group(0) if INTERPRETE.search(
        cmd[cmd.rfind("\n", 0, m.start()) + 1:m.start()]) else "@''@", cmd)


def operacoes(cmd, cwd="."):
    ops = set()
    for m in GIT_SUB.finditer(cmd):
        sub = m.group(1)
        if sub in ("commit", "push"):
            ops.add(sub)
        elif (alias := git(cwd, "config", "--get", "alias." + sub)):  # alias que expande para commit/push
            ops.update(ALIAS_OP.findall(alias))
    return ops


def identidade_ok(cwd, cmd, saida=None):
    """(None|'ask'|'deny', motivo). Cobre autor e committer efetivos (config + env do próprio gate)."""
    esperado = git(cwd, "config", "--local", "--get", "g5n.expectedEmail")
    if not esperado:
        return "ask", "identidade esperada não configurada (git config --local g5n.expectedEmail)"
    if OVERRIDE.search(sem_corpos(cmd)):
        return "deny", "comando sobrescreve identidade/configuração Git"
    if saida:
        bruto = git(cwd, "log", "--format=%ae%n%ce", saida)
        if bruto is None:
            return "ask", "commits de saída não inspecionáveis (upstream ilegível)"
        efetivos = {e.strip().lower() for e in bruto.splitlines() if e.strip()}
        if not efetivos:
            return None, ""  # nada a enviar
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
    cwd = payload.get("cwd") or "."
    ops = operacoes(sem_corpos(cmd), cwd)
    if not ops:
        return "allow", ""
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
