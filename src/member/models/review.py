from dataclasses import dataclass
from enum import Enum

class ReviewRating(str, Enum):
    AGAIN = "Again"
    HARD = "Hard"
    GOOD = "Good"
    EASY = "Easy"


@dataclass(frozen=True)
class Review:
    id: int
    card_id: int
    rating: ReviewRating
    reviewed_at: str