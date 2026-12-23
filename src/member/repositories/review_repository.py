import sqlite3
from pathlib import Path

from member.models.review import Review, ReviewRating
from member.repositories.database import Database

class SQLiteReviewRepository:

    def __init__(self, database: Database):
        self._connection = database.connection
        self._create_tables()

    def _create_tables(self):
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                card_id INTEGER NOT NULL,
                rating TEXT NOT NULL CHECK(
                    rating IN ('Again', 'Hard', 'Good', 'Easy')
                ),
                reviewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (card_id)
                    REFERENCES cards(id)
                    ON DELETE CASCADE
            )
        """)

        self._connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_reviews_card_id
            ON reviews(card_id)
        """)

        self._connection.commit()

    @staticmethod
    def _to_review(row: sqlite3.Row) -> Review:
        return Review(
            id=row["id"],
            card_id=row["card_id"],
            rating=ReviewRating(row["rating"]),
            reviewed_at=row["reviewed_at"],
        )

    def add(
        self,
        card_id: int,
        rating: ReviewRating | str,
    ) -> Review:

        rating = ReviewRating(rating)

        try:
            with self._connection:
                cursor = self._connection.execute(
                    """
                    INSERT INTO reviews (card_id, rating)
                    VALUES (?, ?)
                    """,
                    (card_id, rating.value),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Cannot save review for card {card_id}. "
                "The card may not exist."
            ) from exc

        review_id = cursor.lastrowid

        if review_id is None:
            raise RuntimeError("Failed to retrieve inserted review ID.")

        review = self.get(review_id)

        if review is None:
            raise RuntimeError(
                f"Failed to retrieve inserted review {review_id}."
            )

        return review

    def get(self, review_id: int) -> Review | None:
        row = self._connection.execute(
            "SELECT * FROM reviews WHERE id = ?",
            (review_id,),
        ).fetchone()

        return self._to_review(row) if row else None

    def get_for_card(self, card_id: int) -> list[Review]:
        rows = self._connection.execute(
            """
            SELECT *
            FROM reviews
            WHERE card_id = ?
            ORDER BY reviewed_at DESC, id DESC
            """,
            (card_id,),
        ).fetchall()

        return [self._to_review(row) for row in rows]

    def get_all(self) -> list[Review]:
        rows = self._connection.execute(
            """
            SELECT *
            FROM reviews
            ORDER BY reviewed_at DESC, id DESC
            """
        ).fetchall()

        return [self._to_review(row) for row in rows]

    def count_for_card(self, card_id: int) -> int:
        row = self._connection.execute(
            """
            SELECT COUNT(*)
            FROM reviews
            WHERE card_id = ?
            """,
            (card_id,),
        ).fetchone()

        return row[0]

    def count(self) -> int:
        row = self._connection.execute(
            "SELECT COUNT(*) FROM reviews"
        ).fetchone()

        return row[0]

    def close(self):
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()