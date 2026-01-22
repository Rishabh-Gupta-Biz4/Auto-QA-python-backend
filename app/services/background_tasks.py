"""Background task handlers for async operations."""

import asyncio
from typing import Callable, Any
import logging
from datetime import datetime, timedelta
from pathlib import Path

logger = logging.getLogger(__name__)


class BackgroundTaskService:
    """Service for managing background tasks."""
    
    @staticmethod
    async def run_async_task(task_func: Callable, *args: Any, **kwargs: Any) -> None:
        """
        Run an async task in the background.
        
        Args:
            task_func: Function to run
            *args: Positional arguments for the function
            **kwargs: Keyword arguments for the function
        """
        try:
            logger.info(f"Starting background task: {task_func.__name__}")
            start_time = datetime.now()
            
            if asyncio.iscoroutinefunction(task_func):
                result = await task_func(*args, **kwargs)
            else:
                result = task_func(*args, **kwargs)
            
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(f"Background task {task_func.__name__} completed in {duration:.2f}s")
            
            return result
        except Exception as e:
            logger.error(f"Background task {task_func.__name__} failed: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    async def process_file_upload(file_path: str, user_id: int) -> None:
        """
        Process uploaded file in background.
        
        Args:
            file_path: Path to uploaded file
            user_id: ID of user who uploaded the file
        """
        logger.info(f"Processing file upload: {file_path} for user {user_id}")
        await asyncio.sleep(1)
        logger.info(f"File upload processing completed: {file_path}")
    
    @staticmethod
    async def cleanup_old_uploads(max_age_days: int = 7) -> None:
        """
        Clean up old uploaded files.
        
        Args:
            max_age_days: Maximum age of files to keep in days
        """
        logger.info(f"Cleaning up uploads older than {max_age_days} days")
        upload_dir = Path("./uploads")
        
        if not upload_dir.exists():
            return
        
        cutoff_time = datetime.now() - timedelta(days=max_age_days)
        deleted_count = 0
        
        for file_path in upload_dir.rglob("*"):
            if file_path.is_file():
                file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                if file_mtime < cutoff_time:
                    try:
                        file_path.unlink()
                        deleted_count += 1
                    except Exception as e:
                        logger.error(f"Failed to delete {file_path}: {e}")
        
        logger.info(f"Cleanup completed: {deleted_count} files deleted")


background_service = BackgroundTaskService()
