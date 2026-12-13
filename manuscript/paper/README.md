# Manuscrito da reprodução

Esqueleto do artigo de reprodução no formato ACM (`acmart`, `sigconf`), em português.

- `main.tex`: texto, com um comentário por seção dizendo o que escrever.
- `refs.bib`: referências (já traz o artigo original).
- `figures/`: figuras próprias do manuscrito. A figura de latência vem de `resultados/figuras/`, gerada pelo `resultados/comparar.Rmd`.
- `build/`: PDF compilado. Os auxiliares do LaTeX não vão para o Git.
- `../template/`: cópia local do modelo `acmart`, ignorada pelo Git. Copie `acmart.cls` e `ACM-Reference-Format.bst`
  dela para ao lado de `main.tex`; essas duas cópias também não são versionadas.

Compilar:

```bash
make latex
```
