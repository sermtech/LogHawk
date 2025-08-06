# Log Server for Claude Code

A simple FastAPI server to serve backend and frontend log files for analysis by Claude Code.

## Quick Start

1. **Start the server:**
   ```bash
   python run_loghawk.py
   ```
   Server runs on `http://127.0.0.1:8765`

2. **Configure log folders:** 
   - Backend logs: `./logs` (default)
   - Frontend logs: `./frontend_logs` (default)
   - Edit paths in `log_server.py` lines 9-10 if needed

## API Endpoints

### For Claude Code Integration

- **GET `/api/logs`** - Get all logs in JSON format
  ```bash
  # Default: 3 files, 1000 lines
  curl "http://127.0.0.1:8765/api/logs"
  
  # Custom limits
  curl "http://127.0.0.1:8765/api/logs?max_files=5&max_lines=2000"
  
  # Unlimited lines (all log content)
  curl "http://127.0.0.1:8765/api/logs?max_lines=0"
  ```

- **GET `/api/logs/backend`** - Get only backend logs
  ```bash
  curl "http://127.0.0.1:8765/api/logs/backend?max_lines=500"
  ```

- **GET `/api/logs/frontend`** - Get only frontend logs  
  ```bash
  curl "http://127.0.0.1:8765/api/logs/frontend?max_lines=500"
  ```

### Web Interface

- **GET `/`** - HTML log viewer interface with configurable limits

## Using with Claude Code

1. Start the log server
2. Use WebFetch tool in Claude Code:
   ```
   # Standard analysis
   Use WebFetch with URL: http://127.0.0.1:8765/api/logs?max_lines=1500
   Prompt: "Analyze these application logs for errors and issues"
   
   # Deep analysis (all logs)
   Use WebFetch with URL: http://127.0.0.1:8765/api/logs?max_lines=0
   Prompt: "Perform comprehensive log analysis of all error entries"
   ```

## Parameters

- `max_files`: Number of recent log files to scan (default: 3)
- `max_lines`: Maximum lines to return (default: API=1000, Web=500, 0=unlimited)

## Log Detection

Filters for these log levels:
- WARNING
- ERROR  
- CRITICAL
- FATAL
- Exception
- Traceback

Only scans `.log` and `.txt` files, sorted by modification time (newest first).

## Line Limiting Behavior

- Counts only filtered log lines (warnings/errors), not all file lines
- Includes file headers (`==== filename ====`) in line count
- Shows truncation notice when limit is reached
- Use `max_lines=0` for unlimited (all matching lines)
- Web interface allows 0-10,000 lines, API accepts any value