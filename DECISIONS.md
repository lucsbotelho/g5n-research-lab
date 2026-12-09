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

## D-015 — 2026-12-09 — Domínios de competência
Oito domínios, listados em `FUNCTIONAL_SPEC.md` §1; não equivalem a agentes individuais. **Por quê:** separar competência de implementação. (05.1)

## D-016 — 2026-12-09 — Especialização híbrida
Núcleo reduzido permanente + especialistas sob demanda; sem duplicar responsabilidades. **Por quê:** cobertura com custo baixo (D-005). (05.2)

## D-017 — 2026-12-09 — Execução adaptativa N1/N2/N3
Simples, especializado, investigativo; usar o menor nível suficiente para os critérios de aceitação. **Por quê:** proporcionalidade de custo. (05.3)

## D-018 — 2026-12-09 — Validação automatizada prioritária
Scripts, testes determinísticos e regressão primeiro; revisão independente só se justificada por risco, complexidade ou incerteza. Complementa D-014. **Por quê:** validação barata e reproduzível. (05.4)

## D-019 — 2026-12-09 — Memória compartilhada e modular
Base versionada por domínio, recuperação seletiva, fontes, evidências e histórico experimental; consultar antes de repetir pesquisa; preservar resultados negativos; separar hipótese de fato (classes em D-010). **Por quê:** não repetir trabalho nem perder aprendizado. Estrutura concreta: etapa 10. (05.5)

## D-020 — 2026-12-09 — Evolução controlada das skills
Melhoria com evidências, justificativa, implementação isolada, comparação com a versão anterior e regressão; incorporação definitiva com aprovação humana. **Por quê:** evitar degradação silenciosa. (05.6)

## D-021 — 2026-12-09 — Roteamento adaptativo
Scripts (determinístico), Haiku (simples), Sonnet (engenharia), Opus (alta complexidade/impasses); escalonamento com justificativa objetiva. Viabilidade técnica avaliada nas etapas 06 e 07. **Por quê:** modelo mais barato suficiente. (05.7)

## D-022 — 2026-12-09 — Comunicação seletiva
Só contexto indispensável, resultados, evidências, referências, limitações e próximas ações; sem históricos integrais, releituras ou discussões circulares. **Por quê:** D-005. (05.8)

## D-023 — 2026-12-09 — Comunicação por tags
Saídas executivas por tags, derivadas do mesmo resultado estruturado interno; vocabulário e protocolo de complementação (`[GAP]`…`[NEXT]`) em `FUNCTIONAL_SPEC.md` §8, ambos preliminares. Complementar só com lacuna que comprometa o resultado. Contrato definitivo: etapa 06. **Por quê:** legibilidade e rastreabilidade a baixo custo. (05.9)

## D-024 — 2026-12-09 — Desenvolvimento incremental integrado
Conhecimento mínimo confiável → aplicação prática → validação → expansão por necessidade concreta; sem base enciclopédica prévia. Alinha-se a D-008. **Por quê:** validar utilidade antes de investir em volume. (05.10)

## D-025 — 2026-12-09 — Arquitetura híbrida
Claude Code como núcleo; mecanismos nativos primeiro; ferramenta própria só com necessidade comprovada. Detalhe em `ARCHITECTURE.md` §1. **Por quê:** menor manutenção e dívida. (06.1)

## D-026 — 2026-12-09 — Skills modulares
`.claude/skills/<nome>/SKILL.md`, meta ≤100 linhas, auxiliares opcionais, carregamento progressivo, sem pastas desnecessárias. §3. **Por quê:** economia (D-005). (06.2)

## D-027 — 2026-12-09 — Agentes enxutos
`.claude/agents/`, meta ≤80 linhas; procedimentos nas skills, determinismo nos scripts. §4. **Por quê:** agentes só raciocinam e decidem (D-013). (06.3)

## D-028 — 2026-12-09 — Orçamento adaptativo
Execução imediata de procedimentos conhecidos; sem reflexão redundante ou ciclos indefinidos; escalonar só com impedimento específico; encerrar nos critérios de aceitação. §5. **Por quê:** D-014. (06.4)

## D-029 — 2026-12-09 — Controle híbrido
Instruções orientam; mecanismos técnicos impõem regras críticas; distinguir o aplicável do só instrucional (matriz em §6). Nenhum controle implementado nesta etapa. **Por quê:** instrução sozinha não garante cumprimento. (06.5)

## D-030 — 2026-12-09 — Contrato de comunicação
JSON como fonte única, validado por JSON Schema; tags geradas por script determinístico, sem segunda chamada à IA. Campos preliminares em §7; esquema definitivo adiado. Concretiza D-023. **Por quê:** rastreabilidade e custo zero de renderização. (06.6)

## D-031 — 2026-12-09 — Testes e regressão
Unitários, contratuais, comportamentais, integração; seletivos no desenvolvimento, regressão integrada antes de releases; validação automatizada, auditiva e física distintas. §8. Concretiza D-014/D-018. (06.7)

## D-032 — 2026-12-09 — Conhecimento indexado
Markdown + dados estruturados, IDs, tags, índices gerados, fontes, evidências, classes D-010, versões, hashes e cache por tarefa; RAG só com necessidade comprovada. §9. Concretiza D-019. (06.8)

## D-033 — 2026-12-09 — Tecnologias
Python (stdlib), JSON/JSON Schema, Markdown, Pytest, NumPy/SciPy sob demanda, Git; dependências mínimas, versões fixas, portável. §10. (06.9)

## D-034 — 2026-12-09 — Segurança
Privilégio mínimo; autorização humana para destrutivo, dependências, skills definitivas, commit, push e intervenção física; previstos main protegida, releases, backups independentes e varredura de sensíveis (não implementados). §11. Complementa D-003/D-004. (06.10)

## D-035 — 2026-12-09 — Finais de linha: `.gitattributes`
LF padrão para texto; CRLF só em `.bat`/`.cmd`; binários preservados. Verificado com `git ls-files --eol` e `git check-attr`. `ARCHITECTURE.md` §6. **Por quê:** portabilidade Windows/Linux/cloud e fim dos avisos LF/CRLF. (06.11)

## D-036 — 2026-12-09 — Validação de contratos com `jsonschema`
Biblioteca `jsonschema`, JSON Schema Draft 2020-12; sem validador próprio. Instalação adiada para a etapa 08, em ambiente virtual e versão fixada. `ARCHITECTURE.md` §7. Resolve a pendência de §7 e aplica D-033. **Por quê:** evitar manter validador próprio. (06.12)
