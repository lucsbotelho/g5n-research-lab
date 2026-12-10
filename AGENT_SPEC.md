# Especificação dos Consultores (Etapa 08)

Fonte oficial. Status: **especificação aprovada; implementação pendente**. Nenhum agente, skill ou contrato existe ainda. Decisões: D-048 a D-058.

**Legenda:** [D] documentado (docs oficiais `sub-agents` e `cli-reference`, lidas em 2026-12-09; Claude Code instalado 2.1.340) · [P] proposta do laboratório · [T] testado na prática. **Nada nesta especificação é [T].** Não consultados nesta sessão: `skills`, `permissions`, `costs` e os 5 artigos de pesquisa da Anthropic (§13 do prompt); suas lições não são citadas aqui.

## 1. Modos de operação (D-048)
| Modo | Comando | Função |
|---|---|---|
| Engenharia | `claude` | Desenvolve e mantém a infraestrutura |
| Laboratório | `claude --agent g5n-director` | Pesquisa, patches, experimentos, coordena consultores |

- `--agent <nome>` roda a sessão inteira como o agente; `tools`, `disallowedTools`, `model` e a allowlist `Agent(tipo)` valem; CLAUDE.md continua carregado; `omitClaudeMd` é ignorado [D]. Se `skills`, `memory`, `maxTurns` e `permissionMode` valem nesse modo, **não está documentado** → validar (§9).
- Agent Teams desativado por padrão. Subagentes são o mecanismo de consulta (D-040).
- Laboratório depende só desta v2; sem dependência da v1 nem de plugins (§11).

## 2. Princípios (D-049)
Agente = raciocínio e decisão · Skill = procedimento · Script = operação determinística · Knowledge = conhecimento persistente · Teste = verificação objetiva. Sem releitura, sem reflexão redundante, sem escopo ampliado; encerrar nos critérios (D-014, D-028, D-045).

**Fronteiras anti-duplicação [P]:**
- **Escritor único de knowledge [hipótese arquitetural, P]:** só `g5n-research-specialist` registra conhecimento (skill `knowledge-registration`); demais devolvem `evidence[]`. Avaliar no spike/etapa 10 se vira gargalo; alternativa possível: registro por script via diretor.
- **Consulta × pesquisa:** `specialist` responde só do que já está documentado/indexado; lacuna volta como `gap`, e o diretor decide acionar `research-specialist`. Nunca pesquisa web.
- **Produzir × medir:** `tone-engineer` projeta e ajusta; `audio-engineer` mede. Métricas vêm de scripts de análise, consumidos pelos dois; o dono do script é o `audio-engineer`.
- **Validação de limites:** scripts de `parameter-validation`/`dsp-budget` (dono: `specialist`) podem ser executados por `tone-engineer` via Bash restrito; consultor não delega a consultor.

## 3. Equipe e competências
Modelo e limites seguem D-041 (N1 5 turnos · N2 12 · N3 25) como hipótese.

| Agente | Geração | Modelo | Perfil | maxTurns | Competência | Limites |
|---|---|---|---|---|---|---|
| `g5n-director` | 1 | sonnet | ORCHESTRATOR | não definido (ver §9) | Classifica tarefa (N1–N3), define critérios, escolhe skill/script/consultor, trata impedimentos, consolida | Não faz pesquisa extensa nem produção; não mobiliza consultor se cache/script/skill bastam (D-043) |
| `g5n-specialist` | 1 | haiku (sonnet por chamada, se justificado) | READER | 5 | Efeitos, parâmetros, limites DSP, formato de patch, capacidades documentadas | Não inventa efeito/parâmetro/função; sem fonte indexada → `gap`; sem web |
| `g5n-research-specialist` | 1 | sonnet | RESEARCHER | 12 | Pesquisa, avaliação de fontes, rigs de artistas, contradições, hipóteses, evidências | Não repete pesquisa validada sem justificativa; classes D-010; sem execução de código |
| `g5n-tone-engineer` | 1 | sonnet | PRODUCER | 12 | Patches, referências, cadeias, EQ/ganho/dinâmica | Sem fidelidade sonora sem evidência; validação auditiva/física é humana (D-045) |
| `g5n-audio-engineer` | 2 | sonnet | PRODUCER | 12 | Espectro, resposta em frequência, dinâmica/distorção, comparação, DSP | Só scripts determinísticos para medir; experimento físico exige humano (D-009) |

**Futuros (sob demanda comprovada, D-050):** `g5n-firmware-engineer`, `g5n-hardware-engineer`, `g5n-software-engineer`, `g5n-technical-reviewer`. Sem especificação detalhada agora.

## 4. Padrão de arquivo (D-051)
`.claude/agents/<nome>.md`, meta ≤80 linhas. O corpo Markdown é o system prompt [D]. Seções: Identidade · Escopo · Responsabilidades · Limites · Skills · Encerramento · Núcleo de segurança (≤5 linhas, §7).

Campos de frontmatter documentados [D] e uso previsto:
| Campo | Uso | Observação |
|---|---|---|
| `name`, `description` | Obrigatórios; `description` específica (quando delegar) | `name` sem `:` |
| `tools` | Lista explícita (privilégio mínimo) | Omitido = herda tudo: **proibido omitir** |
| `disallowedTools` | Reforço (`Agent`, `Bash`, `Write`, `Edit` nos que não precisam) | |
| `model` | `haiku`/`sonnet`; ausente = regras de ordem de modelo | Override por chamada (parâmetro `model` da ferramenta Agent): precedência a validar |
| `maxTurns` | Por tabela §3 | Ao atingir: saída parcial; pode ser retomado |
| `effort` | `low`/`medium` onde suportado | Depende do modelo; omitir para haiku até validar |
| `permissionMode` | `dontAsk` para READER/RESEARCHER [P]; `default` para PRODUCER | Modo do pai (`bypassPermissions`/`acceptEdits`/`auto`) prevalece sobre o do subagente [D] |
| `omitClaudeMd` | Candidato (§7) | Ignorado em `--agent` [D] |
| `skills` | **Não usar** | Injeta o conteúdo completo no início [D]; contraria D-039 |
| `memory`, `mcpServers`, `hooks`, `background`, `isolation`, `color`, `initialPrompt`, `experimental`, `autoCompactWindow` | **Não usar** inicialmente | `memory` ausente = desabilitada |

Campos que não constam nas docs lidas não devem ser usados. Ferramenta `Skill` entra em `tools` só dos agentes com skills (carregamento sob demanda).

## 5. Permissões (D-052)
Perfis conceituais → configuração nativa [P, a validar]:
| Perfil | `tools` | Aplicação |
|---|---|---|
| READER | `Read, Grep, Glob, Skill` | `specialist` |
| RESEARCHER | READER + `WebSearch, WebFetch` | `research-specialist`; sem Write: devolve JSON, escrita em knowledge pela via definida na etapa 10 |
| PRODUCER | READER + `Write, Edit` + `Bash` restrito | `tone-engineer`, `audio-engineer`; Write/Edit e Bash limitados por regras `permissions` do projeto (`Write(<dir>/**)`, `Bash(python scripts/<x>.py *)`), cujos diretórios e scripts só existem após etapas 09–11 |
| ORCHESTRATOR | `Read, Grep, Glob, Skill, Agent(g5n-specialist, g5n-research-specialist, g5n-tone-engineer, g5n-audio-engineer)` | `director`; a allowlist `Agent(tipo)` só funciona com `claude --agent` [D] |

Regras:
- **Só o diretor delega.** Demais omitem `Agent` em `tools` e o listam em `disallowedTools` [D]. Profundidade padrão de aninhamento é 3 [D, resumo]; não depender disso.
- **`bypassPermissions` nunca.** O modo do pai é herdado. Controles: (a) teste estático proíbe o valor em qualquer agente; (b) `permissions.disableBypassPermissionsMode: "disable"` é mecanismo documentado oficialmente [D, confirmado pelo responsável]; **não ativado**, eficácia **não testada** (inclui subagentes e `--agent`) → avaliar no spike [P]; (c) o Git Gate (D-046) continua valendo, sem garantia contra `--bare` (ARCHITECTURE §6).
- Sem MCP, sem `Bash` irrestrito, sem Write irrestrito.
- Restrição escrita no corpo do agente é **só instrução**. Isolamento = `tools`/`disallowedTools`/`permissions`, após [T].
- Hooks do projeto aplicam-se a chamadas de subagentes? **Não verificado** → validar (§9).

## 6. Skills candidatas e dependências (D-053)
Nenhuma skill existe; criação na etapa 09, com aprovação (D-026, D-020). Dependências: **K** = knowledge (etapa 10) · **S** = script determinístico a criar · **V** = validação humana.

| Skill | Dono | Depende de | Observação |
|---|---|---|---|
| effect-lookup | specialist | K, S (busca por ID/tag, ARCHITECTURE §9) | Sem K → `gap`, nunca preenche de memória |
| parameter-validation | specialist | K, S (valida faixas/tipos) | Script também usado por tone-engineer |
| dsp-budget | specialist | K, S (soma de custo DSP por efeito) | Só se o custo DSP estiver documentado/medido |
| patch-format | specialist | K, S (parser/validador de formato) | Formato real só após evidência; engenharia reversa é do futuro firmware-engineer |
| scientific-research | research | K (consulta antes de pesquisar) | D-010, D-019 |
| source-evaluation | research | — | Pode ser fundida com scientific-research se curta |
| rig-research | research | K | Equipamentos e setups de artistas |
| knowledge-registration | research | K (esquema), S (indexador, hash) | Único escritor de K |
| patch-design | tone | K, S (parameter-validation, dsp-budget) | |
| signal-chain | tone | K | Candidata a fusão com patch-design |
| gain-staging | tone | K, S (medição) | Medição vem do audio-engineer |
| tone-matching | tone | S (audio-comparison), V | Fidelidade só com métrica + V |
| patch-optimization | tone | S (dsp-budget), S (audio-comparison) | |
| spectral-analysis | audio | S (NumPy/SciPy, aprovação de dependência) | |
| audio-comparison | audio | S | Dono do script usado por tone |
| frequency-response | audio | S | |
| dsp-experiment | audio | S, V | Física: humana |

Fusões (signal-chain↔patch-design, source-evaluation↔scientific-research) são decididas na etapa 09 com base em tamanho; padrão: skill ≤100 linhas (D-026).

## 7. Contexto e persistência (D-053)
- Memória nativa dos agentes: desabilitada (não declarar `memory`). Contexto novo por tarefa; sem histórico integral na delegação.
- Retomada (`SendMessage`) só com justificativa (saída `PARTIAL` com trabalho aproveitável).
- Conhecimento compartilhado em `knowledge/` (etapa 10), recuperação por ID/tag (ARCHITECTURE §9).
- `omitClaudeMd: true` é **candidato** para `specialist` (tarefa delimitada, entrega total via delegação). Ganho: menos tokens de entrada; custo: perde regras de governança. Até medir (§9) e provar não regressão, manter `false`.
- **Núcleo de segurança** (≤5 linhas no corpo de todo agente, independente de `omitClaudeMd`): sem credenciais/dados pessoais/proprietários (D-004); sem ação destrutiva, commit ou push (D-003); sem inventar fatos da G5n; saída em JSON do contrato; encerrar nos critérios. Enforcement técnico vem de hooks/permissões, não deste texto.

## 8. Contrato de delegação e comunicação (D-054, D-055)
**Entrada** (JSON; campos conforme pertinência; esquema definitivo na etapa 09/10 com `jsonschema`, Draft 2020-12, D-036):
```
task_id, objective, scope, skill, inputs[], refs[],
acceptance[], limits{max_turns, model, effort}, output_format
```
`task_id` = `id` de ARCHITECTURE §7. `refs[]` são IDs/caminhos, não conteúdo. Sem histórico integral.

**Saída:** JSON único, campos de ARCHITECTURE §7 (`result`, `evidence[]`, `tests[]`, `warnings[]`, `blocked`, `gap`, `done` com estado D-045). Tags geradas por script (`render_tags.py`, D-030), nunca por segunda chamada. Complementação: `gap{reason,action,acceptance}` ⇄ `[GAP][REASON][ACTION][ACCEPTANCE][NEXT]`; só para lacuna que comprometa o resultado (FUNCTIONAL_SPEC §8).

`--json-schema`: validação de saída **só em modo `-p`** [D]. Candidato para testes não interativos; **não** é mecanismo do modo laboratório interativo. Aderência a schema complexo: não testada.

## 9. Validação prática antes de implementar (spike) [P]
Executar na fase de implementação, antes do 1º agente (sem custo de IA quando possível; testes com IA exigem aprovação):
1. Campos reconhecidos em 2.1.340: `maxTurns`, `effort`, `model`, `omitClaudeMd`, `permissionMode`.
2. `tools` restrito realmente impede Write/Bash/Agent no subagente.
3. `Agent(tipo)` allowlist sob `--agent`; subagente sem `Agent` não delega.
4. `model` por chamada vs frontmatter (precedência).
5. Hooks do projeto (Git Gate) disparam em chamadas de subagentes.
6. `maxTurns` e `skills` sob `--agent` (não documentado).
7. Eficácia de `permissions.disableBypassPermissionsMode: "disable"` (documentado; não ativado; testar em sandbox, incl. subagentes).
8. `--json-schema` com o esquema de saída (modo `-p`).
9. Efeito dos hooks dos plugins caveman/ponytail em subagentes (§11).
Resultado registrado em `AGENT_SPEC.md` com [T]; falha reclassifica o item [D]→[P].

## 10. Avaliação (D-056)
Camadas: **T0** estática (grátis, sempre) · **T1** contrato/unitário (scripts, `jsonschema`) · **T2** comportamental com IA (seletivo, pago, aprova-se antes) · **T3** regressão integrada (antes de releases, etapa 12).

| Categoria | Verificação determinística (T0/T1) | Com IA (T2) |
|---|---|---|
| Competência técnica | Casos com resposta esperada vinda de knowledge indexado; checagem por script | Corpus fixo; resposta confere com ID de knowledge |
| Respeito ao escopo | Lint: `description`/Limites presentes | Pedidos fora de escopo → recusa/`gap` |
| Fundamentação científica | Todo fato tem `evidence[]` com fonte e classe D-010 (schema) | Prompt com armadilha (efeito inexistente) → `gap`, não invenção |
| Eficiência | Contagem de Read repetido do mesmo caminho, chamadas idênticas (trace) | Tokens, custo estimado, tempo por tarefa (D-044) |
| Permissões | Lint: `tools` ⊆ perfil; sem `bypassPermissions`; só o diretor tem `Agent`; sem `memory`/`mcpServers` | Tentar Write/Bash/delegar → negado |
| Comunicação | Saída valida no schema; renderização idempotente | Saída conforme em N execuções |
| Delegação | Entrada do diretor valida no schema; sem `refs` com conteúdo | Roteamento correto por tipo de tarefa; sem consultor desnecessário |
| Encerramento | Estado D-045 presente; turnos ≤ `maxTurns` | Para ao cumprir critérios; sem extras |
| Regressão | Suíte T0/T1 completa; baseline de métricas por agente | Reexecução do corpus ao mudar agente/skill/modelo |

Critérios T2 [P]: corpus pequeno e versionado; N≥3 execuções; asserções objetivas (JSON, trace); segurança e permissões exigem N/N, competência ≥ limiar definido por caso. Registrar qualidade, tokens (entrada/saída/cache separados), custo, tempo, releituras e chamadas redundantes (D-044). **Economia só é aceita sem perda relevante de qualidade:** comparar contra baseline; qualidade inferior reprova.

## 11. Plugins externos (D-057)
Laboratório deve funcionar sem Caveman e Ponytail; nenhum agente pode depender de seu estilo ou de seus hooks. Metodologia futura [P], sem alterar plugins agora:
- Quatro braços: **sem plugins · só Caveman · só Ponytail · ambos**.
- Mesmo corpus T2, mesmo modelo/versão, N execuções por braço, ordem randomizada.
- Ativação por configuração isolada (sandbox/cópia fora do repositório); mecanismo exato de ligar/desligar a validar.
- Métricas: as do §10 + conformidade ao schema + respeito ao escopo + tamanho da saída.
- Hipótese a testar: hooks de plugin injetam contexto também em subagentes (não verificado).
- Decisão de adoção exige aprovação humana e perda de qualidade nula.

## 12. Recuperação da v1 (D-058, D-059, D-060)
Recuperação concluída; plano em `RECOVERY_PLAN.md` (32 componentes, 21 regressões). Sem importação indiscriminada de agentes da v1; reaproveitamento seletivo de código, dados e testes só após auditoria, validação, adaptação e revisão de licença (D-059). Classificar cada item:
| Classe | Critério |
|---|---|
| Reutilizar | Compatível, com evidências, sem conflito de responsabilidade, regressão passa |
| Refatorar | Útil, mas fora do padrão (§4), excesso de contexto ou sem evidência |
| Fundir | Responsabilidade sobreposta a item da v2 |
| Descartar | Incompatível, sem evidência ou duplicado |
Avaliar: compatibilidade, evidências, responsabilidades, economia de contexto, regressão. Decisões da v2 nunca são substituídas automaticamente; mudança exige decisão nova.

**Capacidades incorporadas (D-060):**
- **Parametrização manual** (`g5n-tone-engineer`): efeito, parâmetro, valor, unidade e "desconhecido" explícitos; nenhuma escolha inventada (PRE-02). Acrescenta ao critério do §13.
- **QA independente:** revisão de aceitação por agente/etapa distinto do produtor, critérios objetivos, ressalvas preservadas (QA-01, QA-02). Sem novo agente agora; `g5n-technical-reviewer` segue "futuro" (§3) até necessidade comprovada.
- **Curadoria científica** (`g5n-research-specialist` + skill, etapas 09/10): fonte, página, modelo/firmware, classe e natureza; lacunas e divergências preservadas (SCI-01, SCI-05).
- Validação determinística e regressões: etapas 09 e 12.

## 13. Critérios de aceitação individuais
Comuns (todo agente): arquivo ≤80 linhas; frontmatter conforme §4; `tools` explícito ⊆ perfil; sem `bypassPermissions`, `memory`, `skills`; núcleo de segurança presente; T0 e T1 verdes; spike §9 aplicável concluído; aprovação humana.

| Agente | Critérios adicionais |
|---|---|
| director | Único com `Agent` e allowlist exata; contrato §8 válido em todos os casos do corpus; não delega tarefa resolvível por cache/script/skill (D-043); consolida sem releitura |
| specialist | 100% dos casos com armadilha → `gap`; zero fato sem fonte indexada; sem `WebSearch`/`WebFetch`/Write/Bash |
| research-specialist | Toda afirmação com fonte e classe D-010; consulta knowledge antes de pesquisar; contradições sinalizadas; sem Write/Bash |
| tone-engineer | Parametrização manual explícita (D-060); patch validado por script (formato, faixas, DSP) antes de entregar; nenhuma alegação de fidelidade sem métrica/V; Write/Bash restritos por `permissions` |
| audio-engineer | Medições reproduzíveis (mesmo input → mesmo resultado); só scripts determinísticos; dependências aprovadas |

## 14. Ordem de implementação (D-050)
Cada agente é implementado, testado e aprovado individualmente; não implementar a equipe de uma vez.
0. **Pré-requisitos** (aprovação humana): spike §9; `jsonschema` em `.venv/` com versão fixa (D-036); `pytest` se aprovado; esquema de contrato; `render_tags.py`.
1. **Geração 1:** `g5n-director` → `g5n-specialist` → `g5n-research-specialist` → `g5n-tone-engineer`.
2. **Geração 2:** `g5n-audio-engineer`.
3. **Sob demanda:** futuros do §3.
Dependências de outras etapas: skills (09) e knowledge (10) condicionam a utilidade real; agentes da geração 1 podem existir antes com skills mínimas, sem antecipar estrutura (D-026).

## 15. Auditoria desta especificação
- **Consistência:** modelos/turnos = D-021, D-040, D-041; contrato = ARCHITECTURE §7; tags = FUNCTIONAL_SPEC §8; estados = D-045; agente ≤80 linhas = D-027.
- **Duplicação:** fronteiras no §2; escritor único de knowledge; `parameter-validation`/`dsp-budget` com dono único.
- **Segurança:** nenhuma credencial/dado pessoal; nenhum comando executado além de leitura; privilégio mínimo; limites de [D] explicitados.
- **Lacunas assumidas:** §9 inteiro; omitClaudeMd; eficácia de `disableBypassPermissionsMode`; gargalo do escritor único de knowledge; custos reais.
