#Student Name: Thea Rowan Kane
#Program Title: Spotify Listening History App (Final Project - PROG 1700)
#Description: loads my personal Spotify listening history (spotify_history.csv) into a 2-d list.
#             The user can search it by artist, song, date range, or see a summary of the listening data. 
#             For each search the program shows the results, how many were found,
#             the listening time, how many songs were skipped, a bar chart of the top 5
#             songs/artists and a chart of WHEN I listen (peak hour), and lets the user save
#             the results to a new csv file. Results are shown from the newest to the oldest.
#             The menu repeats until the user types 'done'.
#
# DATA: my own Spotify data (8,898 plays, Oct 2025 - Nov 2026). Spotify sends it as JSON,
#       so I converted it to CSV. Commas inside names were changed to " -" and accents were
#       removed, so every line has exactly 5 values and the file opens on any computer.

from spotify_functions import *     # my module: all the functions live there (Modules & Encapsulation)
                                    # same way as the class demo: from tax_calculator import *

# ---------------------------------------------------------------------------
# (0) CONSTANTS
# ---------------------------------------------------------------------------
DATA_FILE_NAME = "spotify_history.csv"
QUIT_WORD = "done"
OPTION_ARTIST = "1"
OPTION_SONG = "2"
OPTION_DATES = "3"
OPTION_SUMMARY = "4"
MENU_CHOICE = "m"
SAVE_CHOICE = "s"
FILE_EXTENSION = ".csv"
MAX_ROWS_TO_SHOW = 15       # 8,898 records would flood the screen: show the first 15 only
TOP_HOW_MANY = 5            # the chart shows the top 5
BAR_WIDTH = 30              # the longest bar of the chart has 30 stars
NAME_WIDTH = 32             # the names of the chart are padded to 32 characters
LINE = "------------------------------------------------------------"


def main(): #<-- Don't change this line!
    #Write your code below. It must be indented!
    #-----------------------------------------------------------------------------------------------

    # (1) LOAD THE DATA
    #     WHY an if/else around everything: if the file can't be read there is nothing to
    #     search, so instead of crashing later we show one clear message and stop.
    data = loadData(DATA_FILE_NAME)
    # newest first: every search keeps this order, so all the results come newest first too
    data = reverseList(data)

    if len(data) == 0:
        print(f"Sorry, {DATA_FILE_NAME} could not be read or has no records.")
    else:
        # (2) WELCOME
        date_range = getDateRange(data)            # [oldest date, newest date]
        first_date = date_range[0]
        last_date = date_range[1]
        print("\nWelcome to my Spotify Listening History App")
        print(f"{len(data)} songs played are loaded, from {first_date} to {last_date}.\n")
        
        # (3) MENU LOOP
        #     WHY a WHILE with a FLAG (not a for): we don't know how many searches the user
        #     will do. The flag "done" starts False and only becomes True when they type 'done'.
        done = False
        while done != True:
            print(LINE)
            print("Please choose one of the following options:")
            print(f"{OPTION_ARTIST} - Search by artist      (type the full name, upper or lower case)")
            print(f"{OPTION_SONG} - Search by song        (type any word of the title)")
            print(f"{OPTION_DATES} - Search by date range  (type two dates like 2026-02-11)")
            print(f"{OPTION_SUMMARY} - My listening summary  (everything I listened to)")
            print(f"Type '{QUIT_WORD}' to exit the program")
            option = input("\nYour option: ")

            # reset for every round of the menu
            results = []
            search_done = False         # flag: only show results after a VALID option
            top_column = ARTIST_COLUMN
            top_label = "artists"

            # (4) THE OPTIONS
            #     WHY if/elif/else: only ONE option can run each time, and the else catches
            #     anything that is not a valid option.
            if option.lower() == QUIT_WORD:
                done = True

            elif option == OPTION_ARTIST:
                # WHY a while: keep asking until the name is not empty (input validation)
                artist = ""
                while artist == "":
                    artist = input("Enter the artist name: ")
                    if artist == "":
                        print("The artist name can't be empty.")
                results = searchByArtist(data, artist)
                search_done = True
                # Stage 1 feedback: the top ARTIST of an artist search is always the artist
                # searched, so for this option the chart shows the top SONGS instead
                top_column = SONG_COLUMN
                top_label = "songs"

            elif option == OPTION_SONG:
                keyword = ""
                while keyword == "":
                    keyword = input("Enter a word from the song title: ")
                    if keyword == "":
                        print("The song keyword can't be empty.")
                results = searchBySong(data, keyword)
                search_done = True

            elif option == OPTION_DATES:
                # WHY a while + flag: we ask again until BOTH dates exist, are in order,
                # and are inside the dates of my data
                print(f"My data goes from {first_date} to {last_date}.")
                dates_are_valid = False
                while dates_are_valid != True:
                    start_date = input("Enter the start date (YYYY-MM-DD): ").strip()
                    end_date = input("Enter the end date (YYYY-MM-DD): ").strip()
                    start_is_valid = isValidDate(start_date)
                    end_is_valid = isValidDate(end_date)
                    if start_is_valid != True or end_is_valid != True:
                        print("Invalid dates. Use real dates like 2026-02-11.")
                    elif start_date > end_date:
                        print("The start date must come first.")
                    elif start_date < first_date or end_date > last_date:
                        print(f"The dates must be between {first_date} and {last_date}.")
                    else:
                        dates_are_valid = True
                results = searchByDateRange(data, start_date, end_date)
                search_done = True

            elif option == OPTION_SUMMARY:
                # CREATIVITY: no search, the "results" are all my data -> my whole year in music
                results = data
                search_done = True

            else:
                print(f"Invalid option. Please choose {OPTION_ARTIST} to {OPTION_SUMMARY}, or type '{QUIT_WORD}'.")

            # (5) RESULTS
            #     Stage 1 feedback: "Any results?" decision. With 0 results there are no
            #     statistics to calculate and nothing to save, so we go back to the menu.
            if search_done:
                if len(results) == 0:
                    print("\nNo records found.")
                else:
                    # (6) CALCULATIONS - call the functions and keep what they return
                    total_minutes = calculateTotalMinutes(results)
                    time_listened = convertToHours(total_minutes)      # [hours, minutes]
                    skips = countSkips(results)
                    counts_table = countValues(results, top_column)
                    top_rows = findTopValues(counts_table, TOP_HOW_MANY)
                    hour_counts = countByHour(results)
                    period_table = countByPeriod(hour_counts)
                    peak_hour = findPeakHour(hour_counts)

                    # (7) OUTPUT - the records
                    #     WHY for + range(len()): we need the NUMBER of each row to print it
                    #     and to stop after MAX_ROWS_TO_SHOW
                    # the times in the records are UTC, as Spotify saves them (the chart below uses local time)
                    print(f"\nSearch results (Found {len(results)} records, newest first, times in UTC)")
                    for index in range(len(results)):
                        if index < MAX_ROWS_TO_SHOW:
                            row = results[index]
                            date = row[DATE_COLUMN]
                            time = row[TIME_COLUMN]
                            artist_name = row[ARTIST_COLUMN]
                            song_name = row[SONG_COLUMN]
                            minutes = row[MINUTES_COLUMN]
                            print(f"{index + 1}. {date} {time} - {artist_name} - {song_name} ({minutes:.2f} min)")
                    if len(results) > MAX_ROWS_TO_SHOW:
                        print(f"... and {len(results) - MAX_ROWS_TO_SHOW} more (save them to see all)")

                    # (8) OUTPUT - summary statistics
                    print(f"\nListening time: {time_listened[0]} h {time_listened[1]} min ({total_minutes:.2f} minutes)")
                    print(f"Songs skipped (played less than 30 seconds): {skips} of {len(results)}")

                    # (9) OUTPUT - bar chart of the top 5 (CREATIVITY)
                    #     the first row of top_rows has the biggest count -> it gets the full bar
                    print(f"\nTop {top_label} (times played):")
                    max_count = top_rows[0][1]
                    for top_row in top_rows:
                        name = padText(top_row[0], NAME_WIDTH)
                        bar = buildBar(top_row[1], max_count, BAR_WIDTH)
                        print(f"{name} {bar} {top_row[1]}")

                    # (10) OUTPUT - when do I listen? (CREATIVITY - peak listening time)
                    #      percentage = plays in that part of the day / all the plays * 100
                    print("\nWhen do I listen? (Nova Scotia time)")
                    max_period = findTopValues(period_table, 1)[0][1]   # the biggest part gets the full bar
                    for period_row in period_table:
                        label = padText(period_row[0], NAME_WIDTH)
                        percentage = period_row[1] / len(results) * 100
                        if period_row[1] > 0:
                            bar = buildBar(period_row[1], max_period, BAR_WIDTH)
                        else:
                            bar = ""                                    # no plays, no bar
                        print(f"{label} {bar} {percentage:.0f}%")
                    print(f"Peak hour: {peak_hour}:00 - {peak_hour}:59 ({hour_counts[peak_hour]} plays)")

                    # (11) SAVE OR GO BACK - validation loop with a flag
                    choice_is_valid = False
                    while choice_is_valid != True:
                        choice = input(f"\nEnter '{MENU_CHOICE}' to go back to the menu or '{SAVE_CHOICE}' to save the results: ")
                        choice = choice.lower()
                        if choice == MENU_CHOICE or choice == SAVE_CHOICE:
                            choice_is_valid = True
                        else:
                            print("Invalid choice.")

                    if choice == SAVE_CHOICE:
                        # (12) FILE NAME - not empty, and never the original data file
                        #      (opening it with "w" would delete all my data)
                        name_is_valid = False
                        while name_is_valid != True:
                            file_name = input("Enter the file name to save the results to (without .csv): ")
                            file_name = file_name + FILE_EXTENSION        # the program adds .csv
                            if file_name == FILE_EXTENSION:
                                print("The file name can't be empty.")
                            elif file_name.lower() == DATA_FILE_NAME:
                                print("That's the original data file! Please choose another name.")
                            else:
                                name_is_valid = True

                        # saveResults returns True/False, so the if can use it directly
                        if saveResults(file_name, results):
                            print(f"Results saved to {file_name}")
                        else:
                            print("Sorry, the results could not be saved.")

        # (13) GOODBYE
        print("\nGoodbye!")

    #-----------------------------------------------------------------------------------------------
    #Your code ends on the line above

#Do not change any of the code below!
if __name__ == "__main__":
    main()
