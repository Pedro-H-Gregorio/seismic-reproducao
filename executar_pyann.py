#!/usr/bin/env python3
import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PYANNS = RAIZ / "pyanns"
ADAPTADOR = RAIZ / "adaptador" / "pyanns"
DADOS = RAIZ / "dados"
CONVERTIDOS = DADOS / "convertidos" / "data"
CSR = DADOS / "convertidos" / "pyanns"
GERADOS = DADOS / "gerados"
GRAFOS = GERADOS / "pyanns"
LOGS = RAIZ / "resultados" / "logs"
CSV = RAIZ / "resultados" / "dados-coletados"
QRELS = DADOS / "qrels" / "nq_test.tsv"
COMMIT_PYANNS = "cbb5c8189d280419def6b96bc1f781e0d24b77ff"
LIMITE = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=20G", "-p", "MemorySwapMax=0"]
TEMPO = ["/usr/bin/time", "-v"]


def rodar(log, cmd, cwd=RAIZ):
    print(f"-> {log}: {' '.join(map(str, cmd))}", flush=True)
    with open(LOGS / log, "w") as f:
        r = subprocess.run(LIMITE + TEMPO + [str(c) for c in cmd], cwd=cwd, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        sys.exit(f"Falhou ({r.returncode}): veja {LOGS / log}")


def saida(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).stdout.strip()


def ambiente():
    commit = saida(["git", "rev-parse", "HEAD"], PYANNS)
    if commit != COMMIT_PYANNS:
        sys.exit(f"pyanns/ está em {commit}, esperado {COMMIT_PYANNS}. Rode: make install-pyann")
    try:
        import numpy
        from pyanns import SparseHNSWIndex  # noqa: F401  (a pasta pyanns/ da raiz seria aceita como pacote vazio)
    except ImportError:
        sys.exit("pyanns não está instalado neste ambiente. Rode: make install-pyann")
    remendo = saida(["git", "diff", "--stat"], PYANNS)
    linhas = [
        f"data: {saida(['date', '-Is'])}",
        f"pyanns: {commit}",
        f"alteração AVX-512 aplicada: {'sim' if 'dot_impl.hpp' in remendo else 'não'}",
        f"alterações no submódulo:\n{remendo}",
        f"cpu: {saida(['bash', '-c', 'LC_ALL=C lscpu | grep \"Model name\"'])}",
        f"threads: {os.cpu_count()}",
        f"memória: {saida(['bash', '-c', 'free -h | head -2'])}",
        f"kernel: {platform.platform()}",
        f"python: {sys.version.split()[0]}  numpy {numpy.__version__}",
        f"gcc: {saida(['bash', '-c', 'gcc --version | head -1'])}",
    ]
    (LOGS / "pyanns_00_ambiente.log").write_text("\n".join(linhas) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--restart", action="store_true", help="constrói outro grafo (mede a construção)")
    p.add_argument("--M", type=int, default=32, help="grau máximo do grafo (padrão 32, uma das 10 combinações do artigo)")
    p.add_argument("--ef-construcao", type=int, default=1000, help="ef_c da construção (padrão 1000)")
    a = p.parse_args()
    R, L = a.M, a.ef_construcao
    for d in (LOGS, CSV, GRAFOS):
        d.mkdir(parents=True, exist_ok=True)
    docs, qrs = CSR / "documents.csr", CSR / "queries.csr"
    for f in (docs, qrs, CONVERTIDOS / "documents.bin", CONVERTIDOS / "queries.bin", GERADOS / "groundtruth.tsv", QRELS):
        if not f.is_file():
            sys.exit(f"Falta {f}. Rode: make run-conversao")
    ambiente()

    grafo = GRAFOS / f"grafo_nq_R{R}_L{L}.graph"
    if a.restart and grafo.is_file():
        grafo.replace(grafo.with_name(grafo.name + ".anterior"))
    nome = f"pyanns_R{R}_L{L}"
    if a.restart:  # a execução atual vira a "anterior", que o comparar.Rmd confronta com a nova
        for tipo in ("busca", "mrr"):
            if (CSV / f"{nome}_{tipo}.tsv").is_file():
                shutil.copy2(CSV / f"{nome}_{tipo}.tsv", CSV / f"{nome}_{tipo}_anterior.tsv")
    gt = GERADOS / "groundtruth.tsv"
    rodar(f"{nome}_busca.log", [sys.executable, ADAPTADOR / "rodar_pyanns.py", docs, qrs, grafo, R, L, gt,
                                CSV / f"{nome}_busca.tsv"])
    rodar(f"{nome}_mrr.log", [sys.executable, ADAPTADOR / "mrr_pyanns.py", docs, qrs, grafo, QRELS, CONVERTIDOS, gt,
                              CSV / f"{nome}_mrr.tsv"])
    print("Pronto. Regere o relatório: make relatorio")


if __name__ == "__main__":
    main()
