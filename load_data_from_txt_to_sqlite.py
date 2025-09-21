import uuid
import logging
import sqlite3

raw_contents = ""
with open("reddit_links.txt", "r") as f:
    raw_contents = f.read()

contents = raw_contents.strip().split()

logging.info("file read, length of contents: %s", len(contents))

conn = sqlite3.connect("data.db")
cursor = conn.cursor()

sql_query = "INSERT INTO reddit_data (id, link) VALUES (?, ?)"

for content in contents:
    cursor.execute(sql_query, (str(uuid.uuid4()), content))

conn.commit()
conn.close()
logging.info("All data inserted")
