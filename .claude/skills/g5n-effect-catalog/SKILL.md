---
name: g5n-effect-catalog
description: Consulta direcionada e offline do catálogo de efeitos da Zoom G5n (efeitos, parâmetros, unidades, faixas, custo DSP, fonte e classe de evidência) e detecção de inconsistências do catálogo. Use antes de afirmar qualquer dado de efeito ou parâmetro; nunca carregue o catálogo inteiro no contexto.
---
# g5n-effect-catalog

## Responsabilidade
Responder **uma consulta por vez** sobre o catálogo estruturado, com proveniência (fonte, página, sha256 do catálogo) e classe D-010. Somente leitura; não acessa a pedaleira; não pesquisa na web. Script: `scripts/g5n_catalog.py` (stdlib, determinístico).

## Quando usar
- Efeito, parâmetro, unidade, faixa ou custo DSP de um efeito → `effect` ou `param`.
- Descobrir um nome → `search`. Qualidade dos dados → `check`. Visão geral → `summary`.
- Não use para inferir fidelidade sonora, nem para dado ausente do catálogo (devolva lacuna ao research-specialist).

## Entrada
`--catalog ARQ.json` ou variável `G5N_CATALOG` (formato `g5n_fx_catalog/1`). O catálogo real vem de fora do repositório (D-061: licença/procedência pendentes); o repositório só traz uma fixture sintética. `--limits ARQ.json` opcional (bloco `limites`).
Subcomandos: `effect NOME` · `param NOME PARAMETRO` · `search TEXTO [--limit N]` · `check` · `summary`. Nomes exatos (maiúsculas contam); aceita `fx_id` e nome do chart.

## Saída
JSON (stdout). `status`: `found` · `not_found` (com `suggestion` só de maiúsculas, sem correção automática) · `outside_chain` (looper/rhythm) · `parameter_not_found`.
- `dsp.status`: `known` (valor + fonte) ou `unknown` (**valor nulo, nunca zero**, com `reason`).
- `source_label` = rótulo original da v1 (preservado); `validation` = sempre `documental`; `device_verified` = sempre `false`. CONFIRMADO da v1 é confirmação **pelo documento**, não prova física na G5n.
- `class`: mapeamento provisório do rótulo para D-010 (confirmado/provável/hipótese/desconhecido), sempre no sentido documental (D-079).
- `check`: `issues[{severity, code, where, message}]` (duplicatas, DSP sem fonte ou não inteiro, faixa invertida, resumo divergente…).
- Sempre `provenance{format, file, sha256, scale, source_ids}`.

## Erros
Exit `2` + `ERRO DE ENTRADA` em stderr (catálogo ausente/ilegível, nome vazio). Exit `1` só em `check` com erros. Exit `0` = consulta executada (inclusive `not_found`).

## Critérios
- Se não puder executar o script, diga que a análise é manual e **não verificada**; não a apresente como resultado da ferramenta.
- Resposta traz fonte e classe; lacuna é preservada, nunca preenchida.
- Mesma entrada + mesmo catálogo ⇒ mesma saída (testado).
- Dado do catálogo vale para o documento-fonte e firmware indicados; não verificado na pedaleira.

## Exemplo
Execute a partir da **raiz do repositório**, com o comando literal (`python scripts/…`; os scripts não ficam na pasta da skill; sem `cd`).
`export G5N_CATALOG=tests/fixtures/catalog/synthetic_catalog.json` (dados fictícios)
```
python scripts/g5n_catalog.py effect Alpha
python scripts/g5n_catalog.py param Gamma Level
python scripts/g5n_catalog.py search del --limit 5
python scripts/g5n_catalog.py check
```

## Integração com agentes (honesta)
Os cinco agentes têm só `Read/Grep/Glob` (sem `Bash`): **nenhum executa este script hoje**, e esta skill não está nos campos dos agentes. O uso é humano ou por pipeline; a invocação pelo diretor depende da orquestração da etapa 11 (e de decisão sobre permissões, §18 do `AGENT_SPEC.md`). Instruções de agente não equivalem a integração funcional.
