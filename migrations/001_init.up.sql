CREATE TABLE reddit_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    link TEXT NOT NULL,
    scraped INTEGER NOT NULL DEFAULT 0,
    scraping_problem_debug TEXT DEFAULT NULL,
    data TEXT
);
