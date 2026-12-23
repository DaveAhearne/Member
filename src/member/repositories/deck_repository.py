import sqlite3

from member.models.deck import Deck


class SQLiteDeckRepository:

    def __init__(self, database):
        self._connection = database.connection
        self._create_tables()

    def _create_tables(self) -> None:
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS decks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self._connection.commit()

    @staticmethod
    def _to_deck(row: sqlite3.Row) -> Deck:
        return Deck(
            id=row["id"],
            name=row["name"],
            created_at=row["created_at"],
        )

    def add(self, name: str) -> Deck:
        name = name.strip()

        if not name:
            raise ValueError("Deck name cannot be empty.")

        try:
            with self._connection:
                cursor = self._connection.execute(
                    "INSERT INTO decks (name) VALUES (?)",
                    (name,),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"A deck named '{name}' already exists."
            ) from exc

        deck = self.get(cursor.lastrowid)

        if deck is None:
            raise RuntimeError("Failed to retrieve created deck.")

        return deck

    def get(self, deck_id: int) -> Deck | None:
        row = self._connection.execute(
            "SELECT * FROM decks WHERE id = ?",
            (deck_id,),
        ).fetchone()

        return self._to_deck(row) if row else None

    def get_all(self) -> list[Deck]:
        rows = self._connection.execute(
            "SELECT * FROM decks ORDER BY name",
        ).fetchall()

        return [self._to_deck(row) for row in rows]

    def get_or_create_default(self) -> Deck:
        row = self._connection.execute(
            "SELECT * FROM decks WHERE name = 'Default' COLLATE NOCASE"
        ).fetchone()

        if row:
            return self._to_deck(row)

        return self.add("Default")

    def update(self, deck_id: int, name: str) -> bool:
        name = name.strip()

        if not name:
            raise ValueError("Deck name cannot be empty.")

        try:
            with self._connection:
                cursor = self._connection.execute(
                    "UPDATE decks SET name = ? WHERE id = ?",
                    (name, deck_id),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"A deck named '{name}' already exists."
            ) from exc

        return cursor.rowcount > 0

    def delete(self, deck_id: int) -> bool:
        try:
            with self._connection:
                cursor = self._connection.execute(
                    "DELETE FROM decks WHERE id = ?",
                    (deck_id,),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "Cannot delete a deck containing flashcards."
            ) from exc

        return cursor.rowcount > 0

    def count_cards(self, deck_id: int) -> int:
        row = self._connection.execute(
            "SELECT COUNT(*) FROM cards WHERE deck_id = ?",
            (deck_id,),
        ).fetchone()

        return row[0]