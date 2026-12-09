# Ambiente R mínimo para renderizar resultados/comparar.Rmd sem R na máquina.
# A imagem rocker/r-ver:4.1.2 fixa o R e usa um snapshot datado do CRAN, então rmarkdown e knitr
# saem sempre nas mesmas versões.
FROM rocker/r-ver:4.1.2

RUN apt-get update \
    && apt-get install --yes --no-install-recommends pandoc \
    && rm -rf /var/lib/apt/lists/* \
    && Rscript -e 'install.packages(c("rmarkdown", "knitr"))'

WORKDIR /workspace
