from pathlib import Path

from rich.console import Console

from member.repositories.card_repository import SQLiteCardRepository
from member.repositories.database import Database
from member.repositories.deck_repository import SQLiteDeckRepository
from member.repositories.review_repository import SQLiteReviewRepository
from member.repositories.schedule_repository import SQLiteScheduleRepository

from member.services.scheduler import Scheduler
from member.services.study_service import StudyService

from member.ui.input import wait_for_enter
from member.ui.menu import select_option
from member.ui.decks import choose_deck, create_deck, review_reminder
from member.ui.flashcards import (
    add_card,
    browse_cards,
    import_cards,
    study_cards,
)


# A fixed location, so every directory you run from shares the same cards.
DATABASE_PATH = Path.home() / ".local" / "share" / "member" / "cards.db"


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
                        "Import CSV",
                        "Browse a deck",
                        "Create deck",
                        "Exit",
                    ],
                    footer=review_reminder(
                        deck_repository,
                        schedule_repository,
                    ),
                )

                if choice is None or choice == "Exit":
                    break

                if choice == "Study a deck":
                    deck = choose_deck(console, deck_repository)

                    if deck is None:
                        continue

                    completed = study_cards(
                        console,
                        study_service,
                        deck,
                    )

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

                    completed = add_card(
                        console,
                        card_repository,
                        deck,
                    )

                    if not completed:
                        continue

                elif choice == "Import CSV":
                    deck = choose_deck(
                        console,
                        deck_repository,
                        "Which deck should these cards be imported into?",
                    )

                    if deck is None:
                        continue

                    completed = import_cards(
                        console,
                        card_repository,
                        deck,
                    )

                    if not completed:
                        continue

                elif choice == "Browse a deck":
                    deck = choose_deck(console, deck_repository)

                    if deck is None:
                        continue

                    browse_cards(
                        console,
                        card_repository,
                        deck,
                    )

                elif choice == "Create deck":
                    completed = create_deck(
                        console,
                        deck_repository,
                    )

                    if not completed:
                        continue

                wait_for_enter(
                    console,
                    "\n[dim]Press Enter to return to the main menu (Esc to skip)...[/]",
                )

    except KeyboardInterrupt:
        pass

    finally:
        console.clear()


if __name__ == "__main__":
    main()