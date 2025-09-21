import json
import logging
import sqlite3
import time
from typing import Any
from tqdm import tqdm

import requests
from pydantic import BaseModel


class RedditData(BaseModel):
    id: int
    link: str
    scraped: bool
    scraping_problem_debug: str | None
    data: Any

conn = sqlite3.connect("data.db")
cursor = conn.cursor()

sql_query = "SELECT id, link, scraped, scraping_problem_debug, data from reddit_data;"

cursor.execute(sql_query)
rows = cursor.fetchall()

reddit_data: list[RedditData] = []
for row in rows:
    record_data = row[4]
    try:
        parsed_data = json.loads(record_data) if record_data else None
    except json.JSONDecodeError:
        parsed_data = record_data

    reddit_data.append(
        RedditData(
            id=int(row[0]),
            link=row[1],
            scraped=bool(row[2]),
            scraping_problem_debug=row[3],
            data=parsed_data,
        )
    )

logging.info("Fetched all rows, total %s rows", len(reddit_data))

reddit_data_unscraped = list(filter(lambda x: not x.scraped, reddit_data))

logging.info("%s left to be scraped", len(reddit_data_unscraped))

client = requests.Session()

# Visit sub-reddit r/StockMarketIndia @ https://www.reddit.com/r/StockMarketIndia/
browser_headers = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "accept-language": "en-GB,en;q=0.6",
    "cache-control": "no-cache",
    "pragma": "no-cache",
    "priority": "u=1, i",
    "referer": "https://www.reddit.com/r/StockMarketIndia/",
    "sec-ch-ua": '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Linux"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "sec-gpc": "1",
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
}

response = client.get("https://www.reddit.com/r/StockMarketIndia/", headers=browser_headers)
logging.info("Visited subreddit page, status code %s", response.status_code)

# Sleep
time.sleep(5)

update_sql = """
    UPDATE reddit_data
    SET scraped = ?, scraping_problem_debug = ?, data = ?
    WHERE id = ?
"""

for x in tqdm(reddit_data_unscraped):
    scraped_flag = 0
    debug_message: str | None = None
    data_payload: str | None = None

    try:
        response = client.get(f"{x.link[0:-1]}.json", headers=browser_headers)
        response.raise_for_status()
        x.data = response.json()
        data_payload = json.dumps(x.data)
        scraped_flag = 1
        x.scraped = True
        logging.info("scraped %s", x.link)
    except requests.RequestException as exc:
        debug_message = f"RequestException: {exc}"
        logging.error("Failed to scrape %s: %s", x.link, exc)
    except ValueError as exc:
        debug_message = f"ValueError: {exc}"
        logging.error("Failed to parse response for %s: %s", x.link, exc)

    cursor.execute(
        update_sql,
        (
            scraped_flag,
            debug_message,
            data_payload,
            x.id,
        ),
    )
    conn.commit()
    time.sleep(5)

