# Reprodução do Seismic no Conjunto NQ-Splade

Este repositório reproduz o índice invertido aproximado **Seismic** (*SIGIR 2024*) sobre o conjunto de dados
`NQ-Splade`, seguindo os comandos e parâmetros originais do repositório oficial. O projeto adota práticas de ciência
aberta (*Open Science*): mantém o código original como submódulo Git congelado na *tag* `SIGIR`, fixa as dependências
Python via `uv`, isola a adaptação necessária em arquivo externo e reúne os *logs* de execução, as planilhas CSV e o
*script* em R para comparação com o artigo.

## Pergunta de Pesquisa

**Os resultados do artigo original (SIGIR 2024, Tabela 1, `SPLADE` no `NQ`) se mantêm em um hardware reduzido, usando a
mesma metodologia e as consultas disponibilizadas pelos autores? Conseguimos um resultado similar ao do artigo?**

- **Mesmos dados dos autores**: `NQ-Splade` (`2.680.893` documentos), o menor dos dois conjuntos do artigo. O `MS MARCO`
  (`8,8` milhões de passagens) não foi executado.
- **Consultas disponibilizadas**: o conjunto publicado em `tuskanny/seismic-nq-splade` tem `3.452` consultas, e o artigo
  cita `7.842`. Isso é uma limitação (ver [Diferenças da reprodução](./docs/DIFERENCAS-REPRODUCAO.md)).
- **Hardware reduzido**: `i7-13700HX` de *notebook*, com o experimento limitado a `20 GiB` de RAM e sem *swap* (a
  máquina tem `31 GiB`), contra o `i9-9900K` com `64 GiB` do artigo.
- **Mesma metodologia**: código do Seismic na *tag* `SIGIR`, sem alterações, busca com 1 *thread* e latência média por
  consulta no menor tempo com `recall@10` acima de cada corte de `90%` a `97%`.
- **Parâmetros do índice**: o README do Seismic usa `--n-postings 3500`, e o artigo reporta `λ = 5.250`. São o mesmo
  valor: o código trunca cada lista em `3.500 × 1,5 = 5.250` entradas. A reprodução usa os parâmetros do README, que
  equivalem aos do artigo.

## Tabela de Conteúdos

- [Pergunta de Pesquisa](#pergunta-de-pesquisa)
- [Estrutura do Repositório](#estrutura-do-reposit%C3%B3rio)
- [Dependências e Submódulo](#depend%C3%AAncias-e-subm%C3%B3dulo)
  - [Requisitos de Sistema](#requisitos-de-sistema)
- [Como Reproduzir o Experimento](#como-reproduzir-o-experimento)
  - [1. Clonar o Repositório e Sincronizar o Submódulo](#1-clonar-o-reposit%C3%B3rio-e-sincronizar-o-subm%C3%B3dulo)
  - [2. Instalar as Dependências Python com `uv`](#2-instalar-as-depend%C3%AAncias-python-com-uv)
  - [3. Baixar os Dados do Conjunto `NQ-Splade`](#3-baixar-os-dados-do-conjunto-nq-splade)
  - [4. Preparar os Dados (obrigatório)](#4-preparar-os-dados-obrigat%C3%B3rio)
  - [5. Executar o Seismic](#5-executar-o-seismic)
  - [6. Comparar com o PyANN](#6-comparar-com-o-pyann)
- [Resultados, Planilhas CSV e Comparação em R](#resultados-dados-coletados-e-compara%C3%A7%C3%A3o-em-r)
- [Ciência Aberta e Artigo de Reprodução](#ci%C3%AAncia-aberta-e-artigo-de-reprodu%C3%A7%C3%A3o)
- [Documentação Complementar](#documenta%C3%A7%C3%A3o-complementar)
- [Referência Bibliográfica](#refer%C3%AAncia-bibliogr%C3%A1fica)

## Estrutura do Repositório

- `seismic/`: submódulo Git apontando para o repositório oficial do **Seismic** na *tag* `SIGIR` (*commit*
  `1d57e20b490631ba70b7c3479ae979743acea798`), preservado sem modificações.
- `pyanns/`: submódulo Git apontando para o **PyANN** (<https://github.com/hhy3/pyanns>), o melhor *baseline* do artigo,
  no *commit* `cbb5c8189d280419def6b96bc1f781e0d24b77ff`, sem mudança de algoritmo (só o remendo descrito em
  [docs/COMPARACAO-PYANNS.md](./docs/COMPARACAO-PYANNS.md)).
- `adaptador/seismic/convert_nq_streaming.py`: adaptador em Python que lê os 34 *shards* (partições) JSON um por vez em
  *streaming* (leitura sob demanda) para respeitar o limite de RAM sem alterar o submódulo.
- `adaptador/pyanns/`: adaptadores do PyANN (conversão dos `.bin` do Seismic para CSR, busca e MRR@10), o remendo
  `alteracao_AVX-512.diff` e o instalador `instalar_pyann.sh`.
- `executar_conversao.py`: preparação dos dados, obrigatória antes de qualquer experimento. Compila o Seismic, converte
  os documentos e as consultas, gera o gabarito exato, baixa os `qrels` e converte os `.bin` para o formato do PyANN.
  Rode com `make run-conversao`.
- `executar_seismic.py`: orquestrador do Seismic em Python que executa a indexação, a busca, a varredura em grade, a
  consolidação em CSV e a comparação em R. Rode com `make run-seismic`.
- `executar_mrr.py` e `adaptador/seismic/avaliar_mrr.py`: etapa opcional, depois do experimento principal. Calculam
  MRR@10 e nDCG@10 das 50 configurações da grade com os julgamentos de relevância do BEIR NQ (baixados por
  `make run-conversao`) e gravam `resultados/dados-coletados/mrr_grid.tsv` e `mrr_exato.tsv`. O artigo não reporta
  MRR@10 para o NQ: é uma verificação adicional. Rode com `make run-mrr`.
- `executar_pyann.py`: orquestrador do PyANN, no mesmo molde do `executar_seismic.py`. Constrói o grafo e grava
  latência, recall@10, MRR@10 e nDCG@10. Rode com `make run-pyann`.
- `pyproject.toml`, `uv.lock` e `.python-version`: configuração e trava de dependências Python gerenciadas pelo `uv` (o
  grupo `pyanns` traz as dependências de compilação do PyANN).
- `dados/`: pasta local (não versionada no Git) para os arquivos compactados do Hugging Face, os JSONs extraídos, os
  binários convertidos em `dados/convertidos/data/` (e o CSR do PyANN em `dados/convertidos/pyanns/`) e, em
  `dados/gerados/`, o índice `.index.seismic`, o gabarito, a saída da consulta de exemplo e o grafo do PyANN
  (`dados/gerados/pyanns/`).
- `resultados/`: *logs* (`logs/`), dados coletados (`dados-coletados/`), o relatório em R Markdown (`comparar.Rmd`), o
  `comparar.md` gerado por ele e as figuras (`figuras/`).
- `docs/`: registros de decisão (`docs/adr/`), análise comparativa e tradução integral do artigo para português.
- `apresentacao/`: apresentação em PowerPoint da reprodução (`apresentacao-seismic.pptx`).
- `manuscript/`: artigo de reprodução em LaTeX (`paper/`, formato ACM `acmart`); o modelo oficial fica em
  `manuscript/template/` e não é versionado.
- `LICENSE`, `CITATION.cff` e `NOTICE.md`: licença, metadados de citação e avisos sobre o código de terceiros.
- `Makefile`, `.pre-commit-config.yaml` e `.mdformat.toml`: atalhos de execução e verificação de formatação.

## Dependências e Submódulo

A dependência central desta reprodução é o próprio código-fonte do **Seismic**, congelado exatamente na versão usada no
artigo:

- **Submódulo Git**: o arquivo `.gitmodules` aponta `seismic/` para `https://github.com/tusKANNy/seismic.git`, fixado no
  *commit* `1d57e20b490631ba70b7c3479ae979743acea798` (*tag* `SIGIR`). Ao iniciar a preparação dos dados,
  `executar_conversao.py` confere esse *commit* e aborta caso o submódulo esteja em outra revisão. O submódulo `pyanns/`
  segue a mesma regra no *commit* `cbb5c8189d280419def6b96bc1f781e0d24b77ff`, conferido por `executar_pyann.py`.
- **Dependência no `uv`**: o arquivo `pyproject.toml` requer Python `>=3.12,<3.13` e declara `seismic` em
  `[project.dependencies]` e em `[tool.uv.sources]` (`seismic = { path = "seismic", editable = true }`), junto de
  `numpy`, `pandas`, `tqdm` e `tabulate` (usados pelo adaptador e pelos *scripts* de `seismic/scripts/`), todos travados
  em `uv.lock`. O grupo opcional `pyanns` (`uv sync --group pyanns`, via `make install-pyann`) acrescenta `pybind11`,
  `setuptools`, `wheel`, `packaging` e o `pyanns` compilado de `pyanns/python`.

### Requisitos de Sistema

- **Sistema operacional**: Linux com `systemd-run` em modo usuário (`--user --scope`) para conter picos de memória em
  `20 GiB` sem *swap* (`MemoryMax=20G`, `MemorySwapMax=0`) e `/usr/bin/time` para medir uso de RAM e tempo.
- **Compilador Rust**: canal *nightly* exigido por `seismic/rust-toolchain.toml` (`rustc` e `cargo`).
- **Gerenciador Python**: `uv` com suporte a Python `3.12`.
- **Relatório em R**: `Rscript` com os pacotes `rmarkdown` e `knitr` e o `pandoc` instalados, **ou** apenas o Docker.
  Sem R na máquina, o relatório roda no contêiner `docker/analysis/Dockerfile` (R `4.1.2` com pacotes de um *snapshot*
  datado do CRAN).
- **Memória e disco**: Máquina com 16GB de RAM livre para poder executar o experimento e cerca de `42 GiB` livres em
  disco para dados brutos (`4,94 GiB` / `5,30 GB`), extraídos (`22,83 GiB` / `24,52 GB`), convertidos (`5,67 GiB` /
  `6,08 GB`, com `doc_ids.npy`) e índice (`5,57 GiB` / `5,98 GB`).

## Como Reproduzir o Experimento

Execute os passos abaixo a partir do terminal para reproduzir o experimento completo do zero.

### 1. Clonar o Repositório e Sincronizar o Submódulo

Clone o repositório inicializando o submódulo na revisão congelada:

```bash
git clone --recurse-submodules <url-do-repositorio>
cd seismic-reproducao
```

Em um clone já existente sem submódulos inicializados, sincronize e confira o *commit* da *tag* `SIGIR`:

```bash
git submodule update --init --recursive
git -C seismic rev-parse HEAD
git -C pyanns rev-parse HEAD
```

A saída esperada é `1d57e20b490631ba70b7c3479ae979743acea798` (`seismic/`) e `cbb5c8189d280419def6b96bc1f781e0d24b77ff`
(`pyanns/`).

### 2. Instalar as Dependências Python com `uv`

Crie o ambiente `.venv` na raiz do repositório instalando as dependências travadas em `uv.lock`:

```bash
make install  
```

### 3. Baixar os Dados do Conjunto `NQ-Splade`

Baixe os arquivos compactados do conjunto oficial `tuskanny/seismic-nq-splade` no Hugging Face para a pasta `dados/`:

```bash
mkdir -p dados
wget "https://huggingface.co/datasets/tuskanny/seismic-nq-splade/resolve/main/documents.tar.gz?download=true" -O dados/documents.tar.gz
wget "https://huggingface.co/datasets/tuskanny/seismic-nq-splade/resolve/main/queries.tar.gz?download=true" -O dados/queries.tar.gz
```

O passo 4 (`make run-conversao`) extrai `documents.tar.gz` e `queries.tar.gz` automaticamente na primeira execução caso
`dados/documents/` e `dados/queries/` ainda não existam.

### 4. Preparar os Dados (obrigatório)

Antes de qualquer experimento, converta os dados. Este passo é o mesmo para o Seismic e para o PyANN e produz os
arquivos que os dois leem, de modo que ambos comparam os mesmos vetores e o mesmo gabarito:

```bash
make run-conversao
```

Para refazer tudo mesmo que os arquivos já existam, use `RESTART=1` (o `make` não aceita `--restart` como argumento; o
executável aceita):

```bash
make run-conversao RESTART=1  
```

Cada etapa grava seu *log* em `resultados/logs/` e é pulada quando o resultado já existe:

1. **Compilação (`01_compilacao.log`)**: compila os binários Rust originais em `seismic/` com
   `RUSTFLAGS="-C target-cpu=native" cargo build --release`. Valida antes o *commit*
   `1d57e20b490631ba70b7c3479ae979743acea798`.
2. **Conversão em *streaming* (`02_conversao.log`)**: executa `adaptador/seismic/convert_nq_streaming.py` sobre
   `dados/documents/` e `dados/queries/queries.test.json`, gerando os binários em `dados/convertidos/data/`.
3. **Gabarito exato (`04_groundtruth.log`)**: gera os 10 melhores documentos exatos (*top-10*) por consulta usando o
   binário `generate_groundtrouth` (grafia presente no *commit* `1d57e20`).
4. **Julgamentos de relevância**: baixa os `qrels` de teste do BEIR NQ para `dados/qrels/nq_test.tsv`.
5. **CSR do PyANN (`pyanns_conversao_*.log`)**: converte `documents.bin` e `queries.bin` para o formato CSR em
   `dados/convertidos/pyanns/`.

### 5. Executar o Seismic

Com os dados prontos, inicie as etapas do experimento:

```bash
make run-seismic
```

Para reconstruir o índice mesmo que ele já exista em `dados/gerados/`, use `RESTART=1`:

```bash
make run-seismic RESTART=1
```

O executor segue as configurações do `seismic/README.md` para `NQ-Splade` e grava o andamento em `resultados/logs/`:

1. **Ambiente e submódulo (`00_ambiente.log`)**: valida o *commit* `1d57e20b490631ba70b7c3479ae979743acea798` e registra
   CPU, memória, *kernel*, Python e Rust.
2. **Construção do índice (`03_indice.log`)**: executa `build_inverted_index` com `--n-postings 3500`,
   `--centroid-fraction 0.15` e `--summary-energy 0.5`.
3. **Consulta de exemplo e *recall* (`05_consulta.log` e `05_recall.log`)**: executa `perf_inverted_index` com
   `--query-cut 5 --heap-factor 0.7` e calcula a revocação via `seismic/scripts/accuracy.py`.
4. **Varredura em grade (`06_grid_search.log`)**: executa `seismic/scripts/grid_search_only_accuracy.sh` sobre as 50
   combinações de `query_cut` (`1` a `10`) e `heap_factor` (`0.6` a `1.0`), gravando
   `resultados/dados-coletados/grid_search.tsv`.
5. **Extração das melhores configurações (`07_extract_results.log`)**: roda `seismic/scripts/extract_results.py` e
   consolida `resultados/dados-coletados/reproducao_nq_splade.csv` para os cortes de acurácia de 90% a 97%.
6. **Relatório em R Markdown (`08_comparacao_R.log`)**: renderiza `resultados/comparar.Rmd` em `resultados/comparar.md`
   para confrontar os números locais com a Tabela 1 do artigo original e com o PyANN. Sem `Rscript` e com Docker, o
   *runner* usa `make relatorio-container`.

Depois, `make run-mrr` calcula MRR@10 e nDCG@10 das 50 configurações.

### 6. Comparar com o PyANN

Depois do passo 4 (`make run-conversao`), instale e execute o PyANN no mesmo *commit* da reprodução. Ele não depende de
`make run-seismic`, e sim dos dados preparados no passo 4 (cerca de 1 h 15 min, dos quais cerca de 1 h para construir o
grafo):

```bash
make install-pyann  
make run-pyann       
make relatorio 
```

`make run-pyann RESTART=1` constrói outro grafo (o resultado anterior vira `*_anterior.tsv`). Ordem: `make install`
antes de `make install-pyann`, pois o primeiro remove os pacotes do grupo `pyanns.
## Resultados, Dados Coletados e Comparação em R

Todos os artefatos de saída e comparação ficam centralizados em `resultados/`:

| Caminho | Conteúdo |
| -- | -- |
| `resultados/logs/00_ambiente.log` a `08_comparacao_R.log` | Registros completos de cada etapa, com tempo e pico de RAM via `/usr/bin/time -v`. |
| `resultados/dados-coletados/artigo_nq_splade.csv` | Latências médias em `µs` por consulta da Tabela 1 do artigo para `NQ-Splade` (`SEISMIC`, `IOQP`, `SparseIVF`, `GrassRMA` e `PyANN`), nos cortes de 90% a 97%. |
| `resultados/dados-coletados/grid_search.tsv` | Saída bruta das 50 configurações medidas na varredura em grade local (`heap_factor`, `query_cut`, `time`, `recall`). |
| `resultados/dados-coletados/reproducao_nq_splade.csv` | Menor latência local obtida para cada corte de acurácia de 90% a 97% (`recall > corte`, mesmo critério de `extract_results.py`). |
| `resultados/dados-coletados/mrr_grid.tsv`, `mrr_exato.tsv` | MRR@10 e nDCG@10 das 50 configurações do Seismic e do `top-10` exato (`make run-mrr`). |
| `resultados/dados-coletados/pyanns_R32_L1000_{busca,mrr}.tsv` | Varredura de `ef_s` do PyANN: latência, recall@10, MRR@10 e nDCG@10 (`make run-pyann`). |
| `resultados/dados-coletados/*_anterior.*` | Rodadas anteriores (Seismic e PyANN), guardadas para a comparação atual x anterior. |
| `resultados/dados-coletados/comparacao_*.csv` | Tabelas derivadas, gravadas pelo `comparar.Rmd` (artigo x reprodução, Seismic x PyANN e qualidade do ranqueamento). |
| `resultados/comparar.Rmd` | **Único gerador** de tabelas, gráficos e do `.md`: lê `dados-coletados/` e `logs/`. |
| `resultados/comparar.md` | Relatório gerado: Seismic x PyANN, Seismic x artigo, MRR@10 e nDCG@10, custos e rodadas. |
| `resultados/figuras/` | Gráficos gerados pelo `comparar.Rmd` (latência por acurácia; MRR@10 e nDCG@10). A figura de latência entra no artigo. |

Para regerar apenas o relatório em R após uma rodada já concluída, utilize o comando abaixo na raiz do repositório:

```bash
make relatorio
```

Sem R na máquina, o mesmo relatório sai do contêiner (só Docker; a primeira execução baixa a imagem e leva cerca de 1
minuto):

```bash
make relatorio-container
```

## Ciência Aberta e Artigo de Reprodução

O repositório reúne o que outra pessoa precisa para repetir e auditar a reprodução: código de terceiros fixado por
*commit*, dependências travadas em `uv.lock`, *logs* e CSVs em `resultados/`, decisões em `docs/adr/` e licença e
citação nos arquivos da raiz. Os comandos recorrentes ficam no `Makefile`:

| Comando | O que faz |
| -- | -- |
| `make install` | Baixa os submódulos (`seismic/` e `pyanns/`) e sincroniza as dependências com o `uv`. |
| `make run-conversao` | Prepara os dados (obrigatório antes dos experimentos): compilação, conversão, gabarito exato, `qrels` e CSR (`RESTART=1` refaz tudo). |
| `make run-seismic` | Executa o experimento do Seismic: índice, consultas e grade (`RESTART=1` refaz o índice). |
| `make run-mrr` | Calcula MRR@10 e nDCG@10 das 50 configurações do Seismic. |
| `make install-pyann` | Aplica o remendo e compila o PyANN no ambiente do `uv` (depois de `make install`). |
| `make run-pyann` | Executa o PyANN (`RESTART=1` reconstrói o grafo). |
| `make relatorio` | Renderiza `resultados/comparar.Rmd` em Markdown. |
| `make relatorio-container` | Mesmo relatório, no Docker, sem R na máquina. |
| `make check` | Roda as verificações do `pre-commit` (formatação). |
| `make latex` | Compila `manuscript/paper/main.tex` em PDF. |
| `make latex-wrap`, `latex-check-wrap`, `latex-lint` | Quebra de linhas e verificação do LaTeX. |

O artigo de reprodução é escrito em `manuscript/paper/`. As instruções para obter o modelo ACM e compilar estão em
[`manuscript/paper/README.md`](./manuscript/paper/README.md).

## Documentação Complementar

- [ADR 0001: Conversão em Streaming para o Conjunto NQ-Splade](./docs/adr/0001-conversao-em-streaming.md): decisão
  arquitetural que justifica o adaptador externo `adaptador/seismic/convert_nq_streaming.py` frente ao estouro de
  memória do conversor original nos 34 *shards*.
- [ADR 0002: PyANN como Submódulo, com Adaptador e Remendo Mínimo](./docs/adr/0002-pyanns-como-submodulo-com-adaptador.md):
  decisão arquitetural da comparação com o PyANN.
- [Comparação com o PyANN](./docs/COMPARACAO-PYANNS.md): instalação, execução, remendo, medição e limitações.
- [Diferenças da reprodução](./docs/DIFERENCAS-REPRODUCAO.md): comparação com o artigo original, avaliação de
  desempenho, ameaças à validade e inconsistências entre o README do Seismic e o artigo.
- [Tradução do Artigo Original (SEISMIC, SIGIR 2024)](./docs/TRADUCAO-ARTIGO-SEISMIC.md): tradução completa para
  português brasileiro do artigo de referência.

## Referência Bibliográfica

Bruch, S., Nardini, F. M., Rulli, C., e Venturini, R. (2024). *Efficient Inverted Indexes for Approximate Retrieval over
Learned Sparse Representations*. In *Proceedings of the 47th International ACM SIGIR Conference on Research and
Development in Information Retrieval (SIGIR '24)*. ACM.
