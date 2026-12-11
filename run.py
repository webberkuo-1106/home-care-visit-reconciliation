"""Generate the supervisor review CSV from the synthetic demo inputs."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def records(name):
    with (ROOT / "data" / name).open(newline="", encoding="utf-8") as source:
        reader = csv.reader(source)
        next(reader)
        for row in reader:
            yield tuple(value or None for value in row)


def main():
    db = sqlite3.connect(":memory:")
    try:
        db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE schedule (
                visit_id TEXT PRIMARY KEY, worker_id TEXT NOT NULL,
                scheduled_start TEXT NOT NULL, scheduled_end TEXT NOT NULL,
                CHECK (scheduled_start < scheduled_end)
            );
            CREATE TABLE attendance (
                visit_id TEXT PRIMARY KEY REFERENCES schedule(visit_id),
                check_in TEXT, check_out TEXT, CHECK (check_in < check_out)
            );
        """)
        db.executemany("INSERT INTO schedule VALUES (?, ?, ?, ?)", records("schedule.csv"))
        db.executemany("INSERT INTO attendance VALUES (?, ?, ?)", records("attendance.csv"))
        cursor = db.execute((ROOT / "reconcile.sql").read_text(encoding="utf-8"))
        rows = cursor.fetchall()
        output = ROOT / "review.csv"
        with output.open("w", encoding="utf-8", newline="") as report:
            writer = csv.writer(report)
            writer.writerow([column[0] for column in cursor.description])
            writer.writerows(rows)
        print(f"Wrote {len(rows)} findings to {output.name}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
