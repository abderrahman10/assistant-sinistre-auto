# Commands

Run from the project root.

## Install

```bash
uv sync                          # install / update dependencies (after every git pull)
uv add <package>                 # add a dependency
uv add --dev <package>           # add a dev tool
```

## Run the API

```bash
uv run uvicorn assistant_sinistre_auto.main:app --reload
```

- Health: http://127.0.0.1:8000/health
- Docs: http://127.0.0.1:8000/docs
- Stop: `Ctrl+C`

## Ruff (lint + format)

```bash
uv run ruff check . --fix        # find and fix code issues
uv run ruff format .             # format the code
```

## Tests

```bash
uv run pytest -v
```
