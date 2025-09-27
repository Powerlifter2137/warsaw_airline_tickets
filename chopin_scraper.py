import requests
from bs4 import BeautifulSoup
from datetime import datetime
import pandas as pd
import os


def fetch_chopin_departures():
    """Pobiera stronę z odlotami z lotniska Chopina."""
    url = "https://www.lotnisko-chopina.pl/pl/odloty.html"
    headers = {"User-Agent": "Mozilla/5.0 (compatible; FlightScraper/1.0)"}
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()
    return response.text


def parse_departures(html: str):
    """Parsuje HTML i zwraca listę rekordów."""
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", class_="flightboard departures")
    if not table:
        raise ValueError("Nie znaleziono tabeli flightboard departures na stronie")

    rows = table.find_all("tr")[1:]  # pomijamy nagłówek
    flights = []
    now = datetime.utcnow().isoformat()

    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 6:
            continue

        time_col = cols[0].get_text(strip=True)
        flight_no = cols[2].get_text(strip=True)
        destination = cols[1].get_text(strip=True)
        airline = cols[4].get_text(strip=True)

        flights.append({
            "airport": "chopin",
            "scheduled_time": time_col,
            "flight_number": flight_no,
            "destination": destination,
            "airline": airline,
            "ingest_ts": now
        })

    return flights


def save_to_parquet(flights, output_dir="data"):
    """Zapisuje listę rekordów do pliku Parquet z datą."""
    os.makedirs(output_dir, exist_ok=True)

    df = pd.DataFrame(flights)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    path = os.path.join(output_dir, f"chopin_flights_{today}.parquet")

    df.to_parquet(path, index=False)
    print(f"✅ Zapisano {len(df)} rekordów do {path}")
    return path


if __name__ == "__main__":
    print("📡 Pobieram dane z lotniska Chopina...")
    html = fetch_chopin_departures()
    flights = parse_departures(html)
    save_to_parquet(flights)
