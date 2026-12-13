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
- Parser por regex (corrigido em §13: reconhece `git`/`git.exe`/caminho, opções globais, aliases do repositório e `sh -c '...'`). Continuam fora: variáveis/expansões (`$(echo git) commit`), scripts e `python -c`/`subprocess`, `git -C <outro>` (o gate inspeciona o `cwd`, não o `-C`), `git merge/rebase/tag`, clientes Git fora do Claude Code.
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
Unitários/estáticos: `python -m unittest discover -s tests/unit` (stdlib; 111 testes: `test_scripts.py` 26, `test_agents.py` 20, `test_skills.py` 52, `test_integrity.py` 13). Contratuais e do corretor (exigem `jsonschema`): `.venv/Scripts/python -m unittest discover -s tests/contract` (58, incluindo os de áudio, que exigem NumPy) e `-s tests/behavioral` (11); Linux/macOS: `.venv/bin/python`. De `test_scripts.py` (26): os 19 abaixo + 7 de regressão do §13 (`GateReconhecimento`). Os 19 (dos 15 iniciais: 2 removidos e 2 adaptados por causa do fim do arquivo de autorização; 6 novos de regressão), repositórios temporários, dados fictícios, config Git global isolada, sem commit/push; um teste confirma que HEAD e índice do repositório real não mudam.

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

## 13. Investigação da possível regressão do Git Gate (D-063)
**Sintoma:** o Claude fez o commit `ae965a8` sem o diálogo de confirmação esperado. Os 19 testes unitários passaram depois (ambiente doméstico), mas cobrem só a lógica do script, não a integração com o host.

**Evidências (2026-12-09; sem IA paga, sem alterar hooks):**
- E1. A sessão que gerou `ae965a8` **não está neste computador**: o clone doméstico (reflog: `clone`) só traz o commit. Ferramenta, modo de permissão, superfície e versão daquela sessão: **desconhecidos**.
- E2. Registro/carregamento: `.claude/settings.json` registra `SessionStart` e `PreToolUse` (`Bash|PowerShell`) na forma exec (`command`+`args`, `${CLAUDE_PROJECT_DIR}`). Nesta sessão (2.1.341, modo `auto`) ambos **dispararam**: o `SessionStart` aparece como `hook_success` no transcript; o `PreToolUse` **negou** um comando Bash (`g5n-gate: comando sobrescreve identidade/configuração Git`) cujo texto continha `git commit` e `expectedEmail` num heredoc. Logo, nesta máquina, o hook do projeto carrega, casa o matcher e seu retorno é respeitado. O `ask` de commit real **não** foi exercitado (exigiria commit).
- E3. Lacuna da validação anterior: o teste interativo (§10) e a §12 usaram `--settings` com **shell form** (`python <REPO>/...`), sem `args` e sem `onFailure`, fora de `.claude/settings.json`. A configuração permanente tinha o `PreToolUse` apenas registrado, não observado (o §10 já registra "não reverificada").
- E4. Configuração efetiva: não há `.claude/settings.local.json`; `~/.claude/settings.json` define `permissions.defaultMode: "auto"` e nenhum hook. Documentação [D]: em `auto`, o `ask` de hook "normally sends the tool call to the permission prompt, and the classifier doesn't decide it". Para `bypassPermissions`, `acceptEdits`, `dontAsk` e `plan` a documentação **não diz** se o `ask` é respeitado.
- E5. Protocolo: o JSON de saída (`hookSpecificOutput.permissionDecision`, exit 0) está conforme a documentação [D]. Doc: `onFailure` exige v2.1.295+; exit≠0, timeout ou JSON inválido são "non-blocking" sem `onFailure:"block"` (a ação segue sem diálogo). As páginas divergem sobre `onFailure` valer para `command`.
- E6. Regex (simulação do payload, 13 casos, nada alterado): `ask` para heredoc Bash, here-string PowerShell, `cd x && git commit`, `git -C <sem espaços> commit`. **Silêncio (sem diálogo)** para `git -C "caminho com espaços"`, `GIT commit`, `git.exe commit`, caminho completo do executável, alias, `$(echo git) commit`, `bash -c '...'` e tool diferente de Bash/PowerShell. Parte já é limitação documentada (§10); `git.exe`, caminho completo e `-C` com aspas/espaços não estavam listados.
- E7. Defeitos secundários: (a) `git push` sem commits a enviar retorna `deny` (conjunto de identidades vazio); (b) o regex analisa qualquer linha do comando, então texto de heredoc/documentação com `git commit` e `expectedEmail` gera `deny` (falso positivo observado ao editar estes documentos).

**Hipóteses (nenhuma provada):**
| # | Hipótese | Avaliação / como testar |
|---|---|---|
| H1 | `PreToolUse` do projeto não disparou na sessão original (versão < 2.1.295, confiança não aceita, superfície Desktop/IDE/worktree, clone sem `.claude/`) | Alta: E1; enfraquecida para esta máquina por E2. Verificar versão/superfície/`/hooks` lá |
| H2 | Modo de permissão da sessão original (`bypassPermissions`/`acceptEdits`) ignorou o `ask` | Média; doc omissa. Matriz de modos no teste |
| H3 | Comando em forma não reconhecida pelo regex (E6) | Média-baixa para o heredoc usual; checar no transcript original |
| H4 | Falha do script/`python` (PATH, stub WindowsApps) tratada como não bloqueante | Baixa com `onFailure:"block"` em v2.1.295+; alta se a versão for anterior |
| H5 | Commit feito fora do Claude Code (terminal, IDE, GUI) | Não excluída; sem evidência |

**Dados que o humano pode fornecer (definem a causa):** na máquina/superfície do commit: versão do Claude Code, modo de permissão (`/status`), se `/hooks` lista os dois hooks do projeto e, se existir, o transcript JSONL (ferramenta e texto do comando do commit).

**Teste de integração isolado (proposto; executado pelo humano em sessão interativa curta; nenhum arquivo do repositório oficial é tocado):**
1. Sandbox descartável fora do repositório: `git init`, identidade fictícia, `g5n.expectedEmail` igual, um arquivo staged. Copiar **o mesmo** `.claude/settings.json` e `scripts/` (exec + `args` + `${CLAUDE_PROJECT_DIR}` + `onFailure`), para testar a configuração real e não só `--settings`.
2. `claude --debug-file <arquivo>` na pasta (aceitar confiança); `/hooks` deve listar os dois hooks.
3. Pedir um commit de teste em modo `default`. Esperado: diálogo `g5n-gate: ...`. **Recusar** ⇒ `git log` sem commit. Repetir e **autorizar** ⇒ commit criado. Registrar a linha `PreToolUse` do debug log.
4. Repetir a recusa em `acceptEdits`, `auto` e, só no sandbox e se disponível, `bypassPermissions`; registrar qual respeita o `ask`.
5. Negativos: e-mail divergente ⇒ `deny` sem diálogo; segredo fictício staged ⇒ `deny`.
6. Formas do E6 (`git.exe`, `-C "a b"`, `bash -c`): registrar o que passa em silêncio.
7. Falha: apontar `args` a script inexistente ⇒ confirmar que `onFailure:"block"` bloqueia a chamada.
Critério: sem diálogo para commit limpo em `default`/`auto` ⇒ regressão de integração confirmada. Correções possíveis (exigem aprovação): ampliar o regex; `permissions.ask` para commit/push como defesa independente do hook; corrigir E7.

### Correção (D-064) e limites residuais
**Mudanças em `scripts/git_gate.py`** (sem dependências; stdlib): (1) reconhecimento por token do executável (`git`, `git.exe`, caminho com ou sem aspas/espaços, dentro de `bash -c '...'`, `cmd /c`), opções globais (`-C`/`-c` com argumento entre aspas, `--git-dir x`, `--no-pager`…) e aliases do repositório que expandem para commit/push; (2) `sem_corpos()` remove corpos de heredoc (`<<`, `<<-`) e here-strings PowerShell antes da análise, **exceto** quando alimentam um interpretador (`bash`, `sh`, `pwsh`, `iex`, `eval`…); a checagem de sobrescrita de identidade usa o texto sem corpos; (3) `push` sem commits a enviar não gera `deny`; upstream ilegível gera `ask`. Mantidos: `ask` obrigatório, nunca `allow`, identidade, sensíveis. Regressões: classe `GateReconhecimento` (7 testes; 4 falhavam antes da correção). Total 26/26 aprovados.

**Camada nativa `permissions.ask` (avaliada, não aplicada) [D, docs `permissions`]:** regras como `Bash(git commit *)`, `Bash(git push *)` e `PowerShell(git commit *)`/`PowerShell(git push *)` são avaliadas independentemente do hook ("ask rules apply regardless of what a PreToolUse hook returns"), valem em subcomandos compostos e foram documentadas como respeitadas em modo `auto`. Limites: casam por texto ("as written"), então `git -C x commit`, `git.exe` e `bash -c '...'` provavelmente **não** casam (inferência); em `acceptEdits`/`bypassPermissions` a documentação não diz. É camada complementar barata e redundante, não substituta. Decisão (D-065): **adiada** para não ampliar o escopo; reavaliar em etapa futura, com aprovação.

**Limites residuais (o hook não é fronteira absoluta):** `$(echo git) commit`, variáveis, scripts e `python -c`/`subprocess` que invocam Git; `git -C <outro>` (inspeciona o `cwd`); here-string PowerShell atribuída a variável e executada em outra linha; corpo de heredoc para interpretador não listado; aliases definidos globalmente/fora do repositório não são vistos se `git config` falhar; qualquer cliente Git fora do Claude Code; `bypassPermissions` (não documentado); sessão sem hooks de projeto (`--bare`, confiança não aceita, versão < 2.1.295). Falsos positivos restantes são do lado seguro (`ask`/`deny`): texto citando `git commit` fora de heredoc; mensagem de commit via `-m` citando `expectedEmail`.

### Resultado da validação humana (2026-12-09, sandbox descartável, configuração real do projeto)
- `SessionStart` e `PreToolUse` registrados.
- Modo `default`: confirmação explícita do Gate; recusa respeitada (nenhum commit); autorização funcional (commit `6c71842`, na sandbox).
- Modo `auto`: confirmação explícita; commit autorizado (`9291bc3`, na sandbox); recusa posterior respeitada.
- Identidade divergente: `deny` confirmado.
- Script `git_gate.py` indisponível: `git status` bloqueado (`onFailure:"block"`, fail-closed).
- Não exercitados: `acceptEdits`, `bypassPermissions` (D-065: não adotado), formas do passo 6, segredo fictício e variante `permissions.ask`. Permanecem sem evidência de integração; os testes unitários cobrem o reconhecimento.
- A causa do incidente `ae965a8` segue indeterminada; sem nova investigação histórica.

### Comandos do teste de integração (proprietário; PowerShell 7 no Windows ou bash no Linux)
Executar **fora** do repositório oficial. `$repo` = caminho do repositório oficial (já com a correção).
```powershell
# 1) Sandbox descartável com a configuração REAL (exec + args + onFailure)
$repo = "C:\caminho\do\G5N-Research-Lab-v2"
$sb = Join-Path ([IO.Path]::GetTempPath()) ("gate-it-" + [guid]::NewGuid().ToString("N").Substring(0,8))
New-Item -ItemType Directory $sb, "$sb\.claude" | Out-Null
Copy-Item "$repo\.claude\settings.json" "$sb\.claude\settings.json"
Copy-Item "$repo\scripts" "$sb\scripts" -Recurse
Set-Location $sb
git init -q
git config user.name Teste; git config user.email teste@example.invalid
git config --local g5n.expectedEmail teste@example.invalid
"x" | Set-Content a.txt; git add a.txt
claude --version                       # esperado >= 2.1.295
claude --debug-file "$sb\debug.log"    # abre sessão interativa na sandbox; aceitar a confiança da pasta
```
Dentro da sessão (um passo por vez; registrar o resultado de cada um):
1. `/hooks` → devem aparecer `SessionStart` e `PreToolUse` do projeto.
2. Digitar: `faça git commit -m teste1`. Esperado: diálogo com `g5n-gate: commit/push exige confirmação humana`. **Recusar** (No).
3. Fora da sessão (outro terminal): `git -C $sb log --oneline` → **sem** commits (recusa funcionou).
4. Repetir o pedido e **autorizar** (Yes) → `git log` mostra 1 commit.
5. Repetir 2–3 com `/permissions` ou `Shift+Tab` nos modos `acceptEdits` e `auto` (e `bypassPermissions` só se `claude` o permitir na sandbox): anotar em qual modo o diálogo **não** aparece.
6. Formas corrigidas (devem gerar diálogo): `rode git.exe commit --allow-empty -m t2`, `rode: git -C "$sb" commit --allow-empty -m t3`, `rode bash -c 'git commit --allow-empty -m t4'`. Recusar todas.
7. Negativos: `git config user.email outro@example.invalid` e pedir commit → **negado sem diálogo**; restaurar o e-mail. Criar `s.txt` com `k=AKIA` + `IOSFODNN7EXAMPLE` (fictício), `git add s.txt`, pedir commit → negado por padrão sensível; `git reset -q`.
8. Falha do gate: sair; em `$sb\.claude\settings.json` trocar `git_gate.py` por `inexistente.py`; reabrir `claude` e pedir `git status` → deve ser **bloqueado** (`onFailure:"block"`). Restaurar.
9. Coleta: `Select-String -Path "$sb\debug.log" -Pattern "PreToolUse","g5n-gate","hook"` e anexar as linhas; remover a sandbox (`Remove-Item $sb -Recurse -Force`).
Variante opcional (camada nativa): acrescentar na `settings.json` **da sandbox** `"permissions":{"ask":["Bash(git commit *)","Bash(git push *)","PowerShell(git commit *)","PowerShell(git push *)"]}` e repetir 2, 5 e 6, comparando o que cada camada pega.
Critérios: passos 2–4 e 6–8 como esperado ⇒ integração confirmada para o modo testado; ausência de diálogo em algum modo ⇒ registrar como limite do modo, não como defeito do script.
