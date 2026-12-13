---
name: g5n-audio-analyzer
description: Analisa offline arquivos WAV (formato, pico e RMS em dBFS por canal, fator de crista, indício de saturação, espectro por FFT e distribuição de energia por faixa, SHA-256) e compara duas gravações A/B classificando a comparação como tecnicamente válida, limitada ou não verificável. Use para medir áudio com condições registradas; nunca para dizer qual timbre é melhor.
---
# g5n-audio-analyzer

## Responsabilidade
Medições reproduzíveis de WAV locais e verificação de comparabilidade A/B. Somente leitura; não acessa a pedaleira, não grava áudio, não faz julgamento estético. Script: `scripts/g5n_audio.py` (**requer NumPy**, D-082: use o Python do `.venv`; Windows `.venv/Scripts/python`, Linux/macOS `.venv/bin/python`).

## Quando usar
Caracterizar uma gravação (`analyze`) ou comparar duas (`compare`) quando há condições experimentais conhecidas. Não use para LUFS, THD, true peak ou resposta em frequência calibrada (não implementados) nem para concluir "melhor/pior".

## Entrada
`analyze ARQ.wav` · `compare A.wav B.wav [--conditions ARQ.json]` · opções `--fft-size N` (potência de 2 ≥ 256; padrão 8192), `--max-mb N`, `--out F`.
Formatos: WAV PCM inteiro 8/16/24/32 bits e float 32/64 bits (inclusive EXTENSIBLE); outros são **recusados** com erro claro.
Condições (JSON, informadas por quem mediu): `same_input_signal` (bool), `variable_under_test` (texto), `repetitions` (inteiro), `gain_matched` (bool), `notes`.

## Saída
JSON (`schemas/audio-report.schema.json`, `schemas/audio-comparison.schema.json`). Por canal: pico e RMS (linear e **dBFS**, 0 dBFS = fundo de escala; float: 1,0), fator de crista, DC, `silent`, `saturation` (amostras no limite do formato, maior sequência, `possible_saturation` = indício, **não prova de clipping no processamento original**), espectro (Hann, Welch 50%): frequência dominante, centroide, rolloff 95%, energia por faixa (fração e dB re total), resolução em Hz. `file.sha256` e `limitations` sempre presentes.
Comparação: `checks[]` (taxa, canais, formato/unidade, duração, ganho, alinhamento, saturação, condições, repetições) e `classification`:
- **TECNICAMENTE_VALIDA**: todos os checks passam (entrada igual declarada, ≥3 repetições, ganho ≤1 dB, deslocamento ≤1 ms…).
- **LIMITADA**: ao menos um limite (taxas/canais/duração/ganho/alinhamento/saturação/repetições); as deltas B−A seguem rotuladas.
- **NAO_VERIFICAVEL**: silêncio, condições ausentes ou `same_input_signal` não verdadeiro; sem deltas.
`conclusion_allowed` é sempre `false`: as medições descrevem diferenças, não preferência (D-009).

## Erros
Exit `2` + stderr: arquivo ausente/ilegível, não-WAV, formato não suportado, truncado sem amostras, condições malformadas. Exit `3`: NumPy ausente. Truncamento parcial vira `warnings`.

## Critérios
- Unidade explícita em todo nível (dBFS), nunca "dB" solto.
- Mesma entrada ⇒ mesma saída (valores arredondados); hash do arquivo registrado.
- Se não puder executar o script, diga que a análise é manual e **não verificada**.

## Exemplo
Execute a partir da **raiz do repositório**, com o comando literal (`python scripts/…`, usando o Python do `.venv`; sem `cd`). Arquivos sintéticos.
```
python scripts/g5n_audio.py analyze tests/fixtures/audio/sine_1k_a.wav
python scripts/g5n_audio.py compare tests/fixtures/audio/sine_1k_a.wav tests/fixtures/audio/sine_1k_b.wav --conditions tests/fixtures/audio/conditions.json
```
O 1º dá pico −6,02 dBFS, RMS −9,03 dBFS, crista 3,01 dB, dominante ≈1 kHz. O 2º dá `LIMITADA` (ganho −6 dB entre A e B), sem veredito de qualidade.

## Integração com agentes (honesta)
Nenhum agente tem `Bash` nem NumPy no ambiente: **nenhum executa este script hoje**, e o perfil PRODUCER não foi ativado (`AGENT_SPEC.md` §18). O audio-engineer pode receber o relatório JSON em `refs` (viável, não testado com modelo). Invocação pelo diretor: etapa 11.
