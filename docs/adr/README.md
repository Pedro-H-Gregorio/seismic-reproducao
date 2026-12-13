# Registros de Decisão Arquitetural

Este diretório mantém a memória arquitetural durável do repositório de reprodução do **Seismic**. Cada decisão
estrutural com impacto sobre reprodutibilidade, isolamento do submódulo ou formato dos artefatos recebe um arquivo
numerado em `docs/adr/`.

## Quando Registrar um ADR

Crie um ADR quando uma mudança alterar fronteiras entre código original e código da reprodução, formato de entrada ou
saída binária, limites de hardware ou garantias de reprodutibilidade. Ajustes de rotina e valores de parâmetros devem
seguir o fluxo documentado no `README.md` e em `docs/DIFERENCAS-REPRODUCAO.md`.

## Formato e Regras

Cada registro segue o modelo em [TEMPLATE.md](./TEMPLATE.md), com nome no padrão `NNNN-titulo-curto.md` e seções
`Contexto`, `Decisão`, `Consequências` e `Alternativas descartadas`. Os estados válidos são `Proposed`, `Accepted`,
`Superseded by ADR-NNNN` e `Deprecated`. Quando uma decisão muda, crie um novo registro que substitua o anterior sem
reescrever o histórico.

## Índice de Decisões

| ADR | Título | Status | Arquivo |
| -- | -- | -- | -- |
| 0001 | Conversão em streaming para o conjunto NQ-Splade | Accepted | [0001-conversao-em-streaming.md](./0001-conversao-em-streaming.md) |
| 0002 | PyANN como submódulo, com adaptador e remendo mínimo | Accepted | [0002-pyanns-como-submodulo-com-adaptador.md](./0002-pyanns-como-submodulo-com-adaptador.md) |
