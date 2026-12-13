"""MRR@10 e nDCG@10 de resultados do Seismic contra os qrels do BEIR (NQ, teste).

Sem dependências além do numpy. Os ids internos do Seismic são mapeados para os ids originais
(doc_ids.npy e queries_ids.npy, gerados na conversão). Consultas sem julgamento contam como 0.
"""
import math
from collections import defaultdict

import numpy as np


def carregar_qrels(caminho):
    qrels = defaultdict(dict)
    with open(caminho) as f:
        next(f)
        for linha in f:
            q, d, s = linha.rstrip("\n").split("\t")
            qrels[q][d] = int(s)
    return qrels


def avaliar(qrels, dados, resultados):
    """Retorna (MRR@10, nDCG@10). `resultados`: linhas `query_id doc_id rank score` (ids internos)."""
    doc_ids = np.load(f"{dados}/doc_ids.npy", mmap_mode="r")
    query_ids = np.load(f"{dados}/queries_ids.npy")
    runs = defaultdict(list)
    with open(resultados) as f:
        for linha in f:
            p = linha.split("\t")
            if len(p) >= 3:
                runs[int(p[0])].append((int(p[2]), int(p[1])))
    mrr = ndcg = 0.0
    for qi, qid in enumerate(query_ids):
        rel = qrels.get(str(qid), {})
        docs = [str(doc_ids[d]) for _, d in sorted(runs.get(qi, []))[:10]]
        for r, d in enumerate(docs, 1):
            if rel.get(d, 0) > 0:
                mrr += 1 / r
                break
        dcg = sum(rel.get(d, 0) / math.log2(r + 1) for r, d in enumerate(docs, 1))
        ideal = sorted(rel.values(), reverse=True)[:10]
        idcg = sum(g / math.log2(r + 1) for r, g in enumerate(ideal, 1))
        ndcg += dcg / idcg if idcg else 0.0
    return mrr / len(query_ids), ndcg / len(query_ids)
