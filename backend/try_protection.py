import httpx
URL='http://localhost:8000/graphql'
CASES=[('depth 6','query Cycle { student(id:2){ enrollments {course {enrollments {student {enrollments {id}}}}}}}'),('12 aliases','{ '+' '.join(f'a{i}:course(id:"api-design"){{id}}' for i in range(1,13))+' }'),('limit -1','{courses(limit:-1){id}}'),('id abc','{student(id:"abc"){id}}'),('id of 20 digits','{student(id:"99999999999999999999"){id}}'),('introspection','{__schema{queryType{name}}}')]
for title,query in CASES:
    r=httpx.post(URL,json={'query':query})
    errors=r.json().get('errors')
    print(title,r.status_code,errors[0]['message'].splitlines()[0] if errors else 'data, no errors')
