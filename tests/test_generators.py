import pytest
import tempfile
import os
from app.core.utils.generators import read_large_file_sync, read_file_chunks


def test_read_large_file_sync():
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("line1\nline2\nline3\n")
        temp_path = f.name
    
    try:
        lines = list(read_large_file_sync(temp_path))
        assert len(lines) == 3
        assert lines[0] == "line1"
        assert lines[1] == "line2"
        assert lines[2] == "line3"
    finally:
        os.unlink(temp_path)


def test_read_file_chunks():
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
        f.write("Hello World! This is a test file.")
        temp_path = f.name
    
    try:
        chunks = list(read_file_chunks(temp_path, chunk_size=10))
        assert len(chunks) > 0
        assert ''.join(chunks) == "Hello World! This is a test file."
    finally:
        os.unlink(temp_path)
