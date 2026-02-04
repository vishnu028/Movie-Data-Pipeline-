-- Table to store movie details
CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT,
    release_year INTEGER,
    director TEXT,
    plot TEXT,
    box_office TEXT
);

-- Table to store ratings
CREATE TABLE IF NOT EXISTS ratings (
    rating_id SERIAL PRIMARY KEY,
    movie_id INTEGER,
    rating FLOAT,
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);

-- Table to store unique genres
CREATE TABLE IF NOT EXISTS genres (
    genre_id SERIAL PRIMARY KEY,
    genre_name TEXT UNIQUE
);

-- Mapping table for movies and genres (many-to-many)
CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id INTEGER,
    genre_id INTEGER,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (genre_id) REFERENCES genres(genre_id)
);