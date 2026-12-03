import httpx
URL='http://localhost:8000/graphql'
for title,query in [('students → enrollments → course','{ students { name enrollments { course { title } } } }'),('enrollments → course, student','{ enrollments { id course { title } student { name } } }')]:
    response=httpx.post(URL,json={'query':query})
    response.raise_for_status()
    body=response.json()
    if body.get('errors'): raise RuntimeError(body['errors'])
    print(f'{title}: rows: {len(next(iter(body["data"].values())))} SQL queries: {response.headers["x-sql-queries"]}')
