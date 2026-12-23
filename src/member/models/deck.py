from dataclasses import dataclass


@dataclass(frozen=True)
class Deck:
    id: int
    name: str
    created_at: str