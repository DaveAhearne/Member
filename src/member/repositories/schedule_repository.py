import sqlite3
from datetime import datetime, timezone

from member.models.schedule import Schedule


class SQLiteScheduleRepository:

    def __init__(self, database):
        self._connection = database.connection
        self._create_tables()

    def _create_tables(self) -> None:
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                card_id INTEGER PRIMARY KEY,
                due_at TEXT NOT NULL,
                interval_seconds REAL NOT NULL DEFAULT 0,
                repetitions INTEGER NOT NULL DEFAULT 0,

                FOREIGN KEY (card_id)
                    REFERENCES cards(id)
                    ON DELETE CASCADE
            )
        """)
        self._connection.commit()

    @staticmethod
    def _to_datetime(value: str) -> datetime:
        return datetime.fromisoformat(value)

    @staticmethod
    def _to_schedule(row: sqlite3.Row) -> Schedule:
        return Schedule(
            card_id=row["card_id"],
            due_at=SQLiteScheduleRepository._to_datetime(
                row["due_at"]
            ),
            interval_seconds=row["interval_seconds"],
            repetitions=row["repetitions"],
        )

    @staticmethod
    def _serialize_datetime(value: datetime) -> str:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        return value.astimezone(timezone.utc).isoformat(
            timespec="seconds"
        )

    def get(self, card_id: int) -> Schedule | None:
        row = self._connection.execute(
            """
            SELECT *
            FROM schedules
            WHERE card_id = ?
            """,
            (card_id,),
        ).fetchone()

        return self._to_schedule(row) if row else None

    def get_due_card_ids(
        self,
        deck_id: int,
        now: datetime | None = None,
    ) -> list[int]:
        now = now or datetime.now(timezone.utc)
        now_string = self._serialize_datetime(now)

        rows = self._connection.execute(
            """
            SELECT cards.id
            FROM cards
            LEFT JOIN schedules
                ON cards.id = schedules.card_id
            WHERE cards.deck_id = ?
              AND (
                  schedules.card_id IS NULL
                  OR schedules.due_at <= ?
              )
            ORDER BY
                CASE
                    WHEN schedules.card_id IS NULL THEN 0
                    ELSE 1
                END,
                schedules.due_at ASC,
                cards.id ASC
            """,
            (deck_id, now_string),
        ).fetchall()

        return [row["id"] for row in rows]

    def save(self, schedule: Schedule) -> None:
        with self._connection:
            self._connection.execute(
                """
                INSERT INTO schedules (
                    card_id,
                    due_at,
                    interval_seconds,
                    repetitions
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(card_id)
                DO UPDATE SET
                    due_at = excluded.due_at,
                    interval_seconds = excluded.interval_seconds,
                    repetitions = excluded.repetitions
                """,
                (
                    schedule.card_id,
                    self._serialize_datetime(schedule.due_at),
                    schedule.interval_seconds,
                    schedule.repetitions,
                ),
            )

    def count_due(
        self,
        deck_id: int,
        now: datetime | None = None,
    ) -> int:
        return len(
            self.get_due_card_ids(
                deck_id=deck_id,
                now=now,
            )
        )