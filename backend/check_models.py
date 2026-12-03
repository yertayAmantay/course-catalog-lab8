from sqlalchemy import select
from db import SessionLocal
from models import Course, Student, Enrollment
with SessionLocal() as db:
    for model in (Course, Student, Enrollment):
        print(model.__tablename__, len(db.scalars(select(model)).all()))
