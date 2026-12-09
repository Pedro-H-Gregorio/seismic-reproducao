#!/usr/bin/env python3
import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
SEISMIC = RAIZ / "seismic"
DADOS = RAIZ / "dados"
CONVERTIDOS = DADOS / "convertidos" / "data"
GERADOS = DADOS / "gerados" 
LOGS = RAIZ / "resultados" / "logs"
CSV = RAIZ / "resultados" / "csv"
COMMIT_SIGIR = "1d57e20b490631ba70b7c3479ae979743acea798"
INDICE = "nq-splade.3500_0.5_0.15" 
LIMITE = ["systemd-run", "--user", "--scope", "-p", "MemoryMax=20G", "-p", "MemorySwapMax=0"]
TEMPO = ["/usr/bin/time", "-v"]


def rodar(log, cmd, cwd, limitar=True, env=None):
    print(f"-> {log}: {' '.join(map(str, cmd))}", flush=True)
    completo = (LIMITE + TEMPO if limitar else []) + [str(c) for c in cmd]
    with open(LOGS / log, "w") as f:
        r = subprocess.run(completo, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env=env)
    if r.returncode != 0:
        sys.exit(f"Falhou ({r.returncode}): veja {LOGS / log}")


def saida(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).stdout.strip()


def ambiente():
    commit = saida(["git", "rev-parse", "HEAD"], SEISMIC)
    if commit != COMMIT_SIGIR:
        sys.exit(f"seismic/ está em {commit}, esperado {COMMIT_SIGIR} (tag SIGIR). Rode: git submodule update --init")
    linhas = [
        f"data: {saida(['date', '-Is'])}",
        f"seismic: {commit} ({saida(['git', 'describe', '--tags'], SEISMIC)})",
        f"cpu: {saida(['bash', '-c', 'LC_ALL=C lscpu | grep \"Model name\"'])}",
        f"threads: {os.cpu_count()}",
        f"memória: {saida(['bash', '-c', 'free -h | head -2'])}",
        f"kernel: {platform.platform()}",
        f"python: {sys.version.split()[0]}  pandas {pd.__version__}",
        f"rustc: {saida(['rustc', '--version'], SEISMIC)}",
        f"cargo: {saida(['cargo', '--version'], SEISMIC)}",
    ]
    (LOGS / "00_ambiente.log").write_text("\n".join(linhas) + "\n")


def preparar_dados():
    for nome, arq in (("documents", "documents.tar.gz"), ("queries", "queries.tar.gz")):
        if not (DADOS / nome).is_dir():
            if not (DADOS / arq).is_file():
                sys.exit(f"Falta {DADOS / arq} (veja o README: download do Hugging Face).")
            subprocess.run(["tar", "-xzf", DADOS / arq, "-C", DADOS], check=True)


def limpar_temporarios():
    for f in [*SEISMIC.glob("temp_*"), SEISMIC / "time_file", SEISMIC / "useless_temp_2"]:
        f.unlink(missing_ok=True)


def melhor_configuracao():
    df = pd.read_csv(CSV / "grid_search.tsv", sep="\t")
    melhores = [df[df.recall > corte].nsmallest(1, "time").assign(acuracia=corte) for corte in range(90, 98)]
    pd.concat(melhores).rename(columns={"time": "latencia_us"})[
        ["acuracia", "latencia_us", "heap_factor", "query_cut", "recall"]
    ].to_csv(CSV / "reproducao_nq_splade.csv", index=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--forcar-conversao", action="store_true", help="refaz a conversão mesmo que já exista")
    a = p.parse_args()
    for d in (LOGS, CSV, GERADOS):
        d.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PATH=f"{Path(sys.executable).parent}:{os.environ['PATH']}")
    ambiente()

    rodar("01_compilacao.log", ["cargo", "build", "--release"], SEISMIC, env=dict(env, RUSTFLAGS="-C target-cpu=native"))

    preparar_dados()
    if a.forcar_conversao or not (CONVERTIDOS / "documents.bin").is_file():
        rodar("02_conversao.log", [sys.executable, RAIZ / "adaptador" / "convert_nq_streaming.py",
              "--seismic-dir", SEISMIC, "--document-path", DADOS / "documents",
              "--query-path", DADOS / "queries" / "queries.test.json", "--output-dir", DADOS / "convertidos"], RAIZ)
    else:
        print("-> conversão já existe, pulando (--forcar-conversao refaz)")

    docs, qrs = CONVERTIDOS / "documents.bin", CONVERTIDOS / "queries.bin"
    gt, res = GERADOS / "groundtruth.tsv", GERADOS / "results.tsv"
    bin_ = "./target/release/"
    try:
        rodar("03_indice.log", [bin_ + "build_inverted_index", "-i", docs, "-o", GERADOS / INDICE, "--centroid-fraction",
                                "0.15", "--summary-energy", "0.5", "--n-postings", "3500"], SEISMIC)

        rodar("04_groundtruth.log", [bin_ + "generate_groundtrouth", "-i", docs, "-q", qrs, "-o", gt], SEISMIC)

        indice = GERADOS / f"{INDICE}.index.seismic"
        rodar("05_consulta.log", [bin_ + "perf_inverted_index", "-i", indice, "-q", qrs, "-o", res,
                                  "--query-cut", "5", "--heap-factor", "0.7"], SEISMIC)
        rodar("05_recall.log", ["python", "scripts/accuracy.py", gt, res], SEISMIC, limitar=False, env=env)

        rodar("06_grid_search.log", ["bash", "scripts/grid_search_only_accuracy.sh", indice, CSV / "grid_search.tsv", qrs,
                                     gt], SEISMIC, env=env)
    finally:
        limpar_temporarios()

    rodar("07_extract_results.log", ["python", "scripts/extract_results.py", "--file-path", CSV / "grid_search.tsv"],
          SEISMIC, limitar=False, env=env)
    melhor_configuracao()

    if shutil.which("Rscript"):
        rodar("08_comparacao_R.log", ["Rscript", "-e", 'rmarkdown::render("resultados/comparar.Rmd", output_file="comparacao_nq_splade.md")'],
              RAIZ, limitar=False)
    elif shutil.which("docker") and shutil.which("make"):
        rodar("08_comparacao_R.log", ["make", "relatorio-container"], RAIZ, limitar=False)
    else:
        print("Sem Rscript nem Docker: pule a etapa 8 (veja o README).")
    print("Pronto. Resultados em resultados/")


if __name__ == "__main__":
    main()
