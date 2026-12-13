LATEX_MAIN ?= manuscript/paper/main.tex
IMAGEM_R ?= seismic-reproducao-r:local
RENDER_R = rmarkdown::render("resultados/comparar.Rmd")
RESTART ?=
FLAG_RESTART = $(if $(RESTART),--restart,)
PYANN_M ?= 32
PYANN_EFC ?= 1000

.PHONY: install install-pyann run-conversao run-seismic run-mrr run-pyann relatorio relatorio-container check latex latex-wrap latex-check-wrap latex-lint

install:
	git submodule update --init seismic pyanns
	uv sync --no-install-package seismic

install-pyann:
	bash adaptador/pyanns/instalar_pyann.sh


run-conversao:
	uv run --no-sync python executar_conversao.py $(FLAG_RESTART)

run-seismic:
	uv run --no-sync python executar_seismic.py $(FLAG_RESTART)

run-mrr:
	uv run --no-sync python executar_mrr.py

run-pyann:
	uv run --no-sync python executar_pyann.py --M $(PYANN_M) --ef-construcao $(PYANN_EFC) $(FLAG_RESTART)


relatorio:
	Rscript -e '$(RENDER_R)'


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
