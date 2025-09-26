from __future__ import annotations

import re
from pathlib import Path
from typing import Annotated, Any

import frontmatter
import typer
import yaml

from headjack import __version__
from headjack.application.render_service import RenderService
from headjack.application.validate_service import ValidateService
from headjack.domain.blueprint import Blueprint
from headjack.infrastructure import catalog_builtin as cb
from headjack.infrastructure import catalog_fs as cfs
from headjack.infrastructure.frontmatter_loader import load_facet, load_facet_text
from headjack.logging import get_logger
from headjack.safety import safe_substitute, sanitize_filename, verify_checksum

app: typer.Typer = typer.Typer(add_completion=False, help="Headjack CLI")


def version() -> None:
    """Print Headjack version."""
    typer.echo(__version__)


def list(
    kind: Annotated[str, typer.Option(help="facets|blueprints|all")] = "all",
) -> None:
    """List available facets and/or blueprints from built-in and local catalogs."""
    logger = get_logger("headjack.list")
    roots_builtin = cb.builtin_roots()
    roots_local = cfs.local_roots()

    def show_paths_any(kind_key: str, root_obj: Any) -> None:
        try:
            if root_obj.is_dir():
                items = [x for x in root_obj.iterdir() if x.is_file()]
                for p in sorted(items, key=lambda x: x.name):
                    typer.echo(f"{kind_key}: {p.name}")
        except Exception:
            return

    if kind in ("facets", "all"):
        typer.echo("Built-in facets:")
        show_paths_any("facets", roots_builtin["facets"])
        typer.echo("\nLocal facets:")
        show_paths_any("facets", roots_local["facets"])

    if kind in ("blueprints", "all"):
        typer.echo("\nBuilt-in blueprints:")
        show_paths_any("blueprints", roots_builtin["blueprints"])
        typer.echo("\nLocal blueprints:")
        show_paths_any("blueprints", roots_local["blueprints"])

    logger.info("Listed catalog items", extra={"command": "list"})


def init() -> None:
    """Scaffold a local .headjack/ directory with sample folders."""
    logger = get_logger("headjack.init")
    roots = cfs.local_roots()
    for key in ("facets", "blueprints", "locks"):
        roots[key].mkdir(parents=True, exist_ok=True)
    (roots["root"] / "overrides.yml").write_text("# variables: {}\n", encoding="utf-8")
    typer.echo(f"Initialized {roots['root']}")
    logger.info("Initialized local catalog", extra={"command": "init", "path": str(roots["root"])})


def validate(item: Annotated[str, typer.Argument(help="Facet or blueprint path or id")]) -> None:
    """Validate a facet (.md) or blueprint (.yaml/.yml) file by path or id."""
    logger = get_logger("headjack.validate")
    p = Path(item)
    if p.exists():
        if p.suffix.lower() == ".md":
            _ = load_facet(p)  # Will raise if invalid
            typer.echo(f"Facet OK: {p}")
        elif p.suffix.lower() in (".yaml", ".yml"):
            bp = Blueprint.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")))
            typer.echo(f"Blueprint OK: {bp.id}@{bp.version}")
        else:
            raise typer.BadParameter("Unsupported file type (use .md or .yaml)")
    else:
        # Try loading a built-in blueprint by id
        roots = cb.builtin_roots()
        bp_path = roots["blueprints"].joinpath(f"{item}.yaml")
        if not bp_path.is_file():
            raise typer.BadParameter(f"Unknown item: {item}")
        text = bp_path.read_text(encoding="utf-8")
        bp = Blueprint.model_validate(yaml.safe_load(text))
        typer.echo(f"Blueprint OK: {bp.id}@{bp.version}")
    logger.info("Validated item", extra={"command": "validate", "item": item})


def build(  # noqa: PLR0912, PLR0915
    blueprint: Annotated[str, typer.Argument(help="Blueprint id to build")],
    output: Annotated[str | None, typer.Option("-o", "--output", help="Output filename")] = None,
    out_dir: Annotated[Path | None, typer.Option("--out-dir", help="Output directory")] = None,
    vars_file: Annotated[
        Path | None, typer.Option("--vars", help="Path to a YAML variables file")
    ] = None,
    allow_unknown_vars: Annotated[
        bool,
        typer.Option(
            "--allow-unknown-vars", help="Allow unknown ${var} placeholders without failing"
        ),
    ] = False,
) -> None:
    """Build an AGENTS-style file from a named blueprint (built-in or local)."""
    logger = get_logger("headjack.build")
    roots_b = cb.builtin_roots()
    roots_l = cfs.local_roots()

    # Search local (Path) first, then built-in (Traversable)
    bp_text: str | None = None
    local_bp: Path = roots_l["blueprints"] / f"{blueprint}.yaml"
    if local_bp.exists():
        bp_text = local_bp.read_text(encoding="utf-8")
    else:
        builtin_bp = roots_b["blueprints"].joinpath(f"{blueprint}.yaml")
        if builtin_bp.is_file():
            bp_text = builtin_bp.read_text(encoding="utf-8")
    if bp_text is None:
        raise typer.BadParameter(f"Blueprint not found: {blueprint}")

    bp = Blueprint.model_validate(yaml.safe_load(bp_text))

    # Merge variables: blueprint defaults < .headjack/overrides.yml < --vars file
    variables: dict[str, Any] = {}
    variables.update(bp.variables or {})
    # Load project-local overrides if present
    local_overrides = cfs.local_roots()["root"] / "overrides.yml"
    if local_overrides.exists():
        try:
            data = yaml.safe_load(local_overrides.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                if "variables" in data and isinstance(data.get("variables"), dict):
                    variables.update(data["variables"])
                else:
                    variables.update(data)
        except Exception:
            pass
    # Load vars file overrides if provided
    if vars_file is not None:
        if not vars_file.exists():
            raise typer.BadParameter(f"Variables file not found: {vars_file}")
        data = yaml.safe_load(vars_file.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            if "variables" in data and isinstance(data.get("variables"), dict):
                variables.update(data["variables"])
            else:
                variables.update(data)

    # Resolve facets strictly from local first, then built-in
    facets = []
    for sel in bp.facets:
        facet_id, _, _version = sel.partition("@")
        found = None
        # local first
        local_facet: Path = roots_l["facets"] / f"{facet_id}.md"
        if local_facet.exists():
            found = load_facet(local_facet)
        else:
            builtin_facet = roots_b["facets"].joinpath(f"{facet_id}.md")
            if builtin_facet.is_file():
                text2 = builtin_facet.read_text(encoding="utf-8")
                found = load_facet_text(text2)
        if not found:
            raise typer.BadParameter(f"Facet not found: {sel}")
        # Verify integrity if checksum present (against original body)
        if found.checksum:
            try:
                verify_checksum(found.body, found.checksum)
            except Exception as e:  # pragma: no cover - defensive
                raise typer.BadParameter(
                    f"Checksum failed for facet {found.id}@{found.version}"
                ) from e
        # Apply variable substitution to body
        try:
            found.body = safe_substitute(found.body, variables, allow_unknown=allow_unknown_vars)
        except KeyError as e:
            raise typer.BadParameter(str(e)) from e
        facets.append(found)

    # Validate requires/conflicts
    ValidateService().validate_requires_conflicts(facets)

    # Render
    rendered = RenderService().render(bp, facets)
    out_name = sanitize_filename(output or bp.output.filename)
    out_dir = out_dir or Path.cwd()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / out_name
    out_path.write_text(rendered, encoding="utf-8")
    typer.echo(f"Wrote {out_path}")
    logger.info(
        "Build complete",
        extra={"command": "build", "blueprint": blueprint, "output": str(out_path)},
    )


def doctor() -> None:
    """Show environment and catalog paths."""
    b = cb.builtin_roots()
    local = cfs.local_roots()
    typer.echo("Headjack Doctor")
    typer.echo(f"Version: {__version__}")
    typer.echo("Built-in catalog:")
    typer.echo(f"  facets: {b['facets']}")
    typer.echo(f"  blueprints: {b['blueprints']}")
    typer.echo("Local catalog:")
    typer.echo(f"  root: {local['root']}")
    typer.echo(f"  facets: {local['facets']}")
    typer.echo(f"  blueprints: {local['blueprints']}")


def _load_config() -> dict[str, Any]:
    cfg_path = cfs.local_roots()["root"] / "config.yml"
    if cfg_path.exists():
        try:
            data = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            return {}
    return {}


def _validate_id(identifier: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9\-]*", identifier):
        raise typer.BadParameter(
            "Facet id must match [a-z0-9][a-z0-9-]* (lowercase, digits, hyphens)"
        )


def create_facet(  # noqa: PLR0913
    facet_id: Annotated[str, typer.Argument(help="Facet id (e.g., glossary-acme)")],
    title: Annotated[str | None, typer.Option("--title", help="Human-friendly title")] = None,
    version: Annotated[
        str | None, typer.Option("--version", help="Semver version, default 1.0.0")
    ] = None,
    tags: Annotated[str | None, typer.Option("--tags", help="Comma-separated tags")] = None,
    license_: Annotated[str | None, typer.Option("--license", help="SPDX license id")] = None,
    out_dir: Annotated[
        Path | None, typer.Option("--out-dir", help="Output folder for the facet file")
    ] = None,
    force: Annotated[bool, typer.Option("--force", help="Overwrite if file exists")] = False,
) -> None:
    """Scaffold a minimal facet in .headjack/facets/ (or --out-dir)."""
    _validate_id(facet_id)
    cfg = _load_config()
    roots = cfs.local_roots()
    target_dir = out_dir or roots["facets"]
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / f"{facet_id}.md"
    if path.exists() and not force:
        raise typer.BadParameter(f"Facet already exists: {path}. Use --force to overwrite.")

    title = title or facet_id.replace("-", " ").title()
    version = version or cfg.get("default_version", "1.0.0")
    license_val = license_ or cfg.get("default_license", "MIT")
    tags_list = [t.strip() for t in (tags.split(",") if tags else []) if t.strip()]

    front: dict[str, Any] = {
        "id": facet_id,
        "version": version,
        "title": title,
        "tags": tags_list,
        "provides": [],
        "requires": [],
        "conflicts": [],
        "license": license_val,
        "inputs": {},
    }
    body = (
        f"You can write any Markdown content here.\n\n"
        f"This facet '{facet_id}' is a starting point.\n"
    )
    content = "---\n" + yaml.safe_dump(front, sort_keys=False).strip() + "\n---\n\n" + body
    path.write_text(content, encoding="utf-8")
    typer.echo(f"Created facet: {path}")


def import_facet(  # noqa: PLR0913
    source: Annotated[Path, typer.Argument(help="Path to an existing Markdown file")],
    id_: Annotated[
        str | None,
        typer.Option("--id", help="Facet id to assign (default from frontmatter or filename)"),
    ] = None,
    version: Annotated[
        str | None, typer.Option("--version", help="Semver version (default 1.0.0)")
    ] = None,
    license_: Annotated[
        str | None, typer.Option("--license", help="SPDX license id (default MIT)")
    ] = None,
    out_dir: Annotated[
        Path | None, typer.Option("--out-dir", help="Output folder for the facet file")
    ] = None,
    force: Annotated[bool, typer.Option("--force", help="Overwrite if file exists")] = False,
) -> None:
    """Import a Markdown file as a facet under .headjack/facets/ (or --out-dir)."""
    if not source.exists():
        raise typer.BadParameter(f"File not found: {source}")

    roots = cfs.local_roots()
    cfg = _load_config()
    target_dir = out_dir or roots["facets"]
    target_dir.mkdir(parents=True, exist_ok=True)

    text = source.read_text(encoding="utf-8")
    has_front = text.lstrip().startswith("---\n")

    derived_id = (source.stem or "facet").lower().replace("_", "-")
    facet_id = id_ or derived_id
    _validate_id(facet_id)

    if has_front:
        post = frontmatter.loads(text)
        meta = dict(post.metadata or {})
        body = post.content or ""
        meta.setdefault("id", facet_id)
        meta.setdefault("version", version or cfg.get("default_version", "1.0.0"))
        meta.setdefault("title", meta.get("id", facet_id).replace("-", " ").title())
        meta.setdefault("tags", [])
        meta.setdefault("provides", [])
        meta.setdefault("requires", [])
        meta.setdefault("conflicts", [])
        meta.setdefault("license", license_ or cfg.get("default_license", "MIT"))
        meta.setdefault("inputs", {})
        # Ensure id matches chosen facet_id
        meta["id"] = facet_id
        content = "---\n" + yaml.safe_dump(meta, sort_keys=False).strip() + "\n---\n\n" + body
    else:
        # Build minimal frontmatter around the file content
        title = facet_id.replace("-", " ").title()
        meta = {
            "id": facet_id,
            "version": version or cfg.get("default_version", "1.0.0"),
            "title": title,
            "tags": [],
            "provides": [],
            "requires": [],
            "conflicts": [],
            "license": license_ or cfg.get("default_license", "MIT"),
            "inputs": {},
        }
        content = "---\n" + yaml.safe_dump(meta, sort_keys=False).strip() + "\n---\n\n" + text

    out_path = target_dir / f"{facet_id}.md"
    if out_path.exists() and not force:
        raise typer.BadParameter(f"Facet already exists: {out_path}. Use --force to overwrite.")
    out_path.write_text(content, encoding="utf-8")
    typer.echo(f"Imported facet: {out_path}")


app.command()(version)
app.command()(list)
app.command()(init)
app.command()(validate)
app.command()(build)
app.command()(doctor)

app.command(name="create-facet")(create_facet)
app.command(name="import-facet")(import_facet)

if __name__ == "__main__":
    app()
