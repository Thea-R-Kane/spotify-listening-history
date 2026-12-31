#Student Name: Thea Rowan Kane
#Program Title: Spotify Listening History App - FUNCTIONS MODULE
#Description: all the functions of the final project. final_project.py imports this file
#             (Modules & Encapsulation: the "how it works" lives here, main only uses it).
#             Rule for every function: it receives what it needs as parameters (in_...),
#             returns the result, and has no input(), no print() and no global variables.

import csv      # csv.reader splits each line of the file at the commas -> one list per line

# ---------------------------------------------------------------------------
# (0) CONSTANTS - column positions in each row of the data
#     A row looks like: ["2026-02-11", "19:50", "Djavan", "Seca", 4.11]
#     Constants instead of 0, 1, 2... so the code says WHAT it is using
# ---------------------------------------------------------------------------
DATE_COLUMN = 0
TIME_COLUMN = 1
ARTIST_COLUMN = 2
SONG_COLUMN = 3
MINUTES_COLUMN = 4

DATE_LENGTH = 10                    # "2026-02-11" has 10 characters
DATE_DASH_POSITIONS = [4, 7]        # the "-" go in positions 4 and 7
DIGITS = ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
CSV_HEADING = "date,time,artist,song,minutes_played\n"

DAYS_IN_MONTH = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]    # Jan..Dec (Feb: 29 for leap years)
FIRST_MONTH = 1
LAST_MONTH = 12
FIRST_DAY = 1
MINUTES_PER_HOUR = 60
SKIP_LIMIT_MINUTES = 0.5        # played less than 30 seconds = the song was skipped
BAR_CHARACTER = "*"

HOURS_IN_DAY = 24
UTC_OFFSET = -4     # Spotify saves the time in UTC. Nova Scotia is UTC-4 (UTC-3 in summer:
                    # daylight saving time is not handled, so summer hours are 1 hour early)
# Parts of the day for the "when do I listen?" chart: [label, first hour, last hour]
DAY_PERIODS = [["Late night (00:00-05:59)", 0, 5],
               ["Morning    (06:00-11:59)", 6, 11],
               ["Afternoon  (12:00-17:59)", 12, 17],
               ["Evening    (18:00-23:59)", 18, 23]]


# ===========================================================================
# READING THE DATA
# ===========================================================================

def loadData(in_file_name):
    # Reads the csv file into a 2-D LIST: one row per song played.
    # WHY a 2-d list: every play has 5 values that belong together (date, time, artist,
    # song, minutes), so each play is one row and all the rows make the table.
    # WHY try/except: the file is outside our control (it could be missing or damaged),
    # so instead of crashing we return an empty list and main shows a message.
    data_table = []
    is_heading = True                       # flag: the first line is the heading row
    try:
        with open(in_file_name, "r") as my_csv_reader:
            csv_data = csv.reader(my_csv_reader)
            for row in csv_data:
                if is_heading:
                    is_heading = False      # skip the heading, only once
                elif len(row) > 0:          # skip empty lines
                    # minutes come as text ("4.11") -> float so we can add them later
                    row[MINUTES_COLUMN] = float(row[MINUTES_COLUMN])
                    data_table.append(row)
    except FileNotFoundError:
        data_table = []                     # the file does not exist
    except ValueError:
        data_table = []                     # a minutes value was not a number
    except IndexError:
        data_table = []                     # a line had fewer than 5 values
    return data_table


def reverseList(in_list):
    # Spotify saves the plays from oldest to newest, but nobody wants to see the oldest first.
    # This builds a NEW list going backwards: range(last position, -1, -1) counts down
    # to 0, the same way as the rocket counter from class: range(60, -1, -1).
    reversed_list = []
    for index in range(len(in_list) - 1, -1, -1):
        reversed_list.append(in_list[index])
    return reversed_list


# ===========================================================================
# THE THREE SEARCHES
# All three go through EVERY row with a for loop (we need to check all of them)
# and append the rows that match to a new list. The original data never changes.
# ===========================================================================

def searchByArtist(in_data, in_artist):
    # EXACT match, NOT case-sensitive: "djavan" finds "Djavan", but "dja" finds nothing.
    # WHY exact: an artist name is a full name, a partial match would mix different artists
    # (searching "Queen" should not bring "Queens of the Stone Age").
    results = []
    for row in in_data:
        if row[ARTIST_COLUMN].lower() == in_artist.lower():
            results.append(row)
    return results


def searchBySong(in_data, in_keyword):
    # PARTIAL match, NOT case-sensitive: "love" finds "Que Foi My Love?".
    # WHY partial: people often remember only one word of a song title.
    results = []
    for row in in_data:
        if in_keyword.lower() in row[SONG_COLUMN].lower():
            results.append(row)
    return results


def searchByDateRange(in_data, in_start_date, in_end_date):
    # BOTH dates are included. The dates are compared as TEXT:
    # it works because the format is YYYY-MM-DD (year first), so "2026-01-31" < "2026-02-01"
    # in alphabetical order too.
    results = []
    for row in in_data:
        if row[DATE_COLUMN] >= in_start_date and row[DATE_COLUMN] <= in_end_date:
            results.append(row)
    return results


# ===========================================================================
# VALIDATION
# ===========================================================================

def isValidDate(in_text):
    # True only if the text is a REAL date in the format YYYY-MM-DD.
    # Step 1 - the format: 10 characters, "-" in positions 4 and 7, digits everywhere else.
    #   A for loop goes through the text one character at a time (like "for letter in sentence"),
    #   and position counts where we are, starting at 0 like a list.
    #   While we loop, we also collect the month and day digits into their own text.
    # Step 2 - the date has to exist: month 1 to 12, and the day can't be more than the days
    #   of that month ("2026-02-31" has the right format but February has no 31st).
    is_valid = False
    if len(in_text) == DATE_LENGTH:
        is_valid = True                     # assume it's OK, any wrong character flips it
        month_text = ""
        day_text = ""
        position = 0
        for character in in_text:
            if position in DATE_DASH_POSITIONS:
                if character != "-":
                    is_valid = False
            elif character not in DIGITS:
                is_valid = False
            elif position > DATE_DASH_POSITIONS[1]:
                day_text = day_text + character         # positions 8 and 9
            elif position > DATE_DASH_POSITIONS[0]:
                month_text = month_text + character     # positions 5 and 6
            position = position + 1

        # step 2 only makes sense if the format was right (int() needs digits)
        if is_valid:
            month = int(month_text)
            day = int(day_text)
            if month < FIRST_MONTH or month > LAST_MONTH:
                is_valid = False
            elif day < FIRST_DAY or day > DAYS_IN_MONTH[month - 1]:     # month 1 = position 0
                is_valid = False
    return is_valid


# ===========================================================================
# CALCULATIONS (only called when there is at least 1 result)
# ===========================================================================

def calculateTotalMinutes(in_results):
    # ACCUMULATOR: starts at 0 and adds the minutes of every row.
    total = 0
    for row in in_results:
        total = total + row[MINUTES_COLUMN]
    return total


def convertToHours(in_total_minutes):
    # 357 minutes is hard to picture, "5 h 57 min" is not.
    # Same idea as the weight converter from Assignment 1: int() keeps the whole hours,
    # and what's left is the minutes. Returns a 1-d list: [hours, minutes]
    hours = int(in_total_minutes / MINUTES_PER_HOUR)
    minutes = int(in_total_minutes - hours * MINUTES_PER_HOUR)
    return [hours, minutes]


def countSkips(in_results):
    # CREATIVITY: Spotify saves a play even when the song is skipped after 2 seconds.
    # Counting the plays under 30 seconds shows how many songs I skipped (COUNTER pattern).
    skips = 0
    for row in in_results:
        if row[MINUTES_COLUMN] < SKIP_LIMIT_MINUTES:
            skips = skips + 1
    return skips


def countValues(in_results, in_column):
    # Counts how many times each value appears in ONE column (artist or song).
    # WHY a column parameter: the counting is the same for artists and songs,
    # so writing it once avoids duplicated code.
    # Returns a 2-D LIST: [[name, count], [name, count], ...]
    # While counting we use PARALLEL LISTS: names[i] appears counts[i] times.
    names = []
    counts = []
    for row in in_results:
        value = row[in_column]
        if value in names:
            position = names.index(value)
            counts[position] = counts[position] + 1
        else:
            names.append(value)
            counts.append(1)

    counts_table = []
    for index in range(len(names)):
        counts_table.append([names[index], counts[index]])
    return counts_table


def findTopValues(in_counts_table, in_how_many):
    # Returns the in_how_many rows with the biggest counts, from biggest to smallest.
    # How: find the biggest row, add it to the top list, delete it from a COPY of the
    # table, and repeat. We work on a copy so the original table doesn't change.
    # (If there's a tie, the one that appeared first wins.)
    remaining = []
    for row in in_counts_table:
        remaining.append(row)

    top_rows = []
    while len(top_rows) < in_how_many and len(remaining) > 0:
        biggest = 0
        for index in range(len(remaining)):
            if remaining[index][1] > remaining[biggest][1]:
                biggest = index
        top_rows.append(remaining[biggest])
        del remaining[biggest]
    return top_rows


def buildBar(in_count, in_max_count, in_bar_width):
    # CREATIVITY - a text bar chart in the console, no libraries needed.
    # The biggest count gets the full width; the others get a proportional part.
    # The bar is built one character at a time with an accumulator for text.
    length = int(in_count / in_max_count * in_bar_width)
    if length < 1:
        length = 1                          # every value gets at least one star
    bar = ""
    for counter in range(length):
        bar = bar + BAR_CHARACTER
    return bar


def padText(in_text, in_width):
    # Adds spaces at the end until the text has in_width characters,
    # so the bars of the chart start in the same column.
    padded = in_text
    while len(padded) < in_width:
        padded = padded + " "
    return padded


# ===========================================================================
# CREATIVITY - "WHEN DO I LISTEN?" (peak listening time)
# ===========================================================================

def getHour(in_time, in_offset):
    # Takes the hour out of a time like "19:50" -> 19, then moves it to my time zone.
    # A for loop reads the characters until the ":" (like "for letter in sentence"),
    # and int() turns the digits into a number.
    hour_text = ""
    found_colon = False                 # flag: after the ":" come the minutes, we stop adding
    for character in in_time:
        if character == ":":
            found_colon = True
        elif found_colon == False:
            hour_text = hour_text + character
    hour = int(hour_text) + in_offset
    # 2 UTC - 4 = -2 -> that's 22:00 of the day before, so we add 24
    if hour < 0:
        hour = hour + HOURS_IN_DAY
    elif hour >= HOURS_IN_DAY:
        hour = hour - HOURS_IN_DAY
    return hour


def countByHour(in_results):
    # Returns a list of 24 counters: position 0 = plays at 00:xx, position 20 = plays at 20:xx.
    # The POSITION of the list is the hour, so we don't need a second list for the hours.
    hour_counts = []
    for hour in range(HOURS_IN_DAY):
        hour_counts.append(0)
    for row in in_results:
        hour = getHour(row[TIME_COLUMN], UTC_OFFSET)
        hour_counts[hour] = hour_counts[hour] + 1
    return hour_counts


def countByPeriod(in_hour_counts):
    # Adds the 24 hours into the 4 parts of the day (DAY_PERIODS).
    # Returns a 2-D LIST: [[label, count], ...] - the same shape as countValues,
    # so the same bar chart code can show it.
    period_table = []
    for period in DAY_PERIODS:
        total = 0                       # accumulator for this part of the day
        for hour in range(period[1], period[2] + 1):
            total = total + in_hour_counts[hour]
        period_table.append([period[0], total])
    return period_table


def findPeakHour(in_hour_counts):
    # The position with the biggest counter = the hour I listen the most.
    peak = 0
    for hour in range(len(in_hour_counts)):
        if in_hour_counts[hour] > in_hour_counts[peak]:
            peak = hour
    return peak


# ===========================================================================
# SAVING THE RESULTS
# ===========================================================================

def saveResults(in_file_name, in_results):
    # Writes the results to a NEW csv file ("w" creates it, or overwrites it if it exists).
    # WHY try/except: the three file errors from class can happen when writing.
    saved = False
    try:
        file_handle = open(in_file_name, "w")
        file_handle.write(CSV_HEADING)
        for row in in_results:
            file_handle.write(f"{row[DATE_COLUMN]},{row[TIME_COLUMN]},{row[ARTIST_COLUMN]},{row[SONG_COLUMN]},{row[MINUTES_COLUMN]}\n")
        file_handle.close()
        saved = True
    except FileNotFoundError:
        saved = False      # the folder does not exist
    except PermissionError:
        saved = False      # not allowed to write there
    except OSError:
        saved = False      # invalid file name (e.g. it has a ? in Windows)
    return saved


def getDateRange(in_data):
    # Returns a 1-d list: [oldest date, newest date].
    # Goes through every row and keeps the smallest and the biggest date.
    # Comparing dates as TEXT works because the format is YYYY-MM-DD (same as searchByDateRange).
    oldest = in_data[0][DATE_COLUMN]
    newest = in_data[0][DATE_COLUMN]
    for row in in_data:
        if row[DATE_COLUMN] < oldest:
            oldest = row[DATE_COLUMN]
        if row[DATE_COLUMN] > newest:
            newest = row[DATE_COLUMN]
    return [oldest, newest]
