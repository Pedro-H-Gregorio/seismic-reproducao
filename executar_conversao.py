#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SEISMIC = RAIZ / "seismic"
DADOS = RAIZ / "dados"
CONVERTIDOS = DADOS / "convertidos" / "data"
CSR = DADOS / "convertidos" / "pyanns"
GERADOS = DADOS / "gerados"
QRELS = DADOS / "qrels" / "nq_test.tsv"
URL_QRELS = "https://huggingface.co/datasets/BeIR/nq-qrels/resolve/main/test.tsv"
LOGS = RAIZ / "resultados" / "logs"
COMMIT_SIGIR = "1d57e20b490631ba70b7c3479ae979743acea798"
LIMITE = ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=20G", "-p", "MemorySwapMax=0"]
TEMPO = ["/usr/bin/time", "-v"]


def rodar(log, cmd, cwd, env=None):
    print(f"-> {log}: {' '.join(map(str, cmd))}", flush=True)
    with open(LOGS / log, "w") as f:
        r = subprocess.run(LIMITE + TEMPO + [str(c) for c in cmd], cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env=env)
    if r.returncode != 0:
        sys.exit(f"Falhou ({r.returncode}): veja {LOGS / log}")


def conferir_commit():
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=SEISMIC, capture_output=True, text=True)
    if r.stdout.strip() != COMMIT_SIGIR:
        sys.exit(f"seismic/ está em {r.stdout.strip()}, esperado {COMMIT_SIGIR} (tag SIGIR). Rode: make install")


def extrair_dados():
    for nome, arq in (("documents", "documents.tar.gz"), ("queries", "queries.tar.gz")):
        if not (DADOS / nome).is_dir():
            if not (DADOS / arq).is_file():
                sys.exit(f"Falta {DADOS / arq} (veja o README: download do Hugging Face).")
            subprocess.run(["tar", "-xzf", DADOS / arq, "-C", DADOS], check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--restart", action="store_true", help="refaz conversão, gabarito, qrels e CSR mesmo que já existam")
    a = p.parse_args()
    for d in (LOGS, GERADOS, CSR, QRELS.parent):
        d.mkdir(parents=True, exist_ok=True)
    conferir_commit()
    env = dict(os.environ, PATH=f"{Path(sys.executable).parent}:{os.environ['PATH']}")

    rodar("01_compilacao.log", ["cargo", "build", "--release"], SEISMIC, dict(env, RUSTFLAGS="-C target-cpu=native"))

    extrair_dados()
    docs, qrs = CONVERTIDOS / "documents.bin", CONVERTIDOS / "queries.bin"
    if a.restart or not docs.is_file():
        rodar("02_conversao.log", [sys.executable, RAIZ / "adaptador" / "seismic" / "convert_nq_streaming.py",
              "--seismic-dir", SEISMIC, "--document-path", DADOS / "documents",
              "--query-path", DADOS / "queries" / "queries.test.json", "--output-dir", DADOS / "convertidos"], RAIZ)
    else:
        print("-> conversão já existe, pulando (--restart refaz)")

    gt = GERADOS / "groundtruth.tsv"
    if a.restart or not gt.is_file():
        rodar("04_groundtruth.log", ["./target/release/generate_groundtrouth", "-i", docs, "-q", qrs, "-o", gt], SEISMIC)
    else:
        print("-> gabarito já existe, pulando (--restart refaz)")

    if a.restart or not QRELS.is_file():
        print(f"-> baixando qrels: {URL_QRELS}", flush=True)
        urllib.request.urlretrieve(URL_QRELS, QRELS)
    else:
        print("-> qrels já existem, pulando (--restart refaz)")

    for origem in (docs, qrs):
        csr = CSR / f"{origem.stem}.csr"
        if a.restart or not csr.is_file():
            rodar(f"pyanns_conversao_{csr.stem}.log",
                  [sys.executable, RAIZ / "adaptador" / "pyanns" / "converter_csr.py", origem, csr], RAIZ)
        else:
            print(f"-> {csr.name} já existe, pulando (--restart refaz)")
    print("Pronto. Rode os experimentos: make run-seismic, make run-mrr e make run-pyann")


if __name__ == "__main__":
    main()
