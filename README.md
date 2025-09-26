# Headjack

Headjack helps you standardize and accelerate how you “teach” AI agents across many projects and companies. Instead of rewriting expectations, standards, or domain context every time you start something new, you compose reusable Markdown programs (small, focused docs) with pinned loadouts (recipes) to generate an AGENTS.md tailored to each project. This keeps your guidance consistent, security‑minded, and easy to share — while remaining flexible enough for project‑specific glossaries or constraints.

Status: Alpha (0.1.0). License: MIT.

## Quickstart (development)

Prereqs: Python 3.12+, uv installed.

Install runtime + dev dependencies (pytest, ruff, mypy) using the `dev` extra:

```bash
uv sync --extra dev
uv run pre-commit install -t pre-commit -t pre-push
uv run headjack --help
```

List built-ins:

```bash
uv run headjack list
```

Create a new program locally:

```bash
uv run headjack create-program glossary-acme --title "Acme Glossary" --tags glossary,docs
```

Import an existing Markdown file as a program:

```bash
uv run headjack import-program ./docs/glossary.md --id glossary-acme
```

Initialize a project-local catalog:

```bash
uv run headjack init
```

What `init` does:

- Creates a local catalog under `.headjack/` so you can author and resolve content per‑project.
- Folders: `.headjack/programs/`, `.headjack/loadouts/`, `.headjack/locks/` and a stub `.headjack/overrides.yml`.
- Build resolution prefers local first: loadouts/programs in `.headjack/` override built‑ins.

Typical workflow:

- `uv run headjack init`
- `uv run headjack create-program glossary-acme --title "Acme Glossary"`
- Create a loadout at `.headjack/loadouts/my-api.yaml` that pins programs (e.g., `base-python@1.0.0`, `glossary-acme@1.0.0`).
- Optionally add variables to `.headjack/overrides.yml`.
- `uv run headjack build my-api -o AGENTS.md`

Optional config:

- `.headjack/config.yml` (not created by init) can set defaults like `default_version`, `default_license`, and future options (e.g., `allow_unknown_vars`).

# Features

## Build

```bash
headjack build python-fastapi-core -o AGENTS.md --vars vars.yml --emit-trace --trace-format json
```

Builds an AGENTS‑style Markdown file from a loadout. Headjack resolves programs in this order: project‑local `.headjack/programs/` first, then built‑in programs packaged with Headjack. Variables are merged in this order: `loadout.variables` < `.headjack/overrides.yml` < `--vars vars.yml`. Unknown placeholders fail the build (unless `--allow-unknown-vars`).

Output and metadata:
- The generated Markdown contains only program text (no headers/comments). This avoids burning LLM tokens.
- Build metadata is written to a sidecar file next to the output (e.g., `AGENTS.md-headjack-trace.json`) recording loadout, programs, and variable keys.
- Control sidecar behavior with `--emit-trace/--no-emit-trace`, `--trace-path`, and `--trace-format json|yaml`.
 - Program compatibility checks (requires/conflicts) are optional; enable with `--validate-compat` if your catalog uses them.

Debugging:
- Use `--debug-markers` to insert HTML comments like `<!-- Program: id@version -->` between program bodies for local inspection. Do not commit outputs with this flag enabled.

Output defaults to `AGENTS.md`, or you can pick a name (e.g., `Python-API-AGENTS.md`). The sidecar name mirrors the chosen file, e.g., `Python-API-AGENTS.md-headjack-trace.json`.

## List

```bash
headjack list
```

Shows available programs and loadouts from the built‑in catalog and the project‑local `.headjack/` directory so you can see what you can compose.

## Init

```bash
headjack init
```

Bootstraps a local catalog in `.headjack/` with `programs/`, `loadouts/`, `locks/`, and a stub `overrides.yml`. Local items override built‑ins during `build`.

## Validate

```bash
headjack validate .headjack/loadouts/my-api.yaml
headjack validate src/headjack/catalog/programs/base-python.md
```

Validates a loadout (YAML) or program (Markdown) for schema correctness. For Loadouts, this checks basic structure; for Programs, Headjack parses frontmatter and content. Use this before sharing your work with others.

## Create Program

```bash
headjack create-program glossary-acme --title "Acme Glossary" --tags glossary,docs
```

Scaffolds a new program in `.headjack/programs/` with minimal, pinned frontmatter and a starter body. Great for quickly authoring project glossaries or local practices without any strict schema.

## Import Program

```bash
headjack import-program ./docs/glossary.md --id glossary-acme
```

Imports an existing Markdown file as a program into `.headjack/programs/`. If your file already has YAML frontmatter, Headjack normalizes it; otherwise, it wraps the content with minimal frontmatter (id, version, title, etc.).

## Doctor

```bash
headjack doctor
```

Prints environment info and catalog paths (built‑in and local) to help you troubleshoot discovery and resolution.

## Trace (Provenance)

When `--emit-trace` is enabled (default), Headjack writes a sidecar file `<output>.headjack-trace.json` (or `--trace-path`), containing:

- Tool/version, timestamp, output file path
- Loadout id/version/title
- Programs (id/version/checksum)
- Variables: by default only the keys; include values with `--trace-include-variables`

Format can be JSON (default) or YAML via `--trace-format yaml`.

Build from a blueprint:

```bash
uv run headjack build python-fastapi-core -o Python-API-AGENTS.md
```

Variable overrides:

- Place defaults in `.headjack/overrides.yml` (either as a flat mapping or under `variables:`).
- Or pass a file via `--vars path.yml`. CLI merges in order: blueprint variables < `.headjack/overrides.yml` < `--vars`.
- Unknown placeholders cause a failure unless you add `--allow-unknown-vars`.

Run tests and linters:

```bash
uv run pytest -q
uv run ruff check && uv run mypy
```

## Snapshot Testing

The CLI render output is covered by snapshot tests using syrupy. On first run or after intentional output changes, update snapshots with:

```bash
uv run pytest -q --snapshot-update
```

Notes:
- Commit the generated `tests/__snapshots__/*.ambr` files.
- Tests disable trace emission (`--no-emit-trace`) to keep snapshots deterministic.
- If a snapshot failure is unexpected, inspect the diff and adjust code or snapshots accordingly.

## Concepts

- Program: a small, reusable Markdown fragment with YAML frontmatter. Typical fields include `id`, `version`, `title`, optional `tags`, and `license`. Programs can be as simple as plain Markdown (no variables), or they can include placeholders like `${project_name}` that get substituted at build time. Programs are easy to author, easy to share, and version‑pinned when referenced.
- Loadout: a declarative recipe that composes an ordered list of programs and defines defaults for variables. Loadouts must reference exact program versions (e.g., `base-python@1.0.0`) for reproducible builds and can be overridden project‑by‑project using `.headjack/overrides.yml` or a `--vars` file.
- Catalogs: built‑in (packaged), local `.headjack/`, and optional plugin packages.

## Security

- No network calls during build. Deterministic output. No eval/templates.
- Optional checksums in facets are verified when present.
- Exact version pins only in committed blueprints; lock files capture resolutions.

## License

MIT. See LICENSE.
