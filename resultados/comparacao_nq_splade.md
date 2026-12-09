# SEISMIC no NQ-Splade: artigo x reprodução

Métrica: latência média em µs por consulta, com 1 thread, no menor tempo
que atinge cada corte de `recall@10` (Tabela 1 do artigo, SPLADE no NQ).
A reprodução usa 3.452 consultas, o artigo cita 7.842. Fontes:
`csv/artigo_nq_splade.csv` e `csv/reproducao_nq_splade.csv`.

## Latência por corte de acurácia

| Acurácia (%) | Artigo (µs) | Reprodução (µs) | Diferença (µs) | Razão | Recall obtido (%) | heap\_factor | query\_cut |
| -----------: | ----------: | --------------: | -------------: | ----: | ----------------: | -----------: | ---------: |
|           90 |         195 |             231 |             36 |  1.18 |             91.38 |          1.0 |          5 |
|           91 |         195 |             231 |             36 |  1.18 |             91.38 |          1.0 |          5 |
|           92 |         211 |             249 |             38 |  1.18 |             92.23 |          1.0 |          6 |
|           93 |         240 |             282 |             42 |  1.18 |             93.28 |          1.0 |          8 |
|           94 |         250 |             296 |             46 |  1.18 |             94.01 |          0.9 |          4 |
|           95 |         266 |             342 |             76 |  1.29 |             95.18 |          0.9 |          5 |
|           96 |         286 |             378 |             92 |  1.32 |             96.19 |          0.9 |          7 |
|           97 |         362 |             483 |            121 |  1.33 |             97.15 |          0.8 |          5 |

A reprodução ficou mais lenta que o artigo em 8 de 8 cortes. A razão
reprodução/artigo vai de 1.18 a 1.33, com média 1.23.

## Contexto: PyANN, o melhor baseline do artigo

| Acurácia (%) | SEISMIC artigo (µs) | SEISMIC reprodução (µs) | PyANN artigo (µs) |
| -----------: | ------------------: | ----------------------: | ----------------: |
|           90 |                 195 |                     231 |               610 |
|           91 |                 195 |                     231 |               668 |
|           92 |                 211 |                     249 |               748 |
|           93 |                 240 |                     282 |               870 |
|           94 |                 250 |                     296 |              1224 |
|           95 |                 266 |                     342 |              1245 |
|           96 |                 286 |                     378 |              1469 |
|           97 |                 362 |                     483 |              1942 |

## Gráfico

![Latência por corte de acurácia](comparacao_nq_splade.png)
