# Makefile for mumzworld-shopping-agent
# Windows users: run the commands under each target manually, or use Git Bash / WSL.

.PHONY: setup run eval ui clean

## Install dependencies
install:
	pip install -r requirements.txt

## Generate catalog + build FAISS index
setup:
	python data/generate_catalog.py
	python data/build_index.py

## Run agent from CLI (pass QUERY="..." to override)
QUERY ?= My baby is 6 months old and we are starting solids.
run:
	python -m agent.core "$(QUERY)"

## Run the Streamlit UI
ui:
	streamlit run app/streamlit_app.py

## Run the evaluation suite (fast, no Arabic pass)
eval:
	python evals/run_evals.py

## Run evals with Arabic generation (slower)
eval-arabic:
	python evals/run_evals.py --arabic

## Remove generated data (index only; catalog.json kept for reproducibility)
clean:
	rm -rf data/faiss_index
	rm -f evals/results.json
