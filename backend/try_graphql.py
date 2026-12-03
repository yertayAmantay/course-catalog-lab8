import httpx
URL='http://localhost:8000/graphql'
def enroll(course, student):
    return 'mutation { enroll(input: {courseId: "%s", studentId: "%s"}) { enrollment { id } userErrors { code } } }' % (course, student)
CASES=[
 ('courses(limit: 2)','{courses(limit:2){id}}',lambda d:','.join(c['id'] for c in d['data']['courses']),'ai-integration,modern-frontend'),
 ('course details','{course(id:"api-design"){title}}',lambda d:d['data']['course']['title'],'API Design: REST vs GraphQL'),
 ('unknown course','{course(id:"nope"){title}}',lambda d:d['data']['course'],None),
 ('my courses','{student(id:2){enrollments{course{id}}}}',lambda d:len(d['data']['student']['enrollments']),3),
 ('duplicate',enroll('ai-integration','3'),lambda d:d['data']['enroll']['userErrors'][0]['code'],'ALREADY_ENROLLED'),
 ('unknown course',enroll('nope','3'),lambda d:d['data']['enroll']['userErrors'][0]['code'],'COURSE_NOT_FOUND'),
 ('unknown student',enroll('web-security','999'),lambda d:d['data']['enroll']['userErrors'][0]['code'],'STUDENT_NOT_FOUND'),
 ('typo','{course(id:"api-design"){titel}}',lambda d:d['errors'][0]['message'].split('. Did you')[0],"Cannot query field 'titel' on type 'Course'"),
]
failed=0
for name,query,pick,expected in CASES:
    r=httpx.post(URL,json={'query':query})
    try:
        got=pick(r.json()); ok=r.status_code==200 and got==expected
    except (KeyError,TypeError,IndexError,ValueError) as e:
        got=str(e); ok=False
    failed+=not ok
    print('ok' if ok else 'FAIL',name,got)
print(f'{len(CASES)-failed} of {len(CASES)} as expected')
raise SystemExit(bool(failed))
