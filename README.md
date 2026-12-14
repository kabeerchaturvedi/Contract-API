# Contract-API

A FastAPI starter project for contract analysis. The current API provides a root endpoint and interactive API documentation; contract upload, analysis, and persistence are planned features.

## Current status

- `GET /` returns API metadata and the planned endpoint list.
- `GET /docs` opens the interactive Swagger UI.
- Docker Compose can start a local MongoDB instance.

Contract file uploads, text extraction, Gemini analysis, and MongoDB-backed API routes are not implemented yet.

## Requirements

- Python 3.10 or later
- Docker Desktop with Docker Compose

## Run the API

From the repository root, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the development server:

```powershell
python -m uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for the interactive API documentation.

## Start MongoDB

Set a local MongoDB root password in the current PowerShell session, then start the database:

```powershell
$env:MONGO_ROOT_PASSWORD = "choose-a-local-password"
docker compose up -d
```

The database is published on `127.0.0.1:27017` and its data is stored in the `mongodb_data` Docker volume. The API does not connect to MongoDB yet.

Stop the database with:

```powershell
docker compose down
```

## Planned capabilities

- Upload PDF and TXT contracts.
- Extract document text.
- Analyze contracts with Gemini and return key clauses, risk flags, risk level, and recommendations.
- Store contracts and analysis results in MongoDB.
