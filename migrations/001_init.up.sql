CREATE TABLE reddit_data (
    id UUID PRIMARY KEY,
    link TEXT NOT NULL,
    scraped BOOLEAN NOT NULL DEFAULT FALSE,
    scraping_problem_debug TEXT DEFAULT NULL,
    data JSON
);
