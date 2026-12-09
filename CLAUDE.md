# G5N Research Lab v2

Projeto público e independente de pesquisa sobre a pedaleira Zoom G5n. Repositório **público**.

## Abertura de sessão
1. `git status` e `git log -n 5 --oneline`.
2. Ler `PROJECT_STATE.md`.
3. Carregar só a documentação relevante à tarefa. Não ler tudo.
4. `docs/prompts/` e `docs/governance/` **não** são carregados na abertura; ler só sob demanda.

## Encerramento de sessão
1. Atualizar `PROJECT_STATE.md`.
2. Registrar decisões aprovadas em `DECISIONS.md`.
3. Listar alterações e pendências.
4. Preparar para revisão. **Nunca** commit/push sem aprovação.

## Regras
- **Autorização humana** para: ações destrutivas, exclusões significativas, mudanças arquiteturais.
- **Segurança:** sem credenciais, dados pessoais, dados corporativos ou material proprietário.
- **Economia (D-005):** contexto mínimo; sem documentação repetitiva (referenciar, não duplicar); sem chamadas redundantes.
- **Escopo:** não antecipar decisões de etapas futuras; não criar estrutura sem necessidade.
- **Versionamento:** decisões, instruções, agentes, skills e conhecimento vivem no Git.
- Idioma: português; termos técnicos em inglês quando apropriado.

## Mapa
- `MISSION.md` — missão oficial.
- `ROADMAP.md` — etapas.
- `FUNCTIONAL_SPEC.md` — planejamento funcional (sob demanda; ler só a seção pertinente).
- `ARCHITECTURE.md` — arquitetura técnica (sob demanda; ler só a seção pertinente).
- `PROJECT_STATE.md` — estado e próxima etapa.
- `AGENT_SPEC.md` — especificação dos consultores (sob demanda; ler só a seção pertinente).
- `EFFICIENCY.md` — eficiência operacional, gate Git, limites (sob demanda; ler só a seção pertinente).
- `scripts/session_init.py` — estado Git + etapa em saída curta (`python scripts/session_init.py`); pode substituir a leitura manual da abertura.
- `DECISIONS.md` — decisões aprovadas.
- `docs/governance/` — princípios e gates (sob demanda).
- `docs/prompts/` — prompts de implementação, um por etapa (sob demanda).
