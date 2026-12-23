from rich.console import Console

from member.repositories.card_repository import SQLiteCardRepository
from member.repositories.database import Database
from member.repositories.review_repository import SQLiteReviewRepository
from member.repositories.schedule_repository import SQLiteScheduleRepository
from member.services.scheduler import Scheduler
from member.services.study_service import StudyService
from member.ui.flashcards import add_card, browse_cards, study_cards
from member.ui.menu import select_option

DATABASE_PATH = "data/cards.db"

def main():
    console = Console()

    try:
        with Database(DATABASE_PATH) as database:
            card_repository = SQLiteCardRepository(database)
            review_repository = SQLiteReviewRepository(database)
            schedule_repository = SQLiteScheduleRepository(database)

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
                        "Study flashcards",
                        "Add flashcard",
                        "Browse flashcards",
                        "Exit",
                    ],
                )

                if choice == "Study flashcards":
                    study_cards(console, study_service)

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