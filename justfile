@_default:
    just --list --unsorted

# Install development dependencies
install:
    uv sync --extra dev
    uv run pre-commit install

# Run checkers
check:
    uv run ruff check tests
    uv run ruff format --check tests
    uv run pyrefly check
    uv run pyproject-fmt --check pyproject.toml
    uv run rumdl check .

# Run formatters
format:
    uv run ruff format tests
    uv run pyproject-fmt pyproject.toml
    uv run rumdl check --fix .

# Run all tests
test:
    uv run pytest --template .

# Run continuous integration
ci:
    just check
    just test
