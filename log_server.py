from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
import os
from pathlib import Path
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
    <title>Log Viewer with Folder Browser</title>
    <style>
        body {{ font-family: monospace; background: #f4f4f4; padding: 20px; }}
        h1, h2 {{ color: #333; }}
        textarea {{ width: 100%; height: 300px; background: #222; color: #0f0; padding: 10px; border: none; font-family: monospace; }}
        form {{ margin-bottom: 30px; background: #fff; padding: 20px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
        label {{ display: block; margin-top: 10px; font-weight: bold; }}
        input[type=text], input[type=number] {{ width: 70%; padding: 8px; border: 1px solid #ddd; border-radius: 3px; }}
        button {{ padding: 10px 20px; margin: 10px 5px 0 0; border: none; border-radius: 3px; cursor: pointer; }}
        .scan-btn {{ background: #4CAF50; color: white; }}
        .browse-btn {{ background: #2196F3; color: white; font-size: 12px; padding: 5px 10px; }}
        .folder-input-group {{ display: flex; align-items: center; gap: 10px; margin-top: 5px; }}
        .folder-browser {{ background: #f9f9f9; border: 1px solid #ddd; border-radius: 3px; padding: 10px; margin-top: 10px; max-height: 200px; overflow-y: auto; display: none; }}
        .folder-item {{ cursor: pointer; padding: 5px; border-radius: 3px; margin: 2px 0; }}
        .folder-item:hover {{ background: #e0e0e0; }}
        .folder-item.selected {{ background: #2196F3; color: white; }}
        .folder-up {{ color: #666; font-weight: bold; }}
        .folder-dir {{ color: #2196F3; }}
        .folder-path {{ background: #e0e0e0; padding: 5px; border-radius: 3px; margin-bottom: 10px; font-weight: bold; }}
    </style>
</head>
<body>
    <h1>Log Viewer with Folder Browser</h1>
    <form method="post" id="logForm">
        <label>Backend Log Folder:</label>
        <div class="folder-input-group">
            <input type="text" name="backend" id="backend" value="{backend}" required>
            <button type="button" class="browse-btn" onclick="toggleBrowser('backend')">Browse</button>
        </div>
        <div id="backend-browser" class="folder-browser"></div>

        <label>Frontend Log Folder:</label>
        <div class="folder-input-group">
            <input type="text" name="frontend" id="frontend" value="{frontend}" required>
            <button type="button" class="browse-btn" onclick="toggleBrowser('frontend')">Browse</button>
        </div>
        <div id="frontend-browser" class="folder-browser"></div>

        <label>Max Files to Show (per folder):</label>
        <input type="number" name="max_files" value="{max_files}" min="1" max="10" required>

        <label>Max Lines to Show (0 = unlimited):</label>
        <input type="number" name="max_lines" value="{max_lines}" min="0" max="10000" required>

        <button type="submit" class="scan-btn">Scan Logs</button>
    </form>

    <h2>Backend Logs</h2>
    <textarea readonly>{backend_logs}</textarea>

    <h2>Frontend Logs</h2>
    <textarea readonly>{frontend_logs}</textarea>

    <script>
        let currentBrowser = null;
        let currentPath = {{}};

        async function toggleBrowser(inputId) {{
            const browser = document.getElementById(inputId + '-browser');
            const input = document.getElementById(inputId);
            
            if (browser.style.display === 'block') {{
                browser.style.display = 'none';
                currentBrowser = null;
            }} else {{
                // Hide other browsers
                document.querySelectorAll('.folder-browser').forEach(b => b.style.display = 'none');
                
                browser.style.display = 'block';
                currentBrowser = inputId;
                
                // Initialize with current input value or current directory
                const startPath = input.value || '.';
                currentPath[inputId] = startPath;
                await loadFolder(inputId, startPath);
            }}
        }}

        async function loadFolder(browserId, path) {{
            try {{
                const response = await fetch('/api/browse?path=' + encodeURIComponent(path));
                const data = await response.json();
                
                const browser = document.getElementById(browserId + '-browser');
                browser.innerHTML = '';
                
                // Show current path
                const pathDiv = document.createElement('div');
                pathDiv.className = 'folder-path';
                pathDiv.textContent = 'Path: ' + data.current_path;
                browser.appendChild(pathDiv);
                
                // Add parent directory option (except for root)
                if (data.parent_path) {{
                    const parentItem = document.createElement('div');
                    parentItem.className = 'folder-item folder-up';
                    parentItem.textContent = '📁 .. (parent directory)';
                    parentItem.onclick = () => loadFolder(browserId, data.parent_path);
                    browser.appendChild(parentItem);
                }}
                
                // Add directories
                data.directories.forEach(dir => {{
                    const item = document.createElement('div');
                    item.className = 'folder-item folder-dir';
                    item.textContent = '📁 ' + dir;
                    item.onclick = () => {{
                        const newPath = data.current_path + '/' + dir;
                        loadFolder(browserId, newPath);
                    }};
                    browser.appendChild(item);
                }});
                
                // Add "Select this folder" button
                const selectBtn = document.createElement('button');
                selectBtn.type = 'button';
                selectBtn.className = 'scan-btn';
                selectBtn.textContent = 'Select This Folder';
                selectBtn.style.marginTop = '10px';
                selectBtn.onclick = () => {{
                    document.getElementById(browserId).value = data.current_path;
                    browser.style.display = 'none';
                }};
                browser.appendChild(selectBtn);
                
                currentPath[browserId] = data.current_path;
            }} catch (error) {{
                console.error('Error loading folder:', error);
                const browser = document.getElementById(browserId + '-browser');
                browser.innerHTML = '<div style="color: red;">Error loading folder: ' + error.message + '</div>';
            }}
        }}
    </script>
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

# Folder browsing endpoint
@app.get("/api/browse")
async def browse_folders(path: str = ".") -> Dict[str, Any]:
    """Browse filesystem for folder selection"""
    try:
        # Normalize and resolve path
        path = os.path.abspath(path)
        
        # Security check - prevent directory traversal beyond reasonable bounds
        if not os.path.exists(path) or not os.path.isdir(path):
            path = os.path.abspath(".")
        
        # Get directory contents
        directories = []
        try:
            for item in sorted(os.listdir(path)):
                item_path = os.path.join(path, item)
                if os.path.isdir(item_path) and not item.startswith('.'):
                    directories.append(item)
        except PermissionError:
            return {
                "error": "Permission denied accessing this directory",
                "current_path": path,
                "parent_path": None,
                "directories": []
            }
        
        # Get parent directory
        parent_path = None
        if path != os.path.dirname(path):  # Not at filesystem root
            parent_path = os.path.dirname(path)
        
        return {
            "current_path": path.replace("\\", "/"),  # Normalize path separators for frontend
            "parent_path": parent_path.replace("\\", "/") if parent_path else None,
            "directories": directories
        }
        
    except Exception as e:
        return {
            "error": f"Error browsing directory: {str(e)}",
            "current_path": os.path.abspath(".").replace("\\", "/"),
            "parent_path": None,
            "directories": []
        }
