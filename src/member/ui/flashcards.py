import re
from pathlib import Path

from rich.align import Align
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

from member.models.card import Card
from member.models.deck import Deck
from member.models.review import ReviewRating
from member.repositories.card_repository import SQLiteCardRepository
from member.services.csv_import import read_cards
from member.services.study_service import StudyService
from member.ui.input import prompt_text, wait_for_enter
from member.ui.latex import convert_latex
from member.ui.menu import select_option


MATH_PATTERN = re.compile(
    r"(\$\$.*?\$\$|\$(?!\$).*?\$)",
    re.DOTALL,
)


def is_on_own_line(content: str, start: int, end: int) -> bool:
    """Check that only whitespace shares a line with content[start:end]."""
    before = content[:start].rsplit("\n", 1)[-1]
    after = content[end:].split("\n", 1)[0]

    return not before.strip() and not after.strip()


def render_content(console: Console, content: str) -> None:
    """Render regular text and LaTeX mathematical expressions."""

    parts = MATH_PATTERN.split(content)
    text_buffer = Text()
    end = 0

    for part in parts:
        if not part:
            continue

        start, end = end, end + len(part)
        is_double = part.startswith("$$") and part.endswith("$$")

        # Display mathematics: $$ ... $$ with nothing else on its line.
        if is_double and is_on_own_line(content, start, end):
            if text_buffer.plain:
                console.print(text_buffer)
                text_buffer = Text()

            formula = part[2:-2].strip()
            rendered = convert_latex(formula)

            console.print()
            console.print(
                Align.center(
                    Text(rendered, style="bold")
                )
            )
            console.print()

        # Inline mathematics: $ ... $, or $$ ... $$ within a sentence.
        elif part.startswith("$") and part.endswith("$"):
            width = 2 if is_double else 1
            formula = part[width:-width].strip()
            rendered = convert_latex(formula)

            text_buffer.append(rendered)

        # Regular text
        else:
            text_buffer.append(part)

    if text_buffer.plain:
        console.print(text_buffer)


def study_cards(
    console: Console,
    study_service: StudyService,
    deck: Deck,
) -> bool:
    console.clear()

    cards = study_service.get_due_cards(deck.id)

    if not cards:
        console.print(
            Panel(
                "[bold green]You're all caught up![/]\n\n"
                f"No cards are due in [bold]{deck.name}[/].",
                border_style="green",
                padding=(1, 3),
            )
        )
        return True

    for index, card in enumerate(cards, start=1):
        console.clear()

        show_card(console, card, index, len(cards))

        if not wait_for_enter(
            console,
            "\n[dim]Press Enter to reveal the answer (Esc to cancel)...[/]",
        ):
            return False

        console.clear()

        show_card(console, card, index, len(cards))
        show_answer(console, card)

        rating = select_option(
            console,
            "How well did you remember it?",
            ["Again", "Hard", "Good", "Easy"],
        )

        # Escape returns to the main menu without saving a review.
        if rating is None:
            return False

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

    return True


def show_card(
    console: Console,
    card: Card,
    index: int,
    total: int,
) -> None:
    console.print(
        Panel(
            f"[bold cyan]CARD {index}/{total}[/]",
            title="FRONT",
            border_style="cyan",
        )
    )

    render_content(console, card.front)


def show_answer(
    console: Console,
    card: Card,
) -> None:
    console.print(
        Panel(
            "[bold green]ANSWER[/]",
            border_style="green",
        )
    )

    render_content(console, card.back)


def add_card(
    console: Console,
    repository: SQLiteCardRepository,
    deck: Deck,
) -> bool:
    console.clear()
    console.rule("[bold cyan]ADD FLASHCARD[/]")

    # Get front.
    while True:
        front = prompt_text(console, "Front")

        if front is None:
            return False

        front = front.strip()

        if front:
            break

        console.print("[red]Front cannot be empty.[/]")

    # Get back.
    while True:
        back = prompt_text(console, "Back")

        if back is None:
            return False

        back = back.strip()

        if back:
            break

        console.print("[red]Back cannot be empty.[/]")

    card = repository.add(
        front,
        back,
        deck_id=deck.id,
    )

    console.print(
        Panel(
            "[bold green]Flashcard created![/]\n\n"
            f"Added to [cyan]{deck.name}[/].",
            border_style="green",
            padding=(1, 3),
        )
    )

    console.print("\n[bold cyan]Front[/]")
    render_content(console, card.front)

    console.print("\n[bold green]Back[/]")
    render_content(console, card.back)

    return True

def import_cards(
    console: Console,
    repository: SQLiteCardRepository,
    deck: Deck,
) -> bool:
    console.clear()
    console.rule("[bold cyan]IMPORT CSV[/]")

    while True:
        path = prompt_text(console, "Path to CSV file")

        if path is None:
            return False

        # Terminals often quote paths that are dragged into them.
        path = path.strip().strip("'\"")

        if path:
            break

        console.print("[red]Path cannot be empty.[/]")

    try:
        cards = read_cards(Path(path).expanduser())
    except (OSError, ValueError) as exc:
        console.print(f"[red]Import failed: {escape(str(exc))}[/]")
        return True

    added = repository.add_many(cards, deck_id=deck.id)

    console.print(
        Panel(
            "[bold green]Import complete![/]\n\n"
            f"Added [bold]{added}[/] cards to [cyan]{escape(deck.name)}[/].\n"
            f"Skipped [bold]{len(cards) - added}[/] duplicates.",
            border_style="green",
            padding=(1, 3),
        )
    )

    return True


def browse_cards(
    console: Console,
    repository: SQLiteCardRepository,
    deck: Deck,
) -> None:
    console.clear()

    cards = repository.get_all(deck_id=deck.id)

    if not cards:
        console.print("[yellow]No flashcards found.[/]")
        return

    console.rule(f"[bold cyan]{deck.name.upper()}[/]")

    for card in cards:
        console.print(
            Panel(
                f"[dim]ID: {card.id}[/]",
                title="[bold cyan]FLASHCARD[/]",
                border_style="cyan",
            )
        )

        console.print("[bold cyan]Front[/]")
        render_content(console, card.front)

        console.print("\n[bold green]Back[/]")
        render_content(console, card.back)

        console.print()