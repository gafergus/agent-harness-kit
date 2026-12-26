.PHONY: sync test install-tool build

sync:
	uv sync

test:
	uv run pytest -v

install-tool:
	uv tool install . --force

build:
	uv build
