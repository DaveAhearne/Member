from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from member.models.card import Card
from member.models.review import ReviewRating
from member.repositories.review_repository import SQLiteReviewRepository
from member.repositories.card_repository import SQLiteCardRepository
from member.services.study_service import StudyService
from member.ui.menu import select_option

from rich.console import Console
from rich.panel import Panel

def study_cards(
    console: Console,
    study_service: StudyService,
):
    cards = study_service.get_due_cards()

    if not cards:
        console.print(
            Panel(
                "[bold green]You're all caught up![/]\n\n"
                "There are no flashcards due for review.",
                border_style="green",
                padding=(1, 3),
            )
        )
        return

    for index, card in enumerate(cards, start=1):
        console.clear()

        show_card(console, card, index, len(cards))

        console.input(
            "\n[dim]Press Enter to reveal the answer...[/]"
        )

        console.clear()

        show_card(console, card, index, len(cards))
        show_answer(console, card)

        rating = select_option(
            console,
            "How well did you remember it?",
            ["Again", "Hard", "Good", "Easy"],
        )

        study_service.review_card(
            card.id,
            ReviewRating(rating),
        )

    console.clear()

    console.print(
        Panel(
            f"[bold green]Session complete![/]\n\n"
            f"Reviewed [bold]{len(cards)}[/] flashcards.",
            border_style="green",
            padding=(1, 3),
        )
    )


def show_card(
    console: Console,
    card: Card,
    index: int,
    total: int,
) -> None:
    console.print(
        Panel(
            card.front,
            title=f"[bold cyan]CARD {index}/{total}[/]",
            subtitle="[dim]FRONT[/]",
            border_style="cyan",
            padding=(2, 6),
        )
    )


def show_answer(console: Console, card: Card) -> None:
    console.print(
        Panel(
            card.back,
            title="[bold green]ANSWER[/]",
            border_style="green",
            padding=(2, 6),
        )
    )

def add_card(console: Console, repository: SQLiteCardRepository):
    console.clear()
    console.rule("[bold cyan]ADD FLASHCARD[/]")

    front = Prompt.ask("Front", console=console).strip()
    if not front:
        console.print("[red]Front cannot be empty.[/]")
        return

    back = Prompt.ask("Back", console=console).strip()
    if not back:
        console.print("[red]Back cannot be empty.[/]")
        return

    card = repository.add(front, back)

    console.print(
        Panel(
            f"[bold]{card.front}[/]\n\n{card.back}",
            title="[bold green]Flashcard created[/]",
            border_style="green",
            padding=(1, 3),
        )
    )


def browse_cards(console: Console, repository: SQLiteCardRepository):
    console.clear()

    cards = repository.get_all()

    if not cards:
        console.print("[yellow]No flashcards found.[/]")
        return

    table = Table(title="Your flashcards", box=None)

    table.add_column("ID", style="dim")
    table.add_column("Front", style="cyan")
    table.add_column("Back", style="green")

    for card in cards:
        table.add_row(str(card.id), card.front, card.back)

    console.print(table)