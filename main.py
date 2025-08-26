from datetime import datetime
import requests
from bs4 import BeautifulSoup
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv
import os

load_dotenv()

date = input("Which year do you want to travel to? Type the date (YYYY-MM-DD): ")

try:
    valid_date = datetime.strptime(date, "%Y-%m-%d")
except ValueError:
    print("Invalid date format. Please use YYYY-MM-DD.")
    exit()

header = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"}

url = f'https://www.billboard.com/charts/india-songs-hotw/{date}/'

try:
    r = requests.get(url, headers=header)
    r.raise_for_status()  # raises HTTPError for bad status codes
    soup = BeautifulSoup(r.text, "html.parser")

    chart_rows = soup.select("ul.o-chart-results-list-row")

    songs = []

    for row in chart_rows:
        title = row.select_one("h3#title-of-a-story")
        artist = row.select_one("span.c-label.a-no-trucate")
        
        if title and artist:
            songs.append((title.get_text(strip=True), artist.get_text(strip=True)))
    print(songs)
except requests.exceptions.RequestException as e:
    print("❌ Something went wrong:", e)
    exit()

print(os.getenv("SPOTIFY_CLIENT_SECRET"))
#authenticate with spotify
sp = spotipy.Spotify(
    auth_manager=SpotifyOAuth(
        scope="playlist-modify-private",   # permission to create private playlists
        redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),  # must match dashboard
        client_id=os.getenv("SPOTIFY_CLIENT_ID"),
        client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
        show_dialog=True,
        cache_path="token.txt"
    )
)

user_id = sp.current_user()["id"]
print("✅ Logged in as:", user_id)
playlist = sp.user_playlist_create(user=user_id, name="NostalgiFy", public=False)
print("Created:", playlist["external_urls"]["spotify"])

# search for each song on Spotify
song_uris = []
for title, artist in songs:
    query = f"{title} {artist}"
    result = sp.search(q=query, type="track", limit=1)
    try:
        uri = result["tracks"]["items"][0]["uri"]
        song_uris.append(uri)
    except IndexError:
        print(f"❌ Song not found on Spotify: {title} by {artist}")

# add found songs to the playlist
if song_uris:
    sp.playlist_add_items(playlist_id=playlist["id"], items=song_uris)
    print(f"✅ Added {len(song_uris)} songs to the playlist!")
else:
    print("⚠️ No songs were added.")





