from typing import Annotated, Literal
from fastapi import Depends, FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from db import get_db
from models import Course, Student, Enrollment
from schemas import CourseOut, CourseStats, StudentIn, StudentOut, EnrollmentIn, EnrollmentOut, EnrollmentDetail
import services, problem, counter
from graphql_api import graphql_router

app = FastAPI(title='Course Catalog API')
problem.install(app)
counter.install(app)
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:3000'], allow_methods=['*'], allow_headers=['*'], expose_headers=['X-SQL-Queries'])
app.include_router(graphql_router, prefix='/graphql')
SessionDep = Annotated[Session, Depends(get_db)]

@app.get('/')
def health():
    return {'message': 'Course Catalog API is running'}

@app.get('/courses', response_model=list[CourseOut])
def courses(db: SessionDep, is_elective: bool | None = None, level: str | None = None, q: str | None = None, sort: Literal['popular', 'title'] = 'popular', page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    stmt = select(Course)
    if is_elective is not None: stmt = stmt.where(Course.is_elective == is_elective)
    if level is not None: stmt = stmt.where(Course.level == level)
    if q: stmt = stmt.where(Course.title.icontains(q, autoescape=True))
    stmt = stmt.order_by(Course.title, Course.id) if sort == 'title' else stmt.order_by(Course.likes.desc(), Course.id)
    return db.scalars(stmt.offset((page-1)*page_size).limit(page_size)).all()

@app.get('/courses/{course_id}', response_model=CourseOut)
def course(course_id: str, db: SessionDep):
    row = db.get(Course, course_id)
    if row is None: raise services.ServiceError('COURSE_NOT_FOUND', 'Course not found')
    return row

@app.post('/courses/{course_id}/like', response_model=CourseOut)
def like_course(course_id: str, db: SessionDep):
    return services.like_course(db, course_id)

@app.post('/students', response_model=StudentOut, status_code=201)
def create_student(data: StudentIn, db: SessionDep):
    return services.create_student(db, data.name, str(data.email))

@app.post('/enrollments', response_model=EnrollmentOut, status_code=201)
def enroll(data: EnrollmentIn, db: SessionDep):
    return services.enroll(db, data.course_id, data.student_id)

def enrollment_details():
    return select(Enrollment.id, Enrollment.course_id, Course.title.label('course_title'), Enrollment.student_id, Student.name.label('student_name'), Enrollment.enrolled_at).join(Enrollment.course).join(Enrollment.student).order_by(Enrollment.id)

@app.get('/enrollments', response_model=list[EnrollmentDetail])
def enrollments(db: SessionDep):
    return db.execute(enrollment_details()).all()

@app.get('/students/{student_id}', response_model=StudentOut)
def student(student_id: int, db: SessionDep):
    row = db.get(Student, student_id)
    if row is None: raise services.ServiceError('STUDENT_NOT_FOUND', 'Student not found')
    return row

@app.get('/students/{student_id}/enrollments', response_model=list[EnrollmentDetail])
def student_enrollments(student_id: int, db: SessionDep):
    return db.execute(enrollment_details().where(Enrollment.student_id == student_id)).all()

@app.get('/stats/courses', response_model=list[CourseStats])
def course_stats(db: SessionDep):
    enrolled = func.count(Enrollment.id).label('enrolled')
    return db.execute(select(Course.id.label('course_id'), enrolled).outerjoin(Course.enrollments).group_by(Course.id).order_by(enrolled.desc(), Course.id)).all()
