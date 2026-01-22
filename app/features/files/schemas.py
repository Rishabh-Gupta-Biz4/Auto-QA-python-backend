"""Pydantic schemas for file operations."""

from pydantic import BaseModel, Field
from typing import Optional


class FileUploadResponse(BaseModel):
    """Response schema for file upload."""
    
    success: bool
    message: str
    file_path: str
    stats: Optional[dict] = None
    note: Optional[str] = None


class FileStats(BaseModel):
    """File processing statistics."""
    
    total_lines: int = Field(..., description="Total number of lines in file")
    error_count: int = Field(0, description="Number of error lines found")
    warning_count: int = Field(0, description="Number of warning lines found")


class FileAnalysisResponse(BaseModel):
    """Response schema for file analysis."""
    
    success: bool
    message: str
    analysis: FileStats
    generator_info: Optional[dict] = None
