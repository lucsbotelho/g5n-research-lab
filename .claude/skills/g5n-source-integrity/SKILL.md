---
name: g5n-source-integrity
description: Verifica offline a integridade de um registro de fontes e afirmações (hashes SHA-256, IDs duplicados, referências ausentes, registros inconsistentes e proveniência/licença) como preparação da base de conhecimento. Use antes de aceitar propostas de conhecimento; não valida o conteúdo científico.
---
# g5n-source-integrity

## Responsabilidade
Conferir a consistência interna de um registro JSON de fontes e registros (`schemas/source-registry.schema.json`) e calcular hashes de arquivos. Somente leitura; não acessa a pedaleira. **Não** é a base de conhecimento definitiva (etapa 10) e não julga se uma afirmação é verdadeira. Script: `scripts/g5n_integrity.py` (stdlib).

## Quando usar
Antes de aceitar `result.proposals[]` do research-specialist ou de migrar fatos da v1: ids únicos, fontes existentes, hashes corretos, classe coerente com fonte/contradição/lacuna, licença e distribuição declaradas. Não use para checar parâmetros de efeitos (use `g5n-effect-catalog`).

## Entrada
`check REGISTRO.json [--root DIR] [--out F]` e `hash ARQ...`. Fonte: `id`, `kind` (original, transcription, interpretation, computation, measurement, secondary), `provenance.origin`, `license` (ou `pendente`), `distribution` (publico, privado, pendente), opcionais `file` (relativo à `--root`, sem `..`) e `sha256`. Registro: `id`, `claim`, `class`, `scope{model,firmware}`, `sources[{ref,kind,locator}]`, `contradictions[{with,note}]`, `gaps[]`.

## Saída
Relatório (`schemas/integrity-report.schema.json`): `ok`, `counts`, `issues[{severity, code, where, message}]`, `registry_sha256`, `limitations`. Erros: id repetido/mal formado, fonte ou contradição inexistente, hash mal formado ou divergente do arquivo, arquivo ausente ou fora da raiz, classe `confirmado` sem fonte original/medição ou com contradição, `hipótese` sem lacuna, escopo ausente, proveniência ou licença ausentes. Avisos: licença `pendente` (não publicar, D-062), hash ausente ou duplicado, contradição sem retorno. Informações: fonte não usada, distribuição não pública.

## Erros
Exit `0` sem erros · `1` com erros · `2` entrada inválida (JSON ilegível, estrutura sem `sources`/`records`, `--root` inexistente).

## Critérios
- Licença pendente nunca é tratada como publicável.
- Caminhos absolutos ou com `..` são recusados.
- Hash divergente é erro; hash ausente é aviso (integridade não verificável).
- Se não puder executar o script, diga que a análise é manual e **não verificada**.

## Exemplo
Execute a partir da **raiz do repositório**, com o comando literal (`python scripts/…`; sem `cd`). Dados sintéticos.
```
python scripts/g5n_integrity.py check tests/fixtures/knowledge/registry.json --root .
python scripts/g5n_integrity.py hash tests/fixtures/audio/sine_1k_a.wav
```
O 1º dá `ok: true` com avisos de hash ausente nas fontes documentais; o 2º imprime o SHA-256 do WAV (bate com o do registro).

## Integração com agentes (honesta)
Sem `Bash`, os agentes não executam o script: **nenhum executa hoje**. Pode ser rodado por humano ou pipeline sobre as propostas; a integração obrigatória no fluxo é da etapa 11 (D-075). Não há integração funcional declarada.
