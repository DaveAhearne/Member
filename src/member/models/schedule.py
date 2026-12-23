from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Schedule:
    card_id: int
    due_at: datetime
    interval_seconds: float
    repetitions: int