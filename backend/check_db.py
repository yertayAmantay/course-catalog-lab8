from sqlalchemy import text
from db import engine
with engine.connect() as conn:
    print(conn.execute(text('SELECT (SELECT count(*) FROM courses), (SELECT count(*) FROM students), (SELECT count(*) FROM enrollments)')).one())
