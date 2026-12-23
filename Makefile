up:
	docker compose up -d --wait

setup:
	uv sync
	ollama pull $${LLM_MODEL:-qwen3:4b}
	uv run python -m ingest.load_seed

scrape:
	uv run python -m ingest.scrape_olx --target 3000
	uv run python -m ingest.scrape_avtoelon --pages 50

test:
	uv run pytest -q

reset:
	docker compose down -v && docker compose up -d --wait

.PHONY: up setup scrape test reset