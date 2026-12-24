# Stage 1 · Python checks

Run these commands from the repository root. The hooks target Stage 1 Python files. GitHub Actions checks this directory on relevant pushes and pull requests.

## Enable automatic fixes once per clone

```sh
uv tool install pre-commit
pre-commit install
pre-commit run --all-files
```

If your shell cannot find `pre-commit`, run `uv tool update-shell` and restart the terminal. The hooks download Ruff through `uvx` on first use.

When a hook edits a staged file, Git pauses the commit. Review the changes with `git diff`, stage the changes you want and retry the commit. Fix any remaining lint errors reported by Ruff.

## Check without editing

```sh
uvx ruff@0.17.8 check Capstone/Stage_1_Modular_Monolith
uvx ruff@0.17.8 format --check Capstone/Stage_1_Modular_Monolith
```

Linting catches unused imports and undefined names. Formatting standardizes spacing, indentation and line wrapping. To apply fixes manually, add `--fix` to the lint command and remove `--check` from the format command.

## Run the tests

```sh
cd Capstone/Stage_1_Modular_Monolith
uv run python -m pytest tests/unit -q
```

See the [interview questions](interview.md) for examples.
