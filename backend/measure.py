import asyncio
import httpx
API='http://localhost:8000'
MY_COURSES='query MyCourses($id:ID!){student(id:$id){name enrollments{id course{title credits level}}}}'
async def rest(client):
    first=await asyncio.gather(client.get('/students/2'),client.get('/students/2/enrollments'))
    for r in first: r.raise_for_status()
    second=await asyncio.gather(*(client.get('/courses/'+item['courseId']) for item in first[1].json()))
    return [*first,*second],2
async def graphql(client):
    r=await client.post('/graphql',json={'query':MY_COURSES,'variables':{'id':'2'}})
    r.raise_for_status()
    if r.json().get('errors'): raise RuntimeError(r.json()['errors'])
    return [r],1
async def main():
    print('Version   Requests Rounds Bytes SQL queries')
    async with httpx.AsyncClient(base_url=API) as c:
        for name,run in [('REST',rest),('GraphQL',graphql)]:
            responses,rounds=await run(c)
            for r in responses: r.raise_for_status()
            print(f'{name:<9} {len(responses):<8} {rounds:<6} {sum(len(r.content) for r in responses):<5} {sum(int(r.headers["x-sql-queries"]) for r in responses)}')
if __name__=='__main__': asyncio.run(main())
