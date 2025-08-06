# run_logapi.py

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "log_server:app",
        host="127.0.0.1",
        port=8765,  # Change this to a high unused port if needed
        reload=True,
        log_level="debug"
    )
