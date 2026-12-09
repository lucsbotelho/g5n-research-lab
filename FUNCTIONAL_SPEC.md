# Especificação Funcional

Fonte oficial do planejamento funcional (etapa 05). Define **o quê** e **como operar**, não a arquitetura técnica (etapa 06). Decisões: D-015 a D-024 em `DECISIONS.md`. Missão: `MISSION.md`.

## 1. Domínios de competência (D-015)
1. Engenharia da G5n
2. Pesquisa científica
3. DSP e engenharia de áudio
4. Engenharia de timbres
5. Desenvolvimento de patches
6. Engenharia de software
7. Qualidade e regressão
8. Gestão do conhecimento

Domínios não equivalem a agentes individuais.

## 2. Especialização híbrida (D-016)
- Núcleo reduzido de especialistas permanentes + especialistas sob demanda.
- Sem duplicação de responsabilidades.
- Composição concreta: etapa 08.

## 3. Execução adaptativa (D-017)
| Nível | Tipo | Exemplo de natureza |
|-------|------|---------------------|
| N1 | Simples | Tarefa direta, sem especialização |
| N2 | Especializado | Exige competência de domínio |
| N3 | Investigativo | Incerteza, hipóteses, pesquisa |

Regra: usar o menor nível suficiente para atender aos critérios de aceitação.

## 4. Validação (D-018)
- Prioridade: scripts, testes determinísticos, regressão.
- Revisão independente só quando justificada por risco, complexidade ou incerteza.

## 5. Memória e conhecimento (D-019, D-024)
- Base versionada, organizada por domínio, recuperação seletiva.
- Cada item com fonte, evidência e histórico experimental.
- Consultar antes de repetir pesquisa.
- Preservar resultados negativos; separar hipótese de fato (classes em D-010).
- Crescimento incremental: conhecimento mínimo confiável → aplicação prática → validação → expansão por necessidade concreta. Sem base enciclopédica prévia.

## 6. Evolução de skills (D-020)
Melhoria exige: evidências, justificativa, implementação isolada, comparação com a versão anterior, testes de regressão. Incorporação definitiva exige aprovação humana.

## 7. Roteamento de modelos (D-021)
| Executor | Uso |
|----------|-----|
| Scripts | Operações determinísticas |
| Haiku | Tarefas simples |
| Sonnet | Engenharia e tarefas técnicas |
| Opus | Alta complexidade e impasses |

Escalonamento exige justificativa objetiva. Viabilidade técnica: etapas 06 e 07.

## 8. Comunicação (D-022, D-023)
**Seletiva:** transmitir só contexto indispensável, resultados, evidências, referências, limitações e próximas ações. Sem históricos integrais, releituras ou discussões circulares.

**Por tags:** saída executiva curta derivada do mesmo resultado estruturado usado internamente. Vocabulário preliminar:
`[TASK] [PREV] [NEXT] [RESULT] [EVIDENCE] [TEST] [REGRESSION] [WARNING] [BLOCKED] [DECISION] [MODEL] [HANDOFF] [DONE]`

- Usar só tags pertinentes.
- `[PREV]`/`[NEXT]` apontam referências rastreáveis.

**Complementação** (somente com lacuna específica que comprometa o resultado):
```
[GAP]        Lacuna identificada.
[REASON]     Por que compromete o resultado.
[ACTION]     Ação estritamente necessária.
[ACCEPTANCE] Critério objetivo de encerramento.
[NEXT]       Retomada do fluxo.
```
Proibido complementar por curiosidade, perfeccionismo, revisão redundante ou intenção genérica de melhorar.

O contrato técnico definitivo (formato, esquema) é da etapa 06.

## Fora do escopo desta etapa
Agentes, skills, ferramentas, esquema de dados, hooks, roteamento técnico e pesquisa externa.
