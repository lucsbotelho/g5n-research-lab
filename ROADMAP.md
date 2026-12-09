# Roadmap (preliminar)

Status: ✅ concluída · 🔄 em execução · ⬜ pendente. Cada etapa exige aprovação humana para avançar.

| # | Etapa | Status |
|---|-------|--------|
| 01 | Criação do repositório | ✅ |
| 02 | Preparação do ambiente local | ✅ |
| 03 | Governança e memória persistente | ✅ |
| 04 | Definição da missão do laboratório | ✅ |
| 05 | Planejamento funcional | ✅ |
| 06 | Arquitetura técnica | ✅ |
| 07 | Engenharia de eficiência operacional | ✅ (3876c6d publicado e sincronizado, validação humana) |
| 08 | Construção dos agentes | 🔄 especificação aprovada (`AGENT_SPEC.md`); implementação pendente |
| 09 | Construção das skills | ⬜ |
| 10 | Base de conhecimento | ⬜ |
| 11 | Orquestração | ⬜ |
| 12 | Validação prática | ⬜ |

Material da v1 poderá ser recuperado e incorporado depois, mediante avaliação.

## Escopo adicional (D-013, D-014, D-021, D-023)
- **06:** concluída; ver `ARCHITECTURE.md` (estrutura, contrato preliminar, testes, plano de pendências §13).
- **07:** concluída (`EFFICIENCY.md`). Roteamento de modelos (D-021) e `maxTurns`: validação prática na etapa 08.
- **08:** especificação em `AGENT_SPEC.md` (D-048–D-058); pendente: spike de validação (§9), agentes (§14), esquema JSON, renderizador de tags (D-030) e instalação de `jsonschema` em venv com versão fixada (D-036).
- **07:** carregamento progressivo, reutilização de contexto e prevenção de raciocínio redundante.
- **09:** implementação e validação individual das skills.
- **12:** suíte integrada de regressão.

## Pendências herdadas (plano de resolução: `ARCHITECTURE.md` §13)
- **06 (Arquitetura técnica):** avaliar hook para impor o gate de commit/push; hoje é só instrução.
- **07 (Economia de tokens):** avaliar mecanismo técnico para carregamento sob demanda; hoje é só instrução em `CLAUDE.md`.
- **10 (Base de conhecimento):** reavaliar `*.db` e `*.sqlite` no `.gitignore` quando houver datasets.
