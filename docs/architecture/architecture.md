# Arquitetura e Garantias de Ciência Aberta

Este documento descreve a organização do repositório, o isolamento entre o código original do **Seismic** e os artefatos
de reprodução, e as práticas de ciência aberta (*Open Science*) adotadas no experimento com o conjunto `NQ-Splade`.

## Visão Geral e Princípios FAIR

A reprodução separa em camadas os insumos externos imutáveis, os scripts de orquestração, os dados binários
intermediários e os resultados auditáveis. Essa divisão atende aos princípios *FAIR* (*Findable, Accessible,
Interoperable, Reusable*), mantendo todos os produtos finais em formatos abertos (`CSV`, `TSV`, `Markdown`,
`R Markdown`, `LaTeX` e `PNG`).

## Camadas de Código e Dados

O repositório organiza o fluxo de execução em sentido único, sem modificar o submódulo original:

```mermaid
flowchart LR
  HF["Hugging Face<br/>tuskanny/seismic-nq-splade"] --> Adp["adaptador/seismic/convert_nq_streaming.py"]
  Sub["seismic/ (tag SIGIR, 1d57e20)"] --> Bin["Binários Rust<br/>build · groundtrouth · perf"]
  Adp --> Data["dados/convertidos/data/<br/>documents.bin · queries.bin"]
  Data --> Bin
  Bin --> Grid["grid_search_only_accuracy.sh<br/>extract_results.py"]
  Data --> AdpP["adaptador/pyanns/<br/>CSR · busca · MRR"]
  Pya["pyanns/ (cbb5c81) + remendo"] --> AdpP
  Grid --> Res["resultados/dados-coletados/ e logs/"]
  AdpP --> Res
  Res --> Rmd["resultados/comparar.Rmd"]
  Rmd --> Out["comparar.md e figuras/"]
```

A tabela a seguir resume cada camada, o controle de versão no Git e sua função no experimento.

| Camada | Caminho | Versionado | Papel no Experimento |
| -- | -- | -- | -- |
| Código original | `seismic/` | Submódulo fixo | Código Rust e scripts originais na *tag* `SIGIR` (`1d57e20`) |
| Código original (*baseline*) | `pyanns/` | Submódulo fixo | PyANN (HNSW esparso) no *commit* `cbb5c81`, com o remendo sem AVX-512 aplicado na instalação |
| Adaptação | `adaptador/seismic/convert_nq_streaming.py` | Sim | Leitura em *streaming* dos 34 *shards* JSON sem alterar `seismic/` |
| Adaptação (PyANN) | `adaptador/pyanns/` | Sim | Conversão para CSR, busca, MRR@10, remendo e instalador do PyANN |
| Orquestração | `executar_conversao.py`, `executar_seismic.py`, `executar_mrr.py`, `executar_pyann.py` e `Makefile` | Sim | Execução completa sob teto de `20 GiB` de RAM sem *swap* (`make run-conversao`, `run-seismic`, `run-mrr`, `run-pyann`) |
| Dados locais | `dados/` | Não | Arquivos baixados do Hugging Face, binários e índice `.index.seismic` |
| Evidências e análise | `resultados/` | Sim | Logs (`00` a `08`), CSVs, `comparar.Rmd`, relatório `.md` e gráfico `.png` |
| Documentação e escrita | `docs/`, `manuscript/paper/`, `apresentacao/` | Sim | ADRs, análise de diferenças, tradução, artigo ACM e slides |

## Garantias de Reprodutibilidade

- **Código original congelado**: o submódulo `seismic/` aponta para o *commit*
  `1d57e20b490631ba70b7c3479ae979743acea798` (*tag* `SIGIR`), validado no início de `executar_conversao.py` e de
  `executar_seismic.py`. O submódulo `pyanns/` aponta para o *commit* `cbb5c8189d280419def6b96bc1f781e0d24b77ff`,
  validado no início de `executar_pyann.py`.
- **Dependências travadas**: `.python-version` (`3.12`), `pyproject.toml` e `uv.lock` fixam as versões Python, inclusive
  as do grupo `pyanns` (`pybind11` 2.13.6, `setuptools` 74.1.3); a compilação Rust usa `seismic/rust-toolchain.toml` com
  `RUSTFLAGS="-C target-cpu=native"`.
- **Execução contida em memória**: os passos pesados executam sob
  `systemd-run --user --scope -p MemoryMax=20G -p MemorySwapMax=0`, com registro completo de tempo e pico de RAM em
  `resultados/logs/` via `/usr/bin/time -v`.
- **Equivalência da conversão**: o adaptador reutiliza `write_sparse_vectors_to_binary_file` e `convert_queries_from_nq`
  do script original e aplica a mesma ordenação dos *shards* (execução atual registrada em
  `resultados/logs/02_conversao.log`; comparação de resumo SHA-256 entre execuções anteriores não está preservada nos
  *logs* atuais).
- **Comparação automatizada**: `resultados/comparar.Rmd` é o único gerador de tabelas e gráficos: grava os
  `comparacao_*.csv` em `resultados/dados-coletados/`, o `resultados/comparar.md` e as figuras em `resultados/figuras/`
  a partir dos dados versionados (Seismic, PyANN e valores do artigo).

## Conformidade com Ciência Aberta

- **Licença e atribuição**: [LICENSE](../../LICENSE) define licença MIT para os scripts e documentos da reprodução;
  [NOTICE.md](../../NOTICE.md) registra a procedência dos submódulos `seismic/` (MIT) e `pyanns/` (Apache 2.0), do
  conjunto `NQ-Splade` (Hugging Face), do texto original (CC BY 4.0) e do modelo `acmart` (LPPL).
- **Citação estruturada**: [CITATION.cff](../../CITATION.cff) padroniza metadados bibliográficos desta reprodução e
  referencia o artigo original (DOI `10.1145/3626772.3657769`).
- **Rastreabilidade de decisões**: `docs/adr/` registra decisões estruturais de modo imutável, complementado por
  [docs/DIFERENCAS-REPRODUCAO.md](../DIFERENCAS-REPRODUCAO.md) para desvios de ambiente, resultados e ameaças à
  validade.
- **Padrões de formatação e qualidade**: `.mdformat.toml`, `.latexindent.yaml` e `.pre-commit-config.yaml` mantêm
  consistência sintática sem interferir em `seismic/`.

## Lista de Verificação para Terceiros

1. Clone o repositório com `git clone --recurse-submodules <url-do-repositorio>` e verifique
   `git -C seismic rev-parse HEAD` (`1d57e20b490631ba70b7c3479ae979743acea798`) e `git -C pyanns rev-parse HEAD`
   (`cbb5c8189d280419def6b96bc1f781e0d24b77ff`).
2. Instale o ambiente Python com `make install` (`uv sync --no-install-package seismic`).
3. Baixe `documents.tar.gz` e `queries.tar.gz` de `https://huggingface.co/datasets/tuskanny/seismic-nq-splade` para
   `dados/`.
4. Execute `make run-conversao` (obrigatório: compilação, conversão, gabarito exato, `qrels` e CSR do PyANN).
5. Execute `make run-seismic` (ou `uv run --no-sync python executar_seismic.py`) e confira os logs em
   `resultados/logs/`. Depois rode `make run-mrr`.
6. Para a comparação com o PyANN, execute `make install-pyann` e `make run-pyann` (`RESTART=1` reconstrói o grafo) e
   confira `resultados/logs/pyanns_*.log`.
7. Regere a comparação estatística e visual com `make relatorio` e compare a saída com
   [resultados/comparar.md](../../resultados/comparar.md).
