# =========================
# Imports
# =========================
from sqlalchemy import create_engine
import pandas as pd
import requests
import time

# =========================
# Database Configuration
# =========================
DB_USER = "postgres"
DB_PASS = "DVVnaidu123"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "movie_pipeline"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# =========================
# Read MovieLens CSV Files
# =========================
movies = pd.read_csv("movies.csv")
ratings = pd.read_csv("ratings.csv")

# =========================
# Clean Movie Title & Year
# =========================
movies["release_year"] = movies["title"].str.extract(r"\((\d{4})\)")
movies["clean_title"] = (
    movies["title"]
    .str.replace(r"\(\d{4}\)", "", regex=True)
    .str.strip()
)

print("Movies sample:")
print(movies.head())

# =========================
# Load Excel API Backup (Fallback)
# =========================
backup_df = pd.read_excel("api_backups/movies_api_master.xlsx")

backup_df["clean_title"] = (
    backup_df["clean_title"]
    .astype(str)
    .str.strip()
    .str.lower()
)

# IMPORTANT: allow duplicate titles, handle later
backup_lookup = backup_df.set_index("clean_title")

# =========================
# OMDb API Configuration
# =========================
API_KEY = "bcd4a90f"

def fetch_movie(title):
    """
    Fetch movie details from OMDb API.
    Returns dict if success, else None.
    """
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
        print("API response:", data)

        if data.get("Response") == "True":
            return data
        return None

    except Exception as e:
        print("API exception:", e)
        return None

# =========================
# Enrich Movies (API → Excel fallback)
# =========================
movies["director"] = None
movies["plot"] = None
movies["box_office"] = None

print("ETL enrichment started...")

for i, row in movies.iterrows():
    # Uncomment for testing
    # if i >= 5:
    #     break

    title = row["clean_title"]
    title_key = title.lower()

    print(f"\nProcessing: {title}")

    data = fetch_movie(title)

    # -------------------------
    # Case 1: API success
    # -------------------------
    if data:
        print("Source: OMDb API")
        movies.loc[i, "director"] = data.get("Director")
        movies.loc[i, "plot"] = data.get("Plot")
        movies.loc[i, "box_office"] = data.get("BoxOffice")

    # -------------------------
    # Case 2: API failed → Excel fallback
    # -------------------------
    elif title_key in backup_lookup.index:
        print("Source: Excel API backup")

        backup_match = backup_lookup.loc[title_key]

        # If multiple rows exist, pick the first safely
        if isinstance(backup_match, pd.DataFrame):
            backup_row = backup_match.iloc[0]
        else:
            backup_row = backup_match

        movies.loc[i, "director"] = backup_row["api_Director"]
        movies.loc[i, "plot"] = backup_row["api_Plot"]
        movies.loc[i, "box_office"] = backup_row["api_BoxOffice"]

    # -------------------------
    # Case 3: No data anywhere
    # -------------------------
    else:
        print("No data found (API + Excel failed)")

    time.sleep(0.2)  # rate limiting

print("\nETL enrichment completed.")

# =========================
# Prepare Final Movies Table
# =========================
movies_final = movies[
    ["movieId", "clean_title", "release_year", "director", "plot", "box_office"]
]

movies_final.columns = [
    "movie_id", "title", "release_year", "director", "plot", "box_office"
]

print("\nFinal movies preview:")
print(movies_final.head())

# =========================
# Load into PostgreSQL
# =========================
movies_final.to_sql(
    "movies",
    engine,
    if_exists="replace",
    index=False
)

ratings_final = ratings[["movieId", "rating"]].rename(
    columns={"movieId": "movie_id"}
)

ratings_final.to_sql(
    "ratings",
    engine,
    if_exists="replace",
    index=False
)

print("\nETL completed successfully!")