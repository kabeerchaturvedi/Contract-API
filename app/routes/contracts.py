import os
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile

from ..config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB, UPLOAD_DIR
from ..service.document_parser import extract_text_from_file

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
    return {
        "filename": filename,
        "stored_as": unique_name,
        "text": text,
    }
