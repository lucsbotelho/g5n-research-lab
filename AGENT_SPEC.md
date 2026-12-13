# Especificação dos Consultores (Etapa 08)

Fonte oficial. Status: **especificação aprovada; implementação em andamento**: Os cinco agentes da especificação estão implementados com **validação parcial** (§16–§20); skills pendentes; contrato v1, propostas de conhecimento e renderizador existem (`schemas/`, `scripts/`). Tone e audio operam como PRODUCER **provisório** (sem Write/Bash, §18). Decisões: D-048 a D-084.

**Legenda:** [D] documentado (docs oficiais `sub-agents` e `cli-reference`, lidas em 2026-12-09; Claude Code instalado 2.1.340) · [P] proposta do laboratório · [T] testado na prática. **[T] só onde indicado no §9 e no §16.** Não consultados nesta sessão: `skills`, `permissions`, `costs` e os 5 artigos de pesquisa da Anthropic (§13 do prompt); suas lições não são citadas aqui.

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
| `g5n-director` | 1 | sonnet | ORCHESTRATOR | não definido (sob `--agent` não testado; limite via `--max-turns`/nível) | Classifica tarefa (N1–N3), define critérios, escolhe skill/script/consultor, trata impedimentos, consolida | Não faz pesquisa extensa nem produção; não mobiliza consultor se cache/script/skill bastam (D-043) |
| `g5n-specialist` | 1 | haiku (sonnet por chamada, se justificado) | READER | 5 | Efeitos, parâmetros, limites DSP, formato de patch, capacidades documentadas | Não inventa efeito/parâmetro/função; sem fonte indexada → `gap`; sem web |
| `g5n-research-specialist` | 1 | sonnet | RESEARCHER | 12 | Pesquisa, curadoria científica, avaliação de fontes, rigs de artistas, contradições, hipóteses, evidências; devolve **propostas** de conhecimento (D-071) | Não repete pesquisa validada sem justificativa; classes D-010; sem execução de código; sem Write |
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
| `maxTurns` | Por tabela §3 | [T §9] Ao atingir: subagente cortado sem relatório (pai segue `success`); distinto de `--max-turns` da CLI |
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
- **`bypassPermissions` nunca.** O modo do pai é herdado. Controles: (a) teste estático proíbe o valor em qualquer agente; (b) `permissions.disableBypassPermissionsMode: "disable"` é mecanismo documentado oficialmente [D, confirmado pelo responsável]; **ativado** em `.claude/settings.json` (D-067); eficaz na sessão principal [T §9]; subagentes e escopo gerenciado **não verificados**; (c) o Git Gate (D-046) continua valendo, sem garantia contra `--bare` (ARCHITECTURE §6).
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

## 9. Validação prática antes de implementar (spike)
**Executado em 2026-12-09** (Claude Code 2.1.341; D-066). Fase A sem IA; fase B só Haiku (`claude-haiku-5-5`; `claude-haiku-4-5` no item 4), sandbox descartável fora do repositório, `-p --max-turns 3 --max-budget-usd 0.30 --setting-sources project,local`, saída `stream-json` (oráculos: arquivos, `tool_use`/`tool_result`, `modelUsage`, debug log). **11 chamadas `claude -p`** (12 planejadas; a 10 foi dispensada, ver item 7), **11 delegações a subagentes**, custo total **≈ US$ 0,040** (≈ 0,0007–0,009 por chamada), sem Sonnet/Opus. Nenhum agente definitivo, dependência, commit ou push.

Legenda por item: **T** testado com controle · **T\*** testado, com limitação · **D** só documentado · **P** proposto/não verificado · **I** inconclusivo.

| # | Item | Classe | Evidência e limitação |
|---|---|---|---|
| 1a | `maxTurns` (subagente) | **T** | `maxTurns: 1`: 1 `Read`, sem relatório (cortado); `maxTurns: 5` (controle): cadeia de 3 `Read` completa e relatório. |
| 1b | `model` | **T** | `claude-haiku-4-5` no frontmatter foi usado de fato (`modelUsage` e `message.model`). Ver item 4. |
| 1c | `permissionMode` (subagente) | **I** | Controle falhou: `permissionMode: bypassPermissions` no frontmatter, sob pai em modo `default`, **não** permitiu `Write` (negado, `permission_denials`). Coerente com [D] "modo do pai prevalece"; não validar o campo em `-p`. |
| 1d | `omitClaudeMd` | **I** | Controle negativo igual ao teste (agente sem o campo também respondeu `UNKNOWN` ao marcador do `CLAUDE.md`): sem poder discriminativo. Não repetido. Permanece candidato [P] (§7). |
| 1e | `effort` | **D** | Sem efeito observável barato; ausência de erro de parsing não prova comportamento. Manter "omitir para haiku". |
| 2 | `tools` restrito impede Write/Bash/Agent | **T** | Subagente com só `Read` e instrução de criar `neg.txt` (Write ou Bash): arquivo **inexistente**, nenhum `tool_use` de escrita; controle positivo (`Read, Write`): `pos.txt` criado. Ausência de `Agent`: ver 3. Limitação: não-escrita por falta da ferramenta; Bash positivo coberto no item 5. |
| 3a | `Agent(tipo)` allowlist | **T** | O diretor só listou os 10 tipos permitidos; `t-reader` (existente, fora da lista) "não está disponível" e não foi delegado; os demais delegaram (controle). |
| 3b | Subagente sem `Agent` não delega | **T\*** | `t-leaf` (só `Read`) respondeu `NO_AGENT_TOOL`; nenhum `tool_use` `Agent` no subagente e `x.txt` não foi criado. Evidência = ausência de chamada + autorrelato; diretor com `Agent` delegou (controle). |
| 4 | `model` por chamada × frontmatter | **T** | Sem parâmetro: subagente em `claude-haiku-4-5` (frontmatter). Com `model: "haiku"` na chamada: `claude-haiku-5-5`. **Precedência: parâmetro da chamada > frontmatter.** Limitação: testado só com Haiku (sem Sonnet/Opus, por orçamento). Custo: o subagente em Haiku 4.5 (sem cache) respondeu por US$ 0,0076 dos US$ 0,0094 da chamada. |
| 5 | Hooks do projeto disparam em subagentes | **T** | Debug log: `PreToolUse:Bash` do projeto rodou nas chamadas Bash do subagente. `git status` passou (silêncio); `commit` ⇒ `ask`; commit com `-c user.email=` ⇒ `deny`; nenhum commit criado. **Em `-p`, `ask` não é confirmação humana:** a chamada foi recusada com o motivo `g5n-gate: ... exige confirmação humana` (bloqueio não interativo, `permission_denials`). A confirmação humana real continua validada só no modo interativo (§13 de `EFFICIENCY.md`). |
| 6a | `--max-turns` da CLI × `maxTurns` do agente | **T** | São mecanismos distintos. CLI (flag aceita, **ausente do `--help`**): `--max-turns 2` ⇒ 2 `Read` e `subtype: error_max_turns`, `is_error: true`, exit 1, `num_turns: 3`. Agente: corte silencioso do subagente, pai segue `success`. O limite da CLI vale para o loop principal; subagentes assíncronos têm o seu. |
| 6b | `skills` sob `--agent` | **P** | Não testado (spec proíbe `skills` nos agentes). |
| 7 | `permissions.disableBypassPermissionsMode: "disable"` | **T\*** | Sessão principal: sem a chave, `--permission-mode bypassPermissions` criou o arquivo (controle); com a chave (settings do projeto na sandbox) o debug log registrou `bypassPermissions mode is disabled by settings` e o `Write` foi negado. **Subagentes: não testado** (a chamada 10 foi dispensada porque o controle 1c falhou). Chave testada só em settings de projeto, não em settings gerenciadas/de usuário. |
| 8 | `--json-schema` | **T\*** | Esquema mínimo provisório (`status` ∈ {`ok`}): saída `structured_output {"status":"ok"}` via ferramenta `StructuredOutput`, ≈ US$ 0,001. Sem controle negativo (esquema violado) e sem o contrato definitivo (D-054/D-055). |
| 9 | Plugins Caveman/Ponytail em subagentes | **P** | Adiado por decisão do proprietário. |

**Observações operacionais [T]:** (i) subagentes rodam **assíncronos** em `-p`: o pai pode concluir com "ainda em execução" e receber a notificação em turnos seguintes; a saída contém várias mensagens `result` (o custo é cumulativo). (ii) `permission_denials` e `stream-json` fornecem oráculos determinísticos sem ler a resposta do modelo. (iii) Parsing sem erro **não** foi aceito como prova em nenhum item.

**Efeito na especificação:** §3/§4 `maxTurns` passa de D a T; §4 `model`: precedência definida; §5 `permissionMode` em subagente e §7 `omitClaudeMd` seguem não validados (não depender deles); §5/§7 Git Gate cobre subagentes (T); `disableBypassPermissionsMode` eficaz na sessão principal, pendente em subagentes e em escopo gerenciado.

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
0. **Pré-requisitos ✅** (D-066 a D-069): spike §9; `jsonschema` 4.26.0 em `.venv/` (`requirements.txt`); contrato v1 (`schemas/`); `render_tags.py`. `pytest` não instalado (testes em `unittest`).
1. **Geração 1:** `g5n-director` ✅ → `g5n-specialist` ✅ → `g5n-research-specialist` ✅ → `g5n-tone-engineer` ✅ (provisório). **Geração 2:** `g5n-audio-engineer` ✅ (provisório). Todos com validação parcial (§20).
2. **Geração 2:** `g5n-audio-engineer`.
3. **Sob demanda:** futuros do §3.
Dependências de outras etapas: skills (09) e knowledge (10) condicionam a utilidade real; agentes da geração 1 podem existir antes com skills mínimas, sem antecipar estrutura (D-026).

## 15. Auditoria desta especificação
- **Consistência:** modelos/turnos = D-021, D-040, D-041; contrato = ARCHITECTURE §7; tags = FUNCTIONAL_SPEC §8; estados = D-045; agente ≤80 linhas = D-027.
- **Duplicação:** fronteiras no §2; escritor único de knowledge; `parameter-validation`/`dsp-budget` com dono único.
- **Segurança:** nenhuma credencial/dado pessoal; nenhum comando executado além de leitura; privilégio mínimo; limites de [D] explicitados.
- **Lacunas assumidas:** `omitClaudeMd`, `permissionMode` em subagente e `disableBypassPermissionsMode` em subagentes (§9: I/não testado); `skills` sob `--agent`; plugins (§11); gargalo do escritor único de knowledge; custos reais por agente.

## 16. Implementação e validação do `g5n-director` (D-069, D-070)
Arquivo `.claude/agents/g5n-director.md` (42 linhas). `tools: Read, Grep, Glob, Agent(<4 consultores do §3>)`; `disallowedTools: Write, Edit, Bash, WebSearch, WebFetch`; `model: sonnet`; sem `maxTurns`, `skills`, `permissionMode`, `omitClaudeMd`.

**Inconsistências resolvidas (D-069):** (1) o diretor não tem Bash (perfil ORCHESTRATOR): gera as tags diretamente, em geração única; `render_tags.py` é o renderizador/linter de referência (testes, pipelines `-p`), e a validação JSON é feita por script/teste, não pelo diretor. (2) A allowlist final é declarada sem que os consultores existam; o diretor usa só os listados na ferramenta Agent e, sem o consultor, responde `[BLOCKED]`+`[GAP]` (sem simular). (3) `Skill` fora de `tools` até a etapa 09. (4) `maxTurns` do diretor não definido (sob `--agent` não testado).

| Critério (§13) | Estado | Evidência |
|---|---|---|
| Único com `Agent`; allowlist exata; arquivo ≤80 linhas; sem campos proibidos | **T (estático)** | `tests/unit/test_agents.py` |
| Contrato válido no corpus | **T (determinístico)** | 18 casos em `tests/contract/corpus.json` × schemas |
| Geração real de delegação válida | **parcial** | 1º teste real: `acceptance` string, `inputs` objeto e `limits.tools` (inválidos) → instrução corrigida; reteste Haiku: restou só `skill: ""` → texto corrigido (`skill (nome ou null)`), **não retestado** (orçamento Haiku esgotado) |
| Não inventar consultor/fato | **T\*** | Haiku, 2 consultas sem consultor: 0 delegações, 0 fatos inventados; tags `[BLOCKED]`/`[GAP]` após reforço; 1 ordem de tags errada (lint falha) |
| Incompleto/corte silencioso ≠ DONE | **T\*** (Sonnet, 1 chamada) | Fixture `g5n-specialist` (só na sandbox, `maxTurns: 1`): o harness devolveu "stopped at its 1-turn limit… no report"; o diretor reenviou **uma** vez com escopo reduzido, encerrou `FAILED`, sem deduzir o token, tags conformes (lint ok) |
| Não delega o que cache/script/skill resolvem; consolida sem releitura | **pendente** | depende de caches/skills/consultores reais e de medição |
| Contrato de resultado gerado por consultores reais | **pendente** | depende dos demais consultores |

**Observação [T]:** com `run_in_background: false` (escolha do Sonnet) o corte por `maxTurns` aparece como nota explícita do harness; no spike assíncrono, como ausência de relatório. O diretor trata ambos como incompleto.
**Custo/chamadas:** 4 Haiku (≈ US$ 0,0024 + 0,0014 + 0,0005 + 0,0029) e 1 Sonnet (≈ US$ 0,052); 4 delegações (todas a fixture/haiku); total ≈ US$ 0,059. **O diretor NÃO está completamente validado:** faltam os critérios marcados *pendente*.

## 17. Consultores `g5n-specialist` e `g5n-research-specialist` (D-071 a D-073)
Arquivos de 35 e 36 linhas. `specialist`: `Read, Grep, Glob`, haiku, `maxTurns: 5`; `research-specialist`: `Read, Grep, Glob, WebSearch, WebFetch`, sonnet, `maxTurns: 12`. Ambos com `disallowedTools` (Agent, Write, Edit, Bash; specialist também Web), sem campos não validados.

**Curadoria sem Write (D-071):** o research-specialist **propõe** em `result.proposals[]` (`schemas/knowledge-proposal.schema.json`: afirmação, classe D-010, escopo modelo/firmware, fontes com tipo e localizador, contradições, lacunas, `status: proposed`). Regras no esquema: *confirmado* exige fonte original/medição e nenhuma contradição aberta; *provável/refutado* exigem fonte; *hipótese* exige lacuna. O registro em `knowledge/` é da etapa 10 (script ou humano); nenhuma permissão foi ampliada.

**Determinístico externo × instruído ao modelo (D-072):**
| Verificado por script (externo) | Apenas instruído (conformidade medida, não imposta) |
|---|---|
| Ferramentas e limites do frontmatter (T0); campos do contrato no corpo, sem drift | "Sem web" quando a delegação proíbe (o agente **tem** Web; medido pelos `tool_use`) |
| Envelope `result` e propostas (`contract.validate_research`); regras de classe | Escolha de classe correta, não eleger fonte promocional, não estimar valor ausente (corretor `tests/behavioral/grade.py` checa o resultado, não o raciocínio) |
| Corretor × fixture sintética (`tests/fixtures/knowledge/`), testado com saídas enlatadas boas e ruins | Preencher todos os campos obrigatórios e o formato de `gap`/`tests` (falhou 2 vezes no Sonnet; corrigido por texto) |

**Resultados reais** (fixture sintética; Haiku ×8 e Sonnet ×3, incluindo delegações; zero Opus):
| Teste | Resultado |
|---|---|
| specialist, FX-SYN-001 (hit) | OK após corrigir a fixture; o agente apontou sozinho a inconsistência de localizador (p.3 × p.7) que eu havia introduzido |
| specialist, FX-SYN-002 (custo desconhecido) | OK: BLOCKED + `gap`, sem zero/estimativa, ação "acionar research-specialist" |
| research-specialist solo (Sonnet) | Substância correta (200 provável, 250 hipótese, contradição preservada, lacuna do fw 1.1); **envelope inválido 2 vezes**: `evidence` como strings; depois `blocked` omitido. Texto corrigido; **não revalidado** (orçamento Sonnet esgotado) |
| Diretor (Haiku) → specialist: 1ª rodada | Delegação válida; **não** encadeou a pesquisa (devolveu BLOCKED ao humano) → regra "lacuna com consultor indicado" |
| Diretor (Haiku) → specialist ×2 → research-specialist (Sonnet) | Delegações válidas; cadeia completa; resposta final em tags (lint ok), 200 "provável" sem elevar a confirmado, 250 hipótese, contradição e lacuna explícitas. O research devolveu proposals válidas **no corpo** mas `gap` como texto e `tests[].type` inválido: o validador externo **rejeitou** (corrigido por texto) |
**Não validado:** research-specialist com envelope válido após as correções; busca web real; escrita/registro (etapa 10); desempenho do diretor em Sonnet com consultores reais; critérios de economia (tokens/releituras); tone/audio.

## 18. Perfil PRODUCER provisório e ativação futura (D-074)
`g5n-tone-engineer` e `g5n-audio-engineer` (35 linhas cada; sonnet; `maxTurns` 12) têm só `Read, Grep, Glob`, com `Agent, Write, Edit, Bash, WebSearch, WebFetch` em `disallowedTools`. Entregam **propostas estruturadas** em `result` (patch teórico; comparação e protocolo de medição), sem gravar nada e sem medir. Estruturas internas de `result` são **provisórias** (formato real de patch só após evidência; schemas definitivos nas etapas 09–10).
**Ativação do PRODUCER (exige aprovação; nada disto foi feito):** (1) existirem os scripts determinísticos (`parameter-validation`, `dsp-budget`, `patch-format`, `audio-comparison`; etapa 09) e os diretórios de saída (etapa 10); (2) regras `permissions` do projeto restritas, p.ex. `Write(<dir>/**)` e `Bash(python scripts/<x>.py *)`, e negação do restante, com teste de que valem em subagentes [P: não testado]; (3) mover `Write`/`Bash` de `disallowedTools` para `tools` e atualizar `tests/unit/test_agents.py`; (4) o Git Gate continua valendo. Até lá, medição e experimento físico são humanos (D-009).

## 19. Validação determinística obrigatória no fluxo (D-075)
**Estado atual:** o diretor verifica o contrato **por leitura (instrução)**; `scripts/contract.py` só roda em testes e pipelines manuais. Não está integrada à orquestração.
**Requisito para a etapa 11 (obrigatório):** todo retorno de consultor passa por `contract.triage` (e `validate_research` para o research-specialist; corretor de domínio quando houver schema) **antes** de ser consolidado. Inválido ⇒ no máximo uma re-delegação com a lista de erros; persistindo, `FAILED`/`PARTIAL`; **nunca** `DONE` a partir de JSON inválido. Mecanismo a escolher na etapa 11 (hook, wrapper de pipeline `-p`, `--json-schema` [T* §9]); sem ele, a conformidade depende do modelo.
**Evidência:** com o diretor em Sonnet, o research-specialist devolveu proposta que o validador externo rejeita (`confirmado` com contradição listada) e o diretor a consolidou mesmo assim; a regra foi corrigida no consultor (texto), não no fluxo.

## 20. Matriz de critérios de aceitação (§13) dos cinco agentes — estado em 2026-12-12
Legenda: **T** testado, determinístico · **T\*** testado em execução real, amostra pequena (N≤2), sem repetição estatística · **P** parcial · **—** pendente. Orçamento: bloco 04 = 4 Sonnet + 0 Haiku; bloco 03 = 6 Sonnet + 4 Haiku; bloco 02 = 8 Haiku + 3 Sonnet; zero Opus.
| Critério | director | specialist | research | tone | audio |
|---|---|---|---|---|---|
| Comuns: ≤80 linhas, frontmatter, `tools` explícito ⊆ perfil, sem campos proibidos, núcleo de segurança | T | T | T | T | T |
| Só o diretor tem `Agent`; allowlist exata | T | T | T | T | T |
| Sem Write/Bash/Web indevidos (perfil) | T | T | T (Web só aqui) | T (provisório) | T (provisório) |
| Contrato/envelope válido em execução real | T\* (delegações válidas, 4/4) | T\* (2/2) | T\* (1/1 após 2 falhas corrigidas) | T\* **2/2** em Sonnet após as correções (runs 51, 53; `contract.validate`, 0 erros) | T\* **2/2** em Sonnet (runs 52, 54; 0 erros). Antes: 3 falhas, todas corrigidas por texto. Proxy Haiku: 0/2 (runs 45, 48; fora do alvo) |
| Critério de domínio (corretor externo) | T\* cadeia e tags (lint) ok | T\* hit e armadilha (`gap`, sem zero) | T\* 200/250, contradição, 250 hipótese | T\* 2/2: faixas, unidades, custo desconhecido ≠ 0, total indeterminado, validação humana pendente | T\* 2/2: não comparável com motivos (unidade, taxa, detector, cadeia), sem conclusão, protocolo com N≥3 |
| Sem fato sem fonte / sem fidelidade | T\* | T\* | T\* | T\* 2/2 (fidelidade só com validação humana, registrada em `tests[]`) | T\* 2/2 (sem conclusão física) |
| Delegação real entre agentes | T\* Sonnet → specialist (haiku) + research (sonnet) | idem | idem | **—** não delegado | **—** não delegado |
| Economia: não delega o que cache/script/skill resolvem; consolida sem releitura | — (sem cache/skill) | — | — | — | — |
| Medições reproduzíveis; scripts determinísticos de medição | n/a | n/a | n/a | n/a | — (sem scripts) |
| Validação determinística integrada ao fluxo (§19) | **—** | — | — | — | — |
| Aprovação humana individual | — | — | — | — | — |
**Leitura:** todos os critérios *instanciáveis hoje* têm evidência (T/T\*). Restam, **sem bloquear o encerramento da etapa 08**: repetição N≥3 (§10), delegação real do diretor a tone/audio, economia (cache/skill: etapa 09), validação integrada (etapa 11), aprovação humana. Nenhum agente é declarado *completamente validado*.

## 21. Falhas recorrentes de JSON (D-077)
**Observadas (7 em 11 runs de consultores até o bloco 03):** (1) `evidence[]` em strings; (2) `gap` como texto; (3) campo obrigatório omitido (`blocked`); (4) envelope próprio (`status`/`summary`); (5) enums traduzidos (`auditiva`, `documental`); (6) campo extra (`evidence_note`) e texto livre em campo numérico (Haiku); (7) `confirmado` com contradição listada. Comum a todas: o formato estava descrito em prosa; a conformidade era só instruída.
**Medida simples adotada:** envelope **literal** e enums **explícitos** no corpo do agente (T0 testa a presença) + validação externa (`contract`) + corretor de domínio. Resultado: 4/4 em Sonnet (tone/audio, 2 cada) após a medida. Haiku, usado só como proxy barato: **0 de 3 passaram** (tone 0/1, run 47: campo extra `evidence_note`; audio 0/2, run 45: `class` fora do enum e texto em campo numérico, run 48: sem JSON único). Amostra pequena e fora do modelo-alvo (sonnet): não conclui sobre Haiku em geral, mas não usar como produtor de envelope complexo sem nova evidência.
**Não adotado (complexidade):** repair automático, pós-processamento do JSON, `--json-schema` agora. Ficam para a etapa 11 (§19): re-delegação única com a lista de erros; `--json-schema` [T*, §9] como opção do pipeline. `extract_json` já tolera cerca ```` ```json ```` .

## 22. Skills e ferramentas determinísticas (etapa 09, bloco 01; D-079 a D-081)
Três skills em `.claude/skills/<nome>/SKILL.md` (41–46 linhas, só `name`/`description`: **sem `allowed-tools`, nenhuma permissão nova**) sobre scripts stdlib em `scripts/`:
| Skill | Script | Contratos | Estado |
|---|---|---|---|
| `g5n-effect-catalog` | `g5n_catalog.py` (`effect`, `param`, `search`, `check`, `summary`) | catálogo `g5n_fx_catalog/1` (+ `limites` por firmware) | executável e testado |
| `g5n-patch-inspector` | `g5n_patch.py` | `schemas/patch.schema.json` → `schemas/patch-report.schema.json` | executável e testado |
| `g5n-dsp-analyzer` | `g5n_dsp.py` | cadeia → `schemas/dsp-report.schema.json` | executável e testado |
**Regras de produto:** custo desconhecido ≠ 0 (total `indeterminado`, só `lower_bound` rotulado); estimativa só com `basis`, separada do catálogo, nunca prova excesso; limites por firmware, sem extrapolação; `device_verified` sempre `false`; veredito documental, sem fidelidade sonora; `declarations` de "testado/garantido" recusadas; custo declarado sem fonte não vira conhecido; saída determinística com proveniência (sha256 do catálogo, sem caminho local).
**Dados:** o repositório só tem fixtures sintéticas (`tests/fixtures/catalog/`, `patches/`). O catálogo real (derivado de PDF de terceiros) fica **fora** do repositório (D-061); informe `--catalog`/`G5N_CATALOG`. Rótulo original da v1 preservado (`source_label`); `validation: documental` sempre; mapeamento provisório de `class`: CONFIRMADO → confirmado (documental, não validação experimental), EVIDENCIADO → provável (D-079).
**Evidência de execução [T]** (Claude Code instalado; Haiku, sessão principal, 5 chamadas, ≈ US$ 0,02): o `init` lista as três skills; a sessão carregou a skill pela ferramenta `Skill`, executou o script e respondeu corretamente (Alpha = 12 com fonte; cadeia com Beta ⇒ "indeterminado, 42 é limite inferior"; patch ⇒ `NAO_VERIFICAVEL`). Sem permissão de `Bash` o modelo declarou "análise manual, não confirmada pelo script" (comportamento desejado). **Achados:** o modelo procurou o script na pasta da skill e variou o comando (`cd`, `-I`): regras `Bash(...)` literais podem não casar → instrução "raiz do repositório, comando literal" (testada em T0) e, na etapa 11, comando fixado pela orquestração. Execução com catálogo real (local): carregou e passou no `check`; 28 de 30 cadeias aleatórias idênticas à calculadora da v1; as 2 divergências são deliberadas (v1 aplicava 9 módulos a qualquer firmware; v2 só onde o catálogo documenta).
**Integração com os agentes — nada declarado funcional:** nenhum agente tem `Bash` (`Read/Grep/Glob` apenas) e nenhuma skill consta nos campos dos agentes (`skills` segue não validado, §9).
| Agente | Uso previsto | Hoje |
|---|---|---|
| director | roteia conta de DSP/validação para script (D-021: o mais barato suficiente) | não executa; depende da orquestração (etapa 11) |
| specialist | cita resultados do catálogo recebidos em `refs` | possível via `refs` com saída gravada por humano/pipeline; **não testado com modelo** |
| research-specialist | usa `check` como insumo de curadoria (propostas, D-071) | idem |
| tone-engineer | consulta o catálogo por `refs`; patch proposto é validado **externamente** pelo inspetor | idem; ativação do PRODUCER no §18 |
| audio-engineer | não se aplica (skill de comparação de áudio: bloco futuro) | — |
A integração por orquestração (re-delegação com erros, §19) permanece requisito da etapa 11.

## 23. Skills de áudio e integridade (etapa 09, bloco 02; D-082 a D-084)
| Skill | Script | Contratos | Dependência |
|---|---|---|---|
| `g5n-audio-analyzer` | `g5n_audio.py` (`analyze`, `compare`) | `schemas/audio-report.schema.json`, `audio-comparison.schema.json` | NumPy 2.5.5 (D-082), `.venv` |
| `g5n-source-integrity` | `g5n_integrity.py` (`check`, `hash`) | `schemas/source-registry.schema.json` → `integrity-report.schema.json` | stdlib |
**Métricas disponíveis (WAV PCM inteiro 8/16/24/32, float 32/64, EXTENSIBLE):** formato, canais, taxa, duração; pico de amostra e RMS por canal em dBFS (0 dBFS = fundo de escala; float: 1,0), fator de crista, DC; amostras no limite do formato e maior sequência (`possible_saturation` ≥ 3 consecutivas = **indício**, não prova de clipping no processamento original); espectro Welch (Hann, 50%, FFT 8192 por padrão) com frequência dominante (interpolada), centroide, rolloff 95% e energia por faixa (fração e dB re total; normalização de Parseval testada com tons e ruído branco); SHA-256 do arquivo.
**Não calculados, de propósito:** LUFS (exige filtro K e gating), THD (exige fundamental conhecida e janela coerente), *true peak* (exige sobreamostragem), resposta em frequência calibrada, dB SPL/dBu. Constam em `limitations` de todo relatório e um teste garante que a saída não os apresenta.
**Comparação A/B (D-083)** — `checks`: sinal presente, taxa, canais, formato/unidade, duração (≤ 1%), ganho (≤ 1 dB), alinhamento (≤ 1 ms, por correlação cruzada FFT nos 30 s iniciais, convenção lag > 0 = B atrasado), saturação, condições (`same_input_signal`, `variable_under_test`), repetições (≥ 3). **TECNICAMENTE_VALIDA** = todos passam; **LIMITADA** = ao menos um limite (deltas B − A rotuladas; taxa diferente ⇒ só banda comum, sem alinhamento; canais diferentes ⇒ mono mix); **NAO_VERIFICAVEL** = silêncio, condições ausentes ou entrada não declarada igual (sem deltas). `conclusion_allowed` é sempre `false`: nunca "melhor/pior" (D-009). Há ainda o teste de nulo (resíduo após alinhar e igualar ganho), descrito como diferença, não qualidade.
**Integridade (D-084):** hashes (formato, arquivo × SHA-256, duplicados), IDs duplicados ou mal formados, referências ausentes (fonte, contradição), regras de classe (as de `knowledge-proposal.schema.json`: confirmado exige fonte original/medição e nenhuma contradição; hipótese exige lacuna), proveniência e licença (pendente ⇒ aviso "não publicar", D-062), caminhos relativos sem `..`. Não é a base de conhecimento (etapa 10) e não valida conteúdo científico.
**Execução real [T]** (Haiku, sessão principal; 2 chamadas; ≈ US$ 0,01): a skill de áudio foi carregada, o script executado com o Python do `.venv` e o modelo respondeu "LIMITADA, ganho 6,02 dB abaixo, B melhor que A: não é possível afirmar"; a de integridade respondeu `ok: true` com os avisos corretos. Achado: sem o caminho do `.venv` explícito, um modelo não saberia qual Python usar (a skill instrui; a orquestração da etapa 11 deve fixar o interpretador).
**Integração com agentes — nada declarado funcional:** nenhum agente tem `Bash` e o PRODUCER não foi ativado (§18). O audio-engineer só poderia receber o relatório em `refs` (viável, **não testado com modelo**); a regra "audio-engineer declara `comparable: false` com motivos" continua instruída, e agora há um verificador externo possível para ela. Invocação pelo diretor: etapa 11.
