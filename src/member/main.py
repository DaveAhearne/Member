from rich.console import Console

from member.repositories.card_repository import SQLiteCardRepository
from member.repositories.database import Database
from member.repositories.deck_repository import SQLiteDeckRepository
from member.repositories.review_repository import SQLiteReviewRepository
from member.repositories.schedule_repository import SQLiteScheduleRepository

from member.services.scheduler import Scheduler
from member.services.study_service import StudyService

from member.ui.menu import select_option
from member.ui.decks import choose_deck, create_deck
from member.ui.flashcards import (
    add_card,
    browse_cards,
    study_cards,
)


DATABASE_PATH = "data/cards.db"


def main() -> None:
    console = Console()

    try:
        with Database(DATABASE_PATH) as database:

            # Initialize repositories.
            deck_repository = SQLiteDeckRepository(database)

            # Create a Default deck for new installations and migrations.
            default_deck = deck_repository.get_or_create_default()

            card_repository = SQLiteCardRepository(
                database,
                default_deck_id=default_deck.id,
            )

            review_repository = SQLiteReviewRepository(database)
            schedule_repository = SQLiteScheduleRepository(database)

            # Initialize services.
            study_service = StudyService(
                cards=card_repository,
                reviews=review_repository,
                schedules=schedule_repository,
                scheduler=Scheduler(),
            )

            while True:
                console.clear()
                console.rule("[bold cyan]FLASHCARDS[/]")

                choice = select_option(
                    console,
                    "Main menu",
                    [
                        "Study a deck",
                        "Add flashcard",
                        "Browse a deck",
                        "Create deck",
                        "Exit",
                    ],
                )

                # Escape on the main menu simply redraws it.
                if choice is None:
                    break

                if choice == "Study a deck":
                    deck = choose_deck(
                        console,
                        deck_repository,
                    )

                    if deck is None:
                        continue

                    completed = study_cards(
                        console,
                        study_service,
                        deck,
                    )

                    # Escape during studying returns to the main menu.
                    if not completed:
                        continue

                elif choice == "Add flashcard":
                    deck = choose_deck(
                        console,
                        deck_repository,
                        "Which deck should this card belong to?",
                    )

                    if deck is None:
                        continue

                    add_card(
                        console,
                        card_repository,
                        deck,
                    )

                elif choice == "Browse a deck":
                    deck = choose_deck(
                        console,
                        deck_repository,
                    )

                    if deck is None:
                        continue

                    browse_cards(
                        console,
                        card_repository,
                        deck,
                    )

                elif choice == "Create deck":
                    create_deck(
                        console,
                        deck_repository,
                    )

                elif choice == "Exit":
                    break

                # Only pause after an action has completed.
                console.input(
                    "\n[dim]Press Enter to return to the menu...[/]"
                )

    except KeyboardInterrupt:
        pass

    finally:
        console.clear()


if __name__ == "__main__":
    main()