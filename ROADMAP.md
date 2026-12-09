# Roadmap (preliminar)

Status: ✅ concluída · 🔄 em execução · ⬜ pendente. Cada etapa exige aprovação humana para avançar.

| # | Etapa | Status |
|---|-------|--------|
| 01 | Criação do repositório | ✅ |
| 02 | Preparação do ambiente local | ✅ |
| 03 | Governança e memória persistente | ✅ |
| 04 | Definição da missão do laboratório | ✅ |
| 05 | Planejamento funcional | ✅ (local, sem push) |
| 06 | Arquitetura técnica | ⬜ |
| 07 | Estratégia de economia de tokens | ⬜ |
| 08 | Construção dos agentes | ⬜ |
| 09 | Construção das skills | ⬜ |
| 10 | Base de conhecimento | ⬜ |
| 11 | Orquestração | ⬜ |
| 12 | Validação prática | ⬜ |

Material da v1 poderá ser recuperado e incorporado depois, mediante avaliação.

## Escopo adicional (D-013, D-014, D-021, D-023)
- **06:** contrato técnico das tags (D-023) e viabilidade do roteamento de modelos (D-021).
- **07:** viabilidade do roteamento de modelos (D-021).
- **06:** arquitetura modular e estratégia de testes.
- **07:** carregamento progressivo, reutilização de contexto e prevenção de raciocínio redundante.
- **09:** implementação e validação individual das skills.
- **12:** suíte integrada de regressão.

## Pendências herdadas da auditoria da etapa 03
- **06 (Arquitetura técnica):** avaliar hook para impor o gate de commit/push; hoje é só instrução.
- **07 (Economia de tokens):** avaliar mecanismo técnico para carregamento sob demanda; hoje é só instrução em `CLAUDE.md`.
- **10 (Base de conhecimento):** reavaliar `*.db` e `*.sqlite` no `.gitignore` quando houver datasets.
