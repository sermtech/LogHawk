# Advanced Log Analyzer Integration Guide for Claude Code

## Connection Information
- **HTTP**: `http://127.0.0.1:8765` ✅ **RECOMMENDED - Works with all clients**
- **HTTPS**: `https://127.0.0.1:8766` ⚠️ **Self-signed certificate - Limited compatibility**
- **Stateless**: No settings persistence, all configuration via URL parameters
- **Multi-Technology**: Supports React, Python, Java, Node.js, Infrastructure debugging

### ⚠️ WebFetch Compatibility Issue
**IMPORTANT**: Claude Code's WebFetch tool currently has SSL compatibility issues with both:
- HTTP URLs (auto-upgraded to HTTPS causing protocol mismatch)
- HTTPS URLs (rejects self-signed certificates)

**Alternative Solutions:**
1. **Use curl directly**: `curl http://127.0.0.1:8765/api/logs`
2. **Browser access**: Open `http://127.0.0.1:8765` in web browser
3. **Direct API testing**: Use Postman, Insomnia, or similar tools

## Core Endpoints

### 1. All Logs (Recommended)
```
GET http://127.0.0.1:8765/api/logs?max_files=3&max_lines=1000
```
**Use**: Get both backend and frontend logs with advanced filtering
**Advanced Parameters**:
- `categories` - Filter categories: `core_levels`, `user_interactions`, `frontend_react`, `backend_python`, `backend_java`, `backend_nodejs`, `backend_other`, `infrastructure`
- `custom_keywords` - Comma-separated custom keywords or patterns
- `preset` - Quick presets: `debug_user_clicks`, `react_debugging`, `api_testing`, `full_stack_web`, `infrastructure_monitoring`
- `use_regex` - Enable regex pattern matching (true/false)
- `max_files` (default: 3) - Maximum files to read per folder
- `max_lines` (default: 1000) - Maximum lines to return, 0 for unlimited

### 2. Backend Only
```
GET http://127.0.0.1:8765/api/logs/backend?categories=backend_python&max_lines=1000
```
**Use**: Server-side logs only (supports same filtering parameters)

### 3. Frontend Only
```
GET http://127.0.0.1:8765/api/logs/frontend?categories=frontend_react,user_interactions
```
**Use**: Client-side logs only (supports same filtering parameters)

### 4. Folder Browser
```
GET http://127.0.0.1:8765/api/browse?path=./logs
```
**Use**: Browse filesystem for log folder discovery

## Filter Categories

### Core Log Levels
`FATAL`, `ERROR`, `CRITICAL`, `WARN`, `WARNING`, `INFO`, `DEBUG`, `TRACE`, `EMERGENCY`, `ALERT`, `NOTICE`

### User Interactions & Events  
`click`, `mousedown`, `mouseup`, `button`, `submit`, `form`, `navigation`, `router`, `popstate`, `validation`, `addEventListener`, `monitorEvents`, `breadcrumb`, `user journey`, `session`, `page view`, `rage click`, `performance`, `loading`

### Frontend - React/JS/TS
`componentDidCatch`, `Error Boundary`, `useEffect`, `useState`, `Hook`, `render`, `TypeError`, `ReferenceError`, `Promise`, `async`, `await`, `NetworkError`, `CORS`, `404`, `500`, `timeout`, `userEvent`, `fireEvent`, `jest`, `cypress`, `playwright`

### Backend - Python
`Traceback`, `Exception`, `ImportError`, `AttributeError`, `KeyError`, `ValueError`, `django`, `flask`, `fastapi`, `sqlalchemy`

### Backend - Java/Spring
`NullPointerException`, `SQLException`, `RuntimeException`, `Bean`, `Autowired`, `Component`, `Service`, `SpringBoot`, `Hibernate`

### Backend - Node.js
`ECONNREFUSED`, `ENOTFOUND`, `UnhandledPromiseRejection`, `process.exit`, `express`, `mongodb`, `mysql`, `redis`

### Infrastructure & DevOps
`container`, `image`, `pod`, `deployment`, `crash`, `OOMKilled`, `slow query`, `connection timeout`, `deadlock`, `memory usage`, `load balancer`, `ssl`, `dns`

## Quick Presets

### Debug User Clicks
```
GET http://127.0.0.1:8765/api/logs?preset=debug_user_clicks
```
Focus on user interaction events, clicks, forms, navigation

### React Debugging  
```
GET http://127.0.0.1:8765/api/logs?preset=react_debugging
```
React hooks, rendering issues, component errors

### API Testing
```
GET http://127.0.0.1:8765/api/logs?preset=api_testing
```
Backend API calls, request/response issues

### Full Stack Web
```
GET http://127.0.0.1:8765/api/logs?preset=full_stack_web
```
Combined frontend + backend debugging

### Infrastructure Monitoring
```
GET http://127.0.0.1:8765/api/logs?preset=infrastructure_monitoring
```
System-level issues, containers, databases

## Response Format
```json
{
  "backend_logs": "filtered log content with match statistics",
  "frontend_logs": "filtered log content with match statistics", 
  "folders": {
    "backend": "./logs",
    "frontend": "./frontend_logs"
  },
  "filters": {
    "categories": ["core_levels", "user_interactions"],
    "custom_keywords": ["button", "click"],
    "preset": "debug_user_clicks",
    "use_regex": false
  },
  "limits": {
    "max_files": 3,
    "max_lines": 1000
  }
}
```

## Advanced Usage Examples

### Technology-Specific Debugging
```
# React Development Issues
WebFetch: http://127.0.0.1:8765/api/logs?categories=frontend_react,user_interactions&max_lines=2000
Prompt: "Analyze React component errors and user interaction issues"

# Python Backend Problems  
WebFetch: http://127.0.0.1:8765/api/logs?categories=backend_python,core_levels
Prompt: "Review Python backend exceptions and critical errors"

# Full Stack Investigation
WebFetch: http://127.0.0.1:8765/api/logs?preset=full_stack_web&max_lines=0
Prompt: "Comprehensive analysis of full-stack application issues"
```

### User Interaction Tracking
```
# Track User Journey Issues
WebFetch: http://127.0.0.1:8765/api/logs?categories=user_interactions&custom_keywords=click,navigation,form
Prompt: "Analyze user interaction patterns leading to errors"

# Form Submission Problems
WebFetch: http://127.0.0.1:8765/api/logs?custom_keywords=form,submit,validation,required&use_regex=true
Prompt: "Debug form submission and validation issues"
```

### Advanced Pattern Matching
```
# Regex Patterns for Complex Searches
WebFetch: http://127.0.0.1:8765/api/logs?custom_keywords=error.*user.*session,timeout.*connection&use_regex=true
Prompt: "Find complex error patterns involving user sessions and timeouts"

# Multi-Category Filtering
WebFetch: http://127.0.0.1:8765/api/logs?categories=core_levels,infrastructure,backend_nodejs&max_files=5
Prompt: "Analyze critical system and Node.js backend issues"
```

### Performance and Infrastructure
```
# Infrastructure Issues
WebFetch: http://127.0.0.1:8765/api/logs?preset=infrastructure_monitoring&max_lines=3000
Prompt: "Identify infrastructure bottlenecks and system issues"

# Database and Caching Problems
WebFetch: http://127.0.0.1:8765/api/logs?custom_keywords=slow query,deadlock,redis,mongodb,cache miss
Prompt: "Analyze database performance and caching issues"
```

## Best Practices for Claude Code Integration

### 1. Start Broad, Then Narrow
```
# First: General overview
WebFetch: http://127.0.0.1:8765/api/logs?preset=full_stack_web&max_lines=500

# Then: Focus on specific technology
WebFetch: http://127.0.0.1:8765/api/logs?categories=frontend_react&max_lines=0
```

### 2. Use Presets for Common Scenarios
- Use `debug_user_clicks` for UX debugging
- Use `react_debugging` for frontend component issues  
- Use `api_testing` for backend API problems
- Use `infrastructure_monitoring` for system issues

### 3. Combine Filtering Methods
```
# Preset + Custom Keywords
WebFetch: http://127.0.0.1:8765/api/logs?preset=react_debugging&custom_keywords=performance,slow
```

### 4. Leverage Regex for Complex Patterns
```
# Find error sequences
WebFetch: http://127.0.0.1:8765/api/logs?custom_keywords=error.*followed.*by.*crash&use_regex=true
```

## Troubleshooting

### Connection Issues
- **Connection refused**: Start server with `python run_loghawk.py`
- **SSL/HTTPS errors with WebFetch**: Use curl or browser instead (see compatibility issue above)
- **Port busy**: Use `python kill_ports.py restart` or change ports in `run_loghawk.py`
- **HTTPS certificate warnings**: Expected with self-signed certificates, use `-k` flag with curl

### Data Issues  
- **No logs**: Check if log directories `./logs` and `./frontend_logs` exist
- **Too much data**: Use `max_lines` parameter or specific categories to limit output
- **No matches**: Try broader categories or check custom keyword spelling

### Filter Issues
- **Invalid regex**: Server falls back to simple string matching for invalid patterns
- **No category matches**: Verify category names match available options
- **Preset not working**: Check preset name spelling (case-sensitive)

## Server Setup
```bash
# Start dual-protocol servers (HTTP + HTTPS)
python run_loghawk.py

# Kill and restart servers  
python kill_ports.py restart

# Check server status
python kill_ports.py status

# Manual testing
curl http://127.0.0.1:8765/api/logs          # HTTP (works with all clients)  
curl -k https://127.0.0.1:8766/api/logs      # HTTPS (self-signed certificate)
```

## Features
- **Multi-Technology Support**: React, Python, Java, Node.js, Infrastructure debugging
- **Advanced Filtering**: 8 categories with 100+ keywords, regex support, quick presets
- **User Interaction Tracking**: Specialized keywords for debugging user actions
- **Stateless**: No configuration files or persistence needed
- **Fast**: Efficient filtering with configurable limits
- **Flexible**: Mix and match categories, keywords, and presets

---
*Advanced Log Analyzer reads from `./logs`, `./frontend_logs`, and `./browser_logs` directories by default. Supports `.log`, `.txt`, and `.json` files.*