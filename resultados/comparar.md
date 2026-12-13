# Seismic x PyANN no NQ-Splade: reprodução e artigo

Latência média em µs por consulta, com 1 *thread*, no menor tempo que
atinge cada corte de `recall@10` (Tabela 1 do artigo, SPLADE no NQ). A
reprodução usa 3.452 consultas e o artigo cita 7.842. Os valores do
artigo servem só de referência. O PyANN da reprodução é o `hhy3/pyanns`
no *commit* `cbb5c81`, com `M = 32` e `ef_c = 1000` (uma das dez
combinações da grade do artigo), sobre os mesmos documentos, consultas
e gabarito exato do Seismic.

Fontes: `dados-coletados/` (`artigo_nq_splade.csv`,
`reproducao_nq_splade.csv`, `grid_search.tsv`, `mrr_grid.tsv`,
`mrr_exato.tsv`, `pyanns_R32_L1000_busca.tsv`,
`pyanns_R32_L1000_mrr.tsv`) e `logs/`. Este arquivo é a única saída
textual do `comparar.Rmd`; nada aqui é editado à mão.

## 1\. Seismic contra o PyANN na reprodução

| Acurácia (%) | Seismic (µs) | PyANN (µs) | `ef_s` do PyANN | Recall do PyANN (%) | PyANN / Seismic | Seismic, artigo (µs) | PyANN, artigo (µs) | PyANN / Seismic, artigo |
| -----------: | -----------: | ---------: | --------------: | ------------------: | --------------: | -------------------: | -----------------: | ----------------------: |
|           90 |          231 |        969 |              60 |               90,61 |             4,2 |                  195 |                610 |                     3,1 |
|           91 |          231 |      1.034 |              65 |               91,31 |             4,5 |                  195 |                668 |                     3,4 |
|           92 |          249 |      1.136 |              75 |               92,37 |             4,6 |                  211 |                748 |                     3,5 |
|           93 |          282 |      1.233 |              85 |               93,17 |             4,4 |                  240 |                870 |                     3,6 |
|           94 |          296 |      1.413 |             100 |               94,07 |             4,8 |                  250 |              1.224 |                     4,9 |
|           95 |          342 |      1.746 |             130 |               95,09 |             5,1 |                  266 |              1.245 |                     4,7 |
|           96 |          378 |      2.169 |             170 |               96,03 |             5,7 |                  286 |              1.469 |                     5,1 |
|           97 |          483 |      3.122 |             260 |               97,08 |             6,5 |                  362 |              1.942 |                     5,4 |

Na reprodução o Seismic foi de 4,2 a 6,5 vezes mais rápido que o PyANN
(média 4,97). Nos valores do artigo a razão vai de 3,1 a 5,4 (média
4,21). A latência do PyANN vem de uma configuração de índice; outras
combinações de `M` e `ef_c` não foram medidas.

![Latência por corte de acurácia](figuras/latencia_pyanns_seismic.png)

## 2\. Seismic contra o artigo

| Acurácia (%) | Artigo (µs) | Reprodução (µs) | Diferença (µs) | Razão | Recall obtido (%) | `heap_factor` | `query_cut` |
| -----------: | ----------: | --------------: | -------------: | ----: | ----------------: | ------------: | ----------: |
|           90 |         195 |             231 |             36 |  1,18 |             91,38 |           1,0 |           5 |
|           91 |         195 |             231 |             36 |  1,18 |             91,38 |           1,0 |           5 |
|           92 |         211 |             249 |             38 |  1,18 |             92,23 |           1,0 |           6 |
|           93 |         240 |             282 |             42 |  1,18 |             93,28 |           1,0 |           8 |
|           94 |         250 |             296 |             46 |  1,18 |             94,01 |           0,9 |           4 |
|           95 |         266 |             342 |             76 |  1,29 |             95,18 |           0,9 |           5 |
|           96 |         286 |             378 |             92 |  1,32 |             96,19 |           0,9 |           7 |
|           97 |         362 |             483 |            121 |  1,33 |             97,15 |           0,8 |           5 |

A reprodução ficou mais lenta que o artigo em 8 de 8 cortes. A razão
reprodução/artigo vai de 1,18 a 1,33, com média 1,23.

## 3\. Qualidade do ranqueamento: MRR@10 e nDCG@10

MRR@10 e nDCG@10 usam os `qrels` de teste do BEIR NQ. O Seismic entra na
configuração que deu a menor latência de cada corte. O PyANN entra com o
mesmo `ef_s` da Seção 1, numa nova passagem de busca (por isso a
latência difere um pouco da Seção 1). O PyANN devolve os 10 candidatos
sem ordem de pontuação; eles foram reordenados pelo produto interno
exato, fora da medição de tempo. O artigo não reporta MRR@10 nem nDCG@10
para o NQ, então não há valor de referência. A linha “Exato” é o teto: o
`top-10` exato do gabarito.

| Acurácia (%) | MRR@10 Seismic | MRR@10 PyANN | nDCG@10 Seismic | nDCG@10 PyANN | Recall Seismic (%) | Recall PyANN (%) |
| -----------: | -------------: | -----------: | --------------: | ------------: | -----------------: | ---------------: |
|           90 |         0,4875 |       0,4669 |          0,5353 |        0,5132 |              91,38 |            90,61 |
|           91 |         0,4875 |       0,4701 |          0,5353 |        0,5163 |              91,38 |            91,31 |
|           92 |         0,4876 |       0,4723 |          0,5358 |        0,5190 |              92,23 |            92,37 |
|           93 |         0,4879 |       0,4751 |          0,5363 |        0,5223 |              93,28 |            93,17 |
|           94 |         0,4866 |       0,4769 |          0,5344 |        0,5244 |              94,01 |            94,07 |
|           95 |         0,4884 |       0,4799 |          0,5371 |        0,5276 |              95,18 |            95,09 |
|           96 |         0,4889 |       0,4839 |          0,5376 |        0,5320 |              96,19 |            96,03 |
|           97 |         0,4892 |       0,4861 |          0,5376 |        0,5345 |              97,15 |            97,08 |
|        Exato |         0,4901 |           \- |          0,5391 |            \- |                 \- |               \- |

A diferença de MRR@10 (Seismic menos PyANN) vai de 0,0031 a 0,0206, e a
de nDCG@10 de 0,0031 a 0,0221. Os dois métodos ficam abaixo do teto de
MRR@10 0,4901 e nDCG@10 0,5391.

![MRR@10 e nDCG@10 por corte de
acurácia](figuras/mrr_ndcg_pyanns_seismic.png)

## 4\. Custo de construção e de execução

| Etapa                                                | Atual       | Anterior    | Pico de RAM atual |
| :--------------------------------------------------- | :---------- | :---------- | :---------------- |
| Conversão dos dados                                  | 5 min 25 s  | 6 min 21 s  | 3,8 GiB           |
| Construção do índice (Seismic)                       | 14 min 32 s | 23 min 08 s | 14,1 GiB          |
| Gabarito exato (top-10)                              | 2 min 09 s  | 2 min 54 s  | 2,6 GiB           |
| Grade de 50 configurações (Seismic)                  | 6 min 56 s  | 7 min 23 s  | 11,2 GiB          |
| Construção do grafo (PyANN, `M = 32`, `ef_c = 1000`) | 1 h 06 min  | \-          | 10 GiB            |

“Anterior” é a rodada de Seismic anterior à atual, com outro índice (o
K-means da construção não tem semente fixa). Os tempos do Seismic vêm de
`logs/` e os do PyANN, de `logs/pyanns_R32_L1000_busca.log`.

## 5\. Rodada atual contra a anterior (Seismic)

| Corte | Artigo (µs) | Anterior (µs) | Atual (µs) | Atual / anterior | Par anterior (`hf`, `qc`) | Par atual (`hf`, `qc`) | Anterior / artigo | Atual / artigo |
| ----: | ----------: | ------------: | ---------: | ---------------: | :------------------------ | :--------------------- | ----------------: | -------------: |
|    90 |         195 |           254 |        231 |             0,91 | (1,0, 5)                  | (1,0, 5)               |              1,30 |           1,18 |
|    91 |         195 |           254 |        231 |             0,91 | (1,0, 5)                  | (1,0, 5)               |              1,30 |           1,18 |
|    92 |         211 |           270 |        249 |             0,92 | (1,0, 6)                  | (1,0, 6)               |              1,28 |           1,18 |
|    93 |         240 |           317 |        282 |             0,89 | (1,0, 9)                  | (1,0, 8)               |              1,32 |           1,18 |
|    94 |         250 |           352 |        296 |             0,84 | (0,9, 5)                  | (0,9, 4)               |              1,41 |           1,18 |
|    95 |         266 |           352 |        342 |             0,97 | (0,9, 5)                  | (0,9, 5)               |              1,32 |           1,29 |
|    96 |         286 |           404 |        378 |             0,94 | (0,9, 7)                  | (0,9, 7)               |              1,41 |           1,32 |
|    97 |         362 |           512 |        483 |             0,94 | (0,8, 5)                  | (0,8, 5)               |              1,41 |           1,33 |

Entre as duas rodadas a latência atual ficou entre 0,84 e 0,97 da
anterior. A comparação de recall da grade inteira e dos SHA-256 dos
artefatos só existia para a rodada anterior e não é regenerável deste
diretório; ela continua no histórico do Git
(`resultados/comparacao_rodadas.md`, *commit* `627af38`).
