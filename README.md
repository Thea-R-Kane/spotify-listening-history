# Spotify Listening History App

A Python console app that explores a year of my own Spotify listening data (8,898 plays, October 2025 – November 2026).

Final project for **PROG 1700 – Logic and Programming** at Nova Scotia Community College (Fall 2026).

## What it does

- **Search by artist** (full name, not case-sensitive)
- **Search by song** (any word from the title)
- **Search by date range** (validated: real dates, in order, and inside the range of the data)
- **Listening summary** of the whole year

For every search it shows:

- the matching plays, newest first
- total listening time
- how many songs were skipped (played for less than 30 seconds)
- a text bar chart of the top 5 artists or songs
- *When do I listen?*: plays by part of the day and the peak hour, converted from UTC to Nova Scotia time

Results can be saved to a new CSV file.

## The data

Spotify exports listening history as JSON. I converted it to a CSV with five columns:

```
date, time, artist, song, minutes_played
```

To keep every row at exactly five values, commas inside names were replaced with " -" and accents were removed. Times are in UTC, as Spotify saves them.

## How to run it

Requires Python 3. No extra libraries.

```
python final_project.py
```

Keep `final_project.py`, `spotify_functions.py` and `spotify_history.csv` in the same folder.

## How it's built

- `final_project.py`: the menu and all input and output
- `spotify_functions.py`: every calculation, search and file operation, as functions that take parameters and return results (no `input()`, `print()` or global variables)

Concepts used: 2-D lists, loops with flags, input validation, file reading and writing with error handling, and modules.

## Known limitation

Daylight saving time isn't handled, so summer hours in the "When do I listen?" chart show one hour early.
