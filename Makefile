VENV=.venv
PYTHON=$(VENV)/Scripts/python
PIP=$(VENV)/Scripts/pip
PYTEST=$(VENV)/Scripts/pytest

.PHONY: venv install test docker-build docker-up clean

venv:
	python -m venv $(VENV)

install: venv
	$(PIP) install -r requirements.txt

test: install
	$(PYTEST) -q

docker-build:
	docker build -t prototipo-catalog -f services/catalog/Dockerfile services/catalog

docker-up: docker-build
	docker-compose up --build

clean:
	-@rd /s /q $(VENV) 2>nul || true
	-@docker-compose down --rmi local || true
