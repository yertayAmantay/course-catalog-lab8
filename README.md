# Lab 8 — GraphQL Alongside REST

Advanced Web Technologies. Standalone monorepo: `backend` is based on the Lab 7 models, schema, and seed data from [course-catalog-api](https://github.com/yertayAmantay/course-catalog-api); `frontend` is a rebuilt Next.js client rather than the unavailable Lab 5 version. No changes were made to either original GitHub repository.

## 1. How to run

Requirements: Python 3.11+, PostgreSQL 16+ (or Docker Desktop), Node.js 20.9+.

Backend (PowerShell):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
docker compose up -d --wait
alembic upgrade head
Get-Content seed.sql | docker compose exec -T db psql -U catalog_app -d course_catalog -v ON_ERROR_STOP=1
alembic check
python check_db.py
fastapi dev main.py
```

On Linux/macOS use `source .venv/bin/activate`, `cp .env.example .env`, and `docker compose exec -T db psql -U catalog_app -d course_catalog -v ON_ERROR_STOP=1 < seed.sql`. Without Docker, create role `catalog_app` and a database `course_catalog` owned by it in an isolated local PostgreSQL instance, update `.env`, and run `psql -h localhost -U catalog_app -d course_catalog -v ON_ERROR_STOP=1 -f seed.sql`. The compose password is a teaching credential only. **Seed resets all catalog data; never run against production.** For a clean-slate test use a new isolated database or `docker compose down -v` only when the lab volume can safely be deleted.

REST: http://localhost:8000/docs · GraphiQL: http://localhost:8000/graphql

In a second terminal with the backend venv active:

```bash
python try_errors.py
python try_graphql.py
python try_n_plus_1.py
python try_protection.py
python flood_likes.py
python measure.py
```

Frontend (new terminal, from the repository root):

```powershell
cd frontend
Copy-Item .env.local.example .env.local
npm install
npm run dev
```

On Linux/macOS use `cp .env.local.example .env.local`. Open http://localhost:3000/my-courses and http://localhost:3000/my-courses-rest. Both use student 2. `npm run typecheck` checks the TypeScript project after install.

## 2. What changed in the API

- `services.py`: shared create student, enrollment, atomic like operations; constraint violations become `ServiceError` codes after rollback.
- `problem.py`: REST expected rule errors as RFC 9457 `application/problem+json`; FastAPI input validation still returns the original 422 JSON as specified in the main assignment.
- `graphql_api.py`: typed queries, mutations, `userErrors`, one request context/session, four request-local DataLoaders, depth/alias limits, argument validation, error masking and optional introspection.
- `counter.py`: counts SQL statements within each request; `X-SQL-Queries` header reports the result.
- REST adds `/students/{id}` and `/students/{id}/enrollments`.

## 3. Example queries

```graphql
query MyCourses($id: ID!) {
  student(id: $id) {
    name
    enrollments { id course { title credits level } }
  }
}
```
Variables: `{"id":"2"}`.

```graphql
mutation Enroll($input: EnrollInput!) {
  enroll(input: $input) { enrollment { id course { title } } userErrors { code message } }
}
```
Variables for a successful initial enrollment: `{"input":{"courseId":"web-security","studentId":"3"}}`. Repeating the same mutation should yield `enrollment: null` and `userErrors: [{"code":"ALREADY_ENROLLED","message":"Student is already enrolled in this course"}]`. Reset the teaching seed before measurements.

```graphql
mutation { likeCourse(id:"api-design") { course { id likes } userErrors { code message } } }
```

## 4. REST vs GraphQL comparison

These are **expected values from the Lab 8 handout, not measured results**. Run `measure.py` on the provided seed and replace the pending measurements with the actual output. Bytes can vary.

| Criterion | REST | GraphQL |
|---|---|---|
| Requests and rounds | 5 / 2 | 1 / 1 |
| Response bytes | Pending; handout example 1160 | Pending; handout example 339 |
| SQL queries per screen | Expected 5 | Expected 3 |
| SQL growth | Extra detail request per course | Batched relations; expected 3 for each nested test |
| Invalid query | HTTP error if invalid route/params | Inspect `errors` even when HTTP 200 |
| Duplicate enrollment | 409 Problem Details | 200 `userErrors` |
| HTTP cache | GET routes can be cached when appropriate | POST not usually cached by conventional HTTP caches |
| Expensive queries | Fixed route shape, pagination | Depth 5, aliases 10, limit 1..100, masking |

Use REST for predictable simple resources and GraphQL for nested screens where round trips and unused fields matter. DataLoader addresses database round trips, not network latency by itself.

## 5. Experiment log (reproduction plan)

No live PostgreSQL/Strawberry/Node environment was available during packaging. The observations below are expected outcomes; record actual outputs before submitting. The `.env` switches `GRAPHQL_LOADERS` and `GRAPHQL_PROTECTION` are additional educational toggles; disable protections only on the local lab server, never publicly.

| # | Experiment | Expected outcome and reason | Restore |
|---|---|---|---|
| 1 | `{course(id:"api-design"){titel}}`, `courses(is_elective:true)` | Schema validation, GraphQL errors, HTTP 200 | Correct title and isElective |
| 2 | Temporarily make `Query.course` nonnullable; query `nope` | Null propagation; error for nonnull field | Restore `CourseType \| None` |
| 3 | GET `/graphql?query=mutation...` | Mutation rejected; no side effect | Use POST |
| 4 | `GRAPHQL_LOADERS=false`, run `try_n_plus_1.py`; then `more_students.sql` and rerun | Handout: 7/7 on seed, 27/24 on 20 students. N+1 | Enable loaders; expect 3/3, reseed |
| 5 | Temporarily return flat rows from batch loader ordered by column descending | Wrong result count or silently incorrect associations | Restore groups and key order |
| 6 | `GRAPHQL_PROTECTION=false`, run protection checks and flood script; enable and repeat | Depth/aliases rejected; bad arguments readable, unexpected exceptions masked; flood blocked before SQL | Enable protection, reseed |
| 7 | `GRAPHQL_INTROSPECTION=false`, run protection checks and typo query | Introspection rejected; normal queries work, typo hints may still expose names | Restore setting true for GraphiQL |
| 8 | Typo in frontend query, remove errors check temporarily, then stop API | Explicit GraphQL error vs missing data vs network error | Restore both files and restart |

Restart server after each `.env` change. For experiments that change data, reset the seed. Run measurements only against starting data (6 courses, 3 students, 6 enrollments).

## 6. Decisions

1. The service layer knows application rules, not transport details. Both REST and GraphQL translate one shared error code, so changes do not diverge.
2. Request-local DataLoaders avoid stale cross-request caches. Batch results must follow the input keys by value and length, not the database's incidental row order.
3. Expected argument failures need readable GraphQL errors. Unanticipated exceptions should be masked instead of leaking SQL and internal details. Depth and aliases do not replace authentication or rate limiting.

## Verification and publishing status

Python syntax and package contents were checked locally when packaging; runtime integration, actual measurement numbers, experiments, and frontend build still require running the project. This is a new monorepo per request, rather than the original two-repository submission layout required by the handout. The commit history records publication in groups, not historical implementation or experimental results.

Clone this repository using:

```bash
git clone https://github.com/yertayAmantay/course-catalog-lab8.git
cd course-catalog-lab8
```
