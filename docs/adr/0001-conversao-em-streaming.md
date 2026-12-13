# ADR 0001: Conversão em Streaming para o Conjunto NQ-Splade

- **Status:** Aceito
- **Data:** 09/12/2026
- **Contexto Técnico:** `NQ-Splade`, Python, conversão binária, limite de memória RAM

## Contexto e Declaração do Problema

O submódulo `seismic/` (na *tag* `SIGIR`, revisão `1d57e20b490631ba70b7c3479ae979743acea798`) fornece o *script*
`seismic/scripts/convert_json_to_inner_format.py` para converter vetores esparsos no formato binário interno lido pelos
executáveis `build_inverted_index`, `generate_groundtrouth` e `perf_inverted_index`. No modo `--input-format nq`, a
função `convert_documents_from_nq` lista todos os arquivos `.json` da pasta de entrada, lê os 34 *shards* (partições) em
sequência e acumula todos os `2.680.893` dicionários de documentos e identificadores em duas listas na memória principal
antes de gravar `documents.bin`.

Os 34 *shards* do conjunto `NQ-Splade` ocupam `22,82 GiB` (`24,51 GB` decimais) em disco. Em tentativa anterior ao
arranjo atual (sem *log* preservado em `resultados/logs/`), estimou-se consumo de `1,4 GB` por partição em objetos
Python (total estimado entre `45 GB` e `50 GB`), com encerramento por falta de memória no *shard* `20` de `34` (acima de
`27 GB` sob teto de `26 GB`) em máquina com `31 GiB` de RAM úteis (`32 GB` nominais) sem *swap* (área de troca em
disco).

A leitura do código em `seismic/scripts/convert_json_to_inner_format.py` mostra que a função de escrita
`write_sparse_vectors_to_binary_file` utiliza apenas duas operações sobre a sequência de documentos: `len(term_id)` para
gravar o cabeçalho binário com o total de vetores e uma iteração sequencial para gravar cada documento em disco. Três
alternativas foram avaliadas:

1. **Editar `seismic/scripts/convert_json_to_inner_format.py`**: altera arquivo versionado dentro de `seismic/` e viola
   a regra de preservação integral do repositório original na revisão `1d57e20b490631ba70b7c3479ae979743acea798`.
2. **Habilitar *swap* em disco ou trocar de máquina**: gera contenção severa de leitura e escrita e impede a reprodução
   no ambiente disponível de `31 GiB` de RAM úteis (`32 GB` nominais).
3. **Criar um adaptador externo em *streaming* (`adaptador/seismic/convert_nq_streaming.py`)**: importa o módulo
   original em tempo de execução, reaproveita o escritor binário e o leitor de consultas originais e substitui apenas a
   carga de documentos por leitura sob demanda de um *shard* por vez.

O critério de seleção adotado foi preservar o submódulo `seismic/` sem modificações, gerar saída binária idêntica à do
conversor original e manter o consumo de RAM abaixo de `20 GiB` sem *swap*.

## Decisão

O projeto adota o adaptador externo `adaptador/seismic/convert_nq_streaming.py` como etapa de conversão do conjunto
`NQ-Splade` para o formato binário interno do **Seismic**. A solução não altera nenhum arquivo dentro de `seismic/` e
realiza o processamento nas etapas descritas a seguir:

- **Importação sem *bytecode***: carrega `seismic/scripts/convert_json_to_inner_format.py` por meio de
  `importlib.util.spec_from_file_location` com `sys.dont_write_bytecode = True`, impedindo a criação de `__pycache__/`
  dentro de `seismic/`.
- **Ordenação idêntica dos *shards***: a classe `Shards` aplica a mesma chave de ordenação da função
  `convert_documents_from_nq` (`key=lambda x: x.split(".", maxsplit=1)`).
- **Leitura em duas passadas**: na primeira passada (`__init__`), percorre os arquivos para coletar os identificadores e
  responder a `len(docs)` para o cabeçalho de `documents.bin`; na segunda passada (`__iter__`), abre um *shard* por vez
  e entrega cada vetor esparso diretamente a `write_sparse_vectors_to_binary_file`.
- **Reaproveitamento das consultas**: chama `convert_queries_from_nq` e `write_sparse_vectors_to_binary_file` do módulo
  original para gravar `queries.bin`, `doc_ids.npy` e `queries_ids.npy`.

O diagrama a seguir compara o fluxo original em memória com a execução em duas passadas do adaptador externo.

```mermaid
flowchart TD
  Start(["Início da conversão NQ"])
  Orig["convert_documents_from_nq:<br/>acumula 34 shards em RAM"]
  Oom["Estouro de memória<br/>no shard 20 de 34"]
  Pass1["Shards.__init__:<br/>lê e conta IDs por shard"]
  Header["write_sparse_vectors_to_binary_file:<br/>grava total de vetores no cabeçalho"]
  Pass2["Shards.__iter__:<br/>lê 1 shard por vez sob demanda"]
  Out(["Grava documents.bin, queries.bin<br/>e arquivos .npy"])

  Start -- Script original --> Orig
  Orig -- "45 a 50 GB estimados" --> Oom
  Start -- Adaptador em streaming --> Pass1
  Pass1 --> Header
  Header --> Pass2
  Pass2 --> Out

  style Oom fill:#f8d7da,stroke:#f5c6cb,stroke-width:2px,color:#721c24
```

Optou-se por não reimplementar o serializador binário nem editar o submódulo porque a reutilização direta de
`write_sparse_vectors_to_binary_file` garante aderência ao formato esperado pelos binários Rust compilados no *commit*
`1d57e20b490631ba70b7c3479ae979743acea798`.

## Consequências

### Resultados Positivos

- **Consumo de memória reduzido**: na execução completa sobre os 34 *shards* registrada em
  `resultados/logs/02_conversao.log`, o adaptador converteu `2.680.893` documentos e `3.452` consultas em
  `5 min 24,97 s` (`5:24.97`), com pico de `~3,78 GiB` (`3.962.996 kB`, ou `4,06 GB` decimais), `0` trocas de *swap* e
  código de saída `0`. Os arquivos gerados em `dados/convertidos/data/` somam `3.305.812.440` bytes (`documents.bin`),
  `1.413.660` bytes (`queries.bin`), `2.777.405.276` bytes (`doc_ids.npy`) e `110.592` bytes (`queries_ids.npy`). A
  conversão foi executada duas vezes por inteiro (`--forcar-conversao`, hoje `--restart` de `make run-conversao`) e os
  quatro arquivos saíram com SHA-256 idênticos nas duas execuções (a anterior está em `resultados-v1/`). Uma execução
  ainda mais antiga, relatada em `5 min 52 s`, não está preservada nos *logs* (não verificada).
- **Submódulo `seismic/` intacto**: nenhum arquivo rastreado ou arquivo compilado de Python é criado dentro do
  repositório original.
- **Equivalência binária**: uma verificação anterior à reestruturação sobre os 2 primeiros *shards* (via
  `check_equivalencia.py`, removido da árvore atual e sem *log* em `resultados/logs/`) registrou arquivos idênticos byte
  a byte (`documents.bin` com `223.622.860` bytes e `queries.bin` com `1.413.660` bytes, valor este confirmado em
  `dados/convertidos/data/queries.bin`).

### Resultados Negativos e Riscos

- **Leitura dupla em disco**: abrir os `22,82 GiB` (`24,51 GB` decimais) de arquivos JSON em duas passadas acrescenta
  custo de leitura sequencial para contabilizar os identificadores antes de serializar os vetores.
- **Acoplamento às funções internas do módulo original**: alterações futuras na assinatura de
  `write_sparse_vectors_to_binary_file` ou `convert_queries_from_nq` quebrariam a importação dinâmica em
  `adaptador/seismic/convert_nq_streaming.py`.
- **Cobertura restrita ao formato `nq`**: o adaptador trata apenas a estrutura JSON com chave `vectors` usada pelo
  `NQ-Splade` e não resolve a carga em memória do modo `msmarco` (`.jsonl`).

### Estratégias de Mitigação

- **Fixação do submódulo na *tag* `SIGIR`**: o Git registra o submódulo `seismic/` no *commit*
  `1d57e20b490631ba70b7c3479ae979743acea798`, evitando mudanças não intencionais nas funções importadas.
- **Execução controlada e reutilização dos binários**: o processo roda sob
  `systemd-run --user --scope -p MemoryMax=20G -p MemorySwapMax=0`, e os arquivos binários gerados permanecem em
  `dados/convertidos/data/` para evitar reconversão em novas execuções do experimento.
