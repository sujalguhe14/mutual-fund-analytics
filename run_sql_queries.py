import os
import sqlite3
import pandas as pd

os.makedirs("reports", exist_ok=True)
conn = sqlite3.connect("bluestock_mf.db")

with open("sql/queries.sql", "r", encoding="utf-8") as f:
    raw_sql = f.read()

queries = [q.strip() for q in raw_sql.split(";") if q.strip()]
output_lines = ["DAY 2 SQL ANALYTICAL QUERIES OUTPUT", "=" * 60]

for idx, q in enumerate(queries, 1):
    header = q.splitlines()[0]
    df_res = pd.read_sql_query(q, conn)
    block = f"\n[{idx}] {header}\n{df_res.to_string(index=False)}\n" + "-" * 60
    print(block)
    output_lines.append(block)

conn.close()

with open("reports/day2_sql_query_results.txt", "w", encoding="utf-8") as out:
    out.write("\n".join(output_lines))

print("\nSaved all SQL query outputs to reports/day2_sql_query_results.txt")
