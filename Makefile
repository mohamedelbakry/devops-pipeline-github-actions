.PHONY: install check lint test docker-build

install:
	pip install -r requirements-dev.txt

# The same three checks the CI lint and test jobs run.
check: lint test

lint:
	ruff check .
	ruff format --check .

test:
	python -m pytest -q

docker-build:
	docker build -t notes-api:local .
