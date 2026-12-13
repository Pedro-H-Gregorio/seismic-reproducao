# Manuscrito da Reprodução

Este diretório contém o artigo de reprodução do **Seismic**, em português, no formato ACM (`acmart`, `sigconf`).

## Arquivos

- [main.tex](./main.tex): texto do artigo.
- [refs.bib](./refs.bib): referências bibliográficas.
- `figures/`: diretório local para figuras do manuscrito. A figura de latência utilizada no artigo é gerada a partir de
  [resultados/comparar.Rmd](../../resultados/comparar.Rmd).
- `build/`: saída local da compilação, incluindo o PDF `build/main.pdf`.
- `../template/`: cópia local do modelo ACM. O diretório e as cópias locais de `acmart.cls` e
  `ACM-Reference-Format.bst` não são versionados.

## Compilação

Com o modelo ACM disponível em `manuscript/template/`, copie `acmart.cls` e `ACM-Reference-Format.bst` para
`manuscript/paper/`. Depois, execute na raiz do repositório:

```bash
make latex
```

O comando grava o PDF em `manuscript/paper/build/main.pdf`.
