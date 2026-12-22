import os
import sqlite3

p = "db.sqlite3"
print("db exists", os.path.exists(p), "size", os.path.getsize(p) if os.path.exists(p) else None)
if os.path.exists(p):
    con = sqlite3.connect(p)
    cols = [r[1] for r in con.execute("PRAGMA table_info(core_inquirysubmission)")]
    print("inquiry cols:", cols)
    print("migrations", [r[0] for r in con.execute("select name from django_migrations where app='core' order by id")])
    print("inquiry count", con.execute("select count(*) from core_inquirysubmission").fetchone()[0])
    print("status values", list(con.execute("select status, count(*) from core_inquirysubmission group by status")))
