.PHONY: all analyze test lint

FINDINGS := 01_population_and_targeting 02_female_illiteracy 03_missing_girls 04_density_and_area 05_public_goods_deficits

all: analyze test

analyze:
	@for dir in $(FINDINGS); do \
		echo "=== Running $$dir ==="; \
		MPLCONFIGDIR=/tmp PYTHONPATH=. python3 $$dir/analyze.py; \
	done

test:
	PYTHONPATH=. pytest -v

lint:
	black --check common tests $(addsuffix /analyze.py,$(FINDINGS))
	isort --profile black --check common tests $(addsuffix /analyze.py,$(FINDINGS))
	flake8 --max-line-length=88 common tests $(addsuffix /analyze.py,$(FINDINGS))
