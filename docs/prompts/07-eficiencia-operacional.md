# Prompt 07 — Engenharia de eficiência operacional

Data: 2026-12-09 · Etapa: 07 do `ROADMAP.md` · Texto original integral abaixo.

---

# G5N Research Lab v2 — Etapa 07: Engenharia de eficiência operacional

Execute o protocolo de abertura. Consulte somente o contexto necessário.

## Objetivo

Transformar as decisões de eficiência operacional em padrões documentados, mecanismos testáveis e primeiros protótipos funcionais.

Priorizar produção, precisão, baixo consumo de tokens e regressão.

## Decisões aprovadas

### 07.1 — Inicialização mínima automatizada
Criar mecanismo determinístico para recuperar estado do Git, etapa atual, pendências e referências pertinentes.

Evitar reconstrução manual do contexto a cada sessão. Avaliar SessionStart como mecanismo nativo.

### 07.2 — Prevenção de releituras
Cache por tarefa com hashes, controle de versão e persistência dos resultados relevantes.

Um arquivo inalterado não significa que seu conteúdo esteja presente no contexto do modelo. Preservar resultados recuperáveis.

### 07.3 — Carregamento progressivo
Camadas:
- N0: identidade e governança essencial.
- N1: contexto da tarefa.
- N2: skill selecionada.
- N3: conhecimento específico.
- N4: complementação justificada.

Evitar pré-carregamento indiscriminado de skills, referências e históricos.

### 07.4 — Roteamento adaptativo
- N0 determinístico: scripts Python.
- N1 consulta: Haiku.
- N2 produção: Sonnet.
- N3 investigação avançada: Opus.

Subagentes serão o mecanismo principal de consulta especializada.

Agent Teams desativado por padrão.

Escalonamentos exigem justificativa verificável.

### 07.5 — Orçamento adaptativo

Configuração experimental inicial:

| Parâmetro | N1 | N2 | N3 |
|---|---|---|---|
| Esforço | Baixo | Médio | Alto |
| Turnos máximos | 5 | 12 | 25 |
| Tentativas de correção | 1 | 2 | 3 |
| Consultores adicionais | 0 | 1 | 3 |

Aplicar esforço somente quando suportado pelo modelo.

Verificar compatibilidade de maxTurns, effort e demais parâmetros com a versão instalada.

Esses valores são hipóteses experimentais do laboratório, não recomendações oficiais da Anthropic.

Não reiniciar agentes indefinidamente após atingir limites.

### 07.6 — Reutilização de resultados
Distinguir:
- Knowledge Cache.
- Result Cache.
- Prompt Cache nativo.

Invalidar resultados quando houver alterações relevantes nas entradas, dependências, evidências, versões ou critérios de aceitação.

Priorizar arquivos estruturados e scripts simples.

### 07.7 — Delegação condicionada
Ordem preferencial:
1. Cache.
2. Script.
3. Skill.
4. Consultor.
5. Múltiplos consultores.

Avançar somente quando o recurso anterior for insuficiente.

Evitar delegações duplicadas e revisões sem justificativa.

### 07.8 — Monitoramento incremental
Registrar, conforme disponibilidade:
- Tokens por tarefa aprovada.
- Custo estimado.
- Tempo de execução.
- Releituras.
- Chamadas redundantes.
- Acertos de cache.
- Escalonamentos.
- Aprovação na primeira execução.
- Regressões.

Distinguir tokens de entrada, saída, criação e leitura de cache.

Não instalar infraestrutura externa de observabilidade.

Manter telemetria bruta fora do repositório público.

### 07.9 — Critérios de encerramento
Estados:
- DONE
- PARTIAL
- BLOCKED
- FAILED
- CACHED

Encerrar imediatamente quando os critérios de aceitação forem satisfeitos.

Não acrescentar melhorias não solicitadas.

Distinguir validação técnica, auditiva e física.

### 07.10 — Controle de operações Git
Implementar proteção em camadas:
- Permissões e hooks do Claude Code.
- Validações locais do Git.
- Proteção de branch no GitHub, mediante configuração humana.

Validar identidade Git antes de commits e detectar possíveis dados sensíveis.

Não armazenar identidades institucionais, endereços pessoais ou credenciais nos arquivos versionados.

Não tratar hooks como barreiras absolutas de segurança.

## Referências oficiais

Consultar somente se necessário:

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/cli-reference
- https://code.claude.com/docs/en/monitoring-usage
- https://code.claude.com/docs/en/costs
- https://www.anthropic.com/research/building-effective-agents
- https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- https://www.anthropic.com/research/multi-agent-research-system
- https://www.anthropic.com/research/writing-tools-for-agents
- https://www.anthropic.com/research/demystifying-evals-for-ai-agents
- https://git-scm.com/docs/githooks

Registrar referências, decisões fundamentadas e limitações. Não copiar integralmente a documentação.

## Entregáveis desta etapa

1. Criar EFFICIENCY.md como fonte oficial das decisões.
2. Registrar as dez decisões em DECISIONS.md.
3. Atualizar o mapa do CLAUDE.md sem carregamento integral automático.
4. Implementar protótipo mínimo de inicialização automatizada.
5. Implementar protótipo do gate de commit/push.
6. Criar testes determinísticos para os protótipos utilizando a biblioteca padrão do Python.
7. Executar testes específicos e regressão aplicável.
8. Documentar mecanismos confirmados, testados e não testados.
9. Registrar integralmente este prompt.
10. Atualizar ROADMAP.md e PROJECT_STATE.md.

## Critérios de aceitação

- Inicialização recupera o estado real do Git, sem afirmar sincronização remota quando não verificada.
- Inicialização não depende de chamadas adicionais à IA.
- Gate permite operações de leitura.
- Gate detecta ausência de autorização para commit/push no fluxo normal.
- Gate detecta identidade Git incompatível com a identidade pessoal configurada para o projeto.
- Testes não realizam commits, pushes ou alterações destrutivas no repositório real.
- Resultados de testes são reproduzíveis.
- Limitações e possibilidades de bypass são documentadas.

Utilizar repositórios temporários e dados fictícios nos testes quando necessário.

## Restrições

- Não criar agentes ou skills definitivos.
- Não instalar dependências.
- Não implementar um orquestrador próprio.
- Não implementar toda a infraestrutura de cache nesta etapa.
- Não ativar controles que possam bloquear o responsável humano sem aprovação.
- Não modificar configurações globais.
- Não modificar configurações remotas do GitHub.
- Não depender da v1.
- Não iniciar a etapa 08.
- Não executar commit ou push.
- Não repetir auditorias desnecessariamente.

Entregar relatório conciso por tags:

[TASK]
[RESULT]
[TEST]
[REGRESSION]
[EVIDENCE]
[WARNING]
[NEXT]

Utilizar somente as tags pertinentes. Aguardar aprovação humana.
