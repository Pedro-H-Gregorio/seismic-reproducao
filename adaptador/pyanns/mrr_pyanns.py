import sys
import time
from pathlib import Path

import numpy as np
import pyanns

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from adaptador.seismic.avaliar_mrr import avaliar, carregar_qrels  # noqa: E402

docs, queries, grafo, qrels_path, dados, gt_path, saida = sys.argv[1:8]
K = 10
n, m, nnz = np.fromfile(queries, np.int64, 3)
indptr = np.fromfile(queries, np.int64, n + 1, offset=24).astype(np.int32)
off = 24 + 8 * (n + 1)
ind = np.fromfile(queries, np.int32, nnz, offset=off)
val = np.fromfile(queries, np.float32, nnz, offset=off + 4 * nnz)
nq = int(n)
dim = 0  # definido após ler o cabeçalho dos documentos
nd, md, nnzd = np.fromfile(docs, np.int64, 3)
dim = int(max(m, md))
dptr = np.fromfile(docs, np.int64, nd + 1, offset=24)
doff = 24 + 8 * (nd + 1)
dind = np.memmap(docs, np.int32, "r", doff, (nnzd,))
dval = np.memmap(docs, np.float32, "r", doff + 4 * nnzd, (nnzd,))
densas = {}


def reordenar(q, ids):
    if q not in densas:
        v = np.zeros(dim, np.float32)
        v[ind[indptr[q]:indptr[q + 1]]] = val[indptr[q]:indptr[q + 1]]
        densas[q] = v
    v = densas[q]
    pont = [float(v[dind[dptr[d]:dptr[d + 1]]] @ dval[dptr[d]:dptr[d + 1]]) if d >= 0 else -1e9 for d in ids]
    return [ids[i] for i in np.argsort(pont)[::-1]]

gt = [set() for _ in range(nq)]
for linha in open(gt_path):
    p = linha.split("\t")
    if len(p) > 2 and p[0].isdigit():
        gt[int(p[0])].add(int(p[1]))
qrels = carregar_qrels(qrels_path)

s = pyanns.SparseGrapSearcher(docs, grafo)
pyanns.set_num_threads(1)
temp = Path(saida).with_suffix(".run.tmp")
print("ef\tus_por_consulta\trecall10\tmrr10\tndcg10", flush=True)
with open(saida, "w") as out:
    out.write("ef\tus_por_consulta\trecall10\tmrr10\tndcg10\n")
    for ef in [*range(10, 101, 5), *range(110, 401, 10)]:
        s.set_ef(ef)
        t = time.perf_counter()
        r = s.search_batch(nq, indptr, ind, val, K, 0.0).reshape(nq, K)
        us = (time.perf_counter() - t) / nq * 1e6
        rec = 100 * np.mean([len(gt[i] & set(r[i].tolist())) / K for i in range(nq)])
        with open(temp, "w") as f:
            for q in range(nq):
                for rank, d in enumerate(reordenar(q, r[q].tolist()), 1):
                    if d >= 0:
                        f.write(f"{q}\t{d}\t{rank}\t0\n")
        mrr, ndcg = avaliar(qrels, dados, temp)
        linha = f"{ef}\t{us:.0f}\t{rec:.2f}\t{mrr:.4f}\t{ndcg:.4f}"
        print(linha, flush=True)
        out.write(linha + "\n")
temp.unlink(missing_ok=True)
