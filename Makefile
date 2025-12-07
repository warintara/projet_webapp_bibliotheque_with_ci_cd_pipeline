VENV=.venv
PYTHON=$(VENV)/bin/python3
PYTEST=$(VENV)/bin/pytest

install:
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install -U pip
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTEST) -s -v tests/test_ci_smoke.py
