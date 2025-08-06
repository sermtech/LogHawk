# LogHawk Integration Guide for Claude Code

## Connection Information
- **HTTP**: `http://127.0.0.1:8765` (only available protocol)
- **Stateless**: No settings persistence, all configuration via URL parameters

## Core Endpoints

### 1. All Logs
```
GET http://127.0.0.1:8765/api/logs?max_files=3&max_lines=1000
```
**Use**: Get both backend and frontend logs
**Parameters**:
- `max_files` (default: 3) - Maximum files to read per folder
- `max_lines` (default: 1000) - Maximum lines to return, 0 for unlimited

### 2. Backend Only
```
GET http://127.0.0.1:8765/api/logs/backend?max_files=3&max_lines=1000
```
**Use**: Server-side logs only

### 3. Frontend Only
```
GET http://127.0.0.1:8765/api/logs/frontend?max_files=3&max_lines=1000
```
**Use**: Client-side logs only

## Log Filtering
**Built-in Keywords**: WARNING, ERROR, CRITICAL, FATAL, Exception, Traceback

## Response Format
```json
{
  "backend_logs": "filtered log content",
  "frontend_logs": "filtered log content", 
  "folders": {
    "backend": "./logs",
    "frontend": "./frontend_logs"
  },
  "limits": {
    "max_files": 3,
    "max_lines": 1000
  }
}
```

## Usage Examples

### General Error Analysis
```
WebFetch: http://127.0.0.1:8765/api/logs?max_lines=1500
Prompt: "Analyze these logs for critical errors requiring immediate attention"
```

### Backend Investigation
```
WebFetch: http://127.0.0.1:8765/api/logs/backend?max_lines=0
Prompt: "Review all backend errors and exceptions"
```

### Quick Overview
```
WebFetch: http://127.0.0.1:8765/api/logs?max_files=1&max_lines=100
Prompt: "Show recent critical issues from latest log files"
```

## Troubleshooting

### Connection Issues
- **Connection refused**: Start server with `python run_logapi.py`
- **Port busy**: Change port in `run_logapi.py`

### Data Issues
- **No logs**: Check if log directories `./logs` and `./frontend_logs` exist
- **Too much data**: Use `max_lines` parameter to limit output

## Server Setup
```bash
python run_logapi.py    # Start HTTP server on port 8765
```

## Features
- **Stateless**: No configuration files or persistence
- **Simple**: Pure HTTP API with URL parameters
- **Fast**: No caching complexity or file I/O overhead
- **Reliable**: Single process, no reload mechanisms

---
*LogHawk reads from `./logs` and `./frontend_logs` directories by default.*