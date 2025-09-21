"""Extract question selftext content from the reddit_data table."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path


DB_FILENAME = "data.db"
OUTPUT_FILENAME = "questions.json"


def main() -> None:
    db_path = Path(__file__).with_name(DB_FILENAME)
    output_path = Path(__file__).with_name(OUTPUT_FILENAME)

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        query = (
            "SELECT json_extract(data, '$[0].data.children[0].data.selftext') "
            "FROM reddit_data WHERE data IS NOT NULL"
        )
        cursor.execute(query)
        rows = cursor.fetchall()

    questions: list[dict[str, str]] = []
    for (selftext,) in rows:
        if not selftext:
            continue
        text = selftext.strip()
        if not text:
            continue
        questions.append({"question": text})

    output_path.write_text(json.dumps(questions, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
