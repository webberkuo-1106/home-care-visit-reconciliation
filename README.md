# Home-care visit reconciliation

A Python and SQLite portfolio demo comparing scheduled home-care visits with recorded attendance. All records are synthetic. Each output row identifies a missing punch or one overlapping pair for a supervisor to review.

## Run the example

From this folder, run `python3 run.py` (Windows: `py run.py`). Python 3.8+ is sufficient. SQLite is included in Python. Open the resulting `review.csv` or view the [sample report](examples/review.csv).

## What the example finds

| Visit | Finding | Why it appears |
|---|---|---|
| V01 and V02 | Overlap | W1 checked out of V01 at 10:10 and into V02 at 10:00. |
| V03 | Missing check-out | There is a check-in without an end time. |
| V04 | Both punches missing | The shift exists on the schedule but has no attendance row. |
| V05 | Missing check-in | There is a check-out without a start time. |

## How it works

Python loads two CSV files into a fresh SQLite database on each run. The SQL query starts with the schedule and left joins attendance by visit ID to preserve shifts with no punches. A self-join checks actual intervals for the same worker. A strict time comparison allows back-to-back visits, and ordering the IDs reports each overlapping pair once. Missing intervals are reported separately.

The demo assumes one worker and at most one attendance interval per scheduled visit, with timestamps in one local time zone formatted as YYYY-MM-DD HH:MM. Duplicate or unknown visit IDs and invalid interval ordering fail validation. A flag calls for review and does not establish that a visit was missed.

## Try a boundary case

Change V01's check-out in data/attendance.csv from 10:10 to 10:00, preserving the date. Run the script again. The visits now meet at the boundary, and the report should contain three findings. Restore 10:10 to reproduce the sample.
