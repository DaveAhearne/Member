from rich.console import Console

from member.repo import SQLiteCardRepository
from member.ui.flashcards import add_card, browse_cards, study_cards
from member.ui.menu import select_option

def main():
    console = Console()

    try:
        with SQLiteCardRepository() as repository:
            while True:
                console.clear()

                console.rule("[bold cyan]FLASHCARDS[/]")

                choice = select_option(
                    console,
                    "Main menu",
                    [
                        "Study flashcards",
                        "Add flashcard",
                        "Browse flashcards",
                        "Exit",
                    ],
                )

                if choice == "Study flashcards":
                    study_cards(console, repository)

                elif choice == "Add flashcard":
                    add_card(console, repository)

                elif choice == "Browse flashcards":
                    browse_cards(console, repository)

                elif choice == "Exit":
                    break

                console.input("\n[dim]Press Enter to return to the menu...[/]")

    except KeyboardInterrupt:
        console.print("\n[dim]Goodbye![/]")


if __name__ == "__main__":
    main()