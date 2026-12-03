import httpx
BASE = 'http://localhost:8000'
CASES = [
    ('email already taken','/students',{'name':'Aigerim Two','email':'aigerim@example.com'},409,'email-taken'),
    ('already enrolled','/enrollments',{'courseId':'ai-integration','studentId':3},409,'already-enrolled'),
    ('unknown course','/enrollments',{'courseId':'nope','studentId':3},404,'course-not-found'),
    ('unknown student','/enrollments',{'courseId':'web-security','studentId':999},404,'student-not-found'),
    ('name too short','/students',{'name':'N','email':'n@example.com'},422,None),
]
failed=0
for title,path,body,status,slug in CASES:
    r=httpx.post(BASE+path,json=body)
    kind=r.json().get('type','-').rsplit('/',1)[-1]
    ct=r.headers.get('content-type','')
    ok=r.status_code==status and (slug is None and ct.startswith('application/json') or slug==kind and ct.startswith('application/problem+json'))
    failed+=not ok
    print('ok' if ok else 'FAIL',title,r.status_code,ct,kind)
print(f'{len(CASES)-failed} of {len(CASES)} as expected')
raise SystemExit(bool(failed))
