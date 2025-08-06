# LogHawk Integration Guide for Claude Code

## What is LogHawk?
LogHawk is an intelligent log analysis platform that filters and analyzes logs from multiple technologies (React, Python, Java, Node.js, infrastructure). It reads log files from configured directories and provides smart filtering by error types, user interactions, technology-specific patterns, and custom keywords. Use it to debug applications, monitor systems, analyze user behavior, and identify issues across full-stack applications.

**Key capabilities**: Multi-technology filtering, regex pattern matching, preset configurations, persistent path management, browser log capture integration.

## Connection & Compatibility
- **HTTP**: `http://127.0.0.1:8765` ✅ **Use this - WebFetch has SSL issues**  
- **HTTPS**: `https://127.0.0.1:8766` ⚠️ **WebFetch rejects self-signed certs**

**✅ Always use curl**: `curl "http://127.0.0.1:8765/api/logs"`

## Essential Workflow

**1. Check current paths FIRST** (paths may be user-configured):
```bash
curl "http://127.0.0.1:8765/api/paths"
```

**2. Use current paths by default** (only change if user specifies different directories):
```bash
curl "http://127.0.0.1:8765/api/logs?preset=full_stack_web"
```

**3. Update paths only when user requests different directories**:
```bash
curl -X POST "http://127.0.0.1:8765/api/paths" -d "backend=./user_specified_path"
```

## Core Endpoints

### Path Management
```bash
GET  /api/paths                    # Check current backend/frontend paths
POST /api/paths                    # Update paths (JSON or form data)
```

### Log Analysis (uses configured paths)
```bash
GET /api/logs                      # Both backend & frontend logs
GET /api/logs/backend              # Backend only  
GET /api/logs/frontend             # Frontend only
GET /api/browse?path=./logs        # Browse directories
```

## Key Parameters
- **categories**: `core_levels`, `user_interactions`, `frontend_react`, `backend_python`, `backend_java`, `backend_nodejs`, `backend_other`, `infrastructure`
- **preset**: `debug_user_clicks`, `react_debugging`, `api_testing`, `full_stack_web`, `infrastructure_monitoring`
- **custom_keywords**: `error,timeout,failed` (comma-separated)
- **use_regex**: `true` for pattern matching
- **max_files**: `3` (default), increase for broader search
- **max_lines**: `1000` (default), `0` for unlimited

## Quick Reference Examples

**Technology-specific debugging**:
```bash
curl "http://127.0.0.1:8765/api/logs?categories=frontend_react,user_interactions&max_lines=2000"
curl "http://127.0.0.1:8765/api/logs/backend?categories=backend_python,core_levels"
```

**Using presets**:
```bash
curl "http://127.0.0.1:8765/api/logs?preset=react_debugging"
curl "http://127.0.0.1:8765/api/logs?preset=full_stack_web&max_lines=0"
```

**Pattern matching**:
```bash
curl "http://127.0.0.1:8765/api/logs?custom_keywords=error.*timeout,failed.*connection&use_regex=true"
```

**Multi-environment workflow**:
```bash
# Switch to production logs
curl -X POST "http://127.0.0.1:8765/api/paths" -d "backend=./prod_logs"
curl "http://127.0.0.1:8765/api/logs?preset=infrastructure_monitoring"

# Switch back to dev logs  
curl -X POST "http://127.0.0.1:8765/api/paths" -d "backend=./dev_logs"
```

## Response Format
```json
{
  "backend_logs": "filtered log content with statistics",
  "frontend_logs": "filtered log content with statistics", 
  "folders": {"backend": "./current_path", "frontend": "./current_path"},
  "filters": {"categories": [...], "preset": "...", "use_regex": false},
  "limits": {"max_files": 3, "max_lines": 1000}
}
```

## Filter Categories & Keywords

**Core Levels**: `FATAL`, `ERROR`, `CRITICAL`, `WARN`, `WARNING`, `INFO`, `DEBUG`, `TRACE`

**User Interactions**: `click`, `button`, `form`, `submit`, `navigation`, `router`, `validation`, `addEventListener`

**Frontend React/JS**: `useEffect`, `useState`, `Hook`, `render`, `TypeError`, `Promise`, `async`, `CORS`, `404`, `500`, `timeout`

**Backend Python**: `Traceback`, `Exception`, `ImportError`, `AttributeError`, `django`, `flask`, `fastapi`

**Backend Node.js**: `ECONNREFUSED`, `ENOTFOUND`, `UnhandledPromiseRejection`, `express`, `mongodb`

**Infrastructure**: `container`, `pod`, `crash`, `OOMKilled`, `slow query`, `deadlock`, `memory usage`

## Troubleshooting

**Connection**: Start server with `python run_loghawk.py`
**No logs**: Check paths with `curl "http://127.0.0.1:8765/api/paths"`
**Wrong paths**: Update with `curl -X POST "http://127.0.0.1:8765/api/paths" -d "backend=./correct_path"`
**No matches**: Try `preset=full_stack_web` or broader categories like `core_levels`

## Key Behaviors
- **Path Persistence**: Paths persist across API calls until changed or server restart
- **Default Paths**: `./logs` for both backend/frontend if not configured
- **File Types**: Supports `.log`, `.txt`, `.json` files
- **Sorting**: Most recent files first, up to max_files limit