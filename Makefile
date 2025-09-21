DB_FILE := data.db

.PHONY: db.create db.delete db.upgrade db.downgrade

db.create:
	sqlite3 $(DB_FILE) ""

db.delete:
	rm -f $(DB_FILE)

db.upgrade:
	sqlite3 $(DB_FILE) < migrations/001_init.up.sql

db.downgrade:
	sqlite3 $(DB_FILE) < migrations/001_init.down.sql
