from datetime import datetime, timedelta, timezone

from member.models.review import ReviewRating
from member.models.schedule import Schedule

class Scheduler:

    AGAIN_INTERVAL = 10 * 60
    HARD_INTERVAL = 86400
    GOOD_INTERVAL = 3 * 86400
    EASY_INTERVAL = 7 * 86400

    def calculate(
        self,
        card_id: int,
        current: Schedule | None,
        rating: ReviewRating,
        now: datetime | None = None,
    ) -> Schedule:

        now = now or datetime.now(timezone.utc)

        previous_interval = (
            current.interval_seconds if current else 0
        )

        previous_repetitions = (
            current.repetitions if current else 0
        )

        if rating == ReviewRating.AGAIN:
            interval = self.AGAIN_INTERVAL
            repetitions = 0

        elif rating == ReviewRating.HARD:
            interval = max(
                self.HARD_INTERVAL,
                previous_interval * 1.2,
            )
            repetitions = previous_repetitions + 1

        elif rating == ReviewRating.GOOD:
            interval = max(
                self.GOOD_INTERVAL,
                previous_interval * 2.5,
            )
            repetitions = previous_repetitions + 1

        elif rating == ReviewRating.EASY:
            interval = max(
                self.EASY_INTERVAL,
                previous_interval * 3.0,
            )
            repetitions = previous_repetitions + 1

        else:
            raise ValueError(f"Unknown rating: {rating}")

        return Schedule(
            card_id=card_id,
            due_at=now + timedelta(seconds=interval),
            interval_seconds=interval,
            repetitions=repetitions,
        )