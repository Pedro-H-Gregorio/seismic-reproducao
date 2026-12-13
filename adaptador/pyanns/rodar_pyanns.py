"""Constrói o grafo do PyANN (HNSW esparso) e mede latência e recall@10 contra o gabarito exato do Seismic.

Uso: python rodar_pyanns.py DOCS.csr QUERIES.csr GRAFO R L [GABARITO.tsv] [saida.tsv]
Se o grafo já existir, ele é reaproveitado; para medir também a construção, use `make run-pyann RESTART=1` (executar_pyann.py --restart).
Saída (se informada): TSV com ef, latência (µs por consulta) e recall@10, lido pelo resultados/comparar.Rmd.
Latência: busca em lote com 1 thread (set_num_threads(1) só na busca; a construção usa todas), tempo total / número de consultas (inclui o refinamento exato).
"""
import os
import sys
import time

import numpy as np
import pyanns

docs, queries, grafo, R, L = sys.argv[1:6]
gt_path = sys.argv[6] if len(sys.argv) > 6 else None
saida = sys.argv[7] if len(sys.argv) > 7 else None
R, L, K = int(R), int(L), 10

n, m, nnz = np.fromfile(queries, np.int64, 3)
indptr = np.fromfile(queries, np.int64, n + 1, offset=24)
off = 24 + 8 * (n + 1)
ind = np.fromfile(queries, np.int32, nnz, offset=off)
val = np.fromfile(queries, np.float32, nnz, offset=off + 4 * nnz)
nq, indptr = int(n), indptr.astype(np.int32)

if not os.path.exists(grafo):
    t = time.time()
    g = pyanns.SparseHNSWIndex(R, L).build(docs)
    g.save(grafo)
    print(f"build do grafo: {time.time() - t:.1f} s", flush=True)
s = pyanns.SparseGrapSearcher(docs, grafo)
pyanns.set_num_threads(1)

gt = None
if gt_path:
    gt = [set() for _ in range(nq)]
    for linha in open(gt_path):
        p = linha.split("\t")
        if len(p) > 2 and p[0].isdigit():
            gt[int(p[0])].add(int(p[1]))

print("ef\tus\trecall", flush=True)
out = open(saida, "w") if saida else None
if out:
    out.write("ef\tus\trecall\n")
# Grade de ef_s do artigo: passo 5 até 100 e passo 10 de 110 a 400 (sem parada antecipada).
for ef in [*range(10, 101, 5), *range(110, 401, 10)]:
    s.set_ef(ef)
    t = time.perf_counter()
    r = s.search_batch(nq, indptr, ind, val, K, 0.0).reshape(nq, K)
    us = (time.perf_counter() - t) / nq * 1e6
    rec = float("nan") if gt is None else 100 * np.mean([len(gt[i] & set(r[i].tolist())) / K for i in range(nq)])
    linha = f"{ef}\t{us:.0f}\t{rec:.2f}"
    print(linha, flush=True)
    if out:
        out.write(linha + "\n")
        out.flush()
