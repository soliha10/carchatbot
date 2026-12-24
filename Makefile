up:
	docker compose up -d --wait

setup:
	uv sync
	ollama pull $${LLM_MODEL:-gemma4:e2b-it-qat}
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

images:
	uv run python -m ingest.fetch_images

test:
	uv run pytest -q

eval:
	uv run python -m eval.run_eval

reset:
	docker compose down -v && docker compose up -d --wait

.PHONY: up setup run ask scrape images test eval reset
