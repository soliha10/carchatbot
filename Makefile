up:
	docker compose up -d --wait

setup:
	uv sync
	ollama pull $${LLM_MODEL:-qwen3:4b-instruct-2507-q4_K_M}
	ollama pull bge-m3
	uv run python -m ingest.load_seed
	uv run python -m ingest.embed_docs

run:
	uv run python -m app.ui.gradio_app

ask:
	uv run python -m app.agent.agent

scrape:
	uv run python -m ingest.scrape_olx --target 3000
	uv run python -m ingest.scrape_avtoelon --pages 50

test:
	uv run pytest -q

eval:
	uv run python -m eval.run_eval

reset:
	docker compose down -v && docker compose up -d --wait

.PHONY: up setup run ask scrape test eval reset
