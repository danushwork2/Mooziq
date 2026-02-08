import json
import os


class ArtistsManager:

   # global_task4_status = False #fix for task 4 print issue
    show_artist_ids = False #flag to show artist ids in the output
    """Class to manage artist-related operations."""
    
    def __init__(self, artists_dir: str):
        """
        Initialize the ArtistsManager with the path to the artists directory.
        
        Args:
            artists_dir: Path to the artists folder containing JSON files
        """
        self.artists_dir = artists_dir
    
    def get_all_artists(self) -> None:
        """
        Retrieve and display all artists from the artists folder.
        
        Reads all JSON files in the artists directory, extracts artist names,
        and prints them in a formatted list.
        """
        # Check if artists directory exists
        if not os.path.isdir(self.artists_dir):
            print("\n\033[91mError: Artists folder not found\033[0m")
            return
        
        # List all JSON files in the folder
        json_files = [f for f in sorted(os.listdir(self.artists_dir)) if f.endswith('.json')]
        if not json_files:
            print("\n\033[91mNo JSON files found in the folder.\033[0m")
            return
        
        # Read each JSON file and extract artist names
        artists = []
        for json_file in json_files:
            file_path = os.path.join(self.artists_dir, json_file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    artist_name = data.get('name')
                    if artist_name:
                        artists.append(artist_name)
            
            except Exception as e:
                print(f"\n\033[91mError reading {json_file}: {e}\033[0m")
        
        if artists:
            if self.show_artist_ids:
                print("\n\nArtists found in the database:")
            # Print the list of all artists
            for artist in artists:
                print(f" - {artist}")
