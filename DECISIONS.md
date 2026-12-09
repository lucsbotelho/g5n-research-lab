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

## D-006 — 2026-12-09 — Missão do laboratório
Texto oficial em `MISSION.md`. **Por quê:** fonte única de direção para etapas seguintes. (Etapa 04.)

## D-007 — 2026-12-09 — Distribuição estratégica 60/40
60% pesquisa e engenharia da G5n; 40% timbres, patches e efeitos. Prioridade, não cota rígida de tokens ou tempo. **Por quê:** base técnica antes da aplicação musical. (04.1)

## D-008 — 2026-12-09 — Desenvolvimento do conhecimento 60/40
60% aprofundamento; 40% expansão. Prioridade, não cota rígida. **Por quê:** consolidar antes de ampliar. (04.2)

## D-009 — 2026-12-09 — Autonomia científica controlada
Livre para pesquisar, hipotetizar, debater, experimentar com segurança e revisar conclusões. Autorização humana para ações irreversíveis, intervenções físicas e gastos extraordinários. **Por quê:** autonomia com contenção de risco. Complementa D-003. (04.3)

## D-010 — 2026-12-09 — Metodologia científica adaptativa
Rigor proporcional à complexidade, relevância e risco; evidências e fontes rastreáveis; experimentos reproduzíveis quando aplicável. Classes de conhecimento: confirmado, provável, hipótese, refutado. **Por quê:** confiabilidade sem burocracia excessiva (alinhado a D-005). (04.4)

## D-011 — 2026-12-09 — Especialização multidisciplinar e filosofia de timbres
G5n como objeto central, com pesquisa complementar em áreas correlatas. Timbres: reprodução de referências, criação original e justificativa técnica das escolhas. Detalhe em `MISSION.md`. **Por quê:** timbre decorre de fundamento técnico. (04.5, 04.6)

## D-012 — 2026-12-09 — Resultados esperados são objetivos de longo prazo
Nove resultados listados em `MISSION.md`; não são requisitos simultâneos. Execução de novos algoritmos na G5n **não está comprovada**. **Por quê:** evitar antecipar arquitetura e prometer o não verificado. (04.7)

## D-013 — 2026-12-09 — Arquitetura orientada a skills
Agentes para raciocínio e decisão; skills modulares em pastas próprias (mecanismo nativo do Claude Code); carregamento progressivo; scripts determinísticos; base de conhecimento compartilhada. Detalhe em `MISSION.md`. **Por quê:** economia (D-005) e reuso. Não define a arquitetura; isso é da etapa 06. (04.8)

## D-014 — 2026-12-09 — Eficiência operacional e regressão
Sem releituras, pesquisas ou raciocínio redundantes; critérios objetivos de encerramento; testes junto das funcionalidades; regressão antes de aprovar alterações funcionais; resultados, falhas e limitações registrados. Detalhe em `MISSION.md`. **Por quê:** qualidade e custo previsíveis. (04.9)
