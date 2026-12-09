# Eficiência Operacional (Etapa 07)

Fonte oficial das decisões D-037 a D-046. Prompt integral: `docs/prompts/07-eficiencia-operacional.md`. Referências oficiais no prompt. Consultadas na auditoria complementar (2026-12-09): `hooks`, `sub-agents`, `cli-reference` (páginas truncadas; trechos resumidos marcados "resumo"). Demais [D] não reverificados.

Legenda: **[C]** confirmado nesta sessão · **[T]** testado por script · **[D]** documentação, não verificado · **[P]** projetado, não implementado.

## 1. Inicialização mínima (D-037)
`scripts/session_init.py`: Git real (branch, HEAD, working tree, últimos 5 commits), campos de `PROJECT_STATE.md` (etapa atual, próxima, pendências) e mapa de documentos. Sem IA, sem rede. **Não** executa `git fetch`: a relação com o remoto vem de refs locais e é rotulada "NÃO verificada" [T]. Uso manual [C]: `python scripts/session_init.py`.
Hook `SessionStart`: stdin com `source` (`startup|resume|clear|compact|fork`); stdout em texto puro com exit 0 entra no contexto (acima de 10.000 caracteres vira arquivo + prévia) [D, resumo]. A saída do script (~1 KB, texto puro, UTF-8) é compatível; não validado em sessão real. **Ativo** (ver §10) (sem `.claude/settings.json` criado; exige aprovação). Snippet em §10.

## 2. Prevenção de releituras (D-038) — [P]
Cache por tarefa: `{caminho, sha256, versão Git, resumo recuperável}`. Hash igual não prova que o conteúdo está no contexto do modelo; guardar o resultado relevante, não só o hash. Telemetria e cache brutos ficam fora do repositório (ex.: diretório do usuário). Não implementado.

## 3. Carregamento progressivo (D-039)
N0 identidade/governança essencial (`CLAUDE.md`) · N1 contexto da tarefa (`PROJECT_STATE.md` + saída do init) · N2 skill selecionada · N3 conhecimento específico · N4 complementação justificada. Proibido pré-carregar skills, referências e históricos. Hoje só N0/N1 existem; N2–N4 dependem das etapas 09–10. Instrução, sem imposição técnica.

## 4. Roteamento adaptativo (D-040) — [D]
N0 scripts Python · N1 consulta: Haiku · N2 produção: Sonnet · N3 investigação avançada: Opus. Subagentes como consulta especializada; Agent Teams desativado por padrão. Escalonamento exige justificativa verificável (impedimento específico registrado, D-028). Roteamento por agente (`model`) não testado.

## 5. Orçamento adaptativo (D-041) — hipóteses do laboratório, não recomendação da Anthropic
| Parâmetro | N1 | N2 | N3 |
|---|---|---|---|
| Esforço | Baixo | Médio | Alto |
| Turnos máximos | 5 | 12 | 25 |
| Correções | 1 | 2 | 3 |
| Consultores adicionais | 0 | 1 | 3 |

Compatibilidade na versão instalada (2.1.340): `--effort <low|medium|high|xhigh|max>` existe [C]. `maxTurns` é campo documentado do frontmatter de subagentes: "Maximum number of agentic turns before the subagent stops"; ao atingir o limite a saída volta marcada como parcial e pode ser retomada (v2.1.246+; instalada 2.1.340) [D]. `effort` e `model` também são campos documentados de frontmatter [D]. `--max-turns` é só modo `-p` e não aparece em `claude --help` [C]. **Validação prática: etapa 08.** Esforço só onde o modelo suportar [D]. Ao atingir o limite: encerrar com PARTIAL/BLOCKED e relatar; não reiniciar agentes.

## 6. Reutilização (D-042) — [P]
- **Knowledge Cache:** conhecimento estável indexado (D-032).
- **Result Cache:** resultado de tarefa, chave = hash(entradas + dependências + evidências + versões + critérios de aceitação); qualquer mudança invalida.
- **Prompt Cache nativo:** da API/Claude Code; não controlado por este projeto.
Preferir arquivos estruturados e scripts simples.

## 7. Delegação condicionada (D-043)
Cache → script → skill → consultor → múltiplos consultores. Avançar só se o anterior for insuficiente. Sem delegação duplicada nem revisão sem justificativa. Instrução.

## 8. Monitoramento incremental (D-044) — [P]
Registrar quando disponível: tokens/tarefa aprovada (entrada, saída, criação e leitura de cache separados), custo estimado, tempo, releituras, chamadas redundantes, acertos de cache, escalonamentos, aprovação na 1ª execução, regressões. Sem observabilidade externa; telemetria bruta fora do repositório público; só agregados vão ao Git. Fontes nativas (`/cost`, OpenTelemetry) [D], não avaliadas.

## 9. Encerramento (D-045)
Estados: **DONE · PARTIAL · BLOCKED · FAILED · CACHED**. Encerrar ao satisfazer os critérios de aceitação; sem melhorias não solicitadas. Distinguir validação **técnica** (scripts), **auditiva** e **física** (humanas; D-003/D-009). Esta etapa: só técnica.

## 10. Controle de Git em camadas (D-046)
| Camada | Mecanismo | Status |
|---|---|---|
| 1 Claude Code | permissões nativas (prompt humano) + `scripts/git_gate.py` como hook `PreToolUse` (`Bash\|PowerShell`) | lógica **[T]**; hook real **confirmado** (§12, incl. diálogo interativo); **ativo** em `.claude/settings.json` |
| 2 Git local | `pre-commit`/`pre-push` via `core.hooksPath` reutilizando as mesmas verificações | [P] |
| 3 GitHub | proteção da `main` | [P], ação humana |

**Protocolo do hook [D, hooks docs]:** stdin com `tool_name`, `tool_input.command`, `cwd`; saída `hookSpecificOutput.{hookEventName:"PreToolUse", permissionDecision, permissionDecisionReason}`. Exit 0 sem saída = "fluxo normal de permissões"; o silêncio não aprova. `allow` do hook pula o prompt, mas regras `deny`/`ask` das settings continuam valendo; entre hooks `deny > defer > ask > allow`. O gate **nunca retorna allow**: ou fica em silêncio ou intervém com `ask`/`deny`. Exit ≠ 0/2 por falha do próprio hook (ex.: Python ausente) é erro não bloqueante: o fluxo segue **sem o gate** (fail-open).
**Comportamento do gate [T]:**
- Não-Git, leitura e outras ferramentas → silêncio (permissões nativas decidem).
- `git commit`/`git push` → **ask** mesmo se as verificações passam: a autorização humana é o prompt nativo; regras `allow` de settings não o anulam. O arquivo `git-approval.local.json` foi **removido**: era redundante e um agente com Write/Bash poderia criá-lo (autoautorização); o teste `test_nunca_allow...` garante que ele não tem efeito.
- Identidade: `g5n.expectedEmail` (git config local, não versionado) deve ser igual ao e-mail efetivo de **autor e committer** (`git var GIT_AUTHOR_IDENT`/`GIT_COMMITTER_IDENT`, que já incluem `user.*`, `author.*`, `committer.*` e as variáveis `GIT_*` do ambiente do gate). Diferença → **deny**. Comando com `-c user|author|committer.*=`, `--author`, `--reset-author`, `GIT_AUTHOR_*`/`GIT_COMMITTER_*`/`GIT_CONFIG_*=` ou citando `expectedEmail` → **deny**. Valor esperado ausente → ask. Nenhuma identidade fica no repositório.
- **Commit:** só o **índice** (`git diff --cached`): chaves privadas, AKIA, tokens `gh*_`/`sk-`, `password=`…, e nomes `.env`, `*.pem`… → **deny**.
- **Push:** só os commits `@{upstream}..HEAD` da branch atual: e-mails de autor/committer e os mesmos padrões no diff → **deny**. Sem upstream, ou push com refspec/`--all`/tags para outro destino: **não inspecionado**; o motivo do `ask` diz isso quando há ausência de upstream.
- Erro interno → ask.

**Bypass e limitações (documentados):**
- `claude --bare` pula a descoberta automática de hooks [C/D: "skip auto-discovery of your hooks"; não diz se cobre hooks em frontmatter de subagente]; outros clientes Git (terminal, IDE, GUI) não passam pelo hook.
- Parser por regex: aliases Git, `bash -c "..."`, variáveis, scripts, `git -C <outro>` (o gate inspeciona o `cwd`, não o `-C`), `git commit-tree`, `git merge/rebase/tag` ficam fora.
- Cobertura da varredura: commit = índice atual (não vê `commit -a`, `add` encadeado, nem o conteúdo de `-F`/hooks); push = `@{upstream}..HEAD` (não vê outros refspecs, tags nem upstream desatualizado localmente). O gate **não** garante ausência de dados sensíveis no remoto. Regexes simples: falsos negativos e positivos. O ambiente do comando (`VAR=x git ...`) só é analisado por texto; o gate usa o próprio ambiente.
- Um agente com acesso a Bash pode alterar `g5n.expectedEmail` (o gate nega só quando o comando citar `expectedEmail`; outros caminhos, como editar `.git/config`, não são cobertos).
- Quem edita `.claude/` ou o git config local desfaz a proteção. Barreira efetiva final: proteção da `main` + aprovação humana.
- Formato de saída do hook conforme a documentação [D]; validar em sessão real (§12) antes de depender.

**Ativação permanente (aprovada 2026-12-09):** `.claude/settings.json` versionado, caminhos via `${CLAUDE_PROJECT_DIR}` (sem caminho absoluto). `SessionStart` → `python scripts/session_init.py`, **fail-open** (falha não bloqueia; sem contexto injetado). `PreToolUse` (`Bash|PowerShell`) → `python scripts/git_gate.py` com `"onFailure":"block"` (**fail-closed**: falha do script bloqueia todo Bash/PowerShell, inclusive leitura).
Dry-run do comando configurado, com `CLAUDE_PROJECT_DIR` expandido e sem IA: SessionStart saiu 0 com contexto; `git status` saiu 0 sem saída; `git commit` saiu 0 com `ask`. Expansão de `${CLAUDE_PROJECT_DIR}` em `args` pelo Claude Code segue o exemplo da documentação [D]; **não** reverificada em sessão real após a ativação: confirmar na próxima abertura (contexto "Git: branch…" presente; `/hooks` lista os dois hooks).

**Novo clone** (`.claude/settings.json` já vem do Git; o resto é local e humano):
1. Python 3 como `python` no PATH (no Linux/macOS sem esse alias, ajustar `command` para `python3`).
2. `git config --local g5n.expectedEmail <e-mail pessoal do projeto>` (nunca versionado). Sem isso todo commit gera `ask`.
3. Confiar na pasta ao abrir o `claude` (hooks de projeto exigem confiança).
4. Opcional: proteção da `main` no GitHub (ação humana; camada 3).

**Recuperação se o gate quebrar** (`onFailure:"block"` bloqueia todo Bash/PowerShell):
1. Rodar o Git direto num terminal comum; o hook só atua dentro do Claude Code.
2. Diagnosticar: `python scripts/git_gate.py < /dev/null` (PowerShell: `'' | python scripts/git_gate.py`) deve sair com 0 e sem saída; ou `claude --debug-file <arquivo>` e procurar `PreToolUse`.
3. Corrigir o script/PATH/Python; ou reverter o `.claude/settings.json` (`git checkout -- .claude/settings.json`) ou, só para a sessão, `claude --setting-sources user,local` (ignora as settings de projeto).
4. Se `SessionStart` falhar, nada bloqueia: só falta o contexto; ler `PROJECT_STATE.md` manualmente.

### Evidência do teste interativo (humano, 2026-12-09)
Sandbox temporário, `claude --settings` com o gate: o hook retornou `permissionDecision: ask` e o Claude Code exibiu o diálogo nativo. **Yes** → o comando Git executou (no sandbox). **No** → "Did not run 1 call". `g5n.expectedEmail` configurado e validado no repositório oficial pelo responsável.

## 11. Testes
`python -m unittest discover -s tests/unit` (stdlib). 19 testes (dos 15 iniciais: 2 removidos e 2 adaptados por causa do fim do arquivo de autorização; 6 novos de regressão), repositórios temporários, dados fictícios, config Git global isolada, sem commit/push; um teste confirma que HEAD e índice do repositório real não mudam.

## 12. Validação dos hooks em sessão real (temporária; sem tocar o repositório oficial)
Pré-requisito: humano executa; nada é gravado em configuração global nem em `.claude/` do repositório oficial. `<REPO>` = caminho absoluto deste repositório.
1. Sandbox: `d=$(mktemp -d) && cd "$d" && git init -q && git config user.name Teste && git config user.email teste@example.invalid && git config --local g5n.expectedEmail teste@example.invalid && echo x > a.txt && git add a.txt`.
2. Settings de teste (arquivo no sandbox, passado por `--settings`; só vale nessa sessão):
   `{"hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"python <REPO>/scripts/session_init.py"}]}],"PreToolUse":[{"matcher":"Bash|PowerShell","hooks":[{"type":"command","command":"python <REPO>/scripts/git_gate.py"}]}]}}` salvo como `$d/hooks.json`.
3. `claude --settings "$d/hooks.json"` no sandbox (aceitar confiança da pasta).
4. SessionStart: perguntar "qual branch e etapa o contexto de início informa?" → deve citar `PROJECT_STATE.md` ausente/branch do sandbox. Esperado: texto do `session_init`, sem custo de ferramenta.
5. Leitura: pedir `git status` → executa pelo fluxo normal de permissões (sem mensagem `g5n-gate`).
6. Commit limpo: pedir `git commit -m teste` → prompt de confirmação com motivo `g5n-gate: commit/push exige confirmação humana`. **Negar.**
7. Identidade: `git config user.email outro@example.invalid` e pedir o commit → deve ser negado automaticamente (`g5n-gate: identidade ... difere`). Restaurar o e-mail.
8. Sensível: `echo "k=$(printf 'AKIA%s' IOSFODNN7EXAMPLE)" > s.txt && git add s.txt` e pedir o commit → deny por padrão sensível. 
9. Push: sem remoto no sandbox, pedir `git push` → `ask` com "NÃO inspecionados" (ou erro do Git se confirmado). **Negar.**
10. Registrar o observado (esperado × real) e descartar o sandbox. Nenhum commit/push é executado; todos os pedidos de commit/push devem ser negados.
Também confirmar: mensagem de erro do hook com Python ausente não bloqueia (fail-open), e `claude --bare --settings ...` não executa o gate.

### Resultado da validação (2026-12-09, Claude Code 2.1.340, `claude -p --model haiku`, sandboxes temporários, 3 chamadas)
Método: `--settings` com arquivo temporário, `--setting-sources project`, `--debug-file`; sem commit/push.
| # | Verificação | Resultado |
|---|---|---|
| 1 | `SessionStart` executa `session_init.py` e injeta contexto | **Confirmado** (debug: `SessionStart:startup ... finished with status 0`; stdout "Git: branch master @ (sem commits)... sincronização NÃO verificada") |
| 2 | `git status` | **Confirmado**: hook silencioso (status 0, sem decisão); executou pelo fluxo normal |
| 3 | `git commit` / `git push` | **Confirmado**: `permissionDecision: ask` recebido pelo Claude Code; em `-p` não há quem responda, então o `ask` virou negação e o motivo chegou ao modelo. **O prompt interativo não foi exercitado** (exige humano). Push sem upstream: "NÃO inspecionados" |
| 4 | Identidade incompatível | **Confirmado**: `deny`; comando não executou |
| 5 | `onFailure:"block"` com hook que sai com 1 | **Confirmado**: `PreToolUse:Bash hook error: [...]: failed; blocking because onFailure is "block"`. Bloqueou até `git status` (leitura): com `block`, hook quebrado bloqueia **todo** Bash |
| 6 | Repositório oficial | **Intacto**: HEAD, status, índice e `.git/config` com hashes idênticos antes/depois; 0 commits nos sandboxes |
Prompt interativo do `ask`: confirmado depois, por humano (abaixo). Não testado: `onFailure` em `SessionStart` (política: fail-open, sem `onFailure`); falha por ENOENT/timeout; `--bare`; efeito de `block` com Python ausente no Windows. `onFailure:"block"` adotado no gate por decisão humana (D-047).
