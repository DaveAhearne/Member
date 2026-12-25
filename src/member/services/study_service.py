import random
from datetime import datetime, timezone

from member.models.card import Card
from member.models.review import ReviewRating
from member.repositories.card_repository import SQLiteCardRepository
from member.repositories.review_repository import SQLiteReviewRepository
from member.repositories.schedule_repository import SQLiteScheduleRepository
from member.services.scheduler import Scheduler

class StudyService:

    def __init__(
        self,
        cards: SQLiteCardRepository,
        reviews: SQLiteReviewRepository,
        schedules: SQLiteScheduleRepository,
        scheduler: Scheduler,
    ):
        self._cards = cards
        self._reviews = reviews
        self._schedules = schedules
        self._scheduler = scheduler

    def get_due_cards(self, deck_id: int) -> list[Card]:
        """Return the cards due in a deck, in a new random order each time."""
        due_ids = self._schedules.get_due_card_ids(
            deck_id=deck_id,
            now=datetime.now(timezone.utc),
        )

        random.shuffle(due_ids)

        return self._cards.get_many(due_ids)

    def review_card(
        self,
        card_id: int,
        rating: ReviewRating,
    ) -> None:

        card = self._cards.get(card_id)

        if card is None:
            raise ValueError(
                f"Card {card_id} does not exist."
            )

        rating = ReviewRating(rating)

        now = datetime.now(timezone.utc)

        current_schedule = self._schedules.get(card_id)

        next_schedule = self._scheduler.calculate(
            card_id=card_id,
            current=current_schedule,
            rating=rating,
            now=now,
        )

        # Persist the review history.
        self._reviews.add(card_id, rating)

        # Persist the next review date.
        self._schedules.save(next_schedule)