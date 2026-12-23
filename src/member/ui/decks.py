from rich.console import Console
from rich.prompt import Prompt

from member.models.deck import Deck
from member.repositories.deck_repository import SQLiteDeckRepository
from member.ui.menu import select_option

def choose_deck(
    console: Console,
    repository: SQLiteDeckRepository,
    title: str = "Select a deck",
) -> Deck | None:
    decks = repository.get_all()

    if not decks:
        console.print("[yellow]No decks available.[/]")
        return None

    options = [
        f"{deck.name} ({repository.count_cards(deck.id)} cards)"
        for deck in decks
    ]

    deck_by_option = dict(zip(options, decks))

    choice = select_option(console, title, options)

    if choice is None:
        return None

    return deck_by_option[choice]

def create_deck(
    console: Console,
    repository: SQLiteDeckRepository,
) -> None:
    console.clear()
    console.rule("[bold cyan]CREATE DECK[/]")

    name = Prompt.ask("Deck name").strip()

    if not name:
        console.print("[red]Deck name cannot be empty.[/]")
        return

    try:
        deck = repository.add(name)
    except ValueError as exc:
        console.print(f"[red]{exc}[/]")
        return

    console.print(
        f"\n[bold green]Created deck:[/] {deck.name}"
    )