from datetime import datetime
import requests
from bs4 import BeautifulSoup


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


