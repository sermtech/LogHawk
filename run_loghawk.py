# LogHawk Application Server
# Entry point for LogHawk - Advanced Log Analysis Platform

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "log_server:app",
        host="127.0.0.1",
        port=8765,
        log_level="info"
    )