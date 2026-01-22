from typing import Generator, AsyncGenerator
import aiofiles
from pathlib import Path


def read_large_file_sync(file_path: str, chunk_size: int = 8192) -> Generator[str, None, None]:
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            yield line.strip()


async def read_large_file_async(file_path: str) -> AsyncGenerator[str, None]:
    async with aiofiles.open(file_path, mode='r', encoding='utf-8') as file:
        async for line in file:
            yield line.strip()


def read_file_chunks(file_path: str, chunk_size: int = 8192) -> Generator[str, None, None]:
    with open(file_path, 'r', encoding='utf-8') as file:
        while True:
            chunk = file.read(chunk_size)
            if not chunk:
                break
            yield chunk
