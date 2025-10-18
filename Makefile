.PHONY: install test run docker-up docker-down

install:
	pip install -r backend/requirements.txt -r backend/requirements-dev.txt

test:
	cd backend && CHECKER_ENABLED=false python -m pytest tests/

run:
	cd backend && uvicorn app.main:app --reload --port 8000

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down
