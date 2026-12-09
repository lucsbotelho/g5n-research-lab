# Governança

## Princípios
1. **Continuidade** — nova sessão retoma via `PROJECT_STATE.md`, sem histórico de chat.
2. **Economia** — carregar contexto mínimo; sem documentação repetitiva.
3. **Integridade** — destrutivo, exclusão significativa e mudança arquitetural exigem autorização humana.
4. **Versionamento** — decisões, instruções, agentes, skills e conhecimento no Git.
5. **Segurança** — repositório público; nada sensível.

## Protocolo de sessão
Definido em `CLAUDE.md` (fonte única). Não duplicar aqui.

## Gates
- Cada etapa do `ROADMAP.md` termina com relatório e aguarda aprovação humana.
- Commit e push só com aprovação explícita.

## Carregamento de contexto
Somente `CLAUDE.md` e `PROJECT_STATE.md` são lidos na abertura. Este diretório e `docs/prompts/` são lidos sob demanda.

## Fonte de verdade
Ver "Mapa" em `CLAUDE.md`.
