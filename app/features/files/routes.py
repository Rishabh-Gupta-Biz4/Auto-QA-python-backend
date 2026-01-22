from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import StreamingResponse
from app.features.auth.dependencies import get_current_user
from app.services import file_service
from app.models.user import User
import os
from pathlib import Path

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload-and-process", summary="Upload and process large file (Generator Demo)")
async def upload_and_process_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Demo endpoint showcasing generator functionality.
    Uploads a file and processes it line by line using generators.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    content = await file.read()
    file_path = await file_service.save_upload(content, file.filename)
    
    stats = await file_service.process_large_log_file(file_path)
    
    return {
        "success": True,
        "message": "File processed using generator (line by line)",
        "file_path": file_path,
        "stats": stats,
        "note": "Generator read the file line by line without loading entire file in memory"
    }


@router.get("/stream-file/{filename}", summary="Stream file line by line (Generator Demo)")
async def stream_file_lines(
    filename: str,
    current_user: User = Depends(get_current_user)
):
    """
    Demo endpoint that streams file content line by line using async generator.
    Shows real-time streaming capability.
    """
    upload_dir = Path("./uploads")
    file_path = upload_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    async def generate_lines():
        line_number = 0
        async for line in file_service.read_file_async(str(file_path)):
            line_number += 1
            yield f"Line {line_number}: {line}\n"
    
    return StreamingResponse(
        generate_lines(),
        media_type="text/plain",
        headers={"X-Generator-Demo": "Streaming line by line"}
    )


@router.post("/analyze-log", summary="Analyze log file (Generator Demo)")
async def analyze_log_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Demo: Upload log file and analyze it using generator.
    Counts errors, warnings without loading entire file in memory.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    content = await file.read()
    file_path = await file_service.save_upload(content, file.filename)
    
    analysis = await file_service.process_large_log_file(file_path)
    
    try:
        os.remove(file_path)
    except:
        pass
    
    return {
        "success": True,
        "message": "Log file analyzed using async generator",
        "analysis": analysis,
        "generator_info": {
            "method": "Async generator (read_large_file_async)",
            "benefit": "Memory efficient - processes line by line",
            "use_case": "Large log files, CSV files, data processing"
        }
    }
