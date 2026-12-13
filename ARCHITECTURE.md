# Arquitetura Técnica

Fonte oficial das decisões arquiteturais (etapa 06). Decisões: D-025 a D-036 em `DECISIONS.md`. O quê e quando operar: `FUNCTIONAL_SPEC.md`. Nada aqui está implementado; é o alvo para as etapas 07 a 11.

Legenda de status: **[C]** confirmado localmente nesta sessão · **[D]** descrito na documentação do Claude Code, não testado aqui · **[P]** pendente de investigação.

## 1. Princípios (D-025)
- Claude Code é o núcleo operacional; mecanismos nativos primeiro.
- Ferramenta própria só com necessidade comprovada. Sem orquestrador próprio.
- Stack mínima (D-033): Python + stdlib, JSON/JSON Schema, Markdown, Pytest, NumPy/SciPy sob demanda, Git.

## 2. Estrutura prevista (não criada)
Cada pasta nasce junto do primeiro arquivo que a usa.
```
.claude/
  settings.json        # permissões e hooks versionados (06.5)
  skills/<nome>/SKILL.md  (+ references/ scripts/ templates/ examples/ tests/ só se usados)
  agents/<nome>.md
.gitattributes         # finais de linha (existe; D-035)
schemas/               # JSON Schemas (contrato de comunicação)
scripts/               # operações determinísticas compartilhadas
knowledge/<dominio>/   # Markdown + dados estruturados
  index/               # índices gerados (IDs, tags, hashes)
tests/{unit,contract,behavioral,integration}/
```

## 3. Skills (D-026)
- `.claude/skills/<nome>/SKILL.md`, meta ≤100 linhas.
- Carregamento progressivo: detalhe em `references/`, lido só se necessário.
- Critérios de aceitação explícitos no SKILL.md. Sem pastas auxiliares vazias.
- Alteração definitiva exige aprovação humana (D-020).
- Implementadas (etapa 09, bloco 01): `g5n-effect-catalog`, `g5n-patch-inspector`, `g5n-dsp-analyzer` (`AGENT_SPEC.md` §22); scripts stdlib em `scripts/`, dados reais fora do repositório (D-061).

## 4. Agentes (D-027)
- `.claude/agents/<nome>.md`, meta ≤80 linhas.
- Campos obrigatórios: identidade, competência, escopo, permissões, entradas, saídas, modelo, critérios de encerramento.
- Procedimentos ficam nas skills; operações determinísticas nos scripts. Sem pré-carregar skills em bloco.
- Composição do núcleo: etapa 08.

## 5. Orçamento adaptativo (D-028)
Executar procedimento conhecido de imediato. Sem reflexão redundante, releituras ou ciclos sem fim. Escalar (D-021) só com impedimento específico e registrado. Encerrar ao satisfazer os critérios de aceitação. Regras instrucionais; limites técnicos de custo: etapa 07.

## 6. Controles (D-029)
| Controle | Mecanismo candidato | Status | Aplicável ou só instrução |
|----------|---------------------|--------|---------------------------|
| Gate de commit/push | Hook `PreToolUse` em Bash filtrando `git commit`/`git push`, ou regra `ask` em permissões | [D] | Hook: aplicável, **mas** `claude --bare` ignora hooks [C] |
| Bloquear exclusões | Regras `deny` em `.claude/settings.json` (`rm`, `Remove-Item`, `git clean`) | [D] | Aplicável só às ferramentas cobertas; shell arbitrário pode contornar [P] |
| Commit/push fora do Claude | Git hooks `pre-commit`/`pre-push` (nativos do Git 2.56.1 [C]); versionar via `core.hooksPath` | [P] | Aplicável a qualquer cliente; exige config local por clone |
| Proteção da `main` | Branch protection no GitHub | [P] | Aplicável (servidor); requer ação do responsável |
| Detecção de credenciais | Script determinístico em `scripts/` rodando em pre-commit | [P] | Aplicável após implementar |
| Validação de saídas | JSON Schema + testes de contrato | [P] | Aplicável após implementar (ver §7) |
| Finais de linha | `.gitattributes` (D-035): `* text=auto eol=lf`; `.bat`/`.cmd` CRLF; binários sem normalização. `core.autocrlf=true` local [C] continua definido, mas o `eol=lf` do atributo prevalece | [C] criado e verificado (`git ls-files --eol`: índice 100% LF; `git check-attr`) | Aplicável a qualquer cliente Git |
| `.gitignore` de credenciais | Já existe (`.env`, chaves, `*.db`) | [C] | Aplicável parcialmente: não cobre segredos dentro de arquivos rastreados |
| "Menor privilégio", "sem releitura" | Instruções em `CLAUDE.md`/agentes | — | **Só instrução** |

**Hooks e permissões não são barreira absoluta:** `--bare` ignora hooks [C] e `deny` cobre só as ferramentas listadas [P]. São camadas de redução de risco; a barreira efetiva final é a proteção da `main` no servidor e a aprovação humana (D-029, D-034).

Regra: toda regra crítica precisa de mecanismo técnico **e** instrução; regra só instrucional é declarada como tal.

## 7. Contrato de comunicação preliminar (D-030)
JSON é a fonte única; JSON Schema valida; `scripts/render_tags.py` (a criar) gera as tags de `FUNCTIONAL_SPEC.md` §8 sem segunda chamada à IA.

Campos propostos (esquema definitivo: etapa 08/09, com testes de contrato):
```
id, prev[], next[]          # IDs rastreáveis
task, result, model, done
evidence[], tests[], regression
warnings[], blocked, decision, handoff
gap { reason, action, acceptance }   # complementação (§8 da spec)
```
Requisitos: preservar IDs/referências, evidências, testes, limitações e critérios de complementação; renderização idempotente (mesmo JSON → mesmas tags).

**Validação (D-036):** biblioteca `jsonschema`, Draft 2020-12; sem validador próprio. Instalado na etapa 08 (D-068): `.venv/`, `requirements.txt` com versões fixas (inclui **NumPy 2.5.5**, D-082, só para `scripts/g5n_audio.py`); a stdlib não valida JSON Schema. **Contrato v1 implementado** (D-069): `schemas/`, `scripts/contract.py`, `scripts/render_tags.py`.

## 8. Testes e regressão (D-031)
| Categoria | Cobre | Quando |
|-----------|-------|--------|
| Unitários | Scripts e funções puras | Seletivo, a cada mudança |
| Contratuais | JSON × Schema, renderizador de tags | Seletivo, a cada mudança de contrato |
| Comportamentais | Skills/agentes cumprem critérios de aceitação | Ao mudar skill/agente |
| Integração | Fluxo ponta a ponta | Regressão integrada antes de releases/integrações relevantes |

Tipos de validação: **automatizada** (pytest/scripts), **auditiva** (humano ouve) e **física** (na G5n; sempre humana, D-003/D-009). Só a automatizada entra em regressão automática. `pytest` não está instalado [C]; instalar exige aprovação.
Testes comportamentais dependem de execução do modelo (não determinística): critérios devem ser verificáveis por script sempre que possível. [P]

## 9. Conhecimento indexado (D-032)
- Markdown + dados estruturados em `knowledge/<dominio>/`.
- Cada item: ID, tags, fonte, evidência, classe (confirmado/provável/hipótese/refutado, D-010), versão.
- Índice gerado por script, com hash de conteúdo; cache por tarefa invalidado por hash. Recuperação por ID/tag antes de ler o corpo.
- RAG/embeddings só com necessidade comprovada. Estrutura detalhada: etapa 10.

## 10. Tecnologias (D-033)
Python (stdlib) · JSON/JSON Schema (`jsonschema`, Draft 2020-12, D-036) · Markdown · Pytest · NumPy/SciPy quando houver DSP · Git. Dependências mínimas, versões fixadas, portabilidade Windows/Linux/cloud (caminhos com `pathlib`, sem shell específico). Ambiente local [C]: Python 3.14.5, Git 2.56.1, Claude Code 2.1.340. Sem `pytest`/`jsonschema`/NumPy verificados.

## 11. Segurança (D-034)
Privilégio mínimo; isolamento proporcional ao risco. Autorização humana (D-003/D-009) para: operações destrutivas, instalação de dependências, alteração definitiva de skills, commit, push, intervenção física. Previstos, **não implementados**: proteção da `main`, releases, backups independentes, varredura de dados sensíveis.

## 12. Mecanismos nativos do Claude Code
| Recurso | Status | Observação |
|---------|--------|------------|
| CLI 2.1.340 com `--agents`, `--allowedTools`, `--disallowedTools`, `--model`, `--output-format`, `--bare` | [C] | Visto em `claude --help` |
| `--bare` ignora hooks | [C] | Hooks não são barreira contra quem controla a invocação |
| Skills (`SKILL.md`, carregamento progressivo) | [D] | Testar na etapa 09 |
| Agentes em `.claude/agents/` com modelo e ferramentas por agente | [D] | Testar na etapa 08 |
| Hooks `PreToolUse` bloqueando ação | [D] | Testar antes de depender (etapa 07/08) |
| Permissões `allow`/`ask`/`deny` em `.claude/settings.json` | [D] | Testar cobertura real |
| Roteamento de modelo por agente/tarefa (D-021) | [D] | Viabilidade e custo: etapa 07 |
| Saída estruturada/JSON como contrato | [D] | `--output-format` existe [C]; aderência a schema [P] |

[D] = conhecimento da documentação, **não reverificado nesta sessão** (sem consulta externa).

## 13. Resolução das pendências
| Pendência | Origem | Plano | Etapa |
|-----------|--------|-------|-------|
| Hook para gate de commit/push | 03 | Prototipar `PreToolUse` + testar bypass; avaliar git hooks versionados | 07 (protótipo mínimo) |
| Carregamento sob demanda técnico | 03 | Skills com progressive loading; medir tokens na abertura | 07 |
| Roteamento de modelos | 05 | Testar modelo por agente; medir custo/qualidade | 07 |
| Contrato de tags | 05 | Esquema JSON + renderizador + testes de contrato | 08 (primeiro uso) |
| `*.db`/`*.sqlite` no `.gitignore` | 03 | Reavaliar ao surgir dataset | 10 |
| Avisos LF/CRLF | 06 | `.gitattributes` criado (D-035) | ✅ 06 |
| Validador de JSON Schema | 06 | `jsonschema` em venv com versão fixada (D-036) | 08 |
