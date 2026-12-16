from dataclasses import fields
from enum import Enum, StrEnum
from pathlib import Path
from typing import Annotated, Any

import questionary
import typer
from rich.console import Console
from rich.text import Text
from typer._click import ClickException
from typer.rich_utils import rich_format_error

from data import UNSET, add_refs, drop_refs, edit_ref, get_refs
from lib.cli_utils import *
from lib.preprocessing import merge_sorted
from lib.search import SearchEngine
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
    context_settings={"help_option_names":["-h", "--help"]},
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
def search(
    ctx: typer.Context,
    query: Annotated[list[str], typer.Argument(help="search query")],
    categories: Annotated[list[Search_Category], typer.Option("--category", "-c", help="category of references to search (repeatable)")] = [],
    limit: Annotated[int, typer.Option("--limit","-n",help="max number of results to show")] = 5
):
    """search references across the web"""
    state: AppState = ctx.obj

    query_str = " ".join(query)

    state.refs.clear()

    with console.status("[bold cyan]Fetching references...[/bold cyan]", spinner="dots"):
        results = search_web_to_refs(query_str, limit, categories)

    display_refs_table(results, title="Web Search Results")

    state.refs = results

    selected = questionary.select("", choices=[
        "finish", "retry"
    ], default="finish").ask()
    if selected == "retry":
        search(ctx, query, categories, limit)




@app.command()
def save(
    ctx: typer.Context,
    ids: Annotated[list[int] | None, typer.Argument(help="the search row ids of the references (ignored when `-i` option)")] = None,
    interactive: Annotated[bool, typer.Option("--interactive","-i",help="display interactive selector for references in last search (ignores `ids` argument)")] = False
):
    """save the references found in last search"""
    state: AppState = ctx.obj

    if len(state.refs) == 0:
        msg = "run [blue]search[/blue] first to fetch references to save"
        rich_format_error(ClickException(Text.from_markup(msg)))
        raise typer.Exit(1)

    if not ids and not interactive:
        raise typer.BadParameter(f"Pass at least either -i interactive option or `ids` argument.")

    if interactive:
        choices = [
            questionary.Choice(title=f"{r.id} | {r.title} | {r.publisher} | {r.url}", value=r)
            for r in state.refs
        ]
        selected_rows = questionary.checkbox("Select rows", choices=choices, use_search_filter=True, use_jk_keys=False, instruction="Arrows to move, Space to toggle, Tab to toggle-all, type to filter, Enter to confirm").ask()

        if not selected_rows:
            console.print("[yellow]No references selected.[/yellow]")
            return

        refs = [r for r in selected_rows]
        ids = [r.id for r in selected_rows]

    else:
        state_ids = [r.id for r in state.refs]

        for id in ids:
            if not id in state_ids:
                raise typer.BadParameter(f"Invalid search row ID {id}: no matching references found in the last search results")

        refs = [r for r in state.refs if r.id in ids]

    with console.status("[bold blue]Saving the reference(s)...[/bold blue]", spinner="dots"):
        if add_refs(refs):
            console.print(f"[green]Saved reference(s) with search row ID {ids}.[/green]")
        else:
            console.print(f"[yellow]Failed to save reference(s) with search row ID {ids}.[/yellow]")




RefFields = StrEnum("RefFields", {f.name: f.name for f in fields(Ref)})

@app.command(name="list")
def list_(
    sort_by: Annotated[RefFields, typer.Option("--sort-by","-S",help="field to sort the list by",autocompletion=lambda:list(fields(Ref)))] = RefFields.id
):
    """list saved references"""

    ref_dicts = get_refs()

    ref_dicts = merge_sorted(ref_dicts, key=lambda r: r["id"])

    refs = [
        Ref(
            **ref_dict # unpack the dict to the dataclass instance
        ) for ref_dict in ref_dicts
    ]
    display_refs_table(refs, title="Saved References")


# TODO: fix line 93 in li/search.py first
# @app.command()
def find(
    # at runtime, Typer passes the value of `callback`, which is a list of validated (col, op, typed_val) tuples, into `filters`
    query: Annotated[str, typer.Argument()],
    filters: Annotated[list[str] | None, typer.Option("--where", "-w", help="SQL Where clauses to use as filters", callback=validate_sql_filters)] = None,
    phrase: Annotated[str | None, typer.Option("--phrase","-p",help="positional phrase match")] = None
):
    """find saved references"""

    engine = SearchEngine()
    engine.build_from_db()

    results = engine.search(
        raw_query=query,
        exact_phrase=phrase if phrase else None,
        filters=filters if filters else None
    )

    for res in results:
        console.print(res)


    # refs = [
    #     Ref(
    #         **ref_dict # unpack the dict to the dataclass instance
    #     ) for ref_dict in ref_dicts
    # ]
    # display_refs_table(refs)

@app.command()
def enrich(
    ids: Annotated[list[int] | None, typer.Argument(help="ids of the saved references (ignored when -i option)")] = None,
    interactive: Annotated[bool, typer.Option("--interactive","-i",help="display interactive selector for saved references (ignores `ids` argument)")] = False
):
    """enrich the references with metadata from web scraping the pages"""

    saved_refs = get_refs()

    if not ids and not interactive:
        raise typer.BadParameter(f"Pass at least either -i interactive option or `ids` argument.")

    if interactive:
        choices = [
            questionary.Choice(title=f"{r['id']} | {r['title']} | {r['type']} | {r['author']} | {r['publisher']} | {r['published_date']}", value=r)
            for r in saved_refs
        ]
        selected_rows = questionary.checkbox("Multi-select rows", choices=choices, use_search_filter=True, use_jk_keys=False, instruction="Arrows to move, Space to toggle, Tab to toggle-all, type to filter, Enter to confirm" ).ask()

        if not selected_rows:
            console.print("[yellow]No references selected.[/yellow]")
            return

        rows = [r for r in selected_rows]
        refs = [
            Ref(
                **r # unpack the dict to the dataclass instance
            ) for r in rows
        ]

    else:
        saved_ids = [r["id"] for r in saved_refs]

        for id in ids:
            if not id in saved_ids:
                raise typer.BadParameter(f"Invalid ID {id}: no matching references found in the last search results")

        refs = [
            Ref(
                **r # unpack the dict to the dataclass instance
            ) for r in saved_refs
            if r["id"] in ids # only include refs with the passed ids
        ]


    # update each matching ref
    for ref in refs:
        enriched_ref = enrich_selected_ref(ref)
        for f in fields(enriched_ref):
            # assign UNSET to fields to ignore (as edit_ref() nullifies None fields)
            if not f.name in {'type','author','publisher','published_date','id'}:
                enriched_ref.__setattr__(f.name, UNSET)

        with console.status("[bold blue]Enriching the references...[/bold blue]", spinner="dots"):
            edit_ref(enriched_ref)


@app.command(name="tag")
def tag(
    tags: Annotated[list[str], typer.Option("--tag","-t", help="tag to assign to references (repeatable)")],
    id: Annotated[int | None, typer.Argument()] = None,
    interactive: Annotated[bool, typer.Option("--interactive","-i",help="display interactive selector for saved references (ignores `ids` argument)")] = False
):
    """Assign tag(s) to references"""

    if not id and not interactive:
        raise typer.BadParameter(f"Pass at least either -i interactive option or `id` argument.")

    saved_refs = get_refs()

    if not saved_refs:
        msg = "No references to assign tags to."
        rich_format_error(ClickException(Text.from_markup(msg)))
        raise typer.Exit(1)

    if interactive:

        choices = [
            questionary.Choice(title=f"{r['id']} | {r['title']} | {r['publisher']} | {r['url']}", value=r)
            for r in saved_refs
        ]
        selected_rows = questionary.checkbox("Select rows", choices=choices, use_search_filter=True, use_jk_keys=False, instruction="Arrows to move, Space to toggle, Tab to toggle-all, type to filter, Enter to confirm").ask()

        if not selected_rows:
            console.print("[yellow]No references selected.[/yellow]")
            return

        ids = [r["id"] for r in selected_rows]

    else:
        saved_ids = [r["id"] for r in saved_refs]

        if not id in saved_ids:
            raise typer.BadParameter(f"Invalid ID {id}: no matching references found in the last search results")

    with console.status("[bold cyan]Assigning tags...[/bold cyan]", spinner="dots"):
        ref = {} # construct fields
        ref["id"] = id
        for f in fields(Ref):
            # assign UNSET to fields to ignore (as edit_ref() nullifies None fields)
            if not f.name in {"tags","id"}:
                ref[f.name] = UNSET
        ref["tags"] = [Tag(name=n) for n in tags]
        if edit_ref(**ref): # unpack the ref dict
            console.print(f"[green]Assigned tags {tags} to reference(s) with ID {id}[/green]")
        else:
            console.print(f"[green]Failed to assign tags {tags} to reference(s) with ID {id}[/green]")



@app.command()
def delete(
    ids: Annotated[list[int] | None, typer.Argument(help="ids of the references (ignored when `i` option)")] = None,
    interactive: Annotated[bool, typer.Option("--interactive","-i",help="display interactive selector for saved references (ignores `ids` argument)")] = False
):
    """delete references from collection"""

    saved_refs = get_refs()

    if not ids and not interactive:
        raise typer.BadParameter(f"Pass at least either -i interactive option or `ids` argument.")

    if not saved_refs:
        msg = "No references to delete."
        rich_format_error(ClickException(Text.from_markup(msg)))
        raise typer.Exit(1)

    if interactive:
        choices = [
            questionary.Choice(title=f"{r['id']} | {r['title']} | {r['publisher']} | {r['url']}", value=r)
            for r in saved_refs
        ]
        selected_rows = questionary.checkbox("Select rows", choices=choices, use_search_filter=True, use_jk_keys=False, instruction="Arrows to move, Space to toggle, Tab to toggle-all, type to filter, Enter to confirm").ask()

        if not selected_rows:
            console.print("[yellow]No references selected.[/yellow]")
            return

        ids = [r["id"] for r in selected_rows]

    else:
        saved_ids = [r["id"] for r in saved_refs]

        for id in ids:
            if not id in saved_ids:
                raise typer.BadParameter(f"Invalid ID {id}: no matching references found in the last search results")

        ids = [r["id"] for r in saved_refs if r["id"] in ids] # only include ref_ids with the passed ids

    # set default=False so pressing Enter defaults to "No"
    confirmed: bool | None = questionary.confirm(
        f"Are you sure you want to delete the reference(s) with ID {ids}?",
        default=False,
    ).ask()

    # handle both False ("No") and None (Ctrl+C)
    if not confirmed:
        console.print(f"[yellow]Deletion on reference(s) with ID {ids} cancelled.[/yellow]")
        return

    with console.status("[bold red]Deleting the references...[/bold red]", spinner="dots"):
        if drop_refs(ids):
            console.print(f"[yellow]Deleted reference(s) with ID {ids}.[/yellow]")
        else:
            msg = f"[yellow]Failed to delete reference(s) with ID {ids}.[/yellow]"
            rich_format_error(ClickException(Text.from_markup(msg)))
            raise typer.Exit(1)
