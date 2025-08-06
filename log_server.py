from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
import os
from typing import List, Dict, Any

app = FastAPI()

# Default folders
backend_log_folder = "./logs"
frontend_log_folder = "./frontend_logs"

# Log levels to capture
log_levels = ["WARNING", "ERROR", "CRITICAL", "FATAL", "Exception", "Traceback"]

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Simple Log Viewer</title>
    <style>
        body {{ font-family: monospace; background: #f4f4f4; padding: 20px; }}
        h1, h2 {{ color: #333; }}
        textarea {{ width: 100%; height: 300px; background: #222; color: #0f0; padding: 10px; border: none; }}
        form {{ margin-bottom: 30px; }}
        label {{ display: block; margin-top: 10px; }}
        input[type=text], input[type=number] {{ width: 50%; padding: 5px; }}
    </style>
</head>
<body>
    <h1>Log Viewer</h1>
    <form method="post">
        <label>Backend Log Folder:</label>
        <input type="text" name="backend" value="{backend}" required>

        <label>Frontend Log Folder:</label>
        <input type="text" name="frontend" value="{frontend}" required>

        <label>Max Files to Show (per folder):</label>
        <input type="number" name="max_files" value="{max_files}" min="1" max="10" required>

        <label>Max Lines to Show (0 = unlimited):</label>
        <input type="number" name="max_lines" value="{max_lines}" min="0" max="10000" required>

        <button type="submit">Scan Logs</button>
    </form>

    <h2>Backend Logs</h2>
    <textarea readonly>{backend_logs}</textarea>

    <h2>Frontend Logs</h2>
    <textarea readonly>{frontend_logs}</textarea>
</body>
</html>
"""

# Utility to extract log lines containing errors/warnings
def filter_logs_from_folder(folder_path: str, max_files: int = 3, max_lines: int = 500) -> str:
    if not os.path.exists(folder_path):
        return f"[Folder not found: {folder_path}]"
    if not os.path.isdir(folder_path):
        return f"[Not a directory: {folder_path}]"

    log_entries: List[str] = []
    line_count = 0
    unlimited = max_lines <= 0  # 0 or negative means unlimited
    
    files = [
        f for f in os.listdir(folder_path)
        if f.endswith(".log") or f.endswith(".txt")
    ]

    # Sort by last modified time, descending
    files = sorted(
        files,
        key=lambda f: os.path.getmtime(os.path.join(folder_path, f)),
        reverse=True
    )[:max_files]

    for filename in files:
        if not unlimited and line_count >= max_lines:
            break
            
        full_path = os.path.join(folder_path, filename)
        try:
            log_entries.append(f"\n==== {filename} ====")
            line_count += 1
            
            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if not unlimited and line_count >= max_lines:
                        break
                    if any(level in line for level in log_levels):
                        log_entries.append(line.rstrip())
                        line_count += 1
        except Exception as e:
            log_entries.append(f"[{filename}] Error reading file: {e}")
            line_count += 1

    if not unlimited and line_count >= max_lines:
        log_entries.append(f"\n[Limited to {max_lines} lines. Use max_lines=0 for unlimited.]")
    
    return "\n".join(log_entries) or "[No warnings/errors found]"

# GET: initial load
@app.get("/", response_class=HTMLResponse)
async def index():
    backend_logs = filter_logs_from_folder(backend_log_folder, max_lines=500)
    frontend_logs = filter_logs_from_folder(frontend_log_folder, max_lines=500)
    html = HTML_TEMPLATE.format(
        backend=backend_log_folder,
        frontend=frontend_log_folder,
        max_files=3,
        max_lines=500,
        backend_logs=backend_logs,
        frontend_logs=frontend_logs
    )
    return HTMLResponse(content=html)

# POST: handle form submission
@app.post("/", response_class=HTMLResponse)
async def scan_logs(request: Request):
    form = await request.form()
    backend = form.get("backend", backend_log_folder)
    frontend = form.get("frontend", frontend_log_folder)
    try:
        max_files = int(form.get("max_files", 3))
    except ValueError:
        max_files = 3
    try:
        max_lines = int(form.get("max_lines", 500))
    except ValueError:
        max_lines = 500

    backend_logs = filter_logs_from_folder(backend, max_files, max_lines)
    frontend_logs = filter_logs_from_folder(frontend, max_files, max_lines)

    html = HTML_TEMPLATE.format(
        backend=backend,
        frontend=frontend,
        max_files=max_files,
        max_lines=max_lines,
        backend_logs=backend_logs,
        frontend_logs=frontend_logs
    )
    return HTMLResponse(content=html)

# API Endpoints for Claude Code Integration
@app.get("/api/logs")
async def get_all_logs(max_files: int = 3, max_lines: int = 1000) -> Dict[str, Any]:
    """Get all logs in JSON format for Claude Code"""
    backend_logs = filter_logs_from_folder(backend_log_folder, max_files, max_lines)
    frontend_logs = filter_logs_from_folder(frontend_log_folder, max_files, max_lines)
    
    return {
        "backend_logs": backend_logs,
        "frontend_logs": frontend_logs,
        "folders": {
            "backend": backend_log_folder,
            "frontend": frontend_log_folder
        },
        "limits": {
            "max_files": max_files,
            "max_lines": max_lines
        }
    }

@app.get("/api/logs/backend")
async def get_backend_logs(max_files: int = 3, max_lines: int = 1000) -> Dict[str, Any]:
    """Get only backend logs in JSON format"""
    logs = filter_logs_from_folder(backend_log_folder, max_files, max_lines)
    return {
        "logs": logs,
        "folder": backend_log_folder,
        "limits": {
            "max_files": max_files,
            "max_lines": max_lines
        }
    }

@app.get("/api/logs/frontend") 
async def get_frontend_logs(max_files: int = 3, max_lines: int = 1000) -> Dict[str, Any]:
    """Get only frontend logs in JSON format"""
    logs = filter_logs_from_folder(frontend_log_folder, max_files, max_lines)
    return {
        "logs": logs,
        "folder": frontend_log_folder,
        "limits": {
            "max_files": max_files,
            "max_lines": max_lines
        }
    }
