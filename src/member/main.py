from rich.console import Console

from member.repositories.card_repository import SQLiteCardRepository
from member.repositories.database import Database
from member.repositories.review_repository import SQLiteReviewRepository
from member.ui.flashcards import add_card, browse_cards, study_cards
from member.ui.menu import select_option

def main():
    console = Console()

    try:
        with Database("data/cards.db") as database:
            card_repository = SQLiteCardRepository(database)
            review_repository = SQLiteReviewRepository(database)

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
                    study_cards(
                        console,
                        card_repository,
                        review_repository,
                    )

                elif choice == "Add flashcard":
                    add_card(console, card_repository)

                elif choice == "Browse flashcards":
                    browse_cards(console, card_repository)

                elif choice == "Exit":
                    break

                console.input(
                    "\n[dim]Press Enter to return to the menu...[/]"
                )

    except KeyboardInterrupt:
        console.print("\n[dim]Goodbye![/]")


if __name__ == "__main__":
    main()