.PHONY: install update lint lint-ci typecheck test run clean

# Define variables
SRC_DIR=src
TEST_DIR=tests
LINT_TARGETS=$(SRC_DIR) $(TEST_DIR)

# Run install job by default
default: install

# Install dependencies from uv.lock
install:
	uv sync $(ARGS)

# Update dependencies within pyproject.toml's ranges
update:
	uv lock --upgrade

# Run linters locally to fix things
lint:
	uv run ruff check --fix $(LINT_TARGETS)
	uv run ruff format $(LINT_TARGETS)

# Run linters in CI
lint-ci:
	uv run ruff check $(LINT_TARGETS)
	uv run ruff format --check $(LINT_TARGETS)
	uv run mypy

# Type-check src and tests (paths are set in pyproject.toml)
typecheck:
	uv run mypy

# Run tests
test:
	uv run pytest $(TEST_DIR)

# Run the main script
run:
	uv run python $(SRC_DIR)/main.py $(ARGS)

# Clean up the project
clean:
	find . -type f -name '*.pyc' -delete
	find . -type d -name '__pycache__' -delete
