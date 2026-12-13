#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent / "adaptador" / "seismic"))
from avaliar_mrr import avaliar, carregar_qrels  # noqa: E402

RAIZ = Path(__file__).resolve().parent
SEISMIC = RAIZ / "seismic"
CONVERTIDOS = RAIZ / "dados" / "convertidos" / "data"
GERADOS = RAIZ / "dados" / "gerados"
CSV = RAIZ / "resultados" / "dados-coletados"
QRELS = RAIZ / "dados" / "qrels" / "nq_test.tsv"
INDICE = GERADOS / "nq-splade.3500_0.5_0.15.index.seismic"
LIMITE = ["systemd-run", "--user", "--scope", "-p", "MemoryMax=20G", "-p", "MemorySwapMax=0"]


def main():
    if not QRELS.is_file() or not INDICE.is_file():
        sys.exit(f"Falta {QRELS if not QRELS.is_file() else INDICE}. Rode: make run-conversao e make run-seismic")
    qrels = carregar_qrels(QRELS)
    exato = avaliar(qrels, CONVERTIDOS, GERADOS / "groundtruth.tsv")
    pd.DataFrame([exato], columns=["mrr10", "ndcg10"]).to_csv(CSV / "mrr_exato.tsv", sep="\t", index=False)
    print(f"teto (top-10 exato): MRR@10 {exato[0]:.4f}, nDCG@10 {exato[1]:.4f}", flush=True)

    saida, linhas = GERADOS / "temp_mrr.tsv", []
    for qc in range(1, 11):
        for hf in (0.6, 0.7, 0.8, 0.9, 1.0):
            subprocess.run(LIMITE + ["./target/release/perf_inverted_index", "-i", INDICE, "-q", CONVERTIDOS / "queries.bin",
                           "--query-cut", str(qc), "--heap-factor", str(hf), "--output-path", saida],
                           cwd=SEISMIC, check=True, capture_output=True)
            linhas.append((hf, qc, *avaliar(qrels, CONVERTIDOS, saida)))
            print(linhas[-1], flush=True)
    saida.unlink(missing_ok=True)
    mrr = pd.DataFrame(linhas, columns=["heap_factor", "query_cut", "mrr10", "ndcg10"])
    grid = pd.read_csv(CSV / "grid_search.tsv", sep="\t")
    mrr.merge(grid, on=["heap_factor", "query_cut"]).to_csv(CSV / "mrr_grid.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
