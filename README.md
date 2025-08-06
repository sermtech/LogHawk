# 🦅 LogHawk - Advanced Log Analysis Platform

LogHawk is a powerful multi-technology log analysis platform designed for modern development stacks. Built for seamless integration with Claude Code and other AI tools, LogHawk provides intelligent filtering, real-time analysis, and comprehensive debugging capabilities across multiple programming languages and frameworks.

## ✨ Features

- **🔍 Multi-Technology Filtering** - Support for React, Python, Java, Node.js, Infrastructure, and more
- **👆 User Interaction Tracking** - Specialized filters for clicks, navigation, and form events  
- **🚀 Quick Presets** - Instant configuration for common debugging scenarios
- **🎯 Custom Keywords** - Regex support for advanced pattern matching
- **🌐 Modern Web Interface** - Professional accordion-style filter management
- **📡 REST API** - Full programmatic access for AI tools and automation
- **🦆 Browser Log Capture** - Interactive Playwright integration for frontend debugging

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Start LogHawk Dual-Protocol Server
```bash
python run_loghawk.py
```
- **HTTP**: `http://127.0.0.1:8765` ✅ **RECOMMENDED - Works with all clients**
- **HTTPS**: `https://127.0.0.1:8766` ⚠️ **Self-signed certificate - Limited compatibility**

### 3. Configure Log Folders
- **Backend logs**: `./logs` (default)
- **Frontend logs**: `./frontend_logs` (default)  
- **Browser logs**: `./browser_logs` (auto-generated)

## 🔧 Usage

### Web Interface
Open `http://127.0.0.1:8765` in your browser for the full-featured LogHawk interface:

- **Quick Presets**: Debug User Clicks, React Debugging, API Testing, Full Stack Web, Infrastructure
- **Filter Categories**: 8 comprehensive technology-specific filter groups
- **Custom Keywords**: Add your own patterns with regex support
- **Folder Browser**: Visual directory selection
- **Real-time Analysis**: Live filtering and preview

### API Endpoints

#### Get All Logs with Advanced Filtering
```bash
# Basic usage
curl "http://127.0.0.1:8765/api/logs"

# With technology filters
curl "http://127.0.0.1:8765/api/logs?categories=frontend_react,user_interactions&max_lines=1000"

# With custom keywords and regex
curl "http://127.0.0.1:8765/api/logs?custom_keywords=click.*button,form.*submit&use_regex=true"

# Using presets
curl "http://127.0.0.1:8765/api/logs?preset=react_debugging"
```

#### Backend/Frontend Specific
```bash
# Backend logs only
curl "http://127.0.0.1:8765/api/logs/backend?categories=backend_python"

# Frontend logs only  
curl "http://127.0.0.1:8765/api/logs/frontend?categories=frontend_react"
```

## 🎯 Filter Categories

### Core Technology Stacks
- **🔴 Core Log Levels** - FATAL, ERROR, WARNING, INFO, DEBUG, TRACE
- **👆 User Interactions** - clicks, navigation, forms, DOM events
- **⚛️ Frontend React/JS/TS** - hooks, components, browser errors
- **🐍 Backend Python** - exceptions, frameworks (Django, Flask, FastAPI)
- **☕ Backend Java/Spring** - common Java patterns and Spring errors
- **🟢 Backend Node.js** - Node-specific errors and frameworks
- **⚙️ Other Languages** - C#, PHP, Go patterns
- **🏗️ Infrastructure** - Docker, Kubernetes, databases, caching

### Quick Presets
- **Debug User Clicks** - Focus on user interaction events and navigation
- **React Debugging** - Frontend React development issues
- **API Testing** - Backend API and request/response issues
- **Full Stack Web** - Combined frontend + backend debugging  
- **Infrastructure** - DevOps and system-level monitoring

## 🔍 Interactive Browser Capture

Capture real-time browser logs while testing your application:

```bash
# Start interactive browser session
python run_playwright.py --url https://yourapp.com

# Headless capture
python run_playwright.py --headless --url https://yourapp.com
```

Browser logs are automatically saved to `browser_logs/` and integrated with LogHawk analysis.

## 🤖 Claude Code Integration

LogHawk is optimized for AI-powered log analysis:

### ⚠️ WebFetch Compatibility Issue
**IMPORTANT**: Claude Code's WebFetch tool has SSL compatibility issues:
- **HTTP URLs**: Auto-upgraded to HTTPS, causing protocol mismatch
- **HTTPS URLs**: Rejects self-signed certificates

### Recommended Solutions:
```bash
# Use Bash tool with curl (WORKS PERFECTLY)
curl "http://127.0.0.1:8765/api/logs?preset=full_stack_web&max_lines=2000"

# Or use browser directly
# Open: http://127.0.0.1:8765
```

## 🛠️ Port Management

Use the built-in port management utility:

```bash
# Check LogHawk server status
python kill_ports.py status

# Start LogHawk server
python kill_ports.py start

# Restart LogHawk server  
python kill_ports.py restart

# Force kill processes on port 8765
python kill_ports.py kill --force
```

## 📝 Configuration

### API Parameters
- `max_files` - Number of recent log files to scan (default: 3, max: 20)
- `max_lines` - Maximum lines to return (default: 1000, 0=unlimited)
- `categories` - Comma-separated filter categories
- `custom_keywords` - Comma-separated custom patterns
- `preset` - Quick preset configuration
- `use_regex` - Enable regex pattern matching

### Log Detection
LogHawk automatically detects and filters important log levels:
- Standard levels: WARNING, ERROR, CRITICAL, FATAL
- Exception patterns: Exception, Traceback, Stack traces
- Technology-specific patterns: 100+ predefined keywords
- File types: `.log`, `.txt`, `.json` files
- Sorting: By modification time (newest first)

## 🏗️ Architecture

LogHawk is built with:
- **FastAPI** - High-performance async web framework
- **Uvicorn** - ASGI server for production deployment
- **Playwright** - Browser automation and log capture
- **Modern JavaScript** - Interactive web interface
- **Responsive CSS** - Professional cross-platform UI

## 📄 License

MIT License - Built for developers, by developers.

---

**LogHawk** - Advanced Multi-Technology Log Analysis Platform  
🦅 *Soaring above your logs, spotting issues with precision*