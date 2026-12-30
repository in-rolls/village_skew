.PHONY: analyze figures test lint all

all: analyze figures test

analyze:
	python3 scripts/analyze_skew.py
	PYTHONPATH=. python3 scripts/analyze_deep_skew.py

figures:
	MPLCONFIGDIR=/tmp python3 scripts/make_figures.py

test:
	PYTHONPATH=. pytest -v

lint:
	black --check scripts tests
	isort --profile black --check scripts tests
	flake8 --max-line-length=88 scripts tests
