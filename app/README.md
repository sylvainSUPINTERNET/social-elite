# Social Elite API

```` bash

uv sync

uv run uvicorn main:app --reload

````

```` bash

uv run alembic revision --autogenerate -m "add business"

uv run alembic upgrade head

````