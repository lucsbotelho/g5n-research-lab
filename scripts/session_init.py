#!/usr/bin/env python3
"""Inicialização mínima (07.1): estado real do Git + PROJECT_STATE, sem IA e sem rede.

Uso: python scripts/session_init.py [repo]   (stdout = contexto; serve como hook SessionStart)
Só lê. Não executa `git fetch`: a relação com o remoto vem de refs locais e é rotulada como tal.
"""
import re
import subprocess
import sys
from pathlib import Path

MAPA = ("CLAUDE.md (regras), MISSION.md, ROADMAP.md, PROJECT_STATE.md, DECISIONS.md, "
        "EFFICIENCY.md; sob demanda: FUNCTIONAL_SPEC.md, ARCHITECTURE.md, docs/governance/, docs/prompts/")
CAMPOS = ("Atualizado", "Etapa atual", "Próxima etapa")


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else None


def estado_git(repo):
    if git(repo, "rev-parse", "--git-dir") is None:
        return ["Git: não é um repositório."]
    branch = git(repo, "branch", "--show-current") or "(HEAD destacado)"
    head = git(repo, "rev-parse", "--short", "HEAD") or "(sem commits)"
    status = git(repo, "status", "--porcelain")
    sujo = "limpo" if status == "" else f"{len(status.splitlines())} alteração(ões) não commitada(s)"
    out = [f"Git: branch {branch} @ {head}; working tree {sujo}"]
    up = git(repo, "rev-parse", "--abbrev-ref", "@{upstream}")
    if up is None:
        out.append("Remoto: sem upstream configurado; sincronização NÃO verificada.")
    else:
        lr = (git(repo, "rev-list", "--left-right", "--count", f"{up}...HEAD") or "?\t?").split()
        out.append(f"Remoto: {up} (refs locais; sem fetch, sincronização remota NÃO verificada); "
                   f"atrás/à frente: {lr[0]}/{lr[1]}")
    log = git(repo, "log", "-n", "5", "--oneline")
    if log:
        out.append("Últimos commits:\n" + "\n".join("  " + l for l in log.splitlines()))
    return out


def estado_projeto(repo):
    f = Path(repo) / "PROJECT_STATE.md"
    if not f.is_file():
        return ["PROJECT_STATE.md: ausente."]
    linhas = f.read_text(encoding="utf-8").splitlines()
    out = [l.replace("**", "") for l in linhas if any(l.startswith(f"**{c}") for c in CAMPOS)]
    pend, dentro = [], False
    for l in linhas:
        if l.startswith("## "):
            dentro = l.strip() == "## Pendências"
        elif dentro and l.strip():
            pend.append(l)
    return out + (["Pendências:"] + pend if pend else [])


def main(repo="."):
    repo = Path(repo).resolve()
    partes = estado_git(repo) + estado_projeto(repo) + ["Mapa: " + MAPA]
    return "\n".join(partes)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main(*sys.argv[1:2]))
