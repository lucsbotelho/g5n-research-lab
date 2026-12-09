# Prompt 03 — Bootstrap de Governança

Data: 2026-12-09 · Etapa: 03 do `ROADMAP.md` · Texto original integral abaixo.

---

# G5N Research Lab v2 — Bootstrap de Governança

Você está iniciando a segunda geração do G5N Research Lab, um projeto público e independente de pesquisa sobre a pedaleira Zoom G5n.

A v2 será construída do zero. Materiais da v1 poderão ser recuperados e incorporados posteriormente, mediante avaliação.

## Objetivo desta sessão

Estabelecer exclusivamente a governança e a memória operacional do projeto.

## Princípios obrigatórios

1. **Continuidade:** qualquer nova sessão deverá conseguir retomar o projeto sem depender de históricos de conversas.
2. **Economia:** minimizar consumo de tokens, carregamento de contexto, chamadas redundantes e documentação repetitiva.
3. **Integridade:** alterações destrutivas, exclusões significativas e mudanças arquiteturais exigem autorização humana.
4. **Versionamento:** decisões, instruções, agentes, skills e conhecimento deverão ser registrados no Git.
5. **Segurança:** o repositório é público. Não armazenar credenciais, informações pessoais, dados corporativos ou materiais proprietários sem autorização.

## Estrutura inicial

Criar:

- `CLAUDE.md` — instruções operacionais concisas.
- `ROADMAP.md` — planejamento preliminar.
- `PROJECT_STATE.md` — estado atual, pendências e próxima etapa.
- `DECISIONS.md` — registro das decisões aprovadas e suas justificativas.
- `.gitignore` — exclusão de arquivos locais, credenciais e temporários.
- `docs/governance/` — documentação de governança.
- `docs/prompts/` — registro dos prompts de implementação, incluindo este.

Preservar o README existente nesta etapa.

## Roadmap preliminar

1. Criação do repositório — concluída.
2. Preparação do ambiente local — concluída.
3. Governança e memória persistente — em execução.
4. Definição da missão do laboratório.
5. Planejamento funcional.
6. Arquitetura técnica.
7. Estratégia de economia de tokens.
8. Construção dos agentes.
9. Construção das skills.
10. Base de conhecimento.
11. Orquestração.
12. Validação prática.

## Protocolo de sessão

Na abertura:
- Verificar o estado do Git.
- Consultar o PROJECT_STATE.md.
- Carregar somente a documentação relevante à tarefa.

No encerramento:
- Atualizar o estado do projeto.
- Registrar novas decisões aprovadas.
- Identificar alterações e pendências.
- Preparar as alterações para revisão, commit e sincronização.

## Restrições desta etapa

- Não criar agentes ou skills.
- Não iniciar pesquisas externas.
- Não instalar dependências.
- Não antecipar decisões de etapas futuras.
- Não criar estruturas desnecessárias.
- Não executar commit ou push sem aprovação.
- Manter a documentação objetiva, em português, com nomenclatura técnica em inglês quando apropriado.

Ao concluir, apresentar um relatório conciso contendo os arquivos criados, decisões registradas, verificações realizadas e pendências.

Aguardar aprovação humana antes de avançar para a etapa 04.
