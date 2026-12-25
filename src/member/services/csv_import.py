import csv
from pathlib import Path


def read_cards(path: str | Path) -> list[tuple[str, str]]:
    """
    Read (front, back) pairs from a two-column CSV file.

    Blank rows and an optional "front,back" header are skipped.
    Raises ValueError if any row is malformed, so that a bad file
    is rejected before anything is imported.
    """
    cards: list[tuple[str, str]] = []

    # utf-8-sig strips the byte order mark that Excel adds.
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file, strict=True)
        is_first_row = True

        try:
            for row in reader:
                fields = [field.strip() for field in row]

                if not any(fields):
                    continue

                if is_first_row:
                    is_first_row = False

                    if [field.lower() for field in fields] == ["front", "back"]:
                        continue

                if len(fields) != 2 or not all(fields):
                    raise ValueError(
                        f"Line {reader.line_num}: expected a front and a back, "
                        f"got {fields!r}."
                    )

                cards.append((fields[0], fields[1]))
        except csv.Error as exc:
            raise ValueError(f"Line {reader.line_num}: {exc}") from exc

    return cards
