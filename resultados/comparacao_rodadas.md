# Comparação entre a rodada anterior e a atual

## 1. Etapas (tempo de relógio, pico de RAM, código de saída)

| Log | anterior tempo | atual tempo | anterior RAM (GiB) | atual RAM (GiB) | anterior saída | atual saída |
| -- | -- | -- | -- | -- | -- | -- |
| `00_ambiente.log` | - | - | 0.00 | 0.00 | - | - |
| `01_compilacao.log` | 0:18.52 | 0:00.14 | 0.97 | 0.03 | 0 | 0 |
| `02_conversao.log` | 6:20.79 | 5:24.97 | 3.78 | 3.78 | 0 | 0 |
| `03_indice.log` | 23:07.89 | 14:32.03 | 14.05 | 14.05 | 0 | 0 |
| `04_groundtruth.log` | 2:53.89 | 2:08.73 | 2.58 | 2.58 | 0 | 0 |
| `05_consulta.log` | 0:09.92 | 0:09.08 | 11.17 | 11.17 | 0 | 0 |
| `05_recall.log` | - | - | 0.00 | 0.00 | - | - |
| `06_grid_search.log` | 7:22.86 | 6:55.67 | 11.17 | 11.17 | 0 | 0 |
| `07_extract_results.log` | - | - | 0.00 | 0.00 | - | - |
| `08_comparacao_R.log` | - | - | 0.00 | 0.00 | - | - |

Etapas com saída diferente de 0: nenhuma.

## 2. Artefatos (SHA-256)

| Arquivo | Igual à anterior? | Papel |
| -- | -- | -- |
| `documents.bin` | sim | conversão (determinística) |
| `queries.bin` | sim | conversão (determinística) |
| `doc_ids.npy` | sim | conversão (determinística) |
| `queries_ids.npy` | sim | conversão (determinística) |
| `groundtruth.tsv` | sim | busca exata (determinística) |
| `results.tsv` | não | consulta aproximada |
| `nq-splade.3500_0.5_0.15.index.seismic` | não | índice (K-means aleatório, sem semente) |

## 3. Grade de 50 configurações

- Configurações em comum: 50 de 50 (anterior) e 50 (atual).
- Recall idêntico em 6 delas; diferença máxima 0.42 p.p., média 0.054 p.p.
- Razão de latência atual/anterior: mediana 0.93, mínima 0.88, máxima 0.97.

## 4. Melhor configuração por corte de recall@10

| Corte | Artigo (µs) | anterior (µs) | atual (µs) | atual/anterior | anterior par (hf, qc) | atual par (hf, qc) | anterior/artigo | atual/artigo |
| -- | -- | -- | -- | -- | -- | -- | -- | -- |
| 90 | 195 | 254 | 231 | 0.91 | (1.0, 5) | (1.0, 5) | 1.30× | 1.18× |
| 91 | 195 | 254 | 231 | 0.91 | (1.0, 5) | (1.0, 5) | 1.30× | 1.18× |
| 92 | 211 | 270 | 249 | 0.92 | (1.0, 6) | (1.0, 6) | 1.28× | 1.18× |
| 93 | 240 | 317 | 282 | 0.89 | (1.0, 9) | (1.0, 8) | 1.32× | 1.18× |
| 94 | 250 | 352 | 296 | 0.84 | (0.9, 5) | (0.9, 4) | 1.41× | 1.18× |
| 95 | 266 | 352 | 342 | 0.97 | (0.9, 5) | (0.9, 5) | 1.32× | 1.29× |
| 96 | 286 | 404 | 378 | 0.94 | (0.9, 7) | (0.9, 7) | 1.41× | 1.32× |
| 97 | 362 | 512 | 483 | 0.94 | (0.8, 5) | (0.8, 5) | 1.41× | 1.33× |

Razão média contra o artigo: anterior 1.34× (1.28× a 1.41×), atual 1.23× (1.18× a 1.33×). Pares (heap-factor, query-cut)
escolhidos iguais em 6 de 8 cortes.

## 5. Resumo

- Entradas e gabarito determinísticos idênticos: sim.
- Índice idêntico byte a byte: não.
- Etapas com falha: 0.
