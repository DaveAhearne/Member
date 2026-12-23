from rich.console import Console
from rich.panel import Panel

from member.models.deck import Deck
from member.repositories.deck_repository import SQLiteDeckRepository
from member.ui.input import prompt_text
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
) -> bool:
    console.clear()
    console.rule("[bold cyan]CREATE DECK[/]")

    while True:
        name = prompt_text(console, "Deck name")

        if name is None:
            return False

        name = name.strip()

        if name:
            break

        console.print("[red]Deck name cannot be empty.[/]")

    try:
        deck = repository.add(name)
    except ValueError as exc:
        console.print(f"[red]{exc}[/]")
        return True

    console.print(
        Panel(
            f"[bold green]Deck created![/]\n\n"
            f"Created [cyan]{deck.name}[/].",
            border_style="green",
            padding=(1, 3),
        )
    )

    return True