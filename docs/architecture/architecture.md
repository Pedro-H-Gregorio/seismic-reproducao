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
  HF["Hugging Face<br/>tuskanny/seismic-nq-splade"] --> Adp["adaptador/convert_nq_streaming.py"]
  Sub["seismic/ (tag SIGIR, 1d57e20)"] --> Bin["Binários Rust<br/>build · groundtrouth · perf"]
  Adp --> Data["dados/convertidos/data/<br/>documents.bin · queries.bin"]
  Data --> Bin
  Bin --> Grid["grid_search_only_accuracy.sh<br/>extract_results.py"]
  Grid --> Res["resultados/csv/ e logs/"]
  Res --> Rmd["resultados/comparar.Rmd"]
  Rmd --> Out["comparacao_nq_splade.md e .png"]
```

A tabela a seguir resume cada camada, o controle de versão no Git e sua função no experimento.

| Camada | Caminho | Versionado | Papel no Experimento |
| -- | -- | -- | -- |
| Código original | `seismic/` | Submódulo fixo | Código Rust e scripts originais na *tag* `SIGIR` (`1d57e20`) |
| Adaptação | `adaptador/convert_nq_streaming.py` | Sim | Leitura em *streaming* dos 34 *shards* JSON sem alterar `seismic/` |
| Orquestração | `executar_experimento.py` e `Makefile` | Sim | Execução completa sob teto de `20 GiB` de RAM sem *swap* |
| Dados locais | `dados/` | Não | Arquivos baixados do Hugging Face, binários e índice `.index.seismic` |
| Evidências e análise | `resultados/` | Sim | Logs (`00` a `08`), CSVs, `comparar.Rmd`, relatório `.md` e gráfico `.png` |
| Documentação e escrita | `docs/`, `manuscript/paper/`, `apresentacao/` | Sim | ADRs, análise de diferenças, tradução, artigo ACM e slides |

## Garantias de Reprodutibilidade

- **Código original congelado**: o submódulo `seismic/` aponta para o *commit*
  `1d57e20b490631ba70b7c3479ae979743acea798` (*tag* `SIGIR`), validado no início de `executar_experimento.py`.
- **Dependências travadas**: `.python-version` (`3.12`), `pyproject.toml` e `uv.lock` fixam as versões Python; a
  compilação Rust usa `seismic/rust-toolchain.toml` com `RUSTFLAGS="-C target-cpu=native"`.
- **Execução contida em memória**: os passos pesados executam sob
  `systemd-run --user --scope -p MemoryMax=20G -p MemorySwapMax=0`, com registro completo de tempo e pico de RAM em
  `resultados/logs/` via `/usr/bin/time -v`.
- **Equivalência da conversão**: o adaptador reutiliza `write_sparse_vectors_to_binary_file` e `convert_queries_from_nq`
  do script original e aplica a mesma ordenação dos *shards* (execução atual registrada em
  `resultados/logs/02_conversao.log`; comparação de resumo SHA-256 entre execuções anteriores não está preservada nos
  *logs* atuais).
- **Comparação automatizada**: `resultados/comparar.Rmd` gera `resultados/csv/comparacao_seismic.csv`,
  `resultados/comparacao_nq_splade.md` e `resultados/comparacao_nq_splade.png` diretamente a partir dos CSVs
  versionados.

## Conformidade com Ciência Aberta

- **Licença e atribuição**: [LICENSE](../../LICENSE) define licença MIT para os scripts e documentos da reprodução;
  [NOTICE.md](../../NOTICE.md) registra a procedência do submódulo `seismic/` (MIT), do conjunto `NQ-Splade` (Hugging
  Face), do texto original (CC BY 4.0) e do modelo `acmart` (LPPL).
- **Citação estruturada**: [CITATION.cff](../../CITATION.cff) padroniza metadados bibliográficos desta reprodução e
  referencia o artigo original (DOI `10.1145/3626772.3657769`).
- **Rastreabilidade de decisões**: `docs/adr/` registra decisões estruturais de modo imutável, complementado por
  [docs/DIFERENCAS-REPRODUCAO.md](../DIFERENCAS-REPRODUCAO.md) para desvios de ambiente, resultados e ameaças à
  validade.
- **Padrões de formatação e qualidade**: `.mdformat.toml`, `.latexindent.yaml` e `.pre-commit-config.yaml` mantêm
  consistência sintática sem interferir em `seismic/`.

## Lista de Verificação para Terceiros

1. Clone o repositório com `git clone --recurse-submodules <url-do-repositorio>` e verifique
   `git -C seismic rev-parse HEAD` (`1d57e20b490631ba70b7c3479ae979743acea798`).
2. Instale o ambiente Python com `uv sync --no-install-package seismic`.
3. Baixe `documents.tar.gz` e `queries.tar.gz` de `https://huggingface.co/datasets/tuskanny/seismic-nq-splade` para
   `dados/`.
4. Execute `make experimento` (ou `uv run --no-sync python executar_experimento.py`) e confira os logs em
   `resultados/logs/`.
5. Regere a comparação estatística e visual com `make relatorio` e compare a saída com
   [resultados/comparacao_nq_splade.md](../../resultados/comparacao_nq_splade.md).
