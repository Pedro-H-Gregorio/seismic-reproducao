# Dicionário dos Artefatos de Resultados

Este diretório reúne os registros de execução, as planilhas comparativas em CSV/TSV, o relatório em R Markdown e o
gráfico gerado na reprodução do **Seismic** no conjunto `NQ-Splade`. Nenhum arquivo de saída deve ser editado
manualmente após a execução do pipeline.

## Dados Coletados (`dados-coletados/`)

Todos os arquivos de dados tabulares ficam em `resultados/dados-coletados/`. Os de medição são gravados pelos
experimentos e os `comparacao_*.csv` são derivados e gravados pelo `comparar.Rmd`.

### `dados-coletados/artigo_nq_splade.csv`

Contém as latências médias de referência publicadas na Tabela 1 do artigo original (`SPLADE on NQ`, busca com 1
*thread*).

| Campo | Tipo | Origem | Significado |
| -- | -- | -- | -- |
| `metodo` | `str` | Artigo (Tabela 1) | Nome do algoritmo avaliado (`SEISMIC`, `PyANN`, `GrassRMA`, `SparseIVF` ou `IOQP`) |
| `acuracia` | `int` | Artigo (Tabela 1) | Corte mínimo de `recall@10` em porcentagem (`90` a `97`) |
| `latencia_us` | `int` | Artigo (Tabela 1) | Latência média por consulta em microssegundos (`µs`) |

### `dados-coletados/grid_search.tsv`

Registra a saída bruta das 50 combinações executadas por `seismic/scripts/grid_search_only_accuracy.sh` sobre o índice
local `nq-splade.3500_0.5_0.15.index.seismic`.

| Campo | Tipo | Origem | Significado |
| -- | -- | -- | -- |
| `heap_factor` | `float` | Grade (`0.6` a `1.0`) | Fator multiplicativo aplicado ao limiar de poda dinâmica da *Min-Heap* |
| `query_cut` | `int` | Grade (`1` a `10`) | Quantidade de maiores coordenadas da consulta avaliadas na busca |
| `time` | `int` | `perf_inverted_index` | Latência média por consulta em `µs` (1 *thread*, `3.452` consultas) |
| `recall` | `float` | `seismic/scripts/accuracy.py` | Revocação `recall@10` em porcentagem frente ao gabarito exato (`groundtruth.tsv`) |

### `dados-coletados/reproducao_nq_splade.csv`

Consolida a menor latência local obtida em `grid_search.tsv` para cada corte de acurácia (`recall > acuracia`),
aplicando o mesmo filtro de `seismic/scripts/extract_results.py`.

| Campo | Tipo | Origem | Significado |
| -- | -- | -- | -- |
| `acuracia` | `int` | Corte (`90` a `97`) | Corte mínimo de `recall@10` em porcentagem |
| `latencia_us` | `int` | `grid_search.tsv` | Menor latência média obtida acima do corte, em `µs` |
| `heap_factor` | `float` | `grid_search.tsv` | Valor de `heap_factor` da configuração vencedora |
| `query_cut` | `int` | `grid_search.tsv` | Valor de `query_cut` da configuração vencedora |
| `recall` | `float` | `grid_search.tsv` | `recall@10` efetivo alcançado pela configuração vencedora (`%`) |

### `dados-coletados/mrr_grid.tsv` e `mrr_exato.tsv`

Gravados por `executar_mrr.py` (`make run-mrr`) com os `qrels` de teste do BEIR NQ. O artigo não reporta MRR@10 nem
nDCG@10 para o NQ.

| Arquivo | Campos | Significado |
| -- | -- | -- |
| `mrr_grid.tsv` | `heap_factor`, `query_cut`, `mrr10`, `ndcg10`, `time`, `recall` | MRR@10 e nDCG@10 das 50 configurações do Seismic, com a latência e o recall da grade |
| `mrr_exato.tsv` | `mrr10`, `ndcg10` | Teto: o `top-10` exato do gabarito |

### `dados-coletados/pyanns_R32_L1000_busca.tsv` e `pyanns_R32_L1000_mrr.tsv`

Gravados por `executar_pyann.py` (`make run-pyann`) para o grafo `M = 32`, `ef_c = 1000`. A varredura de `ef_s` é a do
artigo (passo 5 até 100 e passo 10 até 400), com 1 *thread* e `budget = 0`.

| Arquivo | Campos | Significado |
| -- | -- | -- |
| `pyanns_R32_L1000_busca.tsv` | `ef`, `us`, `recall` | Latência média por consulta (`µs`, inclui o refinamento exato) e `recall@10` |
| `pyanns_R32_L1000_mrr.tsv` | `ef`, `us_por_consulta`, `recall10`, `mrr10`, `ndcg10` | Nova passagem de busca, com os 10 candidatos reordenados pelo produto interno exato |

Os arquivos `*_anterior.tsv` são a execução anterior do PyANN (mesmo *commit* e parâmetros); `make run-pyann RESTART=1`
os recria a partir dos resultados atuais antes de sobrescrevê-los. Os arquivos `rodada_anterior_nq_splade.csv`
(`acuracia`, `latencia_us`, `heap_factor`, `query_cut`) e `rodada_anterior_etapas.csv` (`log`, `tempo`, `ram_gib`)
guardam a rodada anterior do Seismic, extraída do antigo `comparacao_rodadas.md`.

### `dados-coletados/comparacao_seismic.csv`, `comparacao_pyanns_seismic.csv` e `comparacao_pyanns_seismic_mrr.csv`

Tabelas derivadas, gravadas pelo [comparar.Rmd](./comparar.Rmd). Nada nelas é editado à mão.

| Arquivo | Campos | Fórmula |
| -- | -- | -- |
| `comparacao_seismic.csv` | `acuracia`, `artigo_us`, `reproducao_us`, `heap_factor`, `query_cut`, `recall`, `diferenca_us`, `razao` | `diferenca_us = reproducao_us - artigo_us`; `razao = reproducao_us / artigo_us` |
| `comparacao_pyanns_seismic.csv` | `corte`, `seismic_us`, `ef`, `pyanns_us`, `pyanns_recall`, `razao`, `pyanns_artigo_us`, `seismic_artigo_us`, `razao_artigo` | PyANN: menor latência com `recall > corte`; `razao = pyanns_us / seismic_us` (1 casa decimal) |
| `comparacao_pyanns_seismic_mrr.csv` | `corte`, `seis_*`, `ef`, `pya_*` (`us`, `rec`, `mrr`, `ndcg`) | Seismic na configuração do corte; PyANN no mesmo `ef` da tabela de latência |

## Registros de Execução (`logs/`)

Os arquivos `00_ambiente.log` a `08_comparacao_R.log` em `resultados/logs/` registram a saída padrão e de erro de cada
etapa do `executar_conversao.py` (`01`, `02`, `04` e CSR) e do `executar_seismic.py` (demais), acompanhada das métricas
de `/usr/bin/time -v` (tempo decorrido, uso de CPU, pico de memória residente e contagem de *swaps*).

| Arquivo | Etapa | Duração Medida | Pico de RAM Medido |
| -- | -- | -- | -- |
| `00_ambiente.log` | Validação do submódulo `1d57e20` e hardware | — | — |
| `01_compilacao.log` | `cargo build --release` (`target-cpu=native`) | `0,14 s` (nada a recompilar) | `32.024 kB` (`~0,03 GiB`) |
| `02_conversao.log` | `adaptador/seismic/convert_nq_streaming.py` (34 *shards*) | `5 min 24,97 s` | `3.962.996 kB` (`~3,78 GiB`) |
| `03_indice.log` | `build_inverted_index` (`3500 / 0.15 / 0.5`) | `14 min 32,03 s` | `14.736.396 kB` (`~14,05 GiB`) |
| `04_groundtruth.log` | `generate_groundtrouth` (busca exata *top-10*) | `2 min 08,73 s` | `2.705.928 kB` (`~2,58 GiB`) |
| `05_consulta.log` e `05_recall.log` | `perf_inverted_index` (`qc=5`, `hf=0.7`: `729 µs`/consulta) e `accuracy.py` (`97,96%`) | `9,08 s` | `11.716.032 kB` (`~11,17 GiB`) |
| `06_grid_search.log` | `grid_search_only_accuracy.sh` (50 pontos) | `6 min 55,67 s` | `11.717.256 kB` (`~11,17 GiB`) |
| `07_extract_results.log` | `extract_results.py` sobre `grid_search.tsv` | — | — |
| `08_comparacao_R.log` | Renderização de `comparar.Rmd` via Pandoc | — | — |

## Relatório e Gráficos em R

O [comparar.Rmd](./comparar.Rmd) é o único gerador de tabelas, gráficos e Markdown de resultados. Rode `make relatorio`
na raiz (ou `make relatorio-container`, só com Docker).

- [comparar.md](./comparar.md): relatório GFM gerado, com Seismic x PyANN (latência, MRR@10, nDCG@10), Seismic x artigo
  (referência), custos de construção e comparação com a rodada anterior.
- `figuras/latencia_pyanns_seismic.png`: curvas de latência por acurácia, em escala log, do Seismic e do PyANN na
  reprodução e no artigo. É a figura usada no manuscrito.
- `figuras/mrr_ndcg_pyanns_seismic.png`: MRR@10 e nDCG@10 por corte, com o teto do `top-10` exato.
