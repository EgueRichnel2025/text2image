.PHONY: install install-planner install-generator install-composition test validate lint

install:
	python -m pip install -e .

install-planner:
	python -m pip install -e ".[planner-training]"

install-generator:
	python -m pip install -e ".[image-generation]"

install-composition:
	python -m pip install -e ".[composition]"

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

validate:
	PYTHONPATH=src python scripts/validate_project.py

lint:
	ruff check src scripts tests
