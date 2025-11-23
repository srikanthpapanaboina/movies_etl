# Library Imports
import pandas as pd
from sqlalchemy import create_engine, text
import requests
import time
import numpy as np

# Configuration
OMDB_API_KEY = "dac5706"
MAX_MOVIES_DATA = 50   # Max records: 9743

# Database Configuration
db_user = "root"
db_password = "SrikanthSri"
db_host = "localhost"
db_port = "3306"
db_name = "movies_db"
connection_str = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
engine = create_engine(connection_str)

# Input Data
movies_df = pd.read_csv("datasets/movies.csv")
ratings_df = pd.read_csv("datasets/ratings.csv")

final_movies_df = movies_df.head(MAX_MOVIES_DATA).copy()

# ======================= Data Extraction =======================

# Method to fetch data from omdb api
def fetch_movie_details(title, api_key):
    """Fetch movie details from OMDb API by title. Returns dict or None."""
    clean_title = title.strip()
    url = f"http://www.omdbapi.com/?t={clean_title}&apikey={api_key}"
    try:
        response = requests.get(url, timeout=10)
        result = response.json()
        if result.get("Response", "").lower() == "true":
            return result
        else:
            print(f"Movie not found in OMDb: {title}")
            return None
    except Exception as e:
        print(f"Error fetching {title}: {e}")
        return None

enrichment_results = []
for idx, row in final_movies_df.iterrows():
    movie_title = row['title']
    omdb_data = fetch_movie_details(movie_title, OMDB_API_KEY)
    enrichment_results.append(omdb_data)
    time.sleep(0.2)

final_movies_df['omdb'] = enrichment_results

# ================= Data Transformation =======================

# ********* Movies Dataset *********
csv_columns = ['movieId', 'title']
omdb_columns = [
    'Year', 'Rated', 'Released', 'Runtime', 'Genre', 'Director', 'Writer', 'Actors',
    'Plot', 'Language', 'Country', 'Awards', 'Poster', 'Ratings', 'Metascore',
    'imdbRating', 'imdbVotes', 'imdbID', 'Type', 'DVD', 'BoxOffice', 'Production', 'Website'
]
transformed_columns = ['genres_list', 'decade']

# Expanding the omdb column
omdb_details = final_movies_df['omdb'].apply(pd.Series)
final_movies_df = final_movies_df.join(omdb_details)
final_movies_df.replace({'N/A': None}, inplace=True)
final_movies_df.replace({np.nan: None}, inplace=True)

# Genre List Creation
final_movies_df['genres_list'] = final_movies_df['genres'].apply(
    lambda x: x.split('|') if isinstance(x, str) else []
)

# Decade Categorization
final_movies_df['decade'] = final_movies_df['Year'].apply(
    lambda x: f"{int(float(x) // 10 * 10)}s" if pd.notnull(x) and str(x).isdigit() else None
)

# Converting String column to datatime objects
final_movies_df['Released'] = pd.to_datetime(final_movies_df['Released'], errors='coerce')
final_movies_df['Released'] = final_movies_df['Released'].apply(
    lambda x: str(x) if pd.notnull(x) else None
)

# Retrieving final columns
final_movies_df = final_movies_df[csv_columns + omdb_columns + transformed_columns]

# ********* Ratings Dataset *********

# Converting unix time to datatime objects
ratings_df['timestamp'] = pd.to_datetime(ratings_df['timestamp'], unit='s')
ratings_df['timestamp'] = ratings_df['timestamp'].apply(
    lambda x: x if pd.notnull(x) else None
)

# ======================= Data Loading =======================

# Testing MySQL Connection
'''
with engine.connect() as conn:
    result = conn.execute(text("SELECT 1"))
    print("Connection successful:", result.scalar())
'''

movies_data = final_movies_df.to_dict("records")
ratings_data = ratings_df.to_dict("records")

for m in movies_data:
    if isinstance(m["genres_list"], list):
        m["genres_list"] = "|".join(m["genres_list"])
    if isinstance(m["Released"], pd.Timestamp):
        m["Released"] = str(m["Released"]) if not pd.isnull(m["Released"]) else None

# Filter ratings based on movies
existing_movie_ids = {m["movieId"] for m in movies_data}
filtered_ratings_data = []
for r in ratings_data:
    if r["movieId"] in existing_movie_ids:
        if isinstance(r["timestamp"], pd.Timestamp):
            r["timestamp"] = str(r["timestamp"])
        filtered_ratings_data.append(r)

# Movies Upsert
movie_columns = [
    "movieId", "title", "Year", "Rated", "Released", "Runtime", "Genre", "Director", "Writer", "Actors",
    "Plot", "Language", "Country", "Awards", "Poster", "Metascore", "imdbRating", "imdbVotes",
    "imdbID", "Type", "DVD", "BoxOffice", "Production", "Website", "decade", "genres_list"
]

movies_sql = text(f"""
    INSERT INTO movies ({', '.join(movie_columns)})
    VALUES ({', '.join([f':{col}' for col in movie_columns])})
    ON DUPLICATE KEY UPDATE
    {', '.join([f'{col}=VALUES({col})' for col in movie_columns if col != 'movieId'])},
    updated_at = CURRENT_TIMESTAMP
""")

with engine.begin() as conn:
    conn.execute(movies_sql, movies_data)

# Ratings upsert
rating_columns = ["userId", "movieId", "rating", "timestamp"]

ratings_sql = text(f"""
    INSERT INTO ratings ({', '.join(rating_columns)})
    VALUES ({', '.join([f':{col}' for col in rating_columns])})
    ON DUPLICATE KEY UPDATE
    {', '.join([f'{col}=VALUES({col})' for col in rating_columns if col not in ['userId', 'movieId', 'timestamp']])},
    updated_at = CURRENT_TIMESTAMP
""")

with engine.begin() as conn:
    for r in filtered_ratings_data:
        conn.execute(ratings_sql, r)


