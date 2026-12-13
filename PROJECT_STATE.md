# Estado do Projeto

**Atualizado:** 2026-12-09
**Etapa atual:** 08 — consultores: especificação **aprovada** (`AGENT_SPEC.md`, D-048–D-058); implementação **concluída com validação parcial** (cinco agentes, D-078 aguarda aprovação); 07 (3876c6d) publicada e sincronizada, validação humana
**Próxima etapa:** aprovação humana da matriz (`AGENT_SPEC.md` §20) e do commit consolidado; encerrar a 08 (D-078); 09 só após aprovação

**Sincronização:** `ae965a8` **publicado no GitHub**, confirmado pelo clone doméstico (HEAD = origin/main). Estado local: `python scripts/session_init.py`.
**Ambiente doméstico:** 19/19 testes unitários aprovados (15,269 s); PowerShell 7.7.1, Python 3.14.7, Claude Code 2.1.340 (observado nesta sessão: 2.1.341).

## Feito
- 01–06: repositório, ambiente, governança, missão, planejamento funcional, arquitetura (D-001 a D-036).
- 07: `EFFICIENCY.md`; D-037 a D-047; `scripts/session_init.py`, `scripts/git_gate.py`; 19 testes em `tests/unit/` (stdlib); prompt `docs/prompts/07-eficiencia-operacional.md`. Hooks **ativos** em `.claude/settings.json` (SessionStart fail-open; Git Gate `onFailure:"block"`), validados em sessão real, incl. diálogo interativo.
  - Aprovação humana da 07 (2026-12-09), evidências: `SessionStart` funcional em nova sessão; `PreToolUse` e `SessionStart` registrados como hooks do projeto; configurações compartilhadas carregadas; estado operacional recuperado sem releitura de arquivos pelo agente.
- 08 (especificação): `AGENT_SPEC.md`, D-048 a D-058, prompt `docs/prompts/08-engenharia-consultores.md`. Nada [T]: campos de frontmatter e permissões só [D] (docs `sub-agents`/`cli-reference`, 2026-12-09). Sem agentes, skills, dependências ou testes com IA. Especificação aprovada pelo humano; decisões D-048–D-058 aprovadas.
- 08.13 (Git Gate **corrigido e validado**, D-064/D-065): E6/E7 corrigidos em `scripts/git_gate.py`; 26/26 testes (19 + 7). Integração validada pelo humano em repositório descartável (`EFFICIENCY.md` §13): hooks registrados; modos `default` e `auto` com confirmação, recusa e autorização funcionais; identidade divergente ⇒ `deny`; script indisponível ⇒ `git status` bloqueado (fail-closed). Causa de ae965a8 indeterminada; limites residuais mantidos. Sandbox preservada temporariamente como evidência (fora do repositório). Sem commit.
- 08.18 (bloco 04, D-077/D-078): tone e audio revalidados em Sonnet (2/2 cada, 0 erros de contrato); causa comum das falhas de JSON e medida mínima (§21); auditoria de segurança, permissões, dependências, privacidade e v1 sem achados; matriz §20 revisada; **etapa 08 apta a encerrar, aguardando aprovação e commit**. 72 testes. Gasto: 4 Sonnet, 0 Haiku (≈ US$ 0,14). Sem commit.
- 08.17 (bloco 03, D-074 a D-076): `g5n-tone-engineer` e `g5n-audio-engineer` (PRODUCER provisório, sem Write/Bash, §18); research-specialist revalidado; diretor validado em Sonnet com consultores reais; requisito de validação determinística na orquestração (§19, **não integrada**); matriz de critérios (§20). Gasto: 6 Sonnet + 4 Haiku (≈ US$ 0,27). Tone/audio **não** revalidados no envelope. Testes: 46 unitários, 15 contratuais, 11 do corretor. Sem commit.
- 08.16 (bloco 02, D-071 a D-073): `g5n-specialist` (35 linhas) e `g5n-research-specialist` (36), propostas de conhecimento (`schemas/knowledge-proposal.schema.json`, `contract.validate_research`), fixtures sintéticas e corretor determinístico (`tests/behavioral/`); 8 Haiku + 3 Sonnet (≈ US$ 0,143). Cadeia diretor → specialist → research-specialist observada; **validação parcial** (§17). Testes: 42 unitários, 15 contratuais, 7 do corretor. Sem commit.
- 08.15 (bloco de implementação 01, D-066 a D-070): D-066 aprovada; `disableBypassPermissionsMode` ativo (D-067); `.venv` + `jsonschema==4.26.0` (`requirements.txt`, D-068); contrato v1 (`schemas/`, `scripts/contract.py`, `scripts/render_tags.py`, D-069); `g5n-director` (42 linhas, D-070) com testes estáticos e contratuais (37 + 15) e 5 chamadas reais (4 Haiku + 1 Sonnet, ≈ US$ 0,059). **Diretor parcialmente validado** (`AGENT_SPEC.md` §16). Sem commit.
- 08.14 (spike §9 **executado**, D-066): 11 chamadas `claude -p` (Haiku), 11 delegações, ≈ US$ 0,040; resultados por item em `AGENT_SPEC.md` §9. Testados: `maxTurns` do subagente, `tools` restrito, allowlist `Agent(tipo)`, precedência de `model` (chamada > frontmatter), Git Gate em subagentes, `--max-turns` da CLI (≠ `maxTurns`), `disableBypassPermissionsMode` na sessão principal, `--json-schema` mínimo. Inconclusivos/não testados: `omitClaudeMd`, `permissionMode` em subagente, `disable` em subagentes, `skills`, plugins. Sem commit.
- 08.12 (recuperação da v1 **concluída**): `RECOVERY_PLAN.md`, D-059 a D-063; `AGENT_SPEC.md` §12 e `ROADMAP.md` atualizados. v1 intocada; nada copiado, instalado ou executado. Auditoria documental aprovada com correções (D-059 a D-063 aprovadas; D-059/D-060 ajustadas). Sem commit.

## Pendências
- Commit `9c689d7` (08.12 e 08.13) **publicado** (push feito pelo proprietário). Alterações de 08.14 a 08.18 **sem commit** (commit consolidado proposto).
- Adiado (D-065): `permissions.ask` nativo complementar; `bypassPermissions` não adotado; sandbox de evidência do Git Gate a remover quando o humano decidir.
- Licença do projeto indefinida; nada com licença pendente é publicado (D-062).
- Humano: proteção da `main` no GitHub; `g5n.expectedEmail` em novos clones (`EFFICIENCY.md` §10).
- Etapa 08, residuais **não bloqueantes** (transferidos): repetições N≥3, critérios do diretor (§16: cache/skill, consolidação sem releitura), delegação real a tone/audio, busca web real, registro de conhecimento (etapa 10), ativação do PRODUCER (§18) e validação determinística na orquestração (§19, etapa 11); avaliar gargalo do escritor único de knowledge; metodologia de plugins em §11 (sem alterá-los até aprovação); reaproveitamento da v1 conforme `RECOVERY_PLAN.md`; `disable` em subagentes e `permissionMode`/`omitClaudeMd` seguem não validados (§9).
- Contratuais exigem o Python do `.venv` (`requirements.txt`); `.venv/` e logs ficam fora do Git.
- Projetados, não implementados: caches (§2, §6), telemetria (§8), git hooks locais.

## Decisões abertas
Nenhuma.
