PYTHON ?= python3
VENV ?= .venv
BIN := $(VENV)/bin
PY := $(BIN)/python
PIP := $(BIN)/pip

.PHONY: venv install local hardware preview clean

venv:
	$(PYTHON) -m venv $(VENV)

install:
	$(PIP) install -r requirements.txt

local:
	$(PY) chsh_witness.py --mode local

hardware:
	$(PY) chsh_witness.py --mode hardware --instance open-instance

preview:
	$(PY) -m http.server 8765

clean:
	rm -rf __pycache__
