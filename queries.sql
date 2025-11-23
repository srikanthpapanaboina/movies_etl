-- 1. Which movie has the highest average rating?

SELECT m.title, AVG(r.rating) AS average_rating
FROM movies m
JOIN ratings r ON m.movieId = r.movieId
GROUP BY m.movieId, m.title
ORDER BY average_rating DESC
LIMIT 1;


-- 2. What are the top 5 movie genres that have the highest average rating?

SELECT g.genre, AVG(r.rating) AS average_rating
FROM (
    SELECT movieId, SUBSTRING_INDEX(SUBSTRING_INDEX(genres_list, '|', n.n), '|', -1) AS genre
    FROM movies m
    JOIN (
        SELECT 1 n UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
        UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
    ) n ON LENGTH(m.genres_list) - LENGTH(REPLACE(m.genres_list, '|', '')) >= n.n-1
) g
JOIN ratings r ON g.movieId = r.movieId
GROUP BY g.genre
ORDER BY average_rating DESC
LIMIT 5;


-- 3. Who is the director with the most movies in this dataset?

SELECT Director, COUNT(*) AS movie_count
FROM movies
WHERE Director IS NOT NULL AND Director <> ''
GROUP BY Director
ORDER BY movie_count DESC
LIMIT 1;


-- 4. What is the average rating of movies released each year?

SELECT m.Year, AVG(r.rating) AS average_rating
FROM movies m
JOIN ratings r ON m.movieId = r.movieId
WHERE m.Year IS NOT NULL
GROUP BY m.Year
ORDER BY m.Year;


