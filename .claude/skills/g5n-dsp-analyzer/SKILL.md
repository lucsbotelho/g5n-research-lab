---
name: g5n-dsp-analyzer
description: Calcula offline o custo DSP de uma cadeia de efeitos da Zoom G5n a partir do catálogo, diferenciando custos conhecidos, estimados e desconhecidos; só declara total quando há dados suficientes. Regra central: custo desconhecido não é zero. Use para qualquer conta de DSP.
---
# g5n-dsp-analyzer

## Responsabilidade
Somar custos DSP **somente quando conhecidos**, classificar cada custo (conhecido, estimado, desconhecido) e sinalizar quando o total não pode ser determinado. Refatora a calculadora da v1. Script: `scripts/g5n_dsp.py` (stdlib). Somente leitura; não acessa a pedaleira. Estimativas nunca são apresentadas como medição ou dado da G5n.

## Quando usar
Conta de DSP e contagem de módulos de uma cadeia, para um firmware. Não use para afirmar que "funciona" (soma ≤ limite é condição necessária, não suficiente).

## Entrada
`--catalog`/`G5N_CATALOG`; `--firmware V` (omitido = ausente); `--effects NOME...` e/ou `--chain ARQ.json` (lista de nomes ou `{effect, estimated_dsp, basis}`; estimativa exige `basis`). Limites vêm do bloco `limites` do catálogo, **por firmware**; sem extrapolar de outro firmware.

## Saída
JSON (`schemas/dsp-report.schema.json`): `costs[]` (`known` com fonte, `estimated` com base, `unknown`, `outside_chain` para looper/rhythm, `nonexistent`); `known_sum`; `estimated_sum`; `unknown[]`; `total{status, value, lower_bound}` — **determinado** (todos conhecidos), **estimado** (inclui estimativas rotuladas) ou **indeterminado** (`value` nulo; `lower_bound` = só o conhecido, não é o total); `dsp_limit`, `max_modules`, `margin`; `verdict`:
- `INCOMPATIVEL_DOCUMENTADO`: módulos > máximo documentado, ou soma **conhecida** > limite (um limite inferior já excedido basta; estimativa não prova excesso).
- `INDETERMINADO`: há desconhecido/estimado/inexistente/looper, ou limite não documentado para o firmware.
- `DENTRO_DO_LIMITE_ARITMETICO`: tudo conhecido e soma ≤ limite (inclusivo).
Sempre `messages`, `warnings` e `provenance`.

## Erros
Exit `2` + stderr: cadeia vazia, nome inválido, estimativa sem `basis`/negativa, firmware não texto, catálogo ilegível. Veredito qualquer ⇒ exit `0`.

## Critérios
- Se não puder executar o script, diga que a análise é manual e **não verificada**; não a apresente como resultado da ferramenta.
- Nunca somar desconhecido como 0; nunca declarar total sem dados.
- Estimativa rotulada e separada; custo conhecido do catálogo não é sobrescrito.
- Repetição de efeito conta como módulo e soma de novo.

## Exemplo
Execute a partir da **raiz do repositório**, com o comando literal (`python scripts/…`; os scripts não ficam na pasta da skill; sem `cd`).
`export G5N_CATALOG=tests/fixtures/catalog/synthetic_catalog.json`
```
python scripts/g5n_dsp.py --firmware 1.0 --effects Alpha Gamma
python scripts/g5n_dsp.py --firmware 1.0 --effects Alpha Beta
python scripts/g5n_dsp.py --firmware 1.0 --chain tests/fixtures/patches/example_chain.json
```
O 1º dá `DENTRO_DO_LIMITE_ARITMETICO` (42); o 2º, `INDETERMINADO` (Beta desconhecido; limite inferior 12); o 3º, total `estimado`.

## Integração com agentes (honesta)
Os agentes não têm `Bash`: não executam o script. O diretor só poderá encadeá-lo com a orquestração da etapa 11; o tone-engineer continua propondo custos como `"desconhecido"` até lá. Nenhuma integração funcional é declarada.
