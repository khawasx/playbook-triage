from __future__ import annotations

import json
from pathlib import Path

import typer
import yaml
from rich.console import Console

from triage.engine import triage_with_rules
from triage.playbook import load_playbook
from triage.report import render_markdown_report

app = typer.Typer(add_completion=False)
console = Console()


@app.command()
def main(
    input_path: Path = typer.Argument(..., help="Document file or directory"),
    playbook: Path = typer.Option(..., "--playbook", help="Path to playbook YAML"),
    out: Path = typer.Option(Path("results"), "--out", help="Output directory"),
    provider: str = typer.Option("rules", "--provider", help="rules or anthropic"),
) -> None:
    """Triage document(s) against a playbook and write JSON + markdown reports."""
    pb = load_playbook(playbook)
    out.mkdir(parents=True, exist_ok=True)

    paths = [input_path] if input_path.is_file() else sorted(input_path.glob("*.txt"))
    for doc_path in paths:
        document = doc_path.read_text(encoding="utf-8")
        if provider == "rules":
            report = triage_with_rules(pb, document, doc_path.name)
        else:
            raise typer.BadParameter("Only rules provider is enabled in this repo snapshot")

        json_path = out / f"{doc_path.stem}.json"
        md_path = out / f"{doc_path.stem}.md"
        json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        md_path.write_text(render_markdown_report(report), encoding="utf-8")
        console.print(f"[green]Wrote[/green] {json_path} and {md_path}")


if __name__ == "__main__":
    app()
