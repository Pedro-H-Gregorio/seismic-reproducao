# ADR 0002: PyANN como Submódulo, com Adaptador e Remendo Mínimo

- **Status:** Aceito
- **Data:** 13/12/2026
- **Contexto Técnico:** `NQ-Splade`, PyANN (HNSW esparso), `uv`, C++/pybind11, AVX-512, limite de memória RAM
- **Relacionado:** [ADR 0001](./0001-conversao-em-streaming.md), [docs/COMPARACAO-PYANNS.md](../COMPARACAO-PYANNS.md),
  `executar_pyann.py`, `adaptador/pyanns/`, `pyproject.toml`

## Contexto e Declaração do Problema

O artigo compara o **Seismic** com o **PyANN**, o melhor *baseline* da Tabela 1. Os valores do PyANN no artigo vêm de
outra máquina e de dez índices que o texto não detalha, então não servem de prova local. Para comparar nas mesmas
condições (documentos, consultas, gabarito exato, máquina e limite de `20 GiB` de RAM), a reprodução precisa executar o
PyANN. Três fatos moldaram a decisão:

1. O PyANN (<https://github.com/hhy3/pyanns>) não tem versões publicadas no PyPI. A reprodução depende de um *commit*
   específico, e o resultado muda se o código mudar.
2. O `setup.py` do PyANN não compila com `pybind11` 3.x nem com `setuptools` 75 em diante, e importa `numpy` e
   `pybind11` durante a compilação.
3. A função `dota_u8_s8_256` do `helpa` (biblioteca incluída no PyANN) usa instruções AVX-512 VNNI sem proteção. O
   processador da reprodução (`i7-13700HX`) não tem AVX-512, e o código não compila nele. A função não participa da
   busca esparsa.

Uma primeira versão deste trabalho colocou o PyANN em uma pasta própria (`comparacao-pyanns/`), com ambiente virtual
separado e *scripts* de *shell*. Isso divergia da estrutura do Seismic (submódulo na raiz, adaptadores em `adaptador/`,
dependências no `pyproject.toml`, orquestrador em Python).

## Decisão

O PyANN segue a mesma estrutura do Seismic:

- **Código de terceiros:** submódulo `pyanns/` na raiz, fixado no *commit* `cbb5c8189d280419def6b96bc1f781e0d24b77ff`,
  sem mudança de algoritmo.
- **Remendo:** `adaptador/pyanns/alteracao_AVX-512.diff` protege `dota_u8_s8_256` com `#if defined(__AVX512VNNI__)` e
  usa um laço escalar nos demais casos. É a única alteração no código de terceiros; o `instalar_pyann.sh` a aplica de
  forma idempotente e o submódulo usa `ignore = dirty` em `.gitmodules`.
- **Adaptadores:** `adaptador/pyanns/` guarda os *scripts* próprios (`converter_csr.py`, `rodar_pyanns.py`,
  `mrr_pyanns.py`), que leem os `.bin` do Seismic e usam o mesmo avaliador de MRR (`adaptador/seismic/avaliar_mrr.py`).
- **Dependências:** o grupo `pyanns` do `pyproject.toml` (`pybind11<3`, `setuptools<75`, `wheel`, `packaging`) e o
  próprio `pyanns` como fonte local `pyanns/python`, com `no-build-isolation-package` e metadados estáticos
  (`tool.uv.dependency-metadata`), todos travados em `uv.lock`. Fica fora das dependências padrão: `make install` não o
  instala.
- **Orquestração:** a preparação dos dados é um comando à parte, `executar_conversao.py` (`make run-conversao`), pois os
  dois experimentos leem os mesmos arquivos: `.bin`, gabarito exato, `qrels` e CSR do PyANN. `executar_seismic.py` e
  `executar_pyann.py` só conferem que esses arquivos existem (mesmos limites `systemd-run` e `/usr/bin/time -v`, um
  *log* por etapa em `resultados/logs/`, opção `--restart`). O `Makefile` expõe `make run-conversao`,
  `make run-seismic`, `make run-mrr`, `make install-pyann` e `make run-pyann`; `RESTART=1` refaz a etapa do comando
  (tudo, o índice ou o grafo).
- **Resultados:** vão para `resultados/dados-coletados/pyanns_R32_L1000_*.tsv`, e as tabelas e figuras saem apenas do
  `resultados/comparar.Rmd`.

```mermaid
flowchart LR
  Sis["seismic/ (SIGIR, 1d57e20)"] --> Prep["make run-conversao"]
  Prep --> Bin["dados/convertidos/data/<br/>documents.bin · queries.bin<br/>gabarito exato · qrels"]
  Bin --> RunS["make run-seismic"]
  Py["pyanns/ (cbb5c81)"] --> Inst["make install-pyann<br/>remendo + uv sync --group pyanns"]
  Inst --> RunP["make run-pyann"]
  Prep --> Csr["dados/convertidos/pyanns/<br/>CSR"]
  Csr --> RunP
  RunP --> Res["resultados/dados-coletados/<br/>pyanns_R32_L1000_*.tsv"]
  RunS --> Res
  Res --> Rmd["make relatorio<br/>comparar.Rmd"]
```

## Consequências

### Resultados Positivos

- **Mesma entrada e mesmo gabarito:** o PyANN lê os mesmos documentos e consultas, convertidos para CSR a partir dos
  `.bin` do Seismic, e é avaliado contra o `groundtruth.tsv` exato e os `qrels` do BEIR NQ.
- **Instalação reprodutível:** um *commit* fixado, versões travadas em `uv.lock` (`numpy` 2.5.5, `pybind11` 2.13.6,
  `setuptools` 74.1.3, `wheel` 0.48.0, `packaging` 26.4) e um comando de instalação idempotente.
- **Um ambiente só:** o PyANN compila no mesmo `.venv` do Seismic, sem ambiente paralelo.
- **Medição auditável:** `resultados/logs/pyanns_00_ambiente.log` registra *commit*, remendo, CPU e versões, e o *log*
  de cada etapa traz tempo e pico de RAM.

### Resultados Negativos e Riscos

- **Código de terceiros modificado no disco:** o remendo altera um arquivo do submódulo. O Git registra só o *commit*; o
  remendo é rastreado em `adaptador/pyanns/`. O risco é o remendo não valer em outro *commit* do PyANN, o que o
  instalador detecta ao conferir o *hash*.
- **`make install` remove o PyANN do ambiente:** `uv sync` sem `--group pyanns` é exato e retira os pacotes do grupo. A
  ordem correta é `make install` e depois `make install-pyann`.
- **Uma configuração de índice em dez:** `M = 32`, `ef_c = 1000`. O PyANN pode ficar mais rápido em outras combinações;
  a razão medida é um limite superior contra o melhor PyANN da grade (não verificado).
- **Latência medida por chamada Python em lote**, e não por binário dedicado como no Seismic; varia de 4% a 5% entre
  execuções do mesmo grafo.
- **Reconstrução do grafo pode mudar o resultado:** a construção usa todas as *threads*; se dois grafos construídos do
  zero são idênticos, não foi verificado. Por isso o `Rmd` compara a execução atual com a anterior.
- **O `make` não aceita `--restart` como argumento:** a interface é `RESTART=1`; o executável Python aceita `--restart`.

## Alternativas Descartadas

1. **Pasta `comparacao-pyanns/` com ambiente virtual próprio e *scripts* em *shell*:** versão inicial. Diverge da
   estrutura do Seismic, duplica o gerenciamento de dependências e deixa o ambiente fora do `uv.lock`.
2. **Instalar o PyANN direto do GitHub (`pip install git+...`):** não permite aplicar o remendo antes da compilação.
3. **Fazer um *fork* do PyANN com o remendo:** muda o repositório de terceiros e dificulta a auditoria de que o
   algoritmo é o original. O remendo de 10 linhas é mais fácil de revisar.
4. **Usar os valores do PyANN publicados no artigo:** máquina, índices e metodologia diferentes; não permite medir
   MRR@10, custo de construção nem pico de RAM.
5. **Rodar as dez combinações de `M` e `ef_c`:** a construção de uma combinação leva cerca de 1 h (`M = 32`,
   `ef_c = 1000`); as dez ficam fora do escopo desta reprodução.
