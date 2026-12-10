# Estado do Projeto

**Atualizado:** 2026-12-09
**Etapa atual:** 08 — consultores: especificação **aprovada** (`AGENT_SPEC.md`, D-048–D-058); implementação **pendente**; 07 (3876c6d) publicada e sincronizada, validação humana
**Próxima etapa:** 08 — spike de validação técnica dos agentes (`AGENT_SPEC.md` §9); depois agentes em §14; 09 só após aprovação

**Sincronização:** `ae965a8` **publicado no GitHub**, confirmado pelo clone doméstico (HEAD = origin/main). Estado local: `python scripts/session_init.py`.
**Ambiente doméstico:** 19/19 testes unitários aprovados (15,269 s); PowerShell 7.7.1, Python 3.14.7, Claude Code 2.1.340 (observado nesta sessão: 2.1.341).

## Feito
- 01–06: repositório, ambiente, governança, missão, planejamento funcional, arquitetura (D-001 a D-036).
- 07: `EFFICIENCY.md`; D-037 a D-047; `scripts/session_init.py`, `scripts/git_gate.py`; 19 testes em `tests/unit/` (stdlib); prompt `docs/prompts/07-eficiencia-operacional.md`. Hooks **ativos** em `.claude/settings.json` (SessionStart fail-open; Git Gate `onFailure:"block"`), validados em sessão real, incl. diálogo interativo.
  - Aprovação humana da 07 (2026-12-09), evidências: `SessionStart` funcional em nova sessão; `PreToolUse` e `SessionStart` registrados como hooks do projeto; configurações compartilhadas carregadas; estado operacional recuperado sem releitura de arquivos pelo agente.
- 08 (especificação): `AGENT_SPEC.md`, D-048 a D-058, prompt `docs/prompts/08-engenharia-consultores.md`. Nada [T]: campos de frontmatter e permissões só [D] (docs `sub-agents`/`cli-reference`, 2026-12-09). Sem agentes, skills, dependências ou testes com IA. Especificação aprovada pelo humano; decisões D-048–D-058 aprovadas.
- 08.13 (Git Gate **corrigido e validado**, D-064/D-065): E6/E7 corrigidos em `scripts/git_gate.py`; 26/26 testes (19 + 7). Integração validada pelo humano em repositório descartável (`EFFICIENCY.md` §13): hooks registrados; modos `default` e `auto` com confirmação, recusa e autorização funcionais; identidade divergente ⇒ `deny`; script indisponível ⇒ `git status` bloqueado (fail-closed). Causa de ae965a8 indeterminada; limites residuais mantidos. Sandbox preservada temporariamente como evidência (fora do repositório). Sem commit.
- 08.12 (recuperação da v1 **concluída**): `RECOVERY_PLAN.md`, D-059 a D-063; `AGENT_SPEC.md` §12 e `ROADMAP.md` atualizados. v1 intocada; nada copiado, instalado ou executado. Auditoria documental aprovada com correções (D-059 a D-063 aprovadas; D-059/D-060 ajustadas). Sem commit.

## Pendências
- Alterações das etapas 08.12 e 08.13 **sem commit** (proposta de commit preparada; requer aprovação).
- Adiado (D-065): `permissions.ask` nativo complementar; `bypassPermissions` não adotado; sandbox de evidência do Git Gate a remover quando o humano decidir.
- Licença do projeto indefinida; nada com licença pendente é publicado (D-062).
- Humano: proteção da `main` no GitHub; `g5n.expectedEmail` em novos clones (`EFFICIENCY.md` §10).
- Etapa 08: executar o spike de validação (`AGENT_SPEC.md` §9, incl. eficácia de `permissions.disableBypassPermissionsMode: "disable"`, sem ativar antes; e avaliar se a escrita exclusiva em knowledge pelo research-specialist gera gargalo); instalar `jsonschema` em venv (D-036; aprovação); implementar agentes um a um (§14); metodologia de plugins em §11 (sem alterá-los até aprovação); reaproveitamento da v1 conforme `RECOVERY_PLAN.md`.
- Projetados, não implementados: caches (§2, §6), telemetria (§8), git hooks locais.

## Decisões abertas
Nenhuma.
