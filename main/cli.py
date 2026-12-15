from database.connection import add_refs
from datetime import UTC, datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Annotated

import questionary
import requests
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from typer.core import TyperGroup, TyperOption
from typer.main import TyperChoice, get_command

from lib.cli_utils import AppState, session
from models.models import Ref, Tag

# from typer.rich_utils import rich_format_error

# https://typer.tiangolo.com/#an-example-with-two-subcommands
#


# get Typer object and enable Rich formatting tags like `[bold]` inside docstrings
app = typer.Typer(
    name="refmgr",
    rich_markup_mode="rich",
    help="""
    a reference manager tool to search, save, and export references from the web.
    """,
    context_settings={"help_option_names":["-h", "--help", "-?"]},
    suggest_commands=True,
    add_completion=True,
    epilog="Interactive mode: run without arguments, then type [bold cyan]:h[/bold cyan] or [bold cyan]help[/bold cyan] for REPL shortcuts.",

)
console = Console()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    # initialise the shared state object if not yet
    if ctx.obj is None:
        ctx.obj = AppState()
    # enter a REPL session only if no subcommand is passed
    if ctx.invoked_subcommand is None:
        session(ctx, welcome_msg="""\n[bold blue]Welcome to refmgr, the reference manager tool.[/bold blue]\n[dim]Type [blue]:h[/blue], [blue]:?[/blue], or [blue]:help[/blue] to show REPL shortcuts.[/dim]
    """)


@app.command()
def search(ctx: typer.Context, query: str, limit: int = 5):
    """search references across the web"""
    state: AppState = ctx.obj

    results = search_web_to_refs(query, limit)
    display_refs_table(results)

    state.items.append(*results)



def search_web_to_refs(query: str, limit: int):
    """(AI-assisted)"""

    url = "https://api.firecrawl.dev/v2/search"
    headers = {"Content-Type": "application/json"}
    # if api_key := os.getenv("FIRECRAWL_API_KEY"):
    #     headers["Authorization"] = f"Bearer {api_key}"

    # Passing scrapeOptions populates metadata (author, publisher, published date)
    payload = {
        "query": query,
        "limit": limit,
        "scrapeOptions": {
            "formats": ["markdown"],
            "onlyMainContent": True,
        },
    }

    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    body = response.json()

    # v2/search returns results either as a list in `data` or under `data["web"]`
    raw_data = body.get("data", [])
    items = raw_data.get("web", []) if isinstance(raw_data, dict) else raw_data

    today = datetime.now(UTC).strftime("%Y-%m-%d")
    refs: list[Ref] = []

    for idx, item in enumerate(items, start=1):
        meta = item.get("metadata") or {}

        # Extract keywords/tags if present in page metadata
        raw_keywords = meta.get("keywords")
        tags = (
            [Tag(name=k.strip()) for k in raw_keywords.split(",") if k.strip()]
            if isinstance(raw_keywords, str) and raw_keywords.strip()
            else None
        )

        # Fallback chain for published date across common OpenGraph/meta keys
        pub_date = (
            meta.get("publishedTime")
            or meta.get("article:published_time")
            or meta.get("dc.date")
            or meta.get("date")
        )
        if isinstance(pub_date, str) and "T" in pub_date:
            pub_date = pub_date.split("T", 1)[0]

        refs.append(
            Ref(
                id=idx,
                title=item.get("title") or meta.get("title") or "Untitled",
                tags=tags,
                description=item.get("description") or meta.get("description"),
                type=meta.get("ogType") or meta.get("og:type") or "webpage",
                author=meta.get("author") or meta.get("article:author"),
                publisher=meta.get("ogSiteName") or meta.get("og:site_name"),
                url=item.get("url") or meta.get("sourceURL"),
                published_date=pub_date,
                saved_date=today,
            )
        )

    return refs

def display_refs_table(refs: list[Ref]) -> None:
    """(AI-assisted)"""
    table = Table(title="Web Search Results", show_lines=True)

    table.add_column("ID", style="cyan", justify="right", no_wrap=True)
    table.add_column("Title", style="bold white", max_width=32)
    table.add_column("Type", style="magenta", no_wrap=True)
    table.add_column("Author / Publisher", style="green", max_width=22)
    table.add_column("Published", style="yellow", no_wrap=True)
    table.add_column("Tags", style="blue", max_width=20)
    table.add_column("URL", style="dim", max_width=30)

    for ref in refs:
        author_pub = " · ".join(filter(None, [ref.author, ref.publisher])) or "-"
        tag_str = ", ".join(t.name for t in ref.tags) if ref.tags else "-"

        table.add_row(
            ref.title,
            ref.type or "-",
            author_pub,
            ref.published_date or "-",
            tag_str,
            ref.url or "-",
        )


@app.command()
def save(ctx: typer.Context, id: int):
    """save the references found in search"""
    state: AppState = ctx.obj
    if len(state.items) == 0:
        console.print("run [blue]search[/blue] first to fetch references to save")
        return

    matching_ref: Ref | None = None

    for ref in state.items:
        if ref.id == id:
            matching_ref = ref
            if add_refs([ref]):
                console.print("[green]successfully added to collection[/green]")

    if not matching_ref:
        console.print("[red]Please enter the correct ID listed in the result table.[red]")
        return






@app.command()
def list_(ctx: typer.Context):
    """list added objects"""

    state: AppState = ctx.obj

    console.print(state.items or "[dim]No objects to list[/dim]")
