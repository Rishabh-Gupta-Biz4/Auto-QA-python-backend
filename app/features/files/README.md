# File Upload Feature

This feature handles file uploads and processing using async generators for memory-efficient handling of large files.

## Endpoints

### POST `/api/v1/files/upload-and-process`

Upload and process a file line by line.

**Authentication:** Required

**Request:**

- `file`: File to upload (multipart/form-data)

**Response:**

```json
{
  "success": true,
  "message": "File processed using generator (line by line)",
  "file_path": "uploads/user-id/filename.txt",
  "stats": {
    "total_lines": 1000,
    "error_count": 5,
    "warning_count": 12
  },
  "note": "Generator read the file line by line without loading entire file in memory"
}
```

### GET `/api/v1/files/stream-file/{filename}`

Stream file content line by line.

**Authentication:** Required

**Response:** Text stream with line numbers

### POST `/api/v1/files/analyze-log`

Analyze a log file for errors and warnings.

**Authentication:** Required

**Request:**

- `file`: Log file to analyze (multipart/form-data)

**Response:**

```json
{
  "success": true,
  "message": "Log file analyzed using async generator",
  "analysis": {
    "total_lines": 5000,
    "error_count": 23,
    "warning_count": 45
  },
  "generator_info": {
    "method": "Async generator (read_large_file_async)",
    "benefit": "Memory efficient - processes line by line",
    "use_case": "Large log files, CSV files, data processing"
  }
}
```

## Features

- **Memory Efficient**: Uses async generators to process large files line by line
- **Authentication Required**: All endpoints require valid JWT token
- **File Storage**: Files stored in user-specific directories
- **Log Analysis**: Automatic detection of ERROR and WARN patterns
- **Streaming**: Real-time file content streaming
