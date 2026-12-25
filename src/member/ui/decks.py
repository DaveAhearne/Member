from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from member.models.deck import Deck
from member.repositories.deck_repository import SQLiteDeckRepository
from member.repositories.schedule_repository import SQLiteScheduleRepository
from member.ui.input import prompt_text
from member.ui.menu import select_option

def review_reminder(
    decks: SQLiteDeckRepository,
    schedules: SQLiteScheduleRepository,
) -> Panel:
    """A friendly summary of the decks that have cards to review."""
    due_decks = [
        (deck, count)
        for deck in decks.get_all()
        if (count := schedules.count_due(deck.id))
    ]

    if not due_decks:
        return Panel(
            "🎉 [bold green]You're all caught up![/] "
            "Nothing to review right now.",
            border_style="green",
            padding=(1, 3),
        )

    total = sum(count for _, count in due_decks)

    table = Table.grid(padding=(0, 4))
    table.add_column()
    table.add_column(justify="right", style="bold yellow")

    for deck, count in due_decks:
        # Control characters in a name would garble the terminal.
        name = "".join(c for c in deck.name if c.isprintable())

        table.add_row(
            Text(f"• {name or '(unnamed)'}"),
            _card_count(count),
        )

    heading = (
        "👋 You've got "
        f"[bold yellow]{_card_count(total)}[/] due for review today."
    )

    return Panel(
        Group(heading, "", table),
        title="[bold]Ready when you are[/]",
        border_style="yellow",
        padding=(1, 3),
    )

def _card_count(count: int) -> str:
    return f"{count} card" if count == 1 else f"{count} cards"

def choose_deck(
    console: Console,
    repository: SQLiteDeckRepository,
    title: str = "Select a deck",
) -> Deck | None:
    console.clear()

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