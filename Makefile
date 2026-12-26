.PHONY: up down logs test lint scan clean

up:
	docker compose up --build -d

down:
	docker compose down

logs:
	docker compose logs -f --tail=100

test:
	python -m pytest -q app/tests

lint:
	ruff check app

scan:
	trivy fs --severity HIGH,CRITICAL .

clean:
	docker compose down -v
