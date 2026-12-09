# Prompt 08 — Engenharia dos consultores

Data: 2026-12-09 · Etapa: 08 do `ROADMAP.md` · Texto original integral abaixo.

---

# G5N Research Lab v2 — Etapa 08: Engenharia dos consultores

Execute o protocolo de abertura. Aproveite o contexto recebido pelo SessionStart e consulte somente os arquivos indispensáveis.

## Objetivo

Consolidar a especificação técnica e operacional dos consultores do laboratório.

Priorizar produtividade, especialização, modularidade, economia de tokens, isolamento de contexto e testes de regressão.

Esta sessão é de especificação. Não implementar os agentes ainda, pois materiais da v1 poderão ser recuperados posteriormente.

A v2 permanece completamente independente da v1.

## 1. Arquitetura operacional

Adotar dois modos:

- Engenharia: `claude`
- Laboratório: `claude --agent g5n-director`

O modo engenharia desenvolve e mantém a infraestrutura.

O modo laboratório executa pesquisas, desenvolve patches, conduz experimentos e coordena especialistas.

Priorizar mecanismos nativos do Claude Code.

Agent Teams desativado por padrão. Subagentes serão o mecanismo principal de consulta especializada.

## 2. Filosofia dos consultores

- Agentes pequenos, especializados e produtivos.
- Skills responsáveis pelos procedimentos.
- Scripts responsáveis pelas operações determinísticas.
- Knowledge responsável pelo conhecimento persistente.
- Testes responsáveis pelas verificações objetivas.
- Evitar releituras, reflexões redundantes e duplicação de tarefas.
- Não ampliar o escopo sem necessidade comprovada.
- Encerrar quando os critérios de aceitação forem satisfeitos.

## 3. Equipe candidata

### g5n-director

Modelo padrão: Sonnet.

Responsabilidades:
- Classificação das tarefas.
- Definição dos critérios de aceitação.
- Seleção de skills, scripts e consultores.
- Roteamento adaptativo.
- Gerenciamento de impedimentos.
- Consolidação dos resultados.

Não executar pesquisas extensas que deveriam ser delegadas. Não mobilizar especialistas desnecessariamente.

### g5n-specialist

Modelo preferencial: Haiku para consultas simples e Sonnet quando a complexidade justificar.

Responsabilidades:
- Efeitos e parâmetros da G5n.
- Limites e compatibilidade DSP.
- Formatos de patches.
- Restrições técnicas.
- Capacidades documentadas da pedaleira.

Skills candidatas:
- effect-lookup
- parameter-validation
- dsp-budget
- patch-format

Não inventar efeitos, parâmetros ou funcionalidades.

### g5n-research-specialist

Modelo padrão: Sonnet.

Responsabilidades:
- Pesquisa científica e documental.
- Avaliação de fontes.
- Pesquisa de equipamentos e setups de artistas.
- Investigação de contradições.
- Formulação de hipóteses.
- Registro de evidências.

Skills candidatas:
- scientific-research
- source-evaluation
- rig-research
- knowledge-registration

Não repetir pesquisas validadas sem justificativa.

### g5n-tone-engineer

Modelo padrão: Sonnet.

Responsabilidades:
- Desenvolvimento de patches.
- Reprodução de referências sonoras.
- Engenharia de timbres.
- Cadeias de sinal.
- Equalização, ganho e dinâmica.
- Experimentação sonora.

Skills candidatas:
- patch-design
- signal-chain
- gain-staging
- tone-matching
- patch-optimization

Não afirmar fidelidade sonora sem evidências ou validação adequada.

### g5n-audio-engineer

Modelo padrão: Sonnet.

Responsabilidades:
- Análise espectral.
- Resposta em frequência.
- Dinâmica e distorção.
- Comparação sonora.
- DSP e experimentação.

Skills candidatas:
- spectral-analysis
- audio-comparison
- frequency-response
- dsp-experiment

Priorizar ferramentas determinísticas de análise.

### Especialistas futuros

- g5n-firmware-engineer: firmware, protocolos e engenharia reversa.
- g5n-hardware-engineer: eletrônica e arquitetura física.
- g5n-software-engineer: ferramentas, automações e integrações.
- g5n-technical-reviewer: revisão independente e investigação de falhas.

Esses especialistas serão implementados somente quando houver necessidade comprovada.

## 4. Ordem de implementação futura

Primeira geração operacional:

1. g5n-director
2. g5n-specialist
3. g5n-research-specialist
4. g5n-tone-engineer

Segunda geração:

5. g5n-audio-engineer

Demais especialistas sob demanda.

Não implementar toda a equipe simultaneamente.

## 5. Padrão técnico dos agentes

Utilizar `.claude/agents/<nome>.md`.

Prever:
- Frontmatter nativo.
- Nome e descrição específica.
- Modelo padrão.
- Ferramentas explicitamente permitidas.
- maxTurns.
- effort, quando suportado.
- Identidade.
- Escopo.
- Responsabilidades.
- Limites.
- Skills aplicáveis.
- Critérios de encerramento.

Meta inicial de até 80 linhas por agente, sem sacrificar informações essenciais.

Evitar conhecimento enciclopédico e procedimentos duplicados.

Não presumir que campos documentados sejam efetivamente reconhecidos pela versão instalada. Validar posteriormente.

## 6. Permissões

Adotar perfis conceituais:

- READER
- RESEARCHER
- PRODUCER
- ORCHESTRATOR

Traduzir esses perfis para configurações nativas dos agentes.

Privilégio mínimo.

Somente o diretor poderá delegar tarefas inicialmente.

Não permitir bypassPermissions.

Não conceder Bash, escrita, ferramentas externas ou MCP indiscriminadamente.

Não tratar restrições textuais como isolamento técnico efetivo.

## 7. Contexto e persistência

- Memória individual nativa desabilitada inicialmente.
- Contextos independentes por tarefa.
- Conhecimento científico compartilhado e versionado.
- Recuperação seletiva.
- Retomada de subagentes somente quando justificada.
- Avaliar omitClaudeMd em consultores com tarefas delimitadas.
- Preservar as regras essenciais de segurança e governança mesmo quando houver redução de contexto.

Não pré-carregar indiscriminadamente skills ou documentos.

## 8. Contrato de delegação

Cada delegação deverá fornecer, conforme pertinência:

- Identificador da tarefa.
- Objetivo.
- Escopo.
- Skill aplicável.
- Entradas.
- Referências necessárias.
- Critérios de aceitação.
- Limites de execução.
- Formato de saída.

Não enviar históricos integrais desnecessariamente.

Complementações devem seguir GAP, REASON, ACTION, ACCEPTANCE e NEXT.

## 9. Comunicação

Manter JSON como fonte estruturada única e renderização humana por tags.

Prever integração com JSON Schema Draft 2020-12 e a biblioteca jsonschema, conforme D-036.

Avaliar o mecanismo nativo --json-schema do Claude Code para testes não interativos.

Não instalar dependências nem implementar os contratos nesta sessão de especificação.

## 10. Avaliação dos consultores

Cada consultor deverá possuir testes de:

- Competência técnica.
- Respeito ao escopo.
- Fundamentação científica.
- Eficiência operacional.
- Permissões.
- Comunicação estruturada.
- Delegação.
- Encerramento.
- Regressão.

Priorizar verificações determinísticas.

Testes envolvendo IA deverão ser seletivos, reproduzíveis dentro dos limites da variabilidade dos modelos e possuir critérios objetivos.

Medir qualidade, tokens, custo estimado, tempo, releituras e chamadas redundantes.

Não aceitar economia acompanhada de perda relevante de qualidade.

## 11. Plugins externos

O laboratório deverá funcionar independentemente de Caveman e Ponytail.

Documentar uma metodologia futura para comparar:

- Sem plugins externos.
- Somente Caveman.
- Somente Ponytail.
- Ambos.

Não desativar ou modificar plugins nesta sessão.

## 12. Recuperação da v1

Caso materiais antigos sejam encontrados, classificá-los como:

- Reutilizar.
- Refatorar.
- Fundir.
- Descartar.

Avaliar compatibilidade, evidências, responsabilidades, economia de contexto e regressão.

Não substituir automaticamente as decisões da v2.

## 13. Referências oficiais

Consultar somente as seções necessárias:

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/cli-reference
- https://code.claude.com/docs/en/costs
- https://www.anthropic.com/research/building-effective-agents
- https://www.anthropic.com/research/multi-agent-research-system
- https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- https://www.anthropic.com/research/writing-tools-for-agents
- https://www.anthropic.com/research/demystifying-evals-for-ai-agents

Distinguir recursos documentados, propostas do laboratório e mecanismos efetivamente testados.

## Entregáveis

1. Criar AGENT_SPEC.md como fonte oficial da especificação dos consultores.
2. Registrar as decisões da etapa 08 em DECISIONS.md, preservando a numeração existente.
3. Adicionar AGENT_SPEC.md ao mapa do CLAUDE.md para consulta sob demanda.
4. Registrar integralmente este prompt.
5. Documentar competências, responsabilidades e limites dos consultores.
6. Registrar as skills candidatas e suas dependências.
7. Definir critérios de aceitação individuais.
8. Documentar a ordem de implementação.
9. Atualizar ROADMAP.md e PROJECT_STATE.md.
10. Auditar consistência, referências, segurança e duplicação de responsabilidades.

A etapa 08 deverá permanecer em execução, com a especificação concluída e a implementação pendente.

## Restrições

- Não criar agentes definitivos.
- Não criar skills.
- Não instalar dependências.
- Não executar testes pagos com IA.
- Não modificar os hooks existentes.
- Não implementar o cache ou a telemetria.
- Não depender da recuperação da v1.
- Não iniciar a etapa 09.
- Não executar commit ou push.
- Não realizar melhorias fora do escopo.

Encerrar após satisfazer os critérios documentais.

Apresentar relatório conciso utilizando somente as tags pertinentes:

[TASK]
[RESULT]
[TEST]
[WARNING]
[BLOCKED]
[NEXT]
