# Plano de Reaproveitamento da v1

Recuperação **concluída** (2026-12-09). Concretiza D-058 (`AGENT_SPEC.md` §12); decisões D-059 a D-063 (aprovadas pelo humano, com ajustes). Não é um roadmap paralelo: cada item entra na etapa indicada de `ROADMAP.md`.

**Fontes (locais, não versionadas):** acervo v1 (somente leitura, intocado) e pacote de consolidação (`RECOVERY_SUMMARY.md`, `RECOVERY_MANIFEST.json` com 32 componentes, `RECOVERY_REGRESSIONS.md` com 21 casos). O pacote vive fora do repositório; aqui só há sínteses e IDs de caso.

## 1. Regras de reaproveitamento (D-059)
- **Proibida a importação indiscriminada** de agentes, ferramentas ou bases de conhecimento. Reaproveitamento **seletivo** de código, dados e testes é permitido após, nesta ordem: auditoria do item, validação, adaptação ao padrão da v2 e revisão de licença/procedência. Competências, contratos e casos de regressão são a via preferencial.
- Todo item reaproveitado carrega fonte, modelo/firmware e classe de evidência (D-010). Hipótese, custo desconhecido e teste de software não viram fato físico.
- Resultados históricos (testes, EXP-*) são referência, não prova atual.
- Decisões da v2 prevalecem; mudança exige decisão nova.

## 2. Competências → etapas
| Competência v1 | Destino na v2 | Etapa |
|---|---|---|
| Parametrização manual de presets | Fluxo do `g5n-tone-engineer`: efeito, parâmetro, valor, unidade e desconhecido explícitos; nada inventado (PRE-02) | 08 (contrato), 09 (skill) |
| QA de aceitação independente | Capacidade explícita, separada de quem produz (D-060); critérios objetivos e revisor distinto (QA-01, QA-02) | 08 (especificação), 11 (orquestração) |
| Curadoria científica | Capacidade explícita no `g5n-research-specialist` + skill de curadoria: fonte, classe, lacunas, divergências (SCI-01, SCI-05) | 08, 09, 10 |
| Validação determinística | Scripts stdlib com saída estruturada e código de saída documentado; JSON Schema 2020-12 (PAR-01..03, DSP-01..04) | 09 |
| Procedência de evidências | Esquema de fonte/hash/classe; IDs únicos; lacunas preservadas (KNOW-01, KNOW-02, SCI-01) | 10 |
| Regressões históricas | 21 casos convertidos em fixtures/oráculos, sem execução do código v1 | 12 (suíte); 09/10 criam fixtures conforme o componente |

Direção/roteamento, engenharia de áudio e especialistas de hardware/firmware/software: já cobertos por `AGENT_SPEC.md` §3 (futuros sob demanda, D-050). Context Mode: não adotado nem obrigatório. EXP-0003 (Context Mode 1/6 × leitura nativa 6/6, nas condições registradas) é **preservado como evidência histórica** do manifesto, sem execução atual e sem extrapolação.

## 3. Distribuição por etapa
- **08 (agentes):** refatorar papéis (não importar os 12 agentes); acrescentar à especificação a capacidade de QA independente e curadoria (D-060) e a parametrização manual ao Tone Engineer. Agentes da v1 servem só como requisito histórico.
- **09 (skills/ferramentas):** refatorar catálogo/transcrição de PDF, índice e cálculo DSP, validador de presets, utilitários de conhecimento, verificações de integridade. Python padrão, contrato JSON, intervalos desconhecidos preservados, `exit status` documentado. Casos: DSP-*, PAR-*, PRE-*, AUD-*.
- **10 (conhecimento):** esquema de procedência; migrar fatos só com fonte, versão e classe; contagens 128/131/148/159 mantidas separadas (SCI-05); manual V2.0 e histórico de firmware como base documental, sem arquitetura interna nem capacidade DSP física. Casos: SCI-*, KNOW-*.
- **11 (orquestração):** fluxo produtor → QA independente; reconciliar registros pré-M018 com correções M018; gate de publicação.
- **12 (validação):** suíte integrada com os 21 casos; casos SEC-01 como fixtures de política isoladas, sem presumir segurança do host.

## 4. Separação público/privado (D-061)
| Categoria | Tratamento |
|---|---|
| Público (candidato) | Contratos, esquemas, fixtures sintéticas, casos de regressão escritos de novo, documentação própria — após revisão de licença, procedência e privacidade |
| Avaliação pendente | Catálogo e parâmetros derivados, transcrições, pesquisa de rigs, dossiê, registros de missões: **não publicar** até licença/procedência resolvidas |
| Privado | PDFs e arquivos de terceiros, arquivo web, evidências visuais, histórico/sessões do Claude Code, biblioteca de patches (`.zptc`, banco), backups |
Padrão: **privado até decisão explícita**. O repositório é público: nenhum caminho pessoal, histórico de sessão ou conteúdo de terceiros. Licença do projeto: pendente (D-062).

## 5. Pendências de procedência
- Licença do projeto não definida; PDFs Zoom e dados derivados exigem avaliação antes de qualquer publicação.
- Hash divergente (README do arquivo web) a revisar na etapa 10.
- Intervalos não interpretados (9) e custos DSP nulos (22) permanecem desconhecidos até fonte.
- Patches auxiliares: origem, modelo e firmware não confirmados; triagem futura, fora do escopo atual.
- Pesquisa de rigs de artistas: parte provável/sem fonte; reaproveitar apenas como hipótese.

## 6. Registro de reaproveitamento (etapa 09, bloco 01)
| Componente da v1 | Tratamento na v2 |
|---|---|
| TOOL-0004 `g5n_dsp` (calculadora) | **Refatorada** em `scripts/g5n_dsp.py`: mesma lógica de vereditos, acrescidos estimativa rotulada e limites por firmware (divergência deliberada; 28/30 cadeias iguais, 2 diferem só por isso) |
| TOOL-0005 `g5n_preset_validator` | **Refatorado** em `scripts/g5n_patch.py` (faixas, discreto/misto, intervalo não interpretado, declarações sem evidência, precedência de veredito), com formato de patch alinhado ao tone-engineer |
| TOOL-0003 `g5n_catalog` (formato) | Só o **formato** `g5n_fx_catalog/1` é aceito; parser/montagem de PDF **não** reaproveitados (etapa 10, após decisão de licença) |
| `g5n_fx_catalog.json` (dados) | **Não copiado**: lido localmente, só leitura, para validar as ferramentas; dados reais ficam fora do repositório (D-061) |
| Casos de regressão | Cenários equivalentes reescritos com dados sintéticos; mapeamento aos 21 IDs: etapa 12 |
A v1 permaneceu intocada (nenhum arquivo modificado; execução com `-B`).
