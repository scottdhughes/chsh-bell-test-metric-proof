PYTHON ?= python3
VENV ?= .venv
BIN := $(VENV)/bin
PY := $(BIN)/python
PIP := $(BIN)/pip

.PHONY: venv install local hardware hardware-repeat preview clean

venv:
	$(PYTHON) -m venv $(VENV)

install:
	$(PIP) install -r requirements.txt

local:
	$(PY) chsh_witness.py --mode local

hardware:
	$(PY) chsh_witness.py --mode hardware --instance open-instance

hardware-repeat:
	$(PY) chsh_witness.py --mode hardware --repetitions 3 --instance open-instance --output results/chsh_witness_hardware_repeat.json

preview:
	$(PY) -m http.server 8765

clean:
	rm -rf __pycache__
