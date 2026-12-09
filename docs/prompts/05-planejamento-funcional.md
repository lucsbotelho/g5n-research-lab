# Prompt 05 — Planejamento funcional

Data: 2026-12-09 · Etapa: 05 do `ROADMAP.md` · Texto original integral abaixo.

---

# G5N Research Lab v2 — Etapa 05: Planejamento funcional

Execute o protocolo de abertura. Carregue somente os arquivos necessários.

As seguintes decisões foram aprovadas pelo responsável humano.

## 05.1 — Domínios de competência

- Engenharia da G5n.
- Pesquisa científica.
- DSP e engenharia de áudio.
- Engenharia de timbres.
- Desenvolvimento de patches.
- Engenharia de software.
- Qualidade e regressão.
- Gestão do conhecimento.

Domínios não representam necessariamente agentes individuais.

## 05.2 — Especialização híbrida

Núcleo reduzido de especialistas permanentes, complementado por especialistas sob demanda. Evitar duplicação de responsabilidades.

## 05.3 — Execução adaptativa

Classificar tarefas em três níveis:
- N1: simples.
- N2: especializado.
- N3: investigativo.

Utilizar o menor nível suficiente para atender aos critérios de aceitação.

## 05.4 — Validação automatizada prioritária

Priorizar scripts, testes determinísticos e regressão. Acionar revisão independente somente quando justificada pelo risco, complexidade ou incerteza.

## 05.5 — Memória compartilhada e modular

Base de conhecimento versionada, organizada por domínio, com recuperação seletiva, fontes, evidências e histórico experimental.

Consultar conhecimento existente antes de repetir pesquisas. Preservar resultados negativos e distinguir hipóteses de fatos.

## 05.6 — Evolução controlada das skills

Melhorias devem possuir evidências, justificativa, implementação isolada, comparação com a versão anterior e testes de regressão.

A incorporação definitiva exige aprovação humana.

## 05.7 — Roteamento adaptativo

- Scripts: operações determinísticas.
- Haiku: tarefas simples.
- Sonnet: engenharia e tarefas técnicas.
- Opus: alta complexidade e impasses.

Escalonamentos exigem justificativa objetiva. A viabilidade técnica será avaliada nas etapas 06 e 07.

## 05.8 — Comunicação seletiva

Transmitir apenas contexto indispensável, resultados, evidências, referências, limitações e próximas ações.

Evitar históricos integrais, releituras e discussões circulares.

## 05.9 — Comunicação por tags

Adotar saídas executivas curtas e legíveis, derivadas do mesmo resultado estruturado utilizado internamente.

Vocabulário preliminar:

[TASK], [PREV], [NEXT], [RESULT], [EVIDENCE], [TEST], [REGRESSION], [WARNING], [BLOCKED], [DECISION], [MODEL], [HANDOFF], [DONE].

Utilizar somente tags pertinentes. Identificar tarefas anteriores e próximas por referências rastreáveis.

Complementações somente quando houver lacuna específica que comprometa o resultado.

Protocolo preliminar de complementação:

[GAP] Lacuna identificada.
[REASON] Por que compromete o resultado.
[ACTION] Ação estritamente necessária.
[ACCEPTANCE] Critério objetivo de encerramento.
[NEXT] Retomada do fluxo.

Não complementar por curiosidade, perfeccionismo, revisão redundante ou intenção genérica de melhorar resultados.

O contrato técnico definitivo será estabelecido na etapa 06.

## 05.10 — Desenvolvimento incremental integrado

Construir conhecimento mínimo confiável, produzir aplicações práticas, validar resultados e expandir conforme necessidades concretas.

Evitar construir uma base enciclopédica antes de validar aplicações reais.

## Tarefas

1. Criar FUNCTIONAL_SPEC.md como fonte oficial do planejamento funcional.
2. Registrar as dez decisões em DECISIONS.md, respeitando a numeração existente.
3. Adicionar FUNCTIONAL_SPEC.md ao mapa do CLAUDE.md, sem carregamento automático integral.
4. Registrar este prompt integralmente em docs/prompts/.
5. Atualizar ROADMAP.md e PROJECT_STATE.md.
6. Auditar consistência, referências, redundâncias e segurança das alterações.

## Restrições

- Não criar agentes, skills ou ferramentas.
- Não definir antecipadamente a arquitetura técnica.
- Não pesquisar externamente.
- Não instalar dependências.
- Não iniciar a etapa 06.
- Não executar commit ou push.
- Evitar releituras e raciocínio redundante.

Apresente relatório conciso, preferencialmente utilizando as tags aprovadas, e aguarde autorização humana.
