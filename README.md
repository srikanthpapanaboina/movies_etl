# Movie ETL

This project loads movies and ratings data to MySQL database. It also gets some extra info about movies from OMDb API.

## Setup

- It needs Python and few packages: numpy, pandas, SQLAlchemy, requests, pymysql.
- Install them with `pip install -r requirements.txt`.

## How to use

- First, make sure MySQL is started and you run schema.sql for create tables.
- Put your CSV files (movies and ratings) in `datasets`.
- Change your DB password or Omdb API key in `etl.py` if it not working.
- Run by:  
  ```
  python etl.py
  ```
- Script will read data, fetch movie details, and load data in database. Some records not load if movie id is missing.

## Note

- Sometime OMDb API give errors, script just skips that movie.
- Genres are saved as a string, not as list.
- Change data limits in script if you don’t want process big files.

***