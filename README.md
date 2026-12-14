# Reprodução do Seismic no Conjunto NQ-SPLADE

Este projeto reproduz parte da avaliação do artigo sobre o **Seismic** (SIGIR 2024). O experimento compara a latência de
consulta e a acurácia do Seismic e do PyANN no conjunto NQ com representações SPLADE. A comparação usa uma das dez
configurações de construção do PyANN avaliadas no artigo.

A reprodução usa o código do Seismic na *tag* `SIGIR`, sem alterações. Para executar o PyANN na máquina utilizada, o
projeto aplica uma alteração de compatibilidade com processadores sem AVX-512. O arquivo de consultas disponibilizado
pelos autores contém 3.452 consultas, enquanto o artigo informa 7.842; a origem da diferença não foi esclarecida.

## Tabela de Conteúdos

- [Estrutura do Repositório](#estrutura-do-reposit%C3%B3rio)
- [Requisitos](#requisitos)
- [Reprodução](#reprodu%C3%A7%C3%A3o)
- [Resultados e Documentação](#resultados-e-documenta%C3%A7%C3%A3o)
- [Referência](#refer%C3%AAncia)

## Estrutura do Repositório

A árvore apresenta os diretórios principais e os arquivos usados na execução. `dados/` contém arquivos locais e não é
versionado.

```text
seismic-reproducao/
├── adaptador/                 # Conversão de dados e integração dos métodos
│   ├── seismic/               # Conversão incremental e avaliação de ranqueamento
│   └── pyanns/                # Conversão CSR, execução e alteração de compatibilidade
├── apresentacao/              # Apresentação da reprodução
├── dados/                     # Dados baixados, convertidos e gerados localmente
│   ├── convertidos/           # Vetores em formato Seismic e PyANN
│   ├── gerados/               # Índice, grafo e gabarito exato
│   └── qrels/                 # Julgamentos de relevância
├── docker/                    # Arquivos para execução em contêiner
│   └── analysis/              # Ambiente R para o relatório de resultados
├── docs/                      # Arquitetura, decisões e tradução do artigo
│   ├── adr/                   # Registros de decisões arquiteturais
│   └── architecture/          # Descrição da arquitetura
├── manuscript/                # Artigo de reprodução
│   └── paper/                 # Texto em LaTeX e instruções de compilação
├── pyanns/                    # Submódulo do PyANN
├── resultados/                # Medições, registros, gráficos e relatório em R
│   ├── dados-coletados/       # Dados de referência e resultados em CSV e TSV
│   ├── figuras/               # Gráficos da comparação
│   └── logs/                  # Registros locais das etapas, não versionados
├── seismic/                   # Submódulo do Seismic na tag SIGIR
├── executar_conversao.py      # Preparação dos dados compartilhados
├── executar_seismic.py        # Construção e avaliação do Seismic
├── executar_mrr.py            # Métricas de ranqueamento do Seismic
├── executar_pyann.py          # Construção e avaliação do PyANN
├── Makefile                   # Comandos de instalação e execução
├── pyproject.toml             # Configuração das dependências Python
├── uv.lock                    # Versões fixadas das dependências
├── CITATION.cff               # Metadados para citação
├── LICENSE                    # Licença do projeto
└── NOTICE.md                  # Avisos sobre componentes de terceiros
```

## Requisitos

- Linux com `systemd-run --user --scope` e `/usr/bin/time`. As etapas pesadas usam limite de 20 GiB de memória, sem
  memória de troca (*swap*).
- Git, `make`, `uv` e Python 3.12.
- Rust no canal *nightly*, instalado com `rustup`, e o `cargo`. O canal é escolhido por `seismic/rust-toolchain.toml`. A
  compilação do Seismic é obrigatória e roda dentro de `make run-conversao`.
- Compiladores C e C++ (`gcc` e `g++`) para compilar o PyANN em `make install-pyann`.
- Espaço em disco para os dados originais, os arquivos extraídos e convertidos, o índice e o grafo. Os dados ocupam
  dezenas de GiB.
- Para gerar o relatório, `Rscript`, `rmarkdown`, `knitr` e `pandoc`, ou Docker.

## Reprodução

Execute os comandos na raiz do repositório. Os dados brutos precisam ser baixados antes da preparação. A preparação é
compartilhada pelos dois experimentos; depois dela, o Seismic e o PyANN podem ser executados separadamente.

### 1. Obter o Código

```bash
git clone --recurse-submodules https://github.com/Pedro-H-Gregorio/seismic-reproducao.git
cd seismic-reproducao
make install
```

Em uma cópia já clonada, `make install` inicializa os submódulos e instala as dependências Python. A reprodução usa o
Seismic no *commit* `1d57e20b490631ba70b7c3479ae979743acea798` e o PyANN no *commit*
`cbb5c8189d280419def6b96bc1f781e0d24b77ff`.

### 2. Baixar e Preparar os Dados

```bash
mkdir -p dados
wget "https://huggingface.co/datasets/tuskanny/seismic-nq-splade/resolve/main/documents.tar.gz?download=true" -O dados/documents.tar.gz
wget "https://huggingface.co/datasets/tuskanny/seismic-nq-splade/resolve/main/queries.tar.gz?download=true" -O dados/queries.tar.gz
make run-conversao
```

A preparação começa compilando o Seismic com `cargo build --release` e `RUSTFLAGS="-C target-cpu=native"`, por isso o
Rust precisa estar instalado antes deste passo. Depois, extrai os arquivos quando necessário, converte os vetores, gera
o gabarito exato, obtém os julgamentos de relevância e prepara os dados do PyANN. Para refazer as etapas mesmo quando os
arquivos já existem, execute `make run-conversao RESTART=1`.

### 3. Executar o Seismic

```bash
make run-seismic
make run-mrr
```

O primeiro comando constrói o índice e executa a busca e a grade de parâmetros. O segundo calcula MRR@10 e nDCG@10. Para
reconstruir o índice, use `make run-seismic RESTART=1`.

### 4. Executar o PyANN

Após `make install` e `make run-conversao`, execute:

```bash
make install-pyann
make run-pyann
```

O primeiro comando aplica a alteração de compatibilidade e instala o PyANN. O segundo constrói o grafo e executa as
buscas e a avaliação de ranqueamento. Para reconstruir o grafo, use `make run-pyann RESTART=1`; a execução guarda os
resultados anteriores como `*_anterior.tsv`.

### 5. Gerar o Relatório

```bash
make relatorio
```

Para usar Docker em vez de uma instalação local do R, execute `make relatorio-container`.

## Resultados e Documentação

- [Resultados](./resultados/README.md): descrição dos dados coletados, registros e gráficos.
- [Relatório de comparação](./resultados/comparar.md): tabelas e análise geradas a partir dos resultados.
- [Manuscrito](./manuscript/paper/README.md): arquivos e instruções de compilação do artigo de reprodução.
- [Arquitetura](./docs/architecture/architecture.md): componentes e fluxo de execução.
- [Decisões arquiteturais](./docs/adr/README.md): conversão incremental e integração do PyANN.

## Referência

Bruch, S., Nardini, F. M., Rulli, C. e Venturini, R. (2024). *Efficient Inverted Indexes for Approximate Retrieval over
Learned Sparse Representations*. Proceedings of the 47th International ACM SIGIR Conference on Research and Development
in Information Retrieval. ACM.
