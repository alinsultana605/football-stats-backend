import sqlite3

conexiune = sqlite3.connect("football_stats.db")

rezultat = conexiune.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name = 'competitions';
""")

print(rezultat.fetchone())

rezultat_2 = conexiune.execute("""
SELECT name
FROM sqlite_master
WHERE  type = 'table'
AND name = 'teams'
""")
print(rezultat_2.fetchone())
conexiune.close()