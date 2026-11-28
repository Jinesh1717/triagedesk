.PHONY: install test run-backend run-frontend all

install:
	pip install -r backend/requirements.txt
	cd frontend && npm install

test:
	python -m pytest backend/tests -v

run-backend:
	cd backend && python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload

run-frontend:
	cd frontend && npm run dev -- --host 127.0.0.1

all:
	@echo "Run 'make run-backend' in one terminal and 'make run-frontend' in another."
