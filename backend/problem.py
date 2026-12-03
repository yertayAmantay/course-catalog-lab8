from http import HTTPStatus
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException
from services import ServiceError

PROBLEMS = {
    'EMAIL_TAKEN': (409, 'email-taken', 'Email already taken'),
    'ALREADY_ENROLLED': (409, 'already-enrolled', 'Already enrolled'),
    'COURSE_NOT_FOUND': (404, 'course-not-found', 'Course not found'),
    'STUDENT_NOT_FOUND': (404, 'student-not-found', 'Student not found'),
}

def install(app):
    @app.exception_handler(ServiceError)
    async def service_error(request: Request, exc: ServiceError):
        status, slug, title = PROBLEMS[exc.code]
        return JSONResponse({'type': 'https://example.com/problems/' + slug, 'title': title, 'status': status, 'detail': exc.message, 'instance': request.url.path}, status_code=status, media_type='application/problem+json')

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        return JSONResponse({'type': 'about:blank', 'title': HTTPStatus(exc.status_code).phrase, 'status': exc.status_code, 'detail': str(exc.detail), 'instance': request.url.path}, status_code=exc.status_code, headers=exc.headers, media_type='application/problem+json')
