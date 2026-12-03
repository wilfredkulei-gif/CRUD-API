# Task API – FastAPI, PostgreSQL and Docker

A CRUD (Create, Read, Update, Delete) task management API built with **FastAPI** and **PostgreSQL**. The application and database run in separate Docker containers using Docker Compose.

The project uses a repository pattern to separate database operations from the application logic. This makes it possible to change the database implementation without changing the API routes or service layer.

## Technologies Used

- Python 3.12
- FastAPI
- PostgreSQL 16
- SQLAlchemy
- Psycopg
- Docker
- Docker Compose
- Uvicorn

## Project Architecture

The project separates responsibilities into different layers:

- **API layer (`main.py`):** Defines HTTP endpoints and handles requests.
- **Service layer (`services/`):** Contains application and business logic.
- **Repository layer (`repositories/`):** Handles database operations.
- **Database:** PostgreSQL stores task records persistently.

The PostgreSQL repository implements the same repository interface used by the application, allowing the database implementation to be changed without modifying the API routes or service logic.

## Why PostgreSQL?

PostgreSQL is a relational database management system suitable for applications that require reliable data storage and querying.

It provides:

- Structured data storage using tables and relationships.
- SQL support for retrieving and modifying records.
- Persistent storage through Docker volumes.
- Support for concurrent database connections.
- A scalable foundation for larger applications.

## Running the Project with Docker Compose

### Prerequisites

Install the following:

- Docker Desktop
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

git clone https://github.com/wilfredkulei-gif/CRUD-API.git



### 2. Configure environment variables

Create your local `.env` file using `.env.example` as a reference.

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the database credentials and connection settings.

**Important:** Do not commit `.env` to GitHub. It contains local environment settings and database credentials.

### 3. Build and start the containers

Run:

```powershell
docker compose up -d --build
```

Docker Compose builds the API image, starts PostgreSQL, and starts the API after the database becomes healthy.

### 4. Check container status

```powershell
docker compose ps
```

The PostgreSQL container should report a healthy status, and the API container should be running.

### 5. Access the API documentation

Open:

http://localhost:8000/docs

Swagger UI provides an interactive interface for testing the API endpoints.

## API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/tasks` | Retrieve all tasks |
| GET | `/tasks/{id}` | Retrieve a task by ID |
| POST | `/tasks` | Create a task |
| PUT | `/tasks/{id}` | Update a task |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/stats` | Retrieve task statistics |
| GET | `/health` | Check application health |

Refer to Swagger UI for request schemas, query parameters, and response details.

## Database Configuration

The application connects to PostgreSQL using a database connection URL supplied through environment variables.

The API uses the database service name as its hostname when connecting from inside the Docker Compose network.

PostgreSQL data is stored in a named Docker volume mounted at:

`/var/lib/postgresql/data`

This allows database records to survive container removal and recreation

The project includes `database/init.sql`, which creates the
`tasks` table when PostgreSQL initialises a new database.

Docker Compose mounts this file into:

`/docker-entrypoint-initdb.d/init.sql`

PostgreSQL executes the script during initial database
initialisation. The SQLAlchemy models define the same table
structure for the application.

## Database Verification

You can connect directly to PostgreSQL using:

```powershell
docker compose exec db psql -U crud_user -d crud_api_db
```

List the database tables:

```sql
\dt
```

Retrieve all task records:

```sql
SELECT * FROM tasks;
```

Exit PostgreSQL:

```sql
\q
```

## Testing Data Persistence

To verify that PostgreSQL data survives container restarts:

1. Create a task using the POST endpoint in Swagger UI.
2. Retrieve the task using the GET endpoint.
3. Stop and remove the containers:

```powershell
docker compose down
```

4. Start the containers again:

```powershell
docker compose up -d
```

5. Retrieve the previously created task using its ID.

The task remains available after the restart because PostgreSQL stores its data in a named Docker volume.

**Important:** Do not use `docker compose down -v` when testing persistence because the `-v` option removes the named volumes.

## Environment and Security

- `.env` contains local environment variables and must remain untracked.
- `.env.example` provides a template for configuring the application.
- Database credentials should not be committed to the repository.
- The PostgreSQL database is accessed by the API through the internal Docker Compose network.

## Stopping the Application

To stop the application and remove its containers:

```powershell
docker compose down
```

The named PostgreSQL volume is retained unless explicitly removed.

## Project Learning Objectives

This project demonstrates practical experience with:

- Building REST APIs using FastAPI.
- Separating application logic from database operations.
- Implementing the repository pattern.
- Integrating PostgreSQL with Python.
- Configuring applications using environment variables.
- Containerizing applications with Docker.
- Orchestrating multiple services using Docker Compose.
- Persisting database data using Docker named volumes.
- Testing API endpoints and database persistence.