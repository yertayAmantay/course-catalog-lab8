from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from models import Course, Student, Enrollment

CONSTRAINT_ERRORS = {
    'students_email_key': ('EMAIL_TAKEN', 'Student with this email already exists'),
    'enrollments_course_id_student_id_key': ('ALREADY_ENROLLED', 'Student is already enrolled in this course'),
    'enrollments_course_id_fkey': ('COURSE_NOT_FOUND', 'Course not found'),
    'enrollments_student_id_fkey': ('STUDENT_NOT_FOUND', 'Student not found'),
}
class ServiceError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message

def commit(db):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        known = CONSTRAINT_ERRORS.get(getattr(getattr(exc.orig, 'diag', None), 'constraint_name', None))
        if known is None:
            raise
        raise ServiceError(*known) from exc

def create_student(db, name, email):
    student = Student(name=name, email=email)
    db.add(student)
    commit(db)
    return student

def enroll(db, course_id, student_id):
    enrollment = Enrollment(course_id=course_id, student_id=student_id)
    db.add(enrollment)
    commit(db)
    return enrollment

def like_course(db, course_id):
    course = db.scalars(update(Course).where(Course.id == course_id).values(likes=Course.likes + 1).returning(Course)).one_or_none()
    if course is None:
        raise ServiceError('COURSE_NOT_FOUND', 'Course not found')
    commit(db)
    return course
