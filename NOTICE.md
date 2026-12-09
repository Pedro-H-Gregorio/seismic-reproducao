# Avisos de Terceiros

Este repositório reproduz um experimento de terceiros e não redistribui o código nem os conjuntos de dados originais.

- `seismic/` (submódulo): código do **Seismic** em <https://github.com/tusKANNy/seismic>, *tag* `SIGIR`, *commit*
  `1d57e20b490631ba70b7c3479ae979743acea798`, sob **MIT License** (*Copyright (c) 2024 Rossano Venturini*,
  `seismic/LICENSE.md`). Mantido sem modificações.
- `dados/` (não versionado): conjunto `NQ-Splade` (<https://huggingface.co/datasets/tuskanny/seismic-nq-splade>,
  coleção <https://huggingface.co/collections/tuskanny/seismic-datasets-6610108d39c0f2299f20fc9b>), contendo `2.680.893`
  documentos e `3.452` consultas em vetores SPLADE (`cocondenser-ensembledistil`) derivados do Natural Questions no BEIR.
  Baixado diretamente do Hugging Face em tempo de execução.
- `docs/TRADUCAO-ARTIGO-SEISMIC.md`: tradução para estudo do artigo de Bruch, Nardini, Rulli e Venturini (SIGIR '24,
  DOI `10.1145/3626772.3657769`), publicado sob licença *Creative Commons Attribution 4.0 International* (`CC BY 4.0`).
- `manuscript/template/` (não versionado): modelo `acmart` da ACM, distribuído sob a *LaTeX Project Public License*
  (`LPPL`).
