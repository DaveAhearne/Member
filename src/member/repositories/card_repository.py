import sqlite3
from pathlib import Path

from member.models.card import Card


class SQLiteCardRepository:

    def __init__(
        self,
        database,
        default_deck_id: int,
    ):
        self._connection = database.connection
        self._default_deck_id = default_deck_id

        self._create_tables()

    def _create_tables(self) -> None:
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                deck_id INTEGER NOT NULL,
                front TEXT NOT NULL CHECK(length(trim(front)) > 0),
                back TEXT NOT NULL CHECK(length(trim(back)) > 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (deck_id)
                    REFERENCES decks(id)
                    ON DELETE RESTRICT
            )
        """)

        # Migrate existing databases.
        columns = {
            row["name"]
            for row in self._connection.execute(
                "PRAGMA table_info(cards)"
            ).fetchall()
        }

        if "deck_id" not in columns:
            self._connection.execute("""
                ALTER TABLE cards
                ADD COLUMN deck_id INTEGER
                REFERENCES decks(id) ON DELETE RESTRICT
            """)

        # Assign existing cards to the Default deck.
        self._connection.execute(
            """
            UPDATE cards
            SET deck_id = ?
            WHERE deck_id IS NULL
            """,
            (self._default_deck_id,),
        )

        self._connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_cards_deck_id
            ON cards(deck_id)
        """)

        self._connection.commit()

    @staticmethod
    def _to_card(row: sqlite3.Row) -> Card:
        return Card(
            id=row["id"],
            deck_id=row["deck_id"],
            front=row["front"],
            back=row["back"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    @staticmethod
    def _validate(front: str, back: str) -> None:
        if not front.strip():
            raise ValueError("Card front cannot be empty.")

        if not back.strip():
            raise ValueError("Card back cannot be empty.")

    def add(
        self,
        front: str,
        back: str,
        *,
        deck_id: int,
    ) -> Card:
        self._validate(front, back)

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO cards (deck_id, front, back)
                VALUES (?, ?, ?)
                """,
                (deck_id, front.strip(), back.strip()),
            )

        card_id = cursor.lastrowid

        if card_id is None:
            raise RuntimeError("Failed to retrieve inserted card ID.")

        card = self.get(card_id)

        if card is None:
            raise RuntimeError(
                f"Failed to retrieve inserted card {card_id}."
            )

        return card

    def add_many(
        self,
        cards: list[tuple[str, str]],
        *,
        deck_id: int,
    ) -> int:
        """
        Add (front, back) pairs to a deck in a single transaction.

        Cards already in the deck are skipped. Returns the number added.
        """
        seen = {(card.front, card.back) for card in self.get_all(deck_id)}
        new_cards = []

        for front, back in cards:
            self._validate(front, back)
            key = (front.strip(), back.strip())

            if key not in seen:
                seen.add(key)
                new_cards.append((deck_id, *key))

        with self._connection:
            self._connection.executemany(
                """
                INSERT INTO cards (deck_id, front, back)
                VALUES (?, ?, ?)
                """,
                new_cards,
            )

        return len(new_cards)

    def get(self, card_id: int) -> Card | None:
        row = self._connection.execute(
            "SELECT * FROM cards WHERE id = ?",
            (card_id,),
        ).fetchone()

        return self._to_card(row) if row else None

    def get_all(self, deck_id: int | None = None) -> list[Card]:
        if deck_id is None:
            rows = self._connection.execute(
                "SELECT * FROM cards ORDER BY id"
            ).fetchall()
        else:
            rows = self._connection.execute(
                """
                SELECT *
                FROM cards
                WHERE deck_id = ?
                ORDER BY id
                """,
                (deck_id,),
            ).fetchall()

        return [self._to_card(row) for row in rows]

    def get_many(self, card_ids: list[int]) -> list[Card]:
        if not card_ids:
            return []

        placeholders = ", ".join("?" for _ in card_ids)

        rows = self._connection.execute(
            f"""
            SELECT *
            FROM cards
            WHERE id IN ({placeholders})
            """,
            card_ids,
        ).fetchall()

        cards = {
            row["id"]: self._to_card(row)
            for row in rows
        }

        return [
            cards[card_id]
            for card_id in card_ids
            if card_id in cards
        ]

    def search(
        self,
        query: str,
        deck_id: int | None = None,
    ) -> list[Card]:
        pattern = f"%{query}%"

        if deck_id is None:
            rows = self._connection.execute(
                """
                SELECT *
                FROM cards
                WHERE front LIKE ? OR back LIKE ?
                ORDER BY id
                """,
                (pattern, pattern),
            ).fetchall()
        else:
            rows = self._connection.execute(
                """
                SELECT *
                FROM cards
                WHERE deck_id = ?
                  AND (front LIKE ? OR back LIKE ?)
                ORDER BY id
                """,
                (deck_id, pattern, pattern),
            ).fetchall()

        return [self._to_card(row) for row in rows]

    def update(
        self,
        card_id: int,
        front: str,
        back: str,
    ) -> bool:
        self._validate(front, back)

        with self._connection:
            cursor = self._connection.execute(
                """
                UPDATE cards
                SET front = ?,
                    back = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (front.strip(), back.strip(), card_id),
            )

        return cursor.rowcount > 0

    def move_to_deck(self, card_id: int, deck_id: int) -> bool:
        with self._connection:
            cursor = self._connection.execute(
                """
                UPDATE cards
                SET deck_id = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (deck_id, card_id),
            )

        return cursor.rowcount > 0

    def delete(self, card_id: int) -> bool:
        with self._connection:
            cursor = self._connection.execute(
                "DELETE FROM cards WHERE id = ?",
                (card_id,),
            )

        return cursor.rowcount > 0

    def count(self, deck_id: int | None = None) -> int:
        if deck_id is None:
            row = self._connection.execute(
                "SELECT COUNT(*) FROM cards"
            ).fetchone()
        else:
            row = self._connection.execute(
                "SELECT COUNT(*) FROM cards WHERE deck_id = ?",
                (deck_id,),
            ).fetchone()

        return row[0]