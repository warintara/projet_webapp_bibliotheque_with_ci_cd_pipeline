# Makefile DAAR avec environnement virtuel automatique

VENV = .venv
PYTHON = python3
PIP = $(VENV)/bin/pip
PYTEST = $(VENV)/bin/pytest

.PHONY: venv install test ci

venv:
	@echo "=== Creating virtual environment (.venv) if not exists ==="
	@test -d $(VENV) || $(PYTHON) -m venv $(VENV)

install: venv
	@echo "=== Installing dependencies inside .venv ==="
	$(PIP) install -r requirements.txt

test: install
	@echo "=== Running ONLY CI smoke test ==="
	$(PYTEST) -s -v tests/test_ci_smoke.py

ci: test
	@echo "=== CI smoke test finished ==="
