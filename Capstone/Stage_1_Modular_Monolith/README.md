# Stage 1 · Python checks

Run these commands from the repository root. On every local commit, including documentation-only commits, pre-commit runs these checks in order.

1. Ruff checks the Stage 1 directory and applies safe lint fixes.
2. Ruff formats Python files in Stage 1.
3. pytest runs the full Stage 1 unit suite once using the project lockfile.

The checks stay within Stage 1 even when you commit changes elsewhere. GitHub Actions runs Ruff on relevant pushes and pull requests.

## Enable automatic fixes once per clone

```sh
uv tool install pre-commit
pre-commit install
pre-commit run --all-files
```

If your shell cannot find `pre-commit`, run `uv tool update-shell` and restart the terminal. The hooks download Ruff through `uvx` on first use.

Ruff scans the whole Stage 1 directory, so it can also edit files outside the staged list. If a hook changes tracked files or a test fails, the commit pauses. Review `git diff`, fix any remaining issues, stage the intended changes and retry. To run just the unit test hook, use `pre-commit run stage-1-pytest`.

## Check without editing

```sh
uvx ruff@0.17.8 check Capstone/Stage_1_Modular_Monolith
uvx ruff@0.17.8 format --check Capstone/Stage_1_Modular_Monolith
```

Linting catches unused imports and undefined names. Formatting standardizes spacing, indentation and line wrapping. To apply fixes manually, add `--fix` to the lint command and remove `--check` from the format command.

## Run the tests

```sh
cd Capstone/Stage_1_Modular_Monolith
uv run --locked python -m pytest tests/unit -q
```

See the [interview questions](interview.md) for examples.
