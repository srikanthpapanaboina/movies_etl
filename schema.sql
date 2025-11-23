create database movies_db;

use movies_db;

CREATE TABLE movies (
    movieId INT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    Year INT,
    Rated VARCHAR(10),
    Released DATETIME,
    Runtime VARCHAR(30),
    Genre VARCHAR(255),
    Director VARCHAR(255),
    Writer VARCHAR(255),
    Actors VARCHAR(255),
    Plot TEXT,
    Language VARCHAR(255),
    Country VARCHAR(255),
    Awards TEXT,
    Poster VARCHAR(255),
    Metascore VARCHAR(10),
    imdbRating FLOAT,
    imdbVotes VARCHAR(20),
    imdbID VARCHAR(30),
    Type VARCHAR(30),
    DVD VARCHAR(30),
    BoxOffice VARCHAR(30),
    Production VARCHAR(255),
    Website VARCHAR(255),
    decade VARCHAR(10),
    genres_list NVARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);



CREATE TABLE ratings (
    userId INT NOT NULL,
    movieId INT NOT NULL,
    rating FLOAT,
    timestamp DATETIME,
    PRIMARY KEY (userId, movieId, timestamp),
    FOREIGN KEY (movieId) REFERENCES movies(movieId),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
