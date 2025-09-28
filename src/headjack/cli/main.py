from __future__ import annotations

import builtins as _builtins
import json as _json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any

import frontmatter
import typer
import yaml

from headjack import __version__
from headjack.application.render_service import RenderService
from headjack.application.validate_service import ValidateService
from headjack.core import catalog_builtin as cb
from headjack.core import catalog_fs as cfs
from headjack.core.frontmatter_loader import load_program, load_program_text
from headjack.domain.loadout import Loadout
from headjack.logging import get_logger
from headjack.safety import safe_substitute, sanitize_filename, verify_checksum

app: typer.Typer = typer.Typer(add_completion=False, help="Headjack CLI")


def version() -> None:
    """Print Headjack version."""
    typer.echo(__version__)


def list_cmd(
    kind: Annotated[str, typer.Option(help="programs|loadouts|all")] = "all",
) -> None:
    """List available programs and/or loadouts from built-in and local catalogs."""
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

    if kind in ("programs", "all"):
        typer.echo("Built-in programs:")
        show_paths_any("programs", roots_builtin["programs"])
        typer.echo("\nLocal programs:")
        show_paths_any("programs", roots_local["programs"])

    if kind in ("loadouts", "all"):
        typer.echo("\nBuilt-in loadouts:")
        show_paths_any("loadouts", roots_builtin["loadouts"])
        typer.echo("\nLocal loadouts:")
        show_paths_any("loadouts", roots_local["loadouts"])

    logger.info("Listed catalog items", extra={"command": "list"})


def init() -> None:
    """Scaffold a local .headjack/ directory with sample folders."""
    logger = get_logger("headjack.init")
    roots = cfs.local_roots()
    for key in ("programs", "loadouts", "locks"):
        roots[key].mkdir(parents=True, exist_ok=True)
    (roots["root"] / "overrides.yml").write_text("# variables: {}\n", encoding="utf-8")
    typer.echo(f"Initialized {roots['root']}")
    logger.info("Initialized local catalog", extra={"command": "init", "path": str(roots["root"])})


def validate(item: Annotated[str, typer.Argument(help="Program or loadout path or id")]) -> None:
    """Validate a program (.md) or loadout (.yaml/.yml) file by path or id."""
    logger = get_logger("headjack.validate")
    p = Path(item)
    if p.exists():
        if p.suffix.lower() == ".md":
            _ = load_program(p)
            typer.echo(f"Program OK: {p}")
        elif p.suffix.lower() in (".yaml", ".yml"):
            lo = Loadout.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")))
            # Also ensure referenced programs can be resolved
            roots_b = cb.builtin_roots()
            roots_l = cfs.local_roots()
            ValidateService().validate_loadout_programs_exist(
                lo,
                local_programs_dir=roots_l["programs"],
                builtin_programs_dir=roots_b["programs"],
            )
            typer.echo(f"Loadout OK: {lo.id}@{lo.version}")
        else:
            raise typer.BadParameter("Unsupported file type (use .md or .yaml)")
    else:
        # Try loading a built-in blueprint by id
        roots = cb.builtin_roots()
        lo_path = roots["loadouts"].joinpath(f"{item}.yaml")
        if not lo_path.is_file():
            raise typer.BadParameter(f"Unknown item: {item}")
        text = lo_path.read_text(encoding="utf-8")
        lo = Loadout.model_validate(yaml.safe_load(text))
        # Validate program existence against current catalogs
        roots_b = cb.builtin_roots()
        roots_l = cfs.local_roots()
        ValidateService().validate_loadout_programs_exist(
            lo,
            local_programs_dir=roots_l["programs"],
            builtin_programs_dir=roots_b["programs"],
        )
        typer.echo(f"Loadout OK: {lo.id}@{lo.version}")
    logger.info("Validated item", extra={"command": "validate", "item": item})


def build(  # noqa: PLR0912, PLR0915, PLR0913
    loadout: Annotated[str, typer.Argument(help="Loadout id to build")],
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
    no_header: Annotated[
        bool,
        typer.Option("--no-header", help="Do not include a metadata header in the output file"),
    ] = False,
    emit_trace: Annotated[
        bool,
        typer.Option(
            "--emit-trace/--no-emit-trace",
            help="Write a headjack-trace file next to the output",
        ),
    ] = True,
    trace_path: Annotated[
        Path | None, typer.Option("--trace-path", help="Where to write the headjack-trace file")
    ] = None,
    trace_format: Annotated[
        str,
        typer.Option("--trace-format", help="Trace format: json or yaml"),
    ] = "json",
    trace_include_variables: Annotated[
        bool,
        typer.Option(
            "--trace-include-variables",
            help="Include merged variable values in the trace (keys only by default)",
        ),
    ] = False,
    debug_markers: Annotated[
        bool,
        typer.Option(
            "--debug-markers",
            help="Insert HTML comments marking program boundaries (debug only)",
        ),
    ] = False,
    validate_compat: Annotated[
        bool,
        typer.Option(
            "--validate-compat/--no-validate-compat",
            help="Validate requires/conflicts between programs (optional)",
        ),
    ] = False,
) -> None:
    """Build an AGENTS-style file from a named blueprint (built-in or local)."""
    logger = get_logger("headjack.build")
    roots_b = cb.builtin_roots()
    roots_l = cfs.local_roots()

    # Search local (Path) first, then built-in (Traversable)
    bp_text: str | None = None
    local_lo: Path = roots_l["loadouts"] / f"{loadout}.yaml"
    if local_lo.exists():
        bp_text = local_lo.read_text(encoding="utf-8")
    else:
        builtin_lo = roots_b["loadouts"].joinpath(f"{loadout}.yaml")
        if builtin_lo.is_file():
            bp_text = builtin_lo.read_text(encoding="utf-8")
    if bp_text is None:
        raise typer.BadParameter(f"Loadout not found: {loadout}")

    lo = Loadout.model_validate(yaml.safe_load(bp_text))

    # Merge variables: blueprint defaults < .headjack/overrides.yml < --vars file
    variables: dict[str, Any] = {}
    variables.update(lo.variables or {})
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

    # Resolve programs strictly from local first, then built-in
    programs = []
    for sel in lo.programs:
        facet_id, _, _version = sel.partition("@")
        found = None
        # local first
        local_program: Path = roots_l["programs"] / f"{facet_id}.md"
        if local_program.exists():
            found = load_program(local_program)
        else:
            builtin_program = roots_b["programs"].joinpath(f"{facet_id}.md")
            if builtin_program.is_file():
                text2 = builtin_program.read_text(encoding="utf-8")
                found = load_program_text(text2)
        if not found:
            raise typer.BadParameter(f"Program not found: {sel}")
        # Verify integrity if checksum present (against original body)
        if found.checksum:
            try:
                verify_checksum(found.body, found.checksum)
            except Exception as e:  # pragma: no cover - defensive
                raise typer.BadParameter(
                    f"Checksum failed for program {found.id}@{found.version}"
                ) from e
        # Apply variable substitution to body
        try:
            found.body = safe_substitute(found.body, variables, allow_unknown=allow_unknown_vars)
        except KeyError as e:
            raise typer.BadParameter(str(e)) from e
        programs.append(found)

    # Optional: validate requires/conflicts if requested
    if validate_compat:
        ValidateService().validate_requires_conflicts(programs)

    # Render
    # Always exclude header/comments from AGENTS content; enable markers only when requested.
    rendered = RenderService().render(
        lo, programs, include_header=False, include_markers=debug_markers
    )
    out_name = sanitize_filename(output or lo.output.filename)
    out_dir = out_dir or Path.cwd()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / out_name
    out_path.write_text(rendered, encoding="utf-8")
    typer.echo(f"Wrote {out_path}")
    logger.info(
        "Build complete", extra={"command": "build", "loadout": loadout, "output": str(out_path)}
    )

    # Emit headjack-trace sidecar (provenance & metadata)
    if emit_trace:
        programs_trace = [
            {
                "id": pr.id,
                "version": pr.version,
                "checksum": pr.checksum,
            }
            for pr in programs
        ]
        trace: dict[str, Any] = {
            "tool": "headjack",
            "version": __version__,
            "timestamp": datetime.now(UTC).isoformat(),
            "output_file": str(out_path),
            "loadout": {"id": lo.id, "version": lo.version, "title": lo.title},
            "programs": programs_trace,
        }
        if trace_include_variables:
            trace["variables"] = variables
        else:
            # Use builtins.list explicitly to avoid any accidental name shadowing
            trace["variables_keys"] = sorted(_builtins.list(variables.keys()))

        if trace_path is None:
            # Default: sibling sidecar next to output, hyphenated name
            if trace_format.lower() == "yaml":
                trace_path = out_path.with_name(out_path.name + "-headjack-trace.yaml")
            else:
                trace_path = out_path.with_name(out_path.name + "-headjack-trace.json")
        if trace_format.lower() == "yaml":
            trace_path.write_text(yaml.safe_dump(trace, sort_keys=False), encoding="utf-8")
        else:
            trace_path.write_text(_json.dumps(trace, indent=2), encoding="utf-8")
        typer.echo(f"Wrote trace: {trace_path}")


def doctor() -> None:
    """Show environment and catalog paths."""
    b = cb.builtin_roots()
    local = cfs.local_roots()
    typer.echo("Headjack Doctor")
    typer.echo(f"Version: {__version__}")
    typer.echo("Built-in catalog:")
    typer.echo(f"  programs: {b['programs']}")
    typer.echo(f"  loadouts: {b['loadouts']}")
    typer.echo("Local catalog:")
    typer.echo(f"  root: {local['root']}")
    typer.echo(f"  programs: {local['programs']}")
    typer.echo(f"  loadouts: {local['loadouts']}")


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
            "Program id must match [a-z0-9][a-z0-9-]* (lowercase, digits, hyphens)"
        )


def create_program(  # noqa: PLR0913
    facet_id: Annotated[str, typer.Argument(help="Program id (e.g., glossary-acme)")],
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
    """Scaffold a minimal program in .headjack/programs/ (or --out-dir)."""
    _validate_id(facet_id)
    cfg = _load_config()
    roots = cfs.local_roots()
    target_dir = out_dir or roots["programs"]
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / f"{facet_id}.md"
    if path.exists() and not force:
        raise typer.BadParameter(f"Program already exists: {path}. Use --force to overwrite.")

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
        f"This program '{facet_id}' is a starting point.\n"
    )
    content = "---\n" + yaml.safe_dump(front, sort_keys=False).strip() + "\n---\n\n" + body
    path.write_text(content, encoding="utf-8")
    typer.echo(f"Created program: {path}")


def import_program(  # noqa: PLR0913
    source: Annotated[Path, typer.Argument(help="Path to an existing Markdown file")],
    id_: Annotated[
        str | None,
        typer.Option("--id", help="Program id to assign (default from frontmatter or filename)"),
    ] = None,
    version: Annotated[
        str | None, typer.Option("--version", help="Semver version (default 1.0.0)")
    ] = None,
    license_: Annotated[
        str | None, typer.Option("--license", help="SPDX license id (default MIT)")
    ] = None,
    out_dir: Annotated[
        Path | None, typer.Option("--out-dir", help="Output folder for the program file")
    ] = None,
    force: Annotated[bool, typer.Option("--force", help="Overwrite if file exists")] = False,
) -> None:
    """Import a Markdown file as a program under .headjack/programs/ (or --out-dir)."""
    if not source.exists():
        raise typer.BadParameter(f"File not found: {source}")

    roots = cfs.local_roots()
    cfg = _load_config()
    target_dir = out_dir or roots["programs"]
    target_dir.mkdir(parents=True, exist_ok=True)

    text = source.read_text(encoding="utf-8")
    has_front = text.lstrip().startswith("---\n")

    derived_id = (source.stem or "program").lower().replace("_", "-")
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
        raise typer.BadParameter(f"Program already exists: {out_path}. Use --force to overwrite.")
    out_path.write_text(content, encoding="utf-8")
    typer.echo(f"Imported program: {out_path}")


app.command()(version)
app.command(name="list")(list_cmd)
app.command()(init)
app.command()(validate)
app.command()(build)
app.command()(doctor)

app.command(name="create-program")(create_program)
app.command(name="import-program")(import_program)

if __name__ == "__main__":
    app()
