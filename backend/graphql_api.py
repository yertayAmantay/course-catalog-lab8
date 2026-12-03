from collections import defaultdict
from datetime import datetime
from typing import Annotated
import strawberry
from strawberry.fastapi import BaseContext, GraphQLRouter
from strawberry.types import Info
from strawberry.dataloader import DataLoader
from strawberry.extensions import DisableIntrospection, MaskErrors, MaxAliasesLimiter, QueryDepthLimiter
from graphql import GraphQLError
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from config import settings
from db import get_db
from models import Course, Student, Enrollment
import services


def batch_loader(db, column, many=False):
    model = column.class_
    async def load(keys):
        rows = db.scalars(select(model).where(column.in_(keys)).order_by(model.id)).all()
        groups = defaultdict(list)
        for row in rows:
            groups[getattr(row, column.key)].append(row)
        return [groups[k] if many else next(iter(groups[k]), None) for k in keys]
    return DataLoader(load_fn=load)

class Context(BaseContext):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.course = batch_loader(db, Course.id)
        self.student = batch_loader(db, Student.id)
        self.enrollments_of_course = batch_loader(db, Enrollment.course_id, True)
        self.enrollments_of_student = batch_loader(db, Enrollment.student_id, True)
    def invalidate(self):
        for loader in (self.course, self.student, self.enrollments_of_course, self.enrollments_of_student):
            loader.clear_all()

def get_context(db: Annotated[Session, Depends(get_db)]) -> Context:
    return Context(db)

def check_limit(limit):
    if settings.graphql_protection and not 1 <= limit <= 100:
        raise GraphQLError('limit must be between 1 and 100')
    return limit

def parse_id(value):
    try:
        return int(value)
    except ValueError:
        if not settings.graphql_protection:
            raise
        raise GraphQLError(f'Invalid ID: {value!r}') from None

def should_mask(error):
    return error.original_error is not None and not isinstance(error.original_error, GraphQLError)

@strawberry.type(name='Course')
class CourseType:
    id: strawberry.ID
    title: str
    description: str
    credits: int
    is_elective: bool
    likes: int
    level: str
    @strawberry.field
    async def enrollments(self, info: Info) -> list['EnrollmentType']:
        if not settings.graphql_loaders:
            return self.enrollments
        return await info.context.enrollments_of_course.load(self.id)

@strawberry.type(name='Student')
class StudentType:
    id: strawberry.ID
    name: str
    email: str
    @strawberry.field
    async def enrollments(self, info: Info) -> list['EnrollmentType']:
        if not settings.graphql_loaders:
            return self.enrollments
        return await info.context.enrollments_of_student.load(self.id)

@strawberry.type(name='Enrollment')
class EnrollmentType:
    id: strawberry.ID
    enrolled_at: datetime
    @strawberry.field
    async def course(self, info: Info) -> CourseType:
        if not settings.graphql_loaders:
            return self.course
        return await info.context.course.load(self.course_id)
    @strawberry.field
    async def student(self, info: Info) -> StudentType:
        if not settings.graphql_loaders:
            return self.student
        return await info.context.student.load(self.student_id)

@strawberry.type
class Query:
    @strawberry.field
    def courses(self, info: Info, is_elective: bool | None = None, limit: int = 20) -> list[CourseType]:
        stmt = select(Course).order_by(Course.likes.desc(), Course.id).limit(check_limit(limit))
        if is_elective is not None:
            stmt = stmt.where(Course.is_elective == is_elective)
        return info.context.db.scalars(stmt).all()
    @strawberry.field
    def course(self, info: Info, id: strawberry.ID) -> CourseType | None:
        return info.context.db.get(Course, str(id))
    @strawberry.field
    def students(self, info: Info, limit: int = 20) -> list[StudentType]:
        return info.context.db.scalars(select(Student).order_by(Student.id).limit(check_limit(limit))).all()
    @strawberry.field
    def student(self, info: Info, id: strawberry.ID) -> StudentType | None:
        return info.context.db.get(Student, parse_id(id))
    @strawberry.field
    def enrollments(self, info: Info, limit: int = 20) -> list[EnrollmentType]:
        return info.context.db.scalars(select(Enrollment).order_by(Enrollment.id).limit(check_limit(limit))).all()

@strawberry.type
class UserError:
    code: str
    message: str
@strawberry.input
class EnrollInput:
    course_id: strawberry.ID
    student_id: strawberry.ID
@strawberry.type
class EnrollPayload:
    enrollment: EnrollmentType | None = None
    user_errors: list[UserError] = strawberry.field(default_factory=list)
@strawberry.type
class LikePayload:
    course: CourseType | None = None
    user_errors: list[UserError] = strawberry.field(default_factory=list)

def as_user_errors(err):
    return [UserError(code=err.code, message=err.message)]

@strawberry.type
class Mutation:
    @strawberry.mutation
    def enroll(self, info: Info, input: EnrollInput) -> EnrollPayload:
        try:
            row = services.enroll(info.context.db, str(input.course_id), parse_id(input.student_id))
            info.context.invalidate()
            return EnrollPayload(enrollment=row)
        except services.ServiceError as err:
            return EnrollPayload(user_errors=as_user_errors(err))
    @strawberry.mutation
    def like_course(self, info: Info, id: strawberry.ID) -> LikePayload:
        try:
            row = services.like_course(info.context.db, str(id))
            info.context.invalidate()
            return LikePayload(course=row)
        except services.ServiceError as err:
            return LikePayload(user_errors=as_user_errors(err))

extensions = []
if settings.graphql_protection:
    extensions = [QueryDepthLimiter(max_depth=5), MaxAliasesLimiter(max_alias_count=10), MaskErrors(should_mask_error=should_mask)]
if not settings.graphql_introspection:
    extensions.append(DisableIntrospection())
schema = strawberry.Schema(query=Query, mutation=Mutation, extensions=extensions)
graphql_router = GraphQLRouter(schema, context_getter=get_context)
