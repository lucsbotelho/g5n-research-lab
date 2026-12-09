# Prompt 06 — Arquitetura técnica

Data: 2026-12-09 · Etapa: 06 do `ROADMAP.md` · Texto original integral abaixo.

---

# G5N Research Lab v2 — Etapa 06: Arquitetura técnica

Execute o protocolo de abertura. Evite releituras e carregue somente o contexto pertinente.

## Decisões aprovadas

### 06.1 — Arquitetura híbrida
Claude Code como núcleo operacional. Priorizar mecanismos nativos. Desenvolver ferramentas próprias somente mediante necessidade comprovada.

### 06.2 — Skills modulares
Utilizar `.claude/skills/<nome>/SKILL.md`.

Diretórios auxiliares opcionais:
- references/
- scripts/
- templates/
- examples/
- tests/

Meta inicial de até 100 linhas por SKILL.md. Carregamento progressivo, critérios de aceitação explícitos e ausência de pastas desnecessárias.

### 06.3 — Agentes enxutos
Utilizar `.claude/agents/`.

Meta inicial de até 80 linhas por agente. Definir identidade, competência, escopo, permissões, entradas, saídas, modelo e critérios de encerramento.

Delegar procedimentos às skills e operações determinísticas aos scripts. Evitar pré-carregamento indiscriminado de skills.

### 06.4 — Orçamento adaptativo
Priorizar execução imediata de procedimentos conhecidos.

Evitar reflexão redundante, releituras e ciclos indefinidos. Escalonar somente mediante impedimento específico. Encerrar quando os critérios de aceitação forem satisfeitos.

### 06.5 — Controle híbrido
Utilizar instruções para orientação e mecanismos técnicos para regras críticas.

Avaliar:
- Hooks e permissões.
- Proteção contra exclusões.
- Controle de commits e pushes.
- Validação de saídas.
- Detecção de credenciais.
- Testes automatizados.
- Padronização de finais de linha com .gitattributes.

Distinguir mecanismos efetivamente aplicáveis de regras meramente instrucionais.

### 06.6 — Contrato de comunicação
JSON como fonte estruturada única, validado por JSON Schema.

Gerar apresentação humana por tags mediante script determinístico, sem segunda chamada à IA.

Preservar IDs, referências anteriores e próximas, resultados, evidências, testes, limitações e critérios de complementação.

### 06.7 — Testes e regressão
Categorias:
- Unitários.
- Contratuais.
- Comportamentais.
- Integração.

Executar testes seletivos durante o desenvolvimento e regressão integrada antes de releases e integrações relevantes.

Distinguir validação automatizada, auditiva e física.

### 06.8 — Conhecimento indexado
Arquivos Markdown e dados estruturados, com IDs, tags, índices automatizados, fontes, evidências, classificação científica e versões.

Recuperação seletiva, cache por tarefa e hashes para detectar alterações.

Evitar releituras. Introduzir RAG somente mediante necessidade comprovada.

### 06.9 — Tecnologias
Python como linguagem principal.

Tecnologias previstas:
- Python e biblioteca padrão.
- JSON e JSON Schema.
- Markdown.
- Pytest.
- NumPy e SciPy quando necessários.
- Git.

Dependências mínimas, versões controladas e portabilidade entre Windows, Linux e cloud.

### 06.10 — Segurança
Privilégio mínimo e isolamento proporcional ao risco.

Autorização humana para operações destrutivas, instalação de dependências, alterações definitivas em skills, commits, pushes e intervenções físicas.

Prever proteção da branch main, releases, backups independentes e verificação de informações sensíveis.

## Tarefas

1. Criar ARCHITECTURE.md como fonte oficial das decisões arquiteturais.
2. Registrar as dez decisões em DECISIONS.md.
3. Definir a estrutura de diretórios prevista, sem criar pastas vazias.
4. Documentar o contrato preliminar de comunicação e a estratégia de testes.
5. Documentar os mecanismos nativos disponíveis, distinguindo recursos confirmados, não testados e pendentes de investigação.
6. Planejar a resolução das pendências arquiteturais das etapas anteriores.
7. Adicionar ARCHITECTURE.md ao mapa do CLAUDE.md para consulta sob demanda.
8. Registrar este prompt integralmente.
9. Atualizar ROADMAP.md e PROJECT_STATE.md.
10. Auditar consistência, segurança e ausência de duplicações.

Verificar a viabilidade técnica consultando somente documentação oficial pertinente ou recursos locais disponíveis. Não iniciar pesquisas extensas.

Derivar o estado de sincronização das evidências do Git, evitando afirmações desatualizadas sobre publicação.

## Restrições

- Não criar agentes ou skills.
- Não instalar dependências.
- Não implementar orquestrador próprio.
- Não implementar controles complexos nesta sessão.
- Não depender de materiais da v1.
- Não iniciar a etapa 07.
- Não executar commit ou push.
- Evitar raciocínio redundante.

Apresente relatório curto utilizando as tags aprovadas. Identifique especificamente mecanismos não testados e aguarde aprovação humana.
