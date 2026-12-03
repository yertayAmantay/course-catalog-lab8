import httpx
# Local lab only. With protection disabled this changes the seed data.
query='mutation { '+' '.join(f'a{i}: likeCourse(id:"api-design") {{course {{likes}}}}' for i in range(1,13))+' }'
r=httpx.post('http://localhost:8000/graphql',json={'query':query})
body=r.json()
print('HTTP status:',r.status_code)
if body.get('errors'): print('error:',body['errors'][0]['message'])
else: print('likes:',[body['data'][f'a{i}']['course']['likes'] for i in range(1,13)])
print('SQL queries:',r.headers.get('x-sql-queries'))
