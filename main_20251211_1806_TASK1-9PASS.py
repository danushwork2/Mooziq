# This is where the entry point of your solution should be
# from colorama import Fore, Back, Style
import json
import os
#import sys
import csv
import re
from datetime import datetime
from artists import ArtistsManager
DATASET_DIR = os.path.join(os.path.dirname(__file__), "dataset")
ARTISTS_DIR = os.path.join(DATASET_DIR, "artists")
ALBUMS_DIR = os.path.join(DATASET_DIR, "albums")
TOP_TRACKS_DIR = os.path.join(DATASET_DIR, "top_tracks")
MOOSIFIED_DIR = os.path.join(os.path.dirname(__file__), "moosified")

THRESHOLD_UNKNOWN = 30
THRESHOLD_POPULAR = 50
THRESHOLD_QUITE_POPULAR = 70

CSV_HEADER = [
    "artist_id",
    "artist_name",
    "number_of_albums",
    "top_track_1",
    "top_track2",
    "genres",
]


#utility functions

def _popularity_message(score: int) -> str:
    if score <= THRESHOLD_UNKNOWN:
        return "No one knows this song."
    if score <= THRESHOLD_POPULAR:
        return "Popular song."
    if score <= THRESHOLD_QUITE_POPULAR:
        return "It is quite popular now!"
    return "It is made for the charts!"

def _format_release_date(date_str: str, precision: str) -> str:
    if precision == "year":
        return date_str
    if precision == "month":
        try:
            dt = datetime.strptime(date_str, "%Y-%m")
            return dt.strftime("%B %Y")
        except ValueError:
            return date_str
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        day_ordinal = _ordinal_suffix(dt.day)
        return f"{dt.strftime('%B')} {day_ordinal} {dt.year}"
    except ValueError:
        return date_str
    
def _ordinal_suffix(n: int) -> str:
    if 11 <= (n % 100) <= 13:
        return f"{n}th"
    last = n % 10
    return f"{n}{'st' if last == 1 else 'nd' if last == 2 else 'rd' if last == 3 else 'th'}"
    
def navigate_to_artists_folder(): 
    root = os.path.dirname(os.path.abspath(__file__))

    # Build the correct path to dataset/artists
    folder_path = os.path.join(root, "dataset", "artists")

    if os.path.isdir(folder_path):
       # print("\n Artists-Folder found:", folder_path)
        return folder_path
    else:
        print("\n \033[91mError: Artists-Folder not found\033[0m")

def navigate_to_albums_folder():
                    root = os.path.dirname(os.path.abspath(__file__))

                    # Build the correct path to dataset/albums
                    folder_path = os.path.join(root, "dataset", "albums")

                    if os.path.isdir(folder_path):
                       # print("\n Albums-Folder found:", folder_path)
                        return folder_path
                    else:
                        print("\n \033[91mError: Albums-Folder not found\033[0m")



#main task functions
def main_menu():
    print("\n\nWelcome to Mooziq!\n" \
            "Choose one of the options bellow:\n" )
               
    running = True
    while running:
        
        menu_text = (
            
            "\n\n1. Get All Artists\n" \
            "2. Get All Albums By An Artist\n" \
            "3. Get Top Tracks By An Artist\n" \
            "4. Export Artist Data\n" \
            "5. Get Released Albums By Year\n" \
            "6. Analyze Song Lyrics\n" \
            "7. Calculate Longest Unique Word Sequence In A Song\n" \
            "8. Weather Forecast For Upcoming Concerts\n" \
            "9. Search Song By Lyrics\n" \
            "10. Exit\n\n"
        )
        print(menu_text)
        try:
            option = int(input("Type your option: "))
        except ValueError:
            print("\033[91mError - Invalid option. Please input a number between 1 and 10.\033[0m\n\n")
            continue
        if option == 1:
            ArtistsManager.show_artist_ids = True #flag to show artist ids in the output
            get_all_artists()
            ArtistsManager.show_artist_ids = False #reset flag to hide artist ids in the output
        elif option == 2:
            get_all_albums_by_artist()
        elif option == 3:
            get_top_tracks_by_artist()
        elif option == 4:
            export_artist_data()
        elif option == 5:
            get_released_albums_by_year()
        elif option == 6:
            analyze_song_lyrics()
        elif option == 7:
            calculate_longest_unique_word_sequence_in_a_song()
        elif option == 8:
            weather_forecast_for_upcoming_concerts()
        elif option == 9:
            search_song_by_lyrics()
        elif option == 10:
            print("Thank you for using Mooziq! Have a nice day :)")
            running = False
        else:
            print("\033[91m Error - Invalid option. Please input a number between 1 and 10. \033[0m\n\n")
           # print(Style.RESET_ALL)
# ============================================
# Task 1: Get All Artists
#this function lists all artists in the dataset
# ============================================


def get_all_artists():
    """Get all artists from the database using ArtistsManager."""
    manager = ArtistsManager(ARTISTS_DIR)
    manager.get_all_artists()

# ============================================
# Task 2: Get All Albums By An Artist
#this function lists all albums for a specified artist
# ============================================
def get_all_albums_by_artist(): 
    
    # get all artists and print them, same as get_all_artists function
    get_all_artists()

    #get artist name input from user
    artist_name_input = input("\n\nPlease input the name of one of the following artists: ")

    #get the associated artist id for the artist name input
    artist_id = None                
    folder_path = navigate_to_artists_folder()

    json_files = [f for f in sorted(os.listdir(folder_path)) if f.endswith('.json')]
    artists = []
    for json_file in json_files:
        file_path = os.path.join(folder_path, json_file)
        try:
         with open(file_path, 'r', encoding='utf-8') as f:
          data = json.load(f)
          artist_name = data.get('name')
        #if artist name matches input, get the artist id
          if artist_name.lower() == artist_name_input.lower():
             artist_id = data.get('id')
             #print(f"Artist ID found: {artist_id}")
             #print(f"Artist Name found: {artist_name}")
             break
            
        except Exception as e:
          print(f"\n\033[91mError reading {json_file}: {e}\033[0m")
    #if artist name  is not found, print error message
    if artist_id is None:
        print(f"\033[91mError - Artist name- {artist_name_input} not found.\033[0m")
        return
                                       
# Search for the artist id in the dataset/albums folder and get the album names, release date and precision
    album_folder_path = navigate_to_albums_folder()

    if not album_folder_path:
        return

    artist_albums = []

    #  for album_file in album_files:
    file_path = os.path.join(album_folder_path, f"{artist_id}.json")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            for item in data["items"]:
                # Each album contains a list of artist objects
                # for artist in item["artists"]:  
                #  if artist.get('id') == artist_id: #artist id need not be checked as each file is named after artist id
                artist_albums.append({
                    "name": item.get('name'),
                    "release_date": item.get('release_date'),
                    "precision": item.get('release_date_precision')
                })
    except Exception as e:
        print(f"\033[91mError reading {file_path}: {e}\033[0m")
#keep unsorted albums list for debugging
#    print(artist_albums)
#       
# sort the artist albums by release date descending
#    artist_albums.sort(key=lambda x: (x["release_date"], x["name"].lower()), reverse=True)
    if artist_albums:
        print(f"\n\nListing all available albums from {artist_name}...")
        for album in artist_albums:
         #print(f"  - {album['name']:40} | Released: {album['release_date']:15} | Precision: {album['precision']:10}")
         pretty_date = _format_release_date(album["release_date"], album["precision"])
         print(f'- "{album["name"]}" was released in {pretty_date}.')
    else:
        print(f"\033[91mNo albums found for artist '{artist_name}'.\033[0m")

# ============================================
#  Task 3: Get Top Tracks By An Artist
#this function lists top tracks for a specified artist
# ============================================  
def get_top_tracks_by_artist():
    #get all artists and print them, same as get_all_artists function

    get_all_artists()
    
    #get user input for artist name

    artist_name_input = input("\n\nPlease input the name of one of the following artists: ")

    #get artist id from each artists json files

    artist_id = None                
    folder_path = navigate_to_artists_folder()
    json_files = [f for f in sorted(os.listdir(folder_path)) if f.endswith('.json')]
    artists = []
    for json_file in json_files:
        file_path = os.path.join(folder_path, json_file)
        try:
         with open(file_path, 'r', encoding='utf-8') as f:
          data = json.load(f)
          artist_name = data.get('name')
        #if artist name matches input, get the artist id
          if artist_name.lower() == artist_name_input.lower():
             artist_id = data.get('id')
             #print(f"Artist ID found: {artist_id}")
             #print(f"Artist Name found: {artist_name}")
             break
            
        except Exception as e:
          print(f"\n\033[91mError reading {json_file}: {e}\033[0m")

    #collect the  top tracks name, popularity, message for the artist id from the top tracks files
   
    if artist_id is None:
        print(f"\033[91mError - Artist name- {artist_name_input} not found.\033[0m")
        return
  
    tracks_file = os.path.join(TOP_TRACKS_DIR, f"{artist_id}.json")
    if  tracks_file is None:
        print(f"\033[91mError - No top tracks found for artist id- {artist_id}.\033[0m")
        return
    try:
        with open(tracks_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            top_tracks = []
            for item in data["tracks"]:
                track_name = item.get('name')
                track_popularity = item.get('popularity')
                top_tracks.append({
                    "name": track_name,
                    "popularity": track_popularity
                })  
    except Exception as e:
        print(f"\n\033[91mError reading {tracks_file}: {e}\033[0m")
        return
    
     #print the output  

    if top_tracks:
        print(f"\n\nListing top tracks for {artist_name}...")
        #sort the tracks by popularity descending
        #top_tracks.sort(key=lambda x: x["popularity"], reverse=True)
        for track in top_tracks:
            msg = _popularity_message(track["popularity"])
            print(f'- "{track["name"]}" has a popularity score of {track["popularity"]}. {msg}')


# ============================================
# Task 4: Export Artist Data
# this function exports artist data to a CSV file
# ============================================

def export_artist_data():

    get_all_artists()
    # Prompt for artist name
    artist_query = input("\nPlease input the name of one of the following artists: ").strip()
    if not artist_query:
        print("No artist provided. Aborting.")
        return

    # Find artist JSON and extract id + genres
    artist_id = None
    artist_name = None
    genres_list = []
    if not os.path.isdir(ARTISTS_DIR):
        print("\033[91mError: artists folder not found\033[0m")
        return

    for filename in sorted(os.listdir(ARTISTS_DIR)):
        if not filename.lower().endswith('.json'):
            continue
        path = os.path.join(ARTISTS_DIR, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            continue
        name = data.get('name')
        if isinstance(name, str) and name.lower() == artist_query.lower():
            artist_id = data.get('id')
            artist_name = name
            genres_list = data.get('genres') or []
            if not isinstance(genres_list, list):
                genres_list = []
            break

    if artist_id is None:
        print(f"\033[91mError - Artist name '{artist_query}' not found.\033[0m")
        return

    # Count albums from albums/{artist_id}.json (items array)
    num_albums = 0
    albums_file = os.path.join(ALBUMS_DIR, f"{artist_id}.json")
    if os.path.isfile(albums_file):
        try:
            with open(albums_file, 'r', encoding='utf-8') as f:
                payload = json.load(f)
            num_albums = len(payload.get('items', []))
        except Exception:
            num_albums = 0


    # Read first two top tracks from top_tracks/{artist_id}.json
    t1 = ""
    t2 = ""
    top_file = os.path.join(TOP_TRACKS_DIR, f"{artist_id}.json")
    if os.path.isfile(top_file):
        try:
            with open(top_file, 'r', encoding='utf-8') as f:
                payload = json.load(f)
            items = payload.get('tracks', payload.get('items', []))
            if len(items) >= 1:
                t1 = items[0].get('name', '') or ''
            if len(items) >= 2:
                t2 = items[1].get('name', '') or ''
        except Exception:
            t1 = t2 = ""

    # Prepare genres string (comma separated). CSV writer will quote as needed.
    genres_str = ", ".join([g for g in genres_list if isinstance(g, str)]) if genres_list else ""

    # CSV path in dataset
    csv_path = os.path.join(DATASET_DIR, 'artist-data.csv')

    # Read existing rows (if any)
    rows = []
    if os.path.isfile(csv_path):
        try:
            with open(csv_path, 'r', encoding='utf-8', newline='') as f:
                reader = csv.reader(f)
                for r in reader:
                    rows.append(r)
        except Exception:
            rows = []

    # Ensure header
    header = [
        "artist_id",
        "artist_name",
        "number_of_albums",
        "top_track_1",
        "top_track_2",
        "genres",
    ]
    if not rows or rows[0] != header:
        rows = [header]

    # Update existing row if artist_id present, else append
    updated = False
    for i in range(1, len(rows)):
        if len(rows[i]) >= 1 and rows[i][0] == artist_id:
            rows[i] = [artist_id, artist_name, str(num_albums), t1, t2, genres_str]
            updated = True
            break
    if not updated:
        rows.append([artist_id, artist_name, str(num_albums), t1, t2, genres_str])

    # Write back CSV
    try:
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            for r in rows:
                writer.writerow(r)
    except Exception as e:
        print(f"\033[91mError writing CSV: {e}\033[0m")
        return
    
    if updated:
        print(f'Exporting "{artist_name}" data to CSV file...')
        print("Data successfully updated.")
    else:
        print(f'Exporting "{artist_name}" data to CSV file...')
        print("Data successfully appended.")



# ==================
# Task 5: Get Released Albums By Year
#this function lists all albums released in a user-specified year
# ==================

def get_released_albums_by_year():
   
    # Prompt user for year input
    year_input = input("\n\nPlease enter a year: ").strip()
    
    # Validate year input - check if it's a valid integer
    try:
        year = str(int(year_input))  # Convert to int then back to str for normalization
    except ValueError:
        print(f"\033[91mError - Invalid year '{year_input}'. Please enter a valid year.\033[0m")
        return
    
    
    # Check if albums directory exists
    if not os.path.isdir(ALBUMS_DIR):
        print("\033[91mError: Albums folder not found\033[0m")
        return
    
    # Build a mapping of artist IDs to artist names for quick lookup
    # This avoids having to search through artist files for each album
    artist_id_to_name = {}
    if os.path.isdir(ARTISTS_DIR):
        for filename in os.listdir(ARTISTS_DIR):
            if not filename.lower().endswith('.json'):
                continue
            path = os.path.join(ARTISTS_DIR, filename)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                artist_id = data.get('id')
                artist_name = data.get('name')
                if isinstance(artist_id, str) and isinstance(artist_name, str):
                    artist_id_to_name[artist_id] = artist_name
            except Exception:
                continue
    
    # List to collect all albums released in the target year
    albums_found = []
    
    # Iterate through all album JSON files in the albums folder
    # Each file is named after an artist ID and contains paginated album data
    for filename in os.listdir(ALBUMS_DIR):
        if not filename.lower().endswith('.json'):
            continue
        
        # Extract artist ID from filename (remove .json extension)
        artist_id = filename[:-5]
        # Get the artist name from our mapping, or use artist ID as fallback
        artist_name = artist_id_to_name.get(artist_id, artist_id) #explain to sen
        
        album_path = os.path.join(ALBUMS_DIR, filename)
        try:
            with open(album_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            # Skip files that can't be parsed
            continue
        
        # Extract the items array (contains individual albums)
        items = data.get('items', [])
        
        # Iterate through each album in this file
        for item in items:
            # Get the release_date field
            release_date = item.get('release_date', '')
            
            # Check if the release date starts with the target year
            # This handles formats like "2022", "2022-01", "2022-01-15"
            if isinstance(release_date, str) and release_date.startswith(year):
                album_name = item.get('name', '')
                
                # Only add if we have both album name and valid date
                if album_name:
                    # Store as tuple: (album_name, artist_name)
                    # Python's sort() will sort tuples by first element, then second element
                    albums_found.append((album_name, artist_name))
    
    # Sort albums alphabetically by name (and secondarily by artist name)
    # This produces ascending order with lowercase at the end as per requirement
    albums_found.sort(key=lambda x: (x[0], x[1]))
    
    # Print results
    if albums_found:
        # Print header
        print(f"Albums released in the year {year}:")
        
        # Print each album with artist
        for album_name, artist_name in albums_found:
            print(f'- "{album_name}" by {artist_name}.')
    else:
        # No albums found for this year
        print(f"No albums were released in the year {year}.")

# ============================================
# Task 6: Analyze Song Lyrics
# this function moosifies a song's lyrics
# ============================================

def analyze_song_lyrics():
   
    # Helper: return path to songs directory
    def _songs_dir():
        return os.path.join(DATASET_DIR, "songs")

    # Helper: safely load a song JSON file and return a dict or None
    def _load_song(path):
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                return json.load(fh)
        except Exception:
            return None

    # Helper: check if lyrics are moosifiable per spec
    def _is_moosifiable(lyrics_text: str) -> bool:
        # mo (case-insensitive) OR any question/exclamation marks
        if lyrics_text is None:
            return False
        return bool(re.search(r'mo', lyrics_text, re.IGNORECASE) or re.search(r'[!?]', lyrics_text))

    # Helper: perform the moosification using only re.sub for transformations
    def _moosify(lyrics_text: str) -> str:
        lyrics = re.sub(r'MO', 'MOO', lyrics_text)
        # Replace `Mo` -> `Moo`
        lyrics = re.sub(r'Mo', 'Moo', lyrics)
        # Replace `mo` -> `moo`
        lyrics = re.sub(r'mo', 'moo', lyrics)

        # Replace any word followed by ? or ! with "moo" + same punctuation
        lyrics = re.sub(r"(\b\w+)([!?])", r"moo\2", lyrics)

        return lyrics

    # Helper: sanitize file name using regex (replace forbidden chars)
    def _sanitize_filename(name: str) -> str:
        if not isinstance(name, str) or not name:
            return 'untitled'
        # Replace any characters not allowed in filenames with underscore
        return re.sub(r'[\\/:*?"<>|]', '_', name)

    # Helper: write moosified file under dataset/moosified
    def _write_moosified_file(title: str, original: str, output: str) -> str:
      #  moos_dir = os.path.join(DATASET_DIR, 'moosified')
        moos_dir = MOOSIFIED_DIR

        os.makedirs(moos_dir, exist_ok=True)
        safe_title = _sanitize_filename(title)
        file_name = f"{safe_title} Moosified.txt"
        file_path = os.path.join(moos_dir, file_name)
        try:
            with open(file_path, 'w', encoding='utf-8') as fh:
     #            fh.write('# INPUT\n')
     #           fh.write(original + '\n')
          #      fh.write('Moosified Lyrics\n')
                fh.write(output + '\n')
            return file_path
        except Exception:
            return ''

    #  Main flow of analyze_song_lyrics 
    songs_folder = _songs_dir()
    if not os.path.isdir(songs_folder):
        print("\n\033[91mError: Songs folder not found\033[0m")
        return

    # Collect song files and metadata
    song_files = [f for f in sorted(os.listdir(songs_folder)) if f.lower().endswith('.json')]
    if not song_files:
        print("\n\033[91mNo song files found in dataset/songs\033[0m")
        return

    songs = []  # list of tuples: (filename, title, artist, lyrics)
    for fname in song_files:
        path = os.path.join(songs_folder, fname)
        data = _load_song(path)
        if not data:
            continue
        title = data.get('title') or data.get('name') or fname
        artist = data.get('artist') or data.get('album_artist') or 'Unknown'
        lyrics = data.get('lyrics') or ''
        songs.append((fname, title, artist, lyrics))

    # Display numbered list
    print('\nAvailable songs:')
    idx = 1
    for _f, title, artist, _l in songs:
        print(f' {idx}. {title} by {artist}')
        idx += 1

    # Ask user for selection
    try:
        sel_raw = input('\nPlease select one of the following songs (number): ').strip()
        sel = int(sel_raw)
    except Exception:
        print('\n\033[91mInvalid selection. Please type a number from the list.\033[0m')
        return

    if sel < 1 or sel > len(songs):
        print('\n\033[91mSelection out of range. Aborting.\033[0m')
        return

    # Get the chosen song
    _fname, title, artist, lyrics = songs[sel - 1]

    # Decide if moosifiable per spec
    if not _is_moosifiable(lyrics):
        print(f"\n{title} by {artist} is not moose-compatible!")
        return

    # Perform moosification
    moosified = _moosify(lyrics)

    # Save to dataset/moosified/<title> moosified.txt
    written_path = _write_moosified_file(title, lyrics, moosified)
    if written_path:
        print(f"\n{title} by {artist} has been moos-ified!\nFile saved at ./moosified/{title} Moosified.txt")
        print(r""" ___            ___
/   \          /   \
\_   \        /  __/
 _\   \      /  /__
 \___  \____/   __/
     \_       _/
       | @ @  \__
       |
     _/     /\
    /o)  (o/\ \__
    \_____/ /
      \____/
""")
    else:
        print("\n\033[91mFailed to write moosified file.\033[0m")

# ============================================
# Task 7: Calculate Longest Unique Word Sequence In A Song
# this function calculates the longest sequence of unique consecutive words in a song's lyrics
# ============================================

def calculate_longest_unique_word_sequence_in_a_song():
    # Helper: safely load a song JSON file
    def _load_song(path):
        try:
            with open(path, 'r', encoding='utf-8') as fh:
                return json.load(fh)
        except Exception:
            return None
    
    # Helper: preprocess lyrics according to spec
    def _preprocess_lyrics(lyrics_text: str) -> str:
        if lyrics_text is None:
            return ""
        
        # Step 1: Lowercase
        processed = lyrics_text.lower()
        
        # This regex keeps alphanumeric characters and spaces, removes everything else
        processed = re.sub(r"[^\w\s]", "", processed)
        
        # Step 3: Replace newlines with spaces
        processed = processed.replace('\n', ' ')
        
        # Step 4: Remove extra spaces (collapse multiple spaces to single space)
        processed = re.sub(r'\s+', ' ', processed)
        
        # Step 5: Strip leading/trailing spaces
        processed = processed.strip()
        
        return processed
    
    # Helper: find the longest sequence of unique consecutive words
    def _find_longest_unique_sequence(lyrics_text: str) -> int:
        if not lyrics_text:
            return 0
        
        # Split into words
        words = lyrics_text.split()
        
        if not words:
            return 0
        
        max_length = 0
        left = 0  # Left pointer of the sliding window
        word_position = {}  # Dictionary to store last seen position of each word
        
        # Sliding window approach: expand right, shrink left when duplicate found
        right = 0
        for word in words:
            # If word was seen before and is within current window, move left pointer
            if word in word_position and word_position[word] >= left:
                # Move left pointer past the previous occurrence of this word
                left = word_position[word] + 1
            
            # Record the current position of this word
            word_position[word] = right
            
            # Calculate current window length and update max
            current_length = right - left + 1
            max_length = max(max_length, current_length)
            
            right += 1
        
        return max_length
    
    # --- Main flow ---
    # Get songs directory
    songs_folder = os.path.join(DATASET_DIR, "songs")
    if not os.path.isdir(songs_folder):
        print("\n\033[91mError: Songs folder not found\033[0m")
        return
    
    # Collect all song files
    song_files = [f for f in sorted(os.listdir(songs_folder)) if f.lower().endswith('.json')]
    if not song_files:
        print("\n\033[91mNo song files found in dataset/songs\033[0m")
        return
    
    # Load song metadata
    songs = []  
    for fname in song_files:
        path = os.path.join(songs_folder, fname)
        data = _load_song(path)
        if not data:
            continue
        title = data.get('title') or data.get('name') or fname
        artist = data.get('artist') or data.get('album_artist') or 'Unknown'
        lyrics = data.get('lyrics') or ''
        songs.append((fname, title, artist, lyrics))
    
    if not songs:
        print("\n\033[91mNo valid songs found\033[0m")
        return
    
    # Display available songs
    print('\nAvailable songs:')
    idx = 1
    for _f, title, artist, _l in songs:
        print(f' {idx}. {title} by {artist}')
        idx += 1
    
    # Prompt user for selection
    try:
        sel_raw = input('\nPlease select one of the following songs (number): ').strip()
        sel = int(sel_raw)
    except Exception:
        print('\n\033[91mInvalid selection. Please type a number from the list.\033[0m')
        return
    
    # Validate selection
    if sel < 1 or sel > len(songs):
        print('\n\033[91mSelection out of range. Aborting.\033[0m')
        return
    
    _fname, title, artist, lyrics = songs[sel - 1]
    
    processed_lyrics = _preprocess_lyrics(lyrics)
    
    longest_length = _find_longest_unique_sequence(processed_lyrics)
    
    print(f"\nThe length of the longest unique sequence in {title} is {longest_length}")


# ============================================
# Task 8: Weather Forecast For Upcoming Concerts
# this function shows concerts for a given artist and provides weather-based recommendations
# ============================================



def weather_forecast_for_upcoming_concerts():
    
    # Build CSV file paths
    concerts_csv = os.path.join(DATASET_DIR, 'concerts', 'concerts.csv')
    weather_csv = os.path.join(DATASET_DIR, 'weather', 'weather.csv')

    # Helper: safe parse integer returning None on failure
    def _int(val):
        try:
            return int(val)
        except Exception:
            return None

    # Load concerts data
    concerts = []
    try:
        with open(concerts_csv, 'r', encoding='utf-8') as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                # Expecting columns: artist, month, day, year, city_code
                a = row.get('artist', '').strip()
                m = _int(row.get('month'))
                d = _int(row.get('day'))
                y = _int(row.get('year'))
                code = row.get('city_code', '').strip()
                if not a or m is None or d is None or y is None or not code:
                    # skip malformed rows
                    continue
                try:
                    concert_date = datetime(year=y, month=m, day=d).date()
                except Exception:
                    # skip invalid dates
                    continue
                concerts.append({
                    'artist': a,
                    'date': concert_date,
                    'city_code': code
                })
    except FileNotFoundError:
        print('\n\033[91mError: concerts CSV not found\033[0m')
        return
    except Exception as e:
        print(f"\n\033[91mError reading concerts CSV: {e}\033[0m")
        return

    weather_lookup = {}
    try:
        with open(weather_csv, 'r', encoding='utf-8') as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                date_str = row.get('date', '').strip()
                code = row.get('city_code', '').strip()
                if not date_str or not code:
                    continue
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
                except Exception:
                    continue
                # store the whole row for later use (convert numeric fields lazily)
                weather_lookup[(date_obj, code)] = row
    except FileNotFoundError:
        print('\n\033[91mError: weather CSV not found\033[0m')
        return
    except Exception as e:
        print(f"\n\033[91mError reading weather CSV: {e}\033[0m")
        return

        # Build a unique, sorted list of all artist names for display
    all_artists = sorted({c['artist'] for c in concerts})
    if not all_artists:
        print('\nNo concerts found.')
        return

    # Print available artists
    print('\nArtists with concerts:\n')
    for name in all_artists:
        print(f'- {name}')

    # Prompt user for artist choice
    artist_query = input('\n\nPlease input the name of one of the following artists: ').strip()
    if not artist_query:
        print('\n\033[91mNo artist provided. Aborting.\033[0m')
        return

        # Case-insensitive match for artist (allow partial match by containing the query)
    matches = [a for a in all_artists if a.lower() == artist_query.lower()]
    if not matches:
        # try partial match (contains)
        matches = [a for a in all_artists if artist_query.lower() in a.lower()]

    if not matches:
        print(f"\n\033[91mError - Artist name '{artist_query}' not found among artists.\033[0m")
        return

    # Use the first exact/closest match
    selected_artist = matches[0]
    print(f'\nFetching weather forecast for "{selected_artist}" concerts...')

    # Collect all concerts for the selected artist and sort by date
    artist_concerts = [c for c in concerts if c['artist'].lower() == selected_artist.lower()]
    artist_concerts.sort(key=lambda x: x['date'])

    if len(artist_concerts) == 1:
        print(f"{selected_artist} has {len(artist_concerts)} upcoming concert:")
    else:
        print(f"{selected_artist} has {len(artist_concerts)} upcoming concerts:")

    # For each concert, lookup weather and compute recommendations
    for c in artist_concerts:
        cdate = c['date']
        code = c['city_code']

        # Try to find weather row for this date and city code
        wrow = weather_lookup.get((cdate, code))

        # Prepare human-friendly date (e.g. September 22nd 2025)
        day_suffix = _ordinal_suffix(cdate.day)
        pretty_date = f"{cdate.strftime('%B')} {day_suffix} {cdate.year}"

        # Default city name is city code; if weather row exists use its city name
        city_name = code
        recommendations = []

        if wrow:
            city_name = wrow.get('city', code)
            # Parse numeric fields with safe fallbacks
            try:
                precip = float(wrow.get('precipitation') or 0.0)
            except Exception:
                precip = 0.0
            try:
                temp_min = float(wrow.get('temperature_min') or 0.0)
            except Exception:
                temp_min = None
            try:
                wind_speed = float(wrow.get('wind_speed') or 0.0)
            except Exception:
                wind_speed = None

            if temp_min is not None and temp_min <= 10:
                recommendations.append('Wear warm clothes')

            if precip >= 2.3:
                if wind_speed is not None and wind_speed < 15:
                    recommendations.append('Bring an umbrella')
                else:
                    recommendations.append('Bring a rain jacket')

            if (temp_min is not None and temp_min > 10) and precip < 2.3:
                recommendations.append('Perfect weather!')

        else:
            recommendations.append('Weather data not available')

        rec_sentences = []
        for r in recommendations:
            # If sentence already ends with punctuation, keep it
            if r.endswith('!') or r.endswith('.') or r.endswith('?'):
                rec_sentences.append(r)
            else:
                rec_sentences.append(r + '.')

        rec_text = ' '.join(rec_sentences).strip()

        # Output line for this concert
        print(f'- {city_name}, {pretty_date}. {rec_text}')


# ============================================
# Task 9: Search Song by Lyrics
# This function searches for songs containing a specified lyric phrase
#.... using an inverted index stored in dataset/inverted_index.json
# ============================================
def search_song_by_lyrics():

    # -------- Helper
    songs_folder = os.path.join(DATASET_DIR, "songs")
    if not os.path.isdir(songs_folder):
        print("\n\033[91mError: Songs folder not found\033[0m")
        return

    # -------- Helper: preprocess text (same rules as Task 7) --------
    def _preprocess(text: str) -> str:
        if text is None:
            return ""
        text = text.lower()                         # Step 1: lowercase
        text = re.sub(r"[^\w\s]", "", text)         # Step 2: remove punctuation
        text = text.replace("\n", " ")              # Step 3: remove newlines
        text = re.sub(r"\s+", " ", text).strip()    # Step 4: remove extra spaces
        return text

    # -------- Step 1: Determine index path --------
    inverted_index_path = os.path.join(DATASET_DIR, "inverted_index.json")

    # -------- Step 2: Try loading existing inverted index --------
    inverted_index = None
    if os.path.isfile(inverted_index_path):
        try:
            with open(inverted_index_path, "r", encoding="utf-8") as f:
                inverted_index = json.load(f)
        except Exception:
            inverted_index = None

    # -------- Step 3: If index doesn't exist, build it --------
    if inverted_index is None:
        inverted_index = {}

        # Load all song files
        song_files = [f for f in sorted(os.listdir(songs_folder)) if f.endswith(".json")]
        for fname in song_files:
            path = os.path.join(songs_folder, fname)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                continue

            title = data.get("title") or data.get("name") or fname
            lyrics = data.get("lyrics") or ""

            # Preprocess lyrics → split into words
            clean = _preprocess(lyrics)
            words = clean.split()

            # Add each word to the inverted index
            for w in words:
                if w not in inverted_index:
                    inverted_index[w] = []
                # Avoid duplicates
                if title not in inverted_index[w]:
                    inverted_index[w].append(title)

        # Save index to dataset/inverted_index.json
        try:
            with open(inverted_index_path, "w", encoding="utf-8") as f:
                json.dump(inverted_index, f, indent=4)
        except Exception:
            print("\n\033[91mWarning: Could not save inverted index.\033[0m")

    # -------- Step 4: Ask the user for a search query --------
    query_raw = input("Please type the lyrics you'd like to search for: ").strip()
    if not query_raw:
        print("\033[91mNo input provided.\033[0m")
        return

    # Preprocess query
    query_clean = _preprocess(query_raw)
    query_words = query_clean.split()

    # -------- Step 5: Score songs based on keyword matches --------
    scores = {}   # song_title → match score

    for word in query_words:
        if word in inverted_index:
            for song_title in inverted_index[word]:
                scores[song_title] = scores.get(song_title, 0) + 1

    # -------- Step 6: Display results --------
    print(f"\nListing matches for '{query_clean}'...")

    if not scores:
        print("No matching songs found.")
        return

    # Sort songs by score descending
    results = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    for title, score in results:
        print(f"- {title} with a score of {score}")
# ============================================



main_menu()




