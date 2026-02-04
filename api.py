import pandas as pd
import requests
import time
print("pandas and requests imported")
# =========================
# CONFIG (CHANGE PER RUN)
# =========================
API_KEY = "70c5de8d"  # Your OMDb API Key
START_INDEX = 9000         # 0, 1000, 2000, 3000, 4000, 5000, 6000, 7000,8000, 9000 ...
CHUNK_SIZE = 1000
CHUNK_ID = 10

# =========================
# Load MovieLens Data
# =========================
movies = pd.read_csv("movies.csv")

movies["release_year"] = movies["title"].str.extract(r"\((\d{4})\)")
movies["clean_title"] = (
    movies["title"]
    .str.replace(r"\(\d{4}\)", "", regex=True)
    .str.strip()
)

movies_chunk = movies.iloc[
    START_INDEX : START_INDEX + CHUNK_SIZE
].copy()

# =========================
# OMDb Fetch Function
# =========================
def fetch_movie(title):
    try:
        response = requests.get(
            "https://www.omdbapi.com/",
            params={
                "t": title,
                "apikey": API_KEY,
                "plot": "short"
            },
            timeout=10
        )
        data = response.json()
        print("Fetched data is:", data)
        return data if data.get("Response") == "True" else {}
    except Exception as e:
        print("error is", e)
        return {}

# =========================
# Fetch + Normalize API Data
# =========================
rows = []

for _, row in movies_chunk.iterrows():
    print(f"Fetching: {row['clean_title']}")
    api_data = fetch_movie(row["clean_title"])

    record = row.to_dict()

    # ---- Basic OMDb fields ----
    for key, value in api_data.items():
        if key != "Ratings":
            record[f"api_{key}"] = value

    # ---- Flatten Ratings ----
    record["rating_imdb"] = None
    record["rating_rotten_tomatoes"] = None
    record["rating_metascore"] = None

    for r in api_data.get("Ratings", []):
        if r["Source"] == "Internet Movie Database":
            record["rating_imdb"] = r["Value"]
        elif r["Source"] == "Rotten Tomatoes":
            record["rating_rotten_tomatoes"] = r["Value"]
        elif r["Source"] == "Metacritic":
            record["rating_metascore"] = r["Value"]

    rows.append(record)
    time.sleep(0.3)

# =========================
# Save Excel Backup
# =========================
df = pd.DataFrame(rows)

output_path = f"api_backups/movies_api_chunk_{CHUNK_ID}.xlsx"
df.to_excel(output_path, index=False)

print(f"Saved chunk {CHUNK_ID} → {output_path}")