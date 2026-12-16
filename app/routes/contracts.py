import os
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile

from ..config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB, UPLOAD_DIR
from ..database import contracts_collection
from ..service.document_parser import extract_text_from_file
from .models import Contract

router = APIRouter(
    prefix="/contracts",
    tags=["contracts"],
)


@router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):
    """Upload PDF or TXT contract for analysis"""
    filename = file.filename or ""
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF and TXT files are allowed.",
        )
    content = await file.read()

    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400, detail="File size exceeds the maximum limit of 10 MB."
        )
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)
    with open(file_path, "wb") as f:
        f.write(content)

    parsed = extract_text_from_file(file_path)
    text = parsed["text"] if isinstance(parsed, dict) else parsed
    page_count = int(parsed.get("page_count", 1)) if isinstance(parsed, dict) else 1
    word_count = (
        int(parsed.get("word_count", len(text.split())))
        if isinstance(parsed, dict)
        else len(text.split())
    )

    contract_data = Contract(
        filename=unique_name,
        original_name=filename,
        text_content=text,
        page_count=page_count,
        word_count=word_count,
    )

    result = contracts_collection.insert_one(contract_data.model_dump(exclude={"id"}))
    contract_data.id = str(result.inserted_id)
    return {
        "message": "File uploaded and processed successfully",
        "contract": contract_data.model_dump(),
        "contract_id": contract_data.id,
    }


@router.get("/")
async def get_contracts():
    """Retrieve all uploaded contracts"""
    contracts = []
    for contract in contracts_collection.find({}, {"text_content": 0}):
        contract["id"] = str(contract.pop("_id"))
        contract = Contract(**contract)
        contracts.append(contract.model_dump())
    return {"contracts": contracts}


@router.get("/{contract_id}")
async def get_contract(contract_id: str):
    """Retrieve the details of a specific contract by its ID"""
    from bson import ObjectId

    """Need to convert the contract_id to ObjectId before querying the database. """
    contract = contracts_collection.find_one({"_id": ObjectId(contract_id)})
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    contract["id"] = str(contract.pop("_id"))
    contract = Contract(**contract)
    return {"contract": contract.model_dump()}
