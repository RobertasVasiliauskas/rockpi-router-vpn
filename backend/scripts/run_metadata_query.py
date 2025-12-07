#!/usr/bin/env python3
"""Run metadata_query.sql against router_db.db and write the JSON output to metadata.json.

Usage: python scripts/run_metadata_query.py
"""
import sqlite3
from pathlib import Path

repo_root = Path(__file__).resolve().parents[1]
db_path = repo_root / "router_db.db"
sql_path = repo_root / "metadata_query.sql"
out_path = repo_root / "metadata.json"

sql = sql_path.read_text(encoding="utf-8")

conn = sqlite3.connect(str(db_path))
# ensure we get text results
conn.row_factory = lambda cursor, row: row[0]
cur = conn.cursor()

cur.execute(sql)
result = cur.fetchone()
conn.close()

if result is None:
    print("Query returned no rows")
else:
    # The SQL returns a single JSON string already; write it nicely
    out_path.write_text(result, encoding="utf-8")
    print(f"Wrote metadata JSON to {out_path}")
