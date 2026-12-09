# Dicionário dos Artefatos de Resultados

Este diretório reúne os registros de execução, as planilhas comparativas em CSV/TSV, o relatório em R Markdown e o
gráfico gerado na reprodução do **Seismic** no conjunto `NQ-Splade`. Nenhum arquivo de saída deve ser editado
manualmente após a execução do pipeline.

## Planilhas de Dados (`csv/`)

Todos os arquivos de dados tabulares ficam em `resultados/csv/` e servem de entrada ou saída para a comparação em R.

### `csv/artigo_nq_splade.csv`

Contém as latências médias de referência publicadas na Tabela 1 do artigo original (`SPLADE on NQ`, busca com 1
*thread*).

| Campo | Tipo | Origem | Significado |
| -- | -- | -- | -- |
| `metodo` | `str` | Artigo (Tabela 1) | Nome do algoritmo avaliado (`SEISMIC`, `PyANN`, `GrassRMA`, `SparseIVF` ou `IOQP`) |
| `acuracia` | `int` | Artigo (Tabela 1) | Corte mínimo de `recall@10` em porcentagem (`90` a `97`) |
| `latencia_us` | `int` | Artigo (Tabela 1) | Latência média por consulta em microssegundos (`µs`) |

### `csv/grid_search.tsv`

Registra a saída bruta das 50 combinações executadas por `seismic/scripts/grid_search_only_accuracy.sh` sobre o índice
local `nq-splade.3500_0.5_0.15.index.seismic`.

| Campo | Tipo | Origem | Significado |
| -- | -- | -- | -- |
| `heap_factor` | `float` | Grade (`0.6` a `1.0`) | Fator multiplicativo aplicado ao limiar de poda dinâmica da *Min-Heap* |
| `query_cut` | `int` | Grade (`1` a `10`) | Quantidade de maiores coordenadas da consulta avaliadas na busca |
| `time` | `int` | `perf_inverted_index` | Latência média por consulta em `µs` (1 *thread*, `3.452` consultas) |
| `recall` | `float` | `seismic/scripts/accuracy.py` | Revocação `recall@10` em porcentagem frente ao gabarito exato (`groundtruth.tsv`) |

### `csv/reproducao_nq_splade.csv`

Consolida a menor latência local obtida em `grid_search.tsv` para cada corte de acurácia (`recall > acuracia`),
aplicando o mesmo filtro de `seismic/scripts/extract_results.py`.

| Campo | Tipo | Origem | Significado |
| -- | -- | -- | -- |
| `acuracia` | `int` | Corte (`90` a `97`) | Corte mínimo de `recall@10` em porcentagem |
| `latencia_us` | `int` | `grid_search.tsv` | Menor latência média obtida acima do corte, em `µs` |
| `heap_factor` | `float` | `grid_search.tsv` | Valor de `heap_factor` da configuração vencedora |
| `query_cut` | `int` | `grid_search.tsv` | Valor de `query_cut` da configuração vencedora |
| `recall` | `float` | `grid_search.tsv` | `recall@10` efetivo alcançado pela configuração vencedora (`%`) |

### `csv/comparacao_seismic.csv`

Tabela derivada gerada automaticamente por [comparar.Rmd](./comparar.Rmd) ao cruzar `artigo_nq_splade.csv` (linhas
`SEISMIC`) e `reproducao_nq_splade.csv`.

| Campo | Tipo | Fórmula | Significado |
| -- | -- | -- | -- |
| `acuracia` | `int` | Chave de junção | Corte mínimo de `recall@10` (`90` a `97`) |
| `artigo_us` | `int` | `artigo_nq_splade.csv` | Latência do **Seismic** publicada na Tabela 1 do artigo (`µs`) |
| `reproducao_us` | `int` | `reproducao_nq_splade.csv` | Latência medida na reprodução local (`µs`) |
| `heap_factor` | `float` | `reproducao_nq_splade.csv` | Parâmetro `heap_factor` da configuração local selecionada |
| `query_cut` | `int` | `reproducao_nq_splade.csv` | Parâmetro `query_cut` da configuração local selecionada |
| `recall` | `float` | `reproducao_nq_splade.csv` | `recall@10` efetivo da configuração local (`%`) |
| `diferenca_us` | `int` | `reproducao_us - artigo_us` | Diferença absoluta de latência em microssegundos |
| `razao` | `float` | `round(reproducao_us / artigo_us, 2)` | Razão entre latência local e latência do artigo |

## Registros de Execução (`logs/`)

Os arquivos `00_ambiente.log` a `08_comparacao_R.log` em `resultados/logs/` registram a saída padrão e de erro de cada
etapa do `executar_experimento.py`, acompanhada das métricas de `/usr/bin/time -v` (tempo decorrido, uso de CPU, pico de
memória residente e contagem de *swaps*).

| Arquivo | Etapa | Duração Medida | Pico de RAM Medido |
| -- | -- | -- | -- |
| `00_ambiente.log` | Validação do submódulo `1d57e20` e hardware | — | — |
| `01_compilacao.log` | `cargo build --release` (`target-cpu=native`) | `0,14 s` (nada a recompilar) | `32.024 kB` (`~0,03 GiB`) |
| `02_conversao.log` | `adaptador/convert_nq_streaming.py` (34 *shards*) | `5 min 24,97 s` | `3.962.996 kB` (`~3,78 GiB`) |
| `03_indice.log` | `build_inverted_index` (`3500 / 0.15 / 0.5`) | `14 min 32,03 s` | `14.736.396 kB` (`~14,05 GiB`) |
| `04_groundtruth.log` | `generate_groundtrouth` (busca exata *top-10*) | `2 min 08,73 s` | `2.705.928 kB` (`~2,58 GiB`) |
| `05_consulta.log` e `05_recall.log` | `perf_inverted_index` (`qc=5`, `hf=0.7`: `729 µs`/consulta) e `accuracy.py` (`97,96%`) | `9,08 s` | `11.716.032 kB` (`~11,17 GiB`) |
| `06_grid_search.log` | `grid_search_only_accuracy.sh` (50 pontos) | `6 min 55,67 s` | `11.717.256 kB` (`~11,17 GiB`) |
| `07_extract_results.log` | `extract_results.py` sobre `grid_search.tsv` | — | — |
| `08_comparacao_R.log` | Renderização de `comparar.Rmd` via Pandoc | — | — |

## Relatório e Gráfico em R

- [comparar.Rmd](./comparar.Rmd): fonte em R Markdown que calcula `comparacao_seismic.csv` e gera o relatório e o
  gráfico.
- [comparacao_nq_splade.md](./comparacao_nq_splade.md): relatório GFM renderizado com tabelas comparativas e resumo
  estatístico descritivo.
- [comparacao_nq_splade.png](./comparacao_nq_splade.png): gráfico em escala logarítmica das curvas `SEISMIC (artigo)`,
  `SEISMIC (reprodução)` e `PyANN (artigo)`.
- [comparacao_rodadas.md](./comparacao_rodadas.md): comparação desta execução com a anterior, guardada em
  `resultados-v1/` (tempos por etapa, SHA-256 dos artefatos, recall da grade e latência por corte).
