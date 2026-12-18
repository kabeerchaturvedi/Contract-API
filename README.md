# Contract-API

A FastAPI service for uploading PDF and TXT contracts, storing them in MongoDB, and generating contract summaries and risk analysis with Google's Gemini API.

## Requirements

- Python 3.10 or later
- Docker Desktop with Docker Compose (for the included MongoDB setup)
- A Gemini API key

## Setup

From the repository root, create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create `app\.env` with your MongoDB connection string and Gemini API key:

```dotenv
MONGO_URI=mongodb://root:your-local-password@localhost:27017/mydb?authSource=admin
GEMINI_API_KEY=your-gemini-api-key
```

`GOOGLE_AI_API_KEY` is also accepted as an alternative to `GEMINI_API_KEY`. Keep this file private; environment files are excluded from Git.

## Start MongoDB

In PowerShell, set a local root password and start the included MongoDB container:

```powershell
$env:MONGO_ROOT_PASSWORD = "your-local-password"
docker compose up -d
```

MongoDB is published on `127.0.0.1:27017`; its data is stored in the `mongodb_data` Docker volume. Stop it with:

```powershell
docker compose down
```

## Run the API

Start the development server from the repository root:

```powershell
fastapi dev app\main.py
```

The interactive Swagger UI is available at <http://127.0.0.1:8000/docs>.

## API endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/` | API metadata and endpoint list |
| `POST` | `/contracts/upload` | Upload and extract text from a PDF or TXT file (up to 10 MB) |
| `GET` | `/contracts/` | List uploaded contracts |
| `GET` | `/contracts/{contract_id}` | Retrieve one contract |
| `POST` | `/analysis/analyze/{contract_id}` | Analyze a contract with Gemini and store the result |
| `GET` | `/analysis/` | List all analyses |
| `GET` | `/analysis/{analysis_id}` | Retrieve one analysis |
| `GET` | `/analysis/contract/{contract_id}` | List analyses for a contract |

Uploaded files are stored under `uploads/`, which is excluded from Git. On startup, the app connects to MongoDB and creates the required indexes.
