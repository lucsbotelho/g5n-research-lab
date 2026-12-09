# Decisões

Formato: `D-NNN` · data · decisão · justificativa. Só decisões aprovadas.

## D-001 — 2026-12-09 — v2 construída do zero
Materiais da v1 só entram após avaliação. **Por quê:** evitar herdar estrutura e dívida não avaliadas.

## D-002 — 2026-12-09 — Memória operacional no Git
Estado, decisões e instruções versionados em arquivos do repositório; sessões não dependem de histórico de conversa. **Por quê:** continuidade e auditabilidade.

## D-003 — 2026-12-09 — Autorização humana obrigatória
Ações destrutivas, exclusões significativas, mudanças arquiteturais, commit e push exigem aprovação. **Por quê:** integridade do repositório público.

## D-004 — 2026-12-09 — Repositório público: sem dados sensíveis
Proibidas credenciais, dados pessoais, corporativos ou proprietários sem autorização. **Por quê:** exposição pública.

## D-005 — 2026-12-09 — Economia de tokens como princípio obrigatório
Minimizar consumo de tokens, carregamento de contexto, chamadas redundantes e documentação repetitiva. Na abertura carregam-se só `CLAUDE.md` e `PROJECT_STATE.md`; `docs/governance/` e `docs/prompts/` são sob demanda. **Por quê:** custo e foco de contexto. A estratégia detalhada fica para a etapa 07.
