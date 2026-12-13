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
| 08 | Construção dos agentes | ✅ especificação aprovada; cinco agentes implementados e validados parcialmente (tone e audio como PRODUCER provisório); contrato v1, propostas e renderizador prontos; **encerrada** (D-078; commit `5482f9c`); validação integrada fica na etapa 11 |
| 09 | Construção das skills | 🔄 blocos 01 e 02: catálogo, inspetor de patch, analisador de DSP, analisador de áudio (WAV, A/B) e integridade de fontes; demais pendentes |
| 10 | Base de conhecimento | ⬜ |
| 11 | Orquestração | ⬜ |
| 12 | Validação prática | ⬜ |

Recuperação da v1 **concluída** (D-059); reaproveitamento distribuído pelas etapas 08–12 em `RECOVERY_PLAN.md`, sem roadmap paralelo.

Git Gate: regressão investigada, corrigida e validada (D-063–D-065). **Próxima atividade:** spike de validação técnica dos agentes (`AGENT_SPEC.md` §9).

## Escopo adicional (D-013, D-014, D-021, D-023)
- **06:** concluída; ver `ARCHITECTURE.md` (estrutura, contrato preliminar, testes, plano de pendências §13).
- **07:** concluída (`EFFICIENCY.md`). Roteamento de modelos (D-021) e `maxTurns`: validação prática na etapa 08.
- **08:** especificação em `AGENT_SPEC.md` (D-048–D-058); pendente: spike de validação (§9), agentes (§14), esquema JSON, renderizador de tags (D-030) e instalação de `jsonschema` em venv com versão fixada (D-036).
- **07:** carregamento progressivo, reutilização de contexto e prevenção de raciocínio redundante.
- **09:** implementação e validação individual das skills.
- **12:** suíte integrada de regressão.

## Reaproveitamento da v1 (D-059–D-063; detalhes em `RECOVERY_PLAN.md`)
- **08:** parametrização manual no Tone Engineer; QA independente e curadoria como capacidades (D-060).
- **09:** ferramentas determinísticas refatoradas (validador de presets, DSP, catálogo/PDF, integridade); casos DSP/PAR/PRE/AUD.
- **10:** procedência e esquema de conhecimento; casos SCI/KNOW.
- **11:** fluxo produtor → QA independente; gate de publicação (licença pendente, D-062).
- **12:** suíte com os 21 casos históricos como fixtures.

## Pendências herdadas (plano de resolução: `ARCHITECTURE.md` §13)
- **06 (Arquitetura técnica):** avaliar hook para impor o gate de commit/push; hoje é só instrução.
- **07 (Economia de tokens):** avaliar mecanismo técnico para carregamento sob demanda; hoje é só instrução em `CLAUDE.md`.
- **10 (Base de conhecimento):** reavaliar `*.db` e `*.sqlite` no `.gitignore` quando houver datasets.
