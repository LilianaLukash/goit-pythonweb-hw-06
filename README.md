# goit-pythonweb-hw-06

PostgreSQL + SQLAlchemy + Alembic + Faker.

## 1) Run Postgres in Docker

```bash
docker run --name hw06-postgres -p 5432:5432 -e POSTGRES_PASSWORD=mysecretpassword -d postgres
```

## 2) Configure environment

Create `.env` from `.env.example` and set your password / db name.

## 3) Install dependencies

```bash
poetry install --no-root
```

## 4) Migrations

```bash
poetry run alembic revision --autogenerate -m "init"
poetry run alembic upgrade head
```

## 5) Seed DB

```bash
poetry run python seed.py
```

## 6) Run selects

```bash
poetry run python my_select.py
```

