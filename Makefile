LATEX_MAIN ?= manuscript/paper/main.tex
IMAGEM_R ?= seismic-reproducao-r:local
RENDER_R = rmarkdown::render("resultados/comparar.Rmd", output_file="comparacao_nq_splade.md")

.PHONY: install experimento relatorio relatorio-container check latex latex-wrap latex-check-wrap latex-lint

install:
	git submodule update --init
	uv sync --no-install-package seismic

experimento:
	uv run --no-sync python executar_experimento.py

relatorio:
	Rscript -e '$(RENDER_R)'

# Mesmo relatório, sem R na máquina: só Docker.
relatorio-container:
	docker build --quiet --tag $(IMAGEM_R) docker/analysis
	docker run --rm --user "$$(id -u):$$(id -g)" -e HOME=/tmp \
	  --volume "$(CURDIR)/resultados:/workspace/resultados" $(IMAGEM_R) Rscript -e '$(RENDER_R)'

check:
	uv run pre-commit run --all-files

latex:
	cd manuscript/paper && latexmk -pdf -outdir=build main.tex

latex-wrap:
	latexindent -m -l=.latexindent.yaml -wd $(LATEX_MAIN)

latex-check-wrap:
	latexindent -m -l=.latexindent.yaml -k $(LATEX_MAIN)

latex-lint:
	chktex -q $(LATEX_MAIN)
