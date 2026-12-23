from dataclasses import dataclass

@dataclass(frozen=True)
class Card:
    id: int
    front: str
    back: str
    created_at: str
    updated_at: str