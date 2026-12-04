.PHONY: install update test run clean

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
	uv run black $(LINT_TARGETS)
	uv run isort $(LINT_TARGETS)

# Run linters in CI
lint-ci:
	uv run black --check $(LINT_TARGETS)
	uv run isort --check $(LINT_TARGETS)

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
