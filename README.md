# Headjack

Headjack composes Markdown facets into AGENTS-style files using declarative blueprints.

- Facets: reusable Markdown fragments with YAML frontmatter (id, version, tags, inputs, etc.).
- Blueprints: pinned lists of facets plus variables and output rules.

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

Create a new facet locally:

```bash
uv run headjack create-facet glossary-acme --title "Acme Glossary" --tags glossary,docs
```

Import an existing Markdown file as a facet:

```bash
uv run headjack import-facet ./docs/glossary.md --id glossary-acme
```

Initialize a project-local catalog:

```bash
uv run headjack init
```

What `init` does:

- Creates a local catalog under `.headjack/` so you can author and resolve content per‑project.
- Folders: `.headjack/facets/`, `.headjack/blueprints/`, `.headjack/locks/` and a stub `.headjack/overrides.yml`.
- Build resolution prefers local first: blueprints/facets in `.headjack/` override built‑ins.

Typical workflow:

- `uv run headjack init`
- `uv run headjack create-facet glossary-acme --title "Acme Glossary"`
- Create a blueprint at `.headjack/blueprints/my-api.yaml` that pins facets (e.g., `base-python@1.0.0`, `glossary-acme@1.0.0`).
- Optionally add variables to `.headjack/overrides.yml`.
- `uv run headjack build my-api -o AGENTS.md`

Optional config:

- `.headjack/config.yml` (not created by init) can set defaults like `default_version`, `default_license`, and future options (e.g., `allow_unknown_vars`).

Build from a blueprint:

```bash
uv run headjack build python-fastapi -o Python-API-AGENTS.md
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

## Concepts

- Facet: Markdown + YAML frontmatter with metadata. Example IDs: `base-python`, `skill-fastapi`.
- Blueprint: YAML with exact facet pins (e.g., `base-python@1.0.0`), variables, and output file.
- Catalogs: built-in (packaged), local `.headjack/`, and optional plugin packages.

## Security

- No network calls during build. Deterministic output. No eval/templates.
- Optional checksums in facets are verified when present.
- Exact version pins only in committed blueprints; lock files capture resolutions.

## License

MIT. See LICENSE.
