# Tasks API

API REST de tarefas construída com **FastAPI**, **Pydantic**, **SQLAlchemy 2.0** e
**PostgreSQL**. Tem autenticação JWT, isolamento de dados por usuário, paginação, filtros,
migrações com Alembic, testes automatizados e ambiente Docker.

Projeto de portfólio para demonstrar desenvolvimento backend com Python e FastAPI.

## Funcionalidades

- Cadastro de usuário com e-mail único e senha protegida com Argon2.
- Login via OAuth2 password flow, devolvendo um JWT.
- CRUD de tarefas restrito ao dono de cada tarefa.
- Filtros por `status` e `priority`.
- Paginação com `limit` e `offset`.
- Validação de entrada com Pydantic v2.
- Documentação interativa em `/docs` e OpenAPI em `/openapi.json`.
- Migrações versionadas com Alembic.
- Testes de API com pytest e SQLite em memória.
- Docker Compose com API + PostgreSQL.

## Stack

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.12 |
| Framework | FastAPI |
| Validação | Pydantic v2 + pydantic-settings |
| ORM | SQLAlchemy 2.0 |
| Banco | PostgreSQL 16 (SQLite nos testes) |
| Autenticação | JWT (PyJWT) + Argon2 (pwdlib) |
| Migrações | Alembic |
| Testes | pytest + httpx |
| Qualidade | Ruff |
| Infra | Docker + Docker Compose |
| CI | GitHub Actions |

## Estrutura

```
app/
├─ main.py            # aplicação e registro dos routers
├─ config.py          # configuração via variáveis de ambiente
├─ database.py        # engine, sessão e Base
├─ models.py          # tabelas users e tasks
├─ schemas.py         # contratos de entrada e saída
├─ security.py        # hash de senha e JWT
├─ dependencies.py    # usuário autenticado
└─ routers/
   ├─ health.py
   ├─ auth.py
   └─ tasks.py
alembic/              # migrações
tests/                # testes de API
```

## Como rodar localmente

Pré-requisitos: Python 3.12, [uv](https://docs.astral.sh/uv/) e PostgreSQL (ou use só
SQLite para desenvolvimento rápido).

```bash
cp .env.example .env
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Abra <http://localhost:8000/docs>.

Sem PostgreSQL, o padrão já funciona com SQLite:

```bash
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

### Com Docker

```bash
docker compose up --build
```

A API sobe em <http://localhost:8000> depois de aplicar as migrações no PostgreSQL.

## Endpoints

| Método | Rota | Descrição | Auth |
|---|---|---|---|
| GET | `/health` | Health check | Não |
| POST | `/auth/register` | Cadastra usuário | Não |
| POST | `/auth/login` | Autentica e devolve JWT | Não |
| GET | `/auth/me` | Usuário autenticado | Sim |
| GET | `/tasks` | Lista tarefas com filtros e paginação | Sim |
| POST | `/tasks` | Cria tarefa | Sim |
| GET | `/tasks/{id}` | Busca tarefa do usuário | Sim |
| PATCH | `/tasks/{id}` | Atualiza tarefa | Sim |
| DELETE | `/tasks/{id}` | Remove tarefa | Sim |

### Exemplo com curl

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"felipe@example.com","password":"senha-forte-123"}'

TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -d "username=felipe@example.com&password=senha-forte-123" \
  | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Revisar integração","priority":"high"}'

curl "http://localhost:8000/tasks?status=todo&limit=10&offset=0" \
  -H "Authorization: Bearer $TOKEN"
```

## Testes e qualidade

```bash
uv run pytest
uv run ruff check .
```

Os testes usam SQLite em memória e sobrescrevem a dependência de banco, então não precisam
de PostgreSQL rodando. Cobrem cadastro, login, token inválido, CRUD, isolamento entre
usuários, filtros, paginação e validação.

## Decisões de projeto

- **Camadas explícitas**: routers cuidam de HTTP, schemas definem contratos, models
  cuidam da persistência e `security.py` isola hash e JWT.
- **Sem regra no banco**: `status` e `priority` são validados na borda com `Literal`, o que
  devolve 422 claro e mantém o schema simples e portátil entre PostgreSQL e SQLite.
- **Dono da tarefa sempre no filtro**: toda consulta inclui `owner_id`, evitando
  vazamento de dados entre usuários.
- **Senhas com Argon2** e segredo vindo do ambiente, nunca do código.
- **Migrations desde o início**, em vez de `create_all` em produção.
- **Testes sem banco externo** para rodar rápido no CI.

## Variáveis de ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./tasks.db` | URL do SQLAlchemy |
| `SECRET_KEY` | `dev-only-change-me` | Chave do JWT |
| `ALGORITHM` | `HS256` | Algoritmo do JWT |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Expiração do token |
| `CORS_ORIGINS` | `[]` | Origens permitidas |

Em produção, use uma `SECRET_KEY` longa e aleatória e um PostgreSQL gerenciado.

## Próximos passos

- Refresh tokens e revogação.
- Rate limiting no login.
- Testes de integração contra PostgreSQL no CI.
- Observabilidade com logs estruturados e métricas.
