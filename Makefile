# FreshScan AI — Makefile
# Usage: make <target>

.PHONY: help setup setup-backend setup-frontend download-data validate-data prepare-data \
        train-classifier train-ripeness evaluate run-backend run-frontend run test clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ─── Setup ───────────────────────────────────────────────

setup: setup-backend setup-frontend ## Full project setup

setup-backend: ## Setup Python environment
	python -m venv .venv
	.venv/Scripts/pip install -r requirements.txt

setup-frontend: ## Setup frontend dependencies
	cd frontend && npm install

# ─── Data Pipeline ───────────────────────────────────────

download-data: ## Download all datasets
	python scripts/data/download_fruits360.py
	python scripts/data/download_ripeness.py

validate-data: ## Validate downloaded datasets
	python scripts/data/validate_dataset.py

prepare-data: ## Prepare datasets for training
	python scripts/data/prepare_dataset.py

# ─── Training ────────────────────────────────────────────

train-classifier: ## Train classification model
	python training/classification/train.py

train-ripeness: ## Train all ripeness models
	python training/ripeness/train.py --fruit banana
	python training/ripeness/train.py --fruit mango
	python training/ripeness/train.py --fruit tomato

train-all: train-classifier train-ripeness ## Train all models

# ─── Evaluation ──────────────────────────────────────────

evaluate: ## Run all evaluations
	python evaluation/evaluate_classifier.py
	python evaluation/evaluate_ripeness.py --fruit banana
	python evaluation/evaluate_ripeness.py --fruit mango
	python evaluation/evaluate_ripeness.py --fruit tomato
	python evaluation/calibrate_threshold.py

# ─── Run Application ────────────────────────────────────

run-backend: ## Start FastAPI backend
	cd backend && uvicorn app.main:app --reload --port 8000

run-frontend: ## Start Vite frontend
	cd frontend && npm run dev

run: ## Show run instructions
	@echo "Run in two terminals:"
	@echo "  Terminal 1: make run-backend"
	@echo "  Terminal 2: make run-frontend"

# ─── Testing ─────────────────────────────────────────────

test: ## Run all tests
	python -m pytest backend/tests/ -v
	python -m pytest tests/ -v

test-backend: ## Run backend tests only
	python -m pytest backend/tests/ -v

# ─── Utilities ───────────────────────────────────────────

predict: ## Run CLI prediction (usage: make predict IMAGE=path/to/image.jpg)
	python scripts/predict.py --image $(IMAGE)

clean: ## Clean generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .pytest_cache
