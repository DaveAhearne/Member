import sqlite3
from pathlib import Path

from member.models.card import Card
from member.repositories.database import Database

class SQLiteCardRepository:

    def __init__(self, database: Database):
        self._connection = database.connection
        self._create_tables()

    def _create_tables(self) -> None:
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                front TEXT NOT NULL CHECK(length(trim(front)) > 0),
                back TEXT NOT NULL CHECK(length(trim(back)) > 0),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self._connection.commit()

    @staticmethod
    def _to_card(row: sqlite3.Row) -> Card:
        return Card(
            id=row["id"],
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

    def add(self, front: str, back: str) -> Card:
        self._validate(front, back)

        with self._connection:
            cursor = self._connection.execute(
                """
                INSERT INTO cards (front, back)
                VALUES (?, ?)
                """,
                (front.strip(), back.strip()),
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

    def get(self, card_id: int) -> Card | None:
        row = self._connection.execute(
            "SELECT * FROM cards WHERE id = ?",
            (card_id,),
        ).fetchone()

        return self._to_card(row) if row else None

    def get_all(self) -> list[Card]:
        rows = self._connection.execute(
            """
            SELECT *
            FROM cards
            ORDER BY id
            """
        ).fetchall()

        return [self._to_card(row) for row in rows]

    def search(self, query: str) -> list[Card]:
        pattern = f"%{query}%"

        rows = self._connection.execute(
            """
            SELECT *
            FROM cards
            WHERE front LIKE ? OR back LIKE ?
            ORDER BY id
            """,
            (pattern, pattern),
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

        # Preserve the order of the supplied IDs.
        return [
            cards[card_id]
            for card_id in card_ids
            if card_id in cards
        ]

    def delete(self, card_id: int) -> bool:
        with self._connection:
            cursor = self._connection.execute(
                "DELETE FROM cards WHERE id = ?",
                (card_id,),
            )

        return cursor.rowcount > 0

    def count(self) -> int:
        row = self._connection.execute(
            "SELECT COUNT(*) FROM cards"
        ).fetchone()

        return row[0]

    def close(self) -> None:
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()