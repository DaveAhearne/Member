from rich import box
from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from prompt_toolkit import prompt
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.keys import Keys

console = Console()

RATINGS = {
    "1": ("Again", "red"),
    "2": ("Hard", "yellow"),
    "3": ("Good", "green"),
    "4": ("Easy", "cyan"),
}


def wait_for_enter(message: str = "Press Enter to continue...") -> None:
    console.print(f"[dim]{message}[/dim]")
    input()


def get_rating() -> str:
    """Get a rating immediately when the user presses 1-4."""
    bindings = KeyBindings()

    for key, (rating, _) in RATINGS.items():
        def select(event, value=rating):
            event.app.exit(result=value)

        bindings.add(key, eager=True)(select)

    @bindings.add("c-c", eager=True)
    def cancel(event):
        event.app.exit(exception=KeyboardInterrupt)

    @bindings.add(Keys.Enter, eager=True)
    def ignore_enter(event):
        event.app.output.bell()

    @bindings.add(Keys.Any, eager=True)
    def ignore_other_keys(event):
        event.app.output.bell()

    return prompt("> ", key_bindings=bindings)


def show_card(card: dict, index: int, total: int) -> None:
    console.print(
        Panel(
            Align.center(
                Text(card["front"], style="bold white"),
                vertical="middle",
            ),
            title=f"[bold cyan]CARD {index}/{total}[/]",
            subtitle="[dim]FRONT[/]",
            border_style="cyan",
            padding=(2, 6),
            box=box.ROUNDED,
        )
    )


def show_answer(answer: str) -> None:
    console.print(
        Panel(
            Align.center(
                Text(answer, style="bold white"),
                vertical="middle",
            ),
            title="[bold green]ANSWER[/]",
            border_style="green",
            padding=(2, 6),
            box=box.ROUNDED,
        )
    )


def show_rating_options() -> None:
    options = Text()

    for key, (label, color) in RATINGS.items():
        options.append(f" {key} ", style=f"bold white on {color}")
        options.append(f" {label}   ", style="bold")

    console.print(
        Panel(
            Align.center(options),
            title="[bold]How well did you remember it?[/]",
            border_style="dim",
            padding=(1, 2),
        )
    )


def main():
    cards = [
        {"front": "Breakfast", "back": "Almuerzo"},
    ]

    results = []

    try:
        for index, card in enumerate(cards, start=1):
            console.clear()

            console.rule("[bold cyan]FLASHCARDS[/]", style="dim")
            console.print()

            show_card(card, index, len(cards))
            console.print()

            wait_for_enter("Press Enter to reveal the answer...")
            
            console.clear()

            console.rule("[bold cyan]FLASHCARDS[/]", style="dim")
            console.print()

            show_card(card, index, len(cards))
            console.print()
            show_answer(card["back"])

            console.print()
            show_rating_options()

            rating = get_rating()
            results.append({
                "card": card["front"],
                "rating": rating,
            })

        console.clear()
        console.print(
            Panel(
                f"[bold green]Session complete![/]\n\n"
                f"Reviewed [bold]{len(results)}[/] flashcards.",
                title="Study session",
                border_style="green",
                padding=(1, 4),
            )
        )

    except KeyboardInterrupt:
        console.print("\n[dim]Study session interrupted.[/dim]")


if __name__ == "__main__":
    main()