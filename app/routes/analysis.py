from bson import ObjectId
from fastapi import APIRouter, HTTPException

from ..config import GEMINI_API_KEY
from ..database import analysis_collection, contracts_collection
from ..service.analyze_contract import analyze_contract_with_gemini

router = APIRouter(
    prefix="/analysis",
    tags=["analysis"],
)


@router.post("/analyze/{contract_id}")
async def analyze_contract(contract_id: str):
    """
    Analyze a specific contract using AI by its ID.
    """
    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is not configured. Please set the GEMINI_API_KEY environment variable.",
        )
    contract = contracts_collection.find_one({"_id": ObjectId(contract_id)})
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found.")
    if not contract.get("text_content"):
        raise HTTPException(
            status_code=400, detail="Contract has no text content to analyze."
        )
    contracts_collection.update_one(
        {"_id": ObjectId(contract_id)}, {"$set": {"status": "analyzing"}}
    )

    result = await analyze_contract_with_gemini(contract_id, contract["text_content"])

    doc = result.model_dump()
    insert_result = analysis_collection.insert_one(doc)
    result.id = str(insert_result.inserted_id)

    contracts_collection.update_one(
        {"_id": ObjectId(contract_id)}, {"$set": {"status": "completed"}}
    )

    return {
        "message": "Contract analyzed successfully ",
        "analysis": result.model_dump(),
        "id": result.id,
    }


@router.get("/{analysis_id}")
def get_analysis(analysis_id: str):
    """Retrieve thee results of a specific analysis by ID"""
    analysis = analysis_collection.find_one({"_id": ObjectId(analysis_id)})

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"analysis": analysis}


@router.get("/")
def get_analyses():
    """List all analyses performed"""

    analyses = []
    for doc in analysis_collection.find({}):
        doc["id"] = str(doc["_id"])
        analyses.append(doc)

    return {"analyses": analyses}


@router.get("/contract/{contract_id}")
def get_analyses_for_contract(contract_id: str):
    """Get all analyses for a specific record"""
    analyses = []
    for doc in analysis_collection.find({"contract_id": contract_id}):
        doc["id"] = str(doc.pop("_id"))
        analyses.append(doc)

    return {"analyses": analyses, "total": len(analyses)}
