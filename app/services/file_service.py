from typing import AsyncGenerator
import aiofiles
from pathlib import Path
from app.core.config import get_settings
from app.utils.file_reader import read_large_file_async, read_large_file_sync

settings = get_settings()


class FileService:
    
    @staticmethod
    async def read_file_async(file_path: str) -> AsyncGenerator[str, None]:
        async for line in read_large_file_async(file_path):
            yield line
    
    @staticmethod
    def read_file_sync(file_path: str):
        for line in read_large_file_sync(file_path):
            yield line
    
    @staticmethod
    async def save_upload(file_content: bytes, filename: str) -> str:
        upload_dir = Path(settings.UPLOAD_PATH)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = upload_dir / filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        return str(file_path)
    
    @staticmethod
    async def process_large_log_file(file_path: str) -> dict:
        line_count = 0
        error_count = 0
        warning_count = 0
        
        async for line in read_large_file_async(file_path):
            line_count += 1
            if 'ERROR' in line.upper():
                error_count += 1
            elif 'WARNING' in line.upper():
                warning_count += 1
        
        return {
            "total_lines": line_count,
            "errors": error_count,
            "warnings": warning_count
        }


file_service = FileService()
