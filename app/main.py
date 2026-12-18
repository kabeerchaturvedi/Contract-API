from fastapi import FastAPI
from .routes.analysis import router as analysis_router

from .database import init_db
from .routes.contracts import router as contracts_router

app = FastAPI(
    title="Contracts API",
    description="AI Powered contracts Analysis using Gemini",
    version="1.0.0",
)


@app.on_event("startup")
async def startup_event():
    init_db()  # Initialize the database and create indexes if needed


@app.get("/")
async def root():
    return {
        "app": "Contracts API",
        "version": "1.0.0",
        "endpoints": {
            "POST /contracts/upload": "Upload a PDF or TXT contract for analysis",
            "GET /contracts/": "Retrieve all uploaded contracts",
            "GET /contracts/{id}": "Retrieves the details of a specific contract by its ID",
            "POST /analysis/analyze/{contract_id}": "Analyze a specific contract using AI by its ID",
            "GET /analysis/{analysis_id}": "Retrieve the analysis results of a specific contract by its analysis ID",
            "GET /analysis/contract/{contract_id}": "Retrieve all analysis results for a specific contract by its ID",
        },
    }


app.include_router(contracts_router)
app.include_router(analysis_router)
