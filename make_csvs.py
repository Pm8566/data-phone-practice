# Copies every table in schema.sql into data/<table>.csv,
# so the Python questions use the same made-up ITAD data as the SQL ones.
import csv
import sqlite3

con = sqlite3.connect(":memory:")
con.executescript(open("schema.sql").read())
tables = [row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]

for table in tables:
    cursor = con.execute("SELECT * FROM " + table)
    headers = [col[0] for col in cursor.description]
    with open("data/" + table + ".csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for row in cursor:
            # Whole-number values are written without ".0" (120 not 120.0); NULL becomes an empty cell.
            writer.writerow(["" if v is None else int(v) if isinstance(v, float) and v.is_integer() else v for v in row])
    print("wrote data/" + table + ".csv")
