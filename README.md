# Contract-API

A FastAPI starter project for contract analysis.

## Current status

- `GET /` returns API metadata and the planned endpoint list.
- `GET /docs` opens the interactive Swagger UI.
- `POST /contracts/upload` accepts PDF and TXT files up to 10 MB, saves them locally, and extracts their text.
- On startup, the API connects to MongoDB and creates indexes for contract and analysis records.

MongoDB persistence for uploaded contracts and analysis, and Gemini-powered analysis, are not implemented yet.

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
fastapi dev app\main.py
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for the interactive API documentation.

## Configure MongoDB

The app loads `MONGO_URI` from `app\.env`. Set it to a MongoDB connection string for your local database, including the correct credentials and `authSource=admin` when using the Compose root account. Keep `.env` private; it is excluded from Git. Uploaded files are saved under `uploads/`, which is also excluded from Git.

## Start MongoDB

Set a local MongoDB root password in the current PowerShell session, then start the database:

```powershell
$env:MONGO_ROOT_PASSWORD = "choose-a-local-password"
docker compose up -d
```

The database is published on `127.0.0.1:27017` and its data is stored in the `mongodb_data` Docker volume.

Stop the database with:

```powershell
docker compose down
```

## Planned capabilities

- Upload PDF and TXT contracts.
- Extract document text.
- Analyze contracts with Gemini and return key clauses, risk flags, risk level, and recommendations.
- Store contracts and analysis results in MongoDB.
