init:
	cp web.example.env web.env
	docker-compose up

format_code:
	uv run --frozen --only-group lint ruff format .
	uv run --frozen --only-group lint ruff check --fix .

lint:
	uv run --frozen --only-group lint ruff format --check .
	uv run --frozen --only-group lint ruff check .

lock:
	uv lock --upgrade
