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

## D-037 — 2026-12-09 — Inicialização mínima automatizada
`scripts/session_init.py`: estado Git real + `PROJECT_STATE.md`, sem IA e sem rede; sincronização remota nunca afirmada sem `fetch`. Hook `SessionStart` ativado (D-047). `EFFICIENCY.md` §1. **Por quê:** evitar reconstrução manual do contexto. (07.1)

## D-038 — 2026-12-09 — Prevenção de releituras
Cache por tarefa (hash + versão + resultado recuperável); hash inalterado não implica conteúdo no contexto. Projetado, não implementado. §2. (07.2)

## D-039 — 2026-12-09 — Carregamento progressivo N0–N4
Identidade → tarefa → skill → conhecimento → complementação justificada; sem pré-carregamento indiscriminado. §3. Concretiza D-005. (07.3)

## D-040 — 2026-12-09 — Roteamento adaptativo
N0 scripts, N1 Haiku, N2 Sonnet, N3 Opus; subagentes como consulta; Agent Teams desativado por padrão; escalonamento com justificativa verificável. §4. Concretiza D-021. (07.4)

## D-041 — 2026-12-09 — Orçamento adaptativo experimental
Esforço/turnos/correções/consultores por nível N1–N3; hipóteses do laboratório, não recomendação oficial; esforço só se suportado; sem reinício indefinido. `maxTurns`: campo documentado de frontmatter de subagente (validação prática na etapa 08); `--max-turns` só em modo `-p`. §5. Concretiza D-028. (07.5)

## D-042 — 2026-12-09 — Reutilização de resultados
Knowledge Cache, Result Cache e Prompt Cache nativo são distintos; invalidação por entradas, dependências, evidências, versões ou critérios. Não implementado. §6. (07.6)

## D-043 — 2026-12-09 — Delegação condicionada
Cache → script → skill → consultor → múltiplos consultores; avançar só se o anterior for insuficiente. §7. (07.7)

## D-044 — 2026-12-09 — Monitoramento incremental
Métricas conforme disponibilidade; tokens de entrada/saída/criação/leitura de cache separados; sem observabilidade externa; telemetria bruta fora do repositório. Não implementado. §8. (07.8)

## D-045 — 2026-12-09 — Estados de encerramento
DONE, PARTIAL, BLOCKED, FAILED, CACHED; encerrar ao cumprir critérios; validação técnica, auditiva e física distintas. §9. Concretiza D-014. (07.9)

## D-046 — 2026-12-09 — Controle de Git em camadas
Hook `PreToolUse` (`scripts/git_gate.py`, testado em lógica e em sessão real), git hooks locais [P], proteção da `main` (humano) [P]. Autorização = prompt nativo (o gate usa `ask`, nunca `allow`; sem arquivo de autorização, evitando autoautorização por agentes); identidade esperada em git config local; verifica autor e committer; commit inspeciona o índice, push inspeciona `@{upstream}..HEAD`; nega só identidade incompatível e dado sensível; hooks não são barreira absoluta. §10. Concretiza D-029/D-034. (07.10)

## D-047 — 2026-12-09 — Ativação permanente dos hooks
`.claude/settings.json` versionado com `SessionStart` (fail-open) e `PreToolUse` Git Gate com `onFailure:"block"` (fail-closed); caminhos por `${CLAUDE_PROJECT_DIR}`. Validação: 3 chamadas `-p` + teste interativo humano (Yes executa, No = "Did not run 1 call"). Recuperação e configuração de novo clone em `EFFICIENCY.md` §10. **Por quê:** impor o gate sem depender de instrução; falha fechada aceita pelo responsável, com recuperação documentada. Concretiza D-046.

## D-048 — 2026-12-09 — Modos de operação
Engenharia (`claude`) e Laboratório (`claude --agent g5n-director`); Agent Teams desativado por padrão; subagentes como consulta. `AGENT_SPEC.md` §1. Concretiza D-040. (08.1)

## D-049 — 2026-12-09 — Filosofia e fronteiras dos consultores
Agente raciocina; skill = procedimento; script = determinismo; knowledge = persistência; teste = verificação. Fronteiras: escritor único de knowledge pelo research-specialist (hipótese arquitetural, avaliar gargalo); specialist consulta, research pesquisa; tone produz, audio mede; consultor não delega. §2. **Por quê:** evitar duplicação de responsabilidades (D-016). (08.2)

## D-050 — 2026-12-09 — Equipe e ordem de implementação
Geração 1: director, specialist, research-specialist, tone-engineer; geração 2: audio-engineer; firmware/hardware/software/technical-reviewer só sob necessidade comprovada. Um agente por vez, cada um aprovado. §3, §14. (08.3)

## D-051 — 2026-12-09 — Padrão de arquivo de agente
`.claude/agents/<nome>.md`, ≤80 linhas, `tools` sempre explícito; não usar `skills`, `memory`, `mcpServers`, `hooks`; campos [D] a validar em 2.1.340 antes de depender (spike §9). §4. Concretiza D-027. (08.4)

## D-052 — 2026-12-09 — Perfis de permissão
READER, RESEARCHER, PRODUCER, ORCHESTRATOR traduzidos para `tools`/`disallowedTools`/`permissions`; só o diretor delega (`Agent(tipo)` sob `--agent`); `bypassPermissions` proibido, verificado por teste estático; `permissions.disableBypassPermissionsMode: "disable"` é documentado oficialmente, não ativado, eficácia a avaliar no spike; restrição textual não é isolamento. §5. Concretiza D-029/D-034. **Por quê:** privilégio mínimo. (08.5)

## D-053 — 2026-12-09 — Skills candidatas e contexto
17 skills candidatas com dono e dependências (K/S/V), criação na etapa 09. Memória nativa desabilitada; contexto novo por tarefa; `omitClaudeMd` só candidato (manter `false` até medir); núcleo de segurança de ≤5 linhas em todo agente. §6, §7. Concretiza D-039. (08.6)

## D-054 — 2026-12-09 — Contrato de delegação
Campos: `task_id, objective, scope, skill, inputs, refs, acceptance, limits, output_format`; `refs` são ponteiros, sem histórico integral; complementação `gap`→GAP/REASON/ACTION/ACCEPTANCE/NEXT. Esquema definitivo adiado. §8. Concretiza D-022/D-023. (08.7)

## D-055 — 2026-12-09 — Comunicação e `--json-schema`
JSON como fonte única, tags por script; `--json-schema` documentado como só modo `-p`: candidato a testes não interativos, não ao modo laboratório. `jsonschema` (D-036) continua não instalado. §8. Concretiza D-030. (08.8)

## D-056 — 2026-12-09 — Avaliação dos consultores
Camadas T0 estática, T1 contrato, T2 IA seletiva (aprovação prévia), T3 regressão; nove categorias; segurança/permissões exigem N/N; economia sem perda de qualidade. §10. Concretiza D-018/D-031. (08.9)

## D-057 — 2026-12-09 — Independência de plugins
Laboratório funciona sem Caveman e Ponytail; comparação futura em quatro braços (nenhum, só Caveman, só Ponytail, ambos), sem alterar plugins agora. §11. (08.10)

## D-058 — 2026-12-09 — Recuperação da v1
Material da v1 classificado em Reutilizar/Refatorar/Fundir/Descartar por compatibilidade, evidências, responsabilidades, contexto e regressão; nunca substitui decisões da v2 automaticamente. Nada localizado até agora. §12. Concretiza D-001. (08.11)

## D-059 — 2026-12-09 — Integração da recuperação da v1
Recuperação concluída. **Aprovada pelo humano com ajuste:** proibida a importação indiscriminada; permitido o reaproveitamento seletivo de código, dados e testes após auditoria, validação, adaptação e revisão de licença. Competências, contratos e casos de regressão são a via preferencial. Distribuição pelas etapas 08–12 em `RECOVERY_PLAN.md`, sem roadmap paralelo. Resultados históricos são referência, não prova. Concretiza D-058. (08.12)

## D-060 — 2026-12-09 — QA independente e curadoria como capacidades explícitas
QA de aceitação independente (revisor distinto do produtor) e curadoria científica (fonte, classe, lacunas, divergências) passam a ser capacidades explícitas; parametrização manual integra o fluxo do Tone Engineer. Papéis específicos adiados (D-050): entram como skills/critérios e, se comprovada necessidade, como `g5n-technical-reviewer`. Context Mode não adotado nem obrigatório; EXP-0003 preservado como evidência histórica. `AGENT_SPEC.md` §12.

## D-061 — 2026-12-09 — Separação público/privado
Material da v1 é privado por padrão. Público só após revisão de licença, procedência e privacidade. PDFs/arquivos de terceiros, arquivo web, sessões do Claude Code, patches e backups permanecem locais. Sem caminhos pessoais absolutos no repositório. `RECOVERY_PLAN.md` §4.

## D-062 — 2026-12-09 — Licença pendente
Nenhum material com licença pendente é publicado; a licença do projeto continua indefinida e deve ser decidida pelo proprietário antes do gate de publicação (etapa 11).

## D-063 — 2026-12-09 — Prioridade: possível regressão do Git Gate
A próxima atividade é investigar a possível regressão do Git Gate (`scripts/git_gate.py`, hook `PreToolUse`) antes de avançar a 08. Diagnóstico sem alterar hooks até aprovação. **Sintoma (caracterizado):** o commit ae965a8 foi feito pelo Claude sem o diálogo de confirmação esperado; os 19 testes unitários passaram depois, o que não comprova a integração com o host. Investigação e plano de teste: `EFFICIENCY.md` §13.

**Aprovação humana (2026-12-09):** D-059 a D-063 aprovadas, com os ajustes acima em D-059 e D-060.

## D-064 — 2026-12-09 — Correção do reconhecimento do Git Gate
Causa raiz do incidente ae965a8 permanece indeterminada; investigação histórica encerrada sem novas evidências. Corrigidas as falhas reproduzíveis E6/E7 em `scripts/git_gate.py`: reconhecimento de `git.exe`/caminho/aspas/opções globais/aliases/`sh -c`; corpos de heredoc/here-string não são comandos (exceto se alimentam interpretador); `push` sem commits a enviar não é `deny`; upstream ilegível ⇒ `ask`. Confirmação humana, identidade e varredura de sensíveis inalteradas. O hook não é fronteira absoluta. Camada nativa `permissions.ask` avaliada, **não aplicada** (pendente de aprovação e do teste de integração). `EFFICIENCY.md` §13. Concretiza D-046.

**Aprovação humana (2026-12-09):** D-064 aprovada, após validação de integração em repositório descartável (`EFFICIENCY.md` §13).

## D-065 — 2026-12-09 — Encerramento da correção do Git Gate
Validação humana em sandbox (modos `default` e `auto`, identidade, fail-closed) concluída. Decisões: manter os limites residuais documentados; **não adotar** `bypassPermissions`; não ampliar a investigação histórica de ae965a8; **adiar** `permissions.ask` complementar (reavaliar com aprovação); preservar a sandbox temporariamente como evidência. Próxima atividade: spike de `AGENT_SPEC.md` §9. Concretiza D-063/D-064.

## D-066 — 2026-12-09 — Resultado do spike técnico (08)
Spike executado conforme `AGENT_SPEC.md` §9 (fase A sem IA; fase B só Haiku, 11 chamadas, ≈ US$ 0,040). Itens classificados T/T*/I/D/P no próprio §9. Consequências: (a) `maxTurns` de subagente é efetivo e distinto de `--max-turns` da CLI; (b) precedência de `model`: parâmetro da chamada > frontmatter; (c) hooks do projeto (Git Gate) disparam em subagentes; em `-p`, `ask` vira recusa não interativa, não confirmação humana; (d) `permissions.disableBypassPermissionsMode: "disable"` é eficaz na sessão principal (settings de projeto), não verificado em subagentes nem em escopo gerenciado; (e) `permissionMode` e `omitClaudeMd` em subagentes **não** devem ser considerados validados; (f) `--json-schema` funciona com esquema mínimo; contrato definitivo segue adiado (D-054/D-055). Sem agentes, dependências, commit ou push. **Pendente de aprovação humana.**

**Aprovação humana (2026-12-09):** D-066 aprovada, preservadas as limitações registradas no §9 (itens I/não testados).

## D-067 — 2026-12-09 — `disableBypassPermissionsMode` ativado no projeto
`permissions.disableBypassPermissionsMode: "disable"` em `.claude/settings.json` (escopo do projeto; hooks inalterados). Eficaz na sessão principal [T]; subagentes e escopo gerenciado não verificados. `AGENT_SPEC.md` §5, §9. Concretiza D-052.

## D-068 — 2026-12-09 — Ambiente virtual e `jsonschema`
`.venv/` (ignorado) com `jsonschema==4.26.0` e dependências fixadas em `requirements.txt` (Python 3.14.7). Scripts operacionais (`git_gate`, `session_init`) seguem só stdlib; `contract.py`/`render_tags.py` validam com `jsonschema`; testes contratuais exigem o Python do `.venv` (sem a lib, são ignorados com aviso). `pytest` não instalado. Aplica D-036.

## D-069 — 2026-12-09 — Contrato v1, renderizador e inconsistências do diretor
`schemas/delegation.schema.json` e `schemas/result.schema.json` (Draft 2020-12, D-054/D-030), `scripts/contract.py` (validação e `triage` de saída de subagente: sem saída/JSON/contrato ⇒ `invalid`; `done` ≠ DONE/CACHED ⇒ `incomplete`; nunca promovido a DONE), `scripts/render_tags.py` (puro, idempotente, `lint`). Resoluções: diretor sem Bash gera as tags em geração única, com o renderizador como referência/teste; allowlist final declarada sem simular consultores; `Skill` omitido até a etapa 09; `maxTurns` do diretor indefinido. `AGENT_SPEC.md` §16. Concretiza D-030, D-054, D-055.

## D-070 — 2026-12-09 — `g5n-director` implementado (validação parcial)
Primeiro agente definitivo (§16), 42 linhas, sem recursos não validados. Validação: estática e contratual (determinísticas) + 4 chamadas Haiku e 1 Sonnet (≈ US$ 0,059). Critérios dependentes dos demais consultores permanecem pendentes; **não** declarado totalmente validado. Concretiza D-050.

**Aprovação humana (2026-12-09):** D-066 a D-070 aprovadas preliminarmente, preservando as limitações registradas.

## D-071 — 2026-12-09 — Curadoria por propostas estruturadas
O research-specialist permanece sem Write: devolve `result.proposals[]` conforme `schemas/knowledge-proposal.schema.json` (classe D-010, escopo modelo/firmware, fontes tipadas, contradições, lacunas, `status: proposed`; regras de classe no esquema). `contract.validate_research` valida envelope e propostas. Registro em `knowledge/`: etapa 10. Nenhuma permissão ampliada. `AGENT_SPEC.md` §17. Resolve a incompatibilidade curadoria × ausência de Write.

## D-072 — 2026-12-09 — Validação externa × conformidade instruída
Separar nos relatórios o que script verifica (frontmatter, contrato, propostas, corretor `tests/behavioral/grade.py` contra fixture sintética, testado com saídas enlatadas) do que só é instruído ao modelo (p.ex. "sem web" num agente que tem Web; classe correta; campos obrigatórios), medindo o segundo pelos transcripts. Fixtures sintéticas rotuladas em `tests/fixtures/knowledge/` até a etapa 10. `AGENT_SPEC.md` §17.

## D-073 — 2026-12-09 — `g5n-specialist` e `g5n-research-specialist` implementados; roteamento
Dois agentes (35 e 36 linhas) com perfis READER e RESEARCHER e limites do §3. O diretor usa o modelo do frontmatter de cada consultor (specialist haiku; demais sonnet) salvo justificativa em `decision`, e encadeia o consultor indicado em `gap` antes de responder BLOCKED. Validação **parcial**: 8 chamadas Haiku e 3 Sonnet (≈ US$ 0,143; zero Opus); envelope do research-specialist não revalidado após as correções. Concretiza D-050.

**Aprovação humana (2026-12-09):** D-071 a D-073 aprovadas preliminarmente.

## D-074 — 2026-12-09 — Tone e Audio Engineer como PRODUCER provisório
Implementados `g5n-tone-engineer` e `g5n-audio-engineer` (35 linhas, sonnet, `maxTurns` 12) sem Write nem Bash: entregam propostas estruturadas em `result` (estruturas provisórias, fixtures sintéticas em `tests/fixtures/`), sem skills da etapa 09. Condições de ativação do PRODUCER documentadas em `AGENT_SPEC.md` §18 (scripts determinísticos, diretórios definitivos, `permissions` restritas testadas em subagentes, aprovação). Competências da v1 reaproveitadas como requisitos, sem importar material (D-059). Concretiza D-050, D-052.

## D-075 — 2026-12-09 — Validação determinística obrigatória na orquestração
Requisito da etapa 11: todo retorno de consultor passa por `contract.triage`/`validate_research` antes de consolidar; inválido ⇒ uma re-delegação com erros, depois FAILED/PARTIAL, nunca DONE. **Hoje não ocorre em produção**: o diretor verifica por instrução (declarado no corpo do agente). Evidência: o diretor (Sonnet) consolidou retorno do research-specialist rejeitado pelo validador externo. `AGENT_SPEC.md` §19. Concretiza D-030, D-072.

## D-076 — 2026-12-09 — Estado da validação do bloco 03
Envelope do research-specialist revalidado (1/1 após correção). Diretor validado em Sonnet com consultores reais (cadeia specialist + research). Tone e audio: **não** revalidados no envelope após as correções (Sonnet esgotado; proxies Haiku: 0 de 3 passaram, 1 de tone e 2 de audio; amostra pequena e fora do modelo-alvo). Nenhum agente declarado completamente validado; matriz em `AGENT_SPEC.md` §20. Gasto do bloco: 6 Sonnet + 4 Haiku, ≈ US$ 0,27; zero Opus.

**Aprovação humana (2026-12-12):** D-074 a D-076 aprovadas preliminarmente (bloco 03).

## D-077 — 2026-12-12 — Conformidade de JSON: envelope literal + validação externa
Falhas recorrentes de JSON (7 em 11 runs) tinham causa comum: formato descrito em prosa. Medida mínima: envelope literal e enums explícitos nos corpos dos agentes (testado em T0), validação externa por `contract`/corretores e, na etapa 11, uma re-delegação com erros (D-075). Sem repair automático. Evidência: tone e audio 2/2 cada em Sonnet (runs 51–54). JSON inválido nunca vale DONE. `AGENT_SPEC.md` §21.

## D-078 — 2026-12-12 — Encerramento da etapa 08 (condicionado à aprovação humana)
Cinco agentes implementados; critérios instanciáveis hoje com evidência; 72 testes automatizados (46 + 15 + 11); auditoria de permissões, dependências (só `jsonschema` e transitivas, `.venv` ignorado), privacidade e v1 (intocada) sem achados. Residuais **não bloqueantes**, transferidos: economia/cache/skill (09), registro de conhecimento (10), validação determinística na orquestração e ativação do PRODUCER (11), repetição N≥3 e delegação real do diretor a tone/audio. Validação permanece **parcial**: nada declarado completo. Vigora após aprovação e commit pelo humano.

**Aprovação humana (2026-12-12):** D-077 e D-078 aprovadas; etapa 08 encerrada (commit `5482f9c`).

## D-079 — 2026-12-12 — Catálogo de efeitos: formato, dados e classes
Formato `g5n_fx_catalog/1` da v1 mantido, mais bloco opcional `limites` (DSP e nº de módulos, por firmware, com fonte). Dados reais **fora** do repositório (D-061): só `--catalog`/`G5N_CATALOG`; fixtures sintéticas no repositório. Rótulo original da v1 **preservado** (`source_label`); toda saída traz `validation: "documental"` e `device_verified: false`: CONFIRMADO na v1 é confirmação pelo documento-fonte, **não** validação experimental nem prova física na G5n. `class` é mapeamento **provisório** só para consulta (CONFIRMADO → confirmado documental, EVIDENCIADO → provável, ausente → desconhecido, outro → hipótese). Revisão do modelo de evidências: etapa 10. `AGENT_SPEC.md` §22.

**Aprovação humana (2026-12-12):** D-079 (com o ajuste acima), D-080 e D-081 aprovadas.

## D-080 — 2026-12-12 — Skills da etapa 09: forma e permissões
Cada skill: `.claude/skills/<nome>/SKILL.md` ≤100 linhas, só `name`/`description` (**sem `allowed-tools`**: nenhuma permissão nova), responsabilidade, entrada, saída, erros, critérios, exemplo executável (testado) e nota de integração honesta. Lógica em scripts stdlib com JSON e exit codes (0 executou · 1 `check` com erros · 2 entrada inválida). Integração com os agentes **não declarada**: sem `Bash` nos agentes, depende da etapa 11 e do §18. Concretiza D-026.

## D-081 — 2026-12-12 — Regras do analisador de DSP e do inspetor de patch
Três estados de custo (conhecido, estimado com `basis`, desconhecido); total `determinado`/`estimado`/`indeterminado` (sem total quando há desconhecido; só limite inferior rotulado); estimativa não prova excesso nem vira dado do catálogo; limites e máximo de módulos **por firmware, sem extrapolação** (diverge da v1, que aplicava 9 módulos a qualquer firmware); veredito de patch documental (REPROVADO > INCOMPLETO > NAO_VERIFICAVEL > TEORICAMENTE_COMPATIVEL_DOCUMENTAL), sem afirmar fidelidade nem funcionamento físico; custo declarado sem fonte e declarações "testado/garantido" não são aceitos. Concretiza D-010 e a regra "custo desconhecido ≠ 0".

## D-082 — 2026-12-12 — NumPy como dependência (aprovada pelo humano; versão fixada)
Autorizada pelo humano para a etapa 09, bloco 02. `numpy==2.5.5` em `requirements.txt` (sem dependências transitivas), instalado só no `.venv`. **Necessidade:** FFT (`numpy.fft`), estatísticas vetorizadas e correlação cruzada em `scripts/g5n_audio.py`; a stdlib não tem FFT e laços em Python seriam inviáveis para áudio. Nenhuma outra biblioteca adicionada. Os demais scripts continuam stdlib; sem NumPy a ferramenta sai com exit 3 e mensagem clara. Estende D-033/D-068.

## D-083 — 2026-12-12 — Analisador de áudio e classificação de comparações A/B (proposta; aguarda aprovação)
`scripts/g5n_audio.py`: WAV PCM inteiro 8/16/24/32 e float 32/64 (formato fora disso é recusado, nunca interpretado); níveis em dBFS explícitos; pico de amostra (não true peak); saturação como indício; espectro Welch/Hann com distribuição relativa de energia; SHA-256. **Não calcula LUFS, THD nem true peak** até haver os requisitos técnicos. Comparação: TECNICAMENTE_VALIDA / LIMITADA / NAO_VERIFICAVEL conforme `checks` objetivos e condições informadas pelo humano (`same_input_signal`, `variable_under_test`, repetições ≥ 3, ganho ≤ 1 dB, deslocamento ≤ 1 ms, duração ≤ 1%); `conclusion_allowed` sempre falso; sem juízo de "melhor" (D-009). Limiares são parâmetros de engenharia desta etapa, a revisar com dados reais. `AGENT_SPEC.md` §23.

## D-084 — 2026-12-12 — Verificação de integridade de fontes (proposta; aguarda aprovação)
`scripts/g5n_integrity.py` (stdlib) confere um registro mínimo (`schemas/source-registry.schema.json`): hashes, IDs, referências, regras de classe, proveniência, licença/distribuição (pendente ⇒ não publicar, D-062) e caminhos seguros. Prepara a etapa 10 sem antecipá-la: o registro não é a base de conhecimento e nada é validado quanto ao conteúdo científico. Skills `g5n-audio-analyzer` e `g5n-source-integrity` seguem D-080 (sem `allowed-tools`; integração com agentes não declarada).
