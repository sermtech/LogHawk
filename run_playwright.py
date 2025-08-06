#!/usr/bin/env python3
"""
Interactive Browser Log Capture with Playwright
Captures console logs, network requests, and errors while user interacts with websites
Saves logs to browser_logs/ folder for analysis with log_server.py
"""

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any

from playwright.async_api import async_playwright, Page, BrowserContext


class BrowserLogCapture:
    def __init__(self, headless: bool = False, log_dir: str = "browser_logs"):
        self.headless = headless
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Storage for captured logs
        self.console_logs: List[Dict[str, Any]] = []
        self.network_requests: List[Dict[str, Any]] = []
        self.errors: List[Dict[str, Any]] = []
        
        # Session info
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.start_time = datetime.now()
        
    def _format_timestamp(self, dt: datetime = None) -> str:
        """Format timestamp for log entries"""
        if dt is None:
            dt = datetime.now()
        return dt.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    
    def _log_level_from_type(self, console_type: str) -> str:
        """Convert Playwright console type to standard log level"""
        mapping = {
            "log": "LOG",
            "info": "INFO", 
            "warn": "WARNING",
            "warning": "WARNING",
            "error": "ERROR",
            "debug": "DEBUG",
            "trace": "TRACE"
        }
        return mapping.get(console_type.lower(), "LOG")
    
    async def setup_page_listeners(self, page: Page) -> None:
        """Setup event listeners for the page"""
        
        # Console message handler
        async def on_console(msg):
            log_entry = {
                "timestamp": self._format_timestamp(),
                "level": self._log_level_from_type(msg.type),
                "type": msg.type,
                "text": msg.text,
                "location": {
                    "url": msg.location.get("url", "") if msg.location else "",
                    "line": msg.location.get("lineNumber", 0) if msg.location else 0,
                    "column": msg.location.get("columnNumber", 0) if msg.location else 0
                }
            }
            self.console_logs.append(log_entry)
            print(f"[{log_entry['level']}] {log_entry['text']}")
        
        # Network request/response handler
        async def on_response(response):
            request = response.request
            
            # Capture failed requests and server errors
            if response.status >= 400:
                error_entry = {
                    "timestamp": self._format_timestamp(),
                    "type": "network_error",
                    "method": request.method,
                    "url": request.url,
                    "status": response.status,
                    "status_text": response.status_text
                }
                self.errors.append(error_entry)
                print(f"[ERROR] {request.method} {request.url} - {response.status} {response.status_text}")
            
            # Log all requests for analysis
            request_entry = {
                "timestamp": self._format_timestamp(),
                "method": request.method,
                "url": request.url,
                "status": response.status,
                "status_text": response.status_text,
                "headers": dict(response.headers),
                "resource_type": request.resource_type
            }
            self.network_requests.append(request_entry)
        
        # Page error handler (JavaScript errors)
        async def on_page_error(error):
            error_entry = {
                "timestamp": self._format_timestamp(),
                "type": "javascript_error", 
                "message": str(error),
                "stack": getattr(error, 'stack', '')
            }
            self.errors.append(error_entry)
            print(f"[ERROR] JavaScript Error: {error}")
        
        # Setup listeners
        page.on("console", on_console)
        page.on("response", on_response)
        page.on("pageerror", on_page_error)
    
    def save_logs(self) -> tuple[str, str]:
        """Save captured logs to files"""
        timestamp_suffix = self.session_id
        
        # Prepare combined log data
        log_data = {
            "session_info": {
                "session_id": self.session_id,
                "start_time": self.start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "total_console_messages": len(self.console_logs),
                "total_network_requests": len(self.network_requests),
                "total_errors": len(self.errors)
            },
            "console_logs": self.console_logs,
            "network_requests": self.network_requests,
            "errors": self.errors
        }
        
        # Save JSON file
        json_file = self.log_dir / f"browser_console_{timestamp_suffix}.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
        
        # Save human-readable log file
        log_file = self.log_dir / f"browser_console_{timestamp_suffix}.log"
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write(f"# LogHawk Browser Console Capture\n")
            f.write(f"# Session: {self.session_id}\n")
            f.write(f"# Total messages: {len(self.console_logs)}\n")
            f.write(f"# Captured: {self._format_timestamp()}\n\n")
            
            # Write console logs
            for entry in self.console_logs:
                f.write(f"{entry['timestamp']} [{entry['level']}] {entry['text']}\n")
            
            # Write network errors
            if self.errors:
                f.write(f"\n# Network Errors ({len(self.errors)})\n")
                for error in self.errors:
                    if error['type'] == 'network_error':
                        f.write(f"{error['timestamp']} [ERROR] {error['method']} {error['url']} - {error['status']} {error['status_text']}\n")
            
            # Write JavaScript errors
            js_errors = [e for e in self.errors if e['type'] == 'javascript_error']
            if js_errors:
                f.write(f"\n# JavaScript Errors ({len(js_errors)})\n")
                for error in js_errors:
                    f.write(f"{error['timestamp']} [ERROR] {error['message']}\n")
        
        return str(json_file), str(log_file)
    
    async def start_interactive_session(self, url: str = "https://google.com") -> None:
        """Start interactive browser session with log capture"""
        async with async_playwright() as p:
            print(f"🚀 Starting browser log capture session: {self.session_id}")
            print(f"📁 Logs will be saved to: {self.log_dir}")
            
            # Launch browser
            browser = await p.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']
            )
            
            # Create context with realistic user agent
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            page = await context.new_page()
            
            # Setup logging
            await self.setup_page_listeners(page)
            
            # Navigate to initial URL
            print(f"🌐 Navigating to: {url}")
            await page.goto(url)
            
            print("\n" + "="*60)
            print("🎯 INTERACTIVE BROWSER SESSION STARTED")
            print("="*60)
            print("• Browser window is open - interact with the website")
            print("• All console logs, network requests, and errors are being captured")
            print("• Press Ctrl+C to stop capture and save logs")
            print("• Logs will be saved to browser_logs/ folder")
            print("="*60 + "\n")
            
            try:
                # Keep the session alive - user can interact with browser
                while True:
                    await asyncio.sleep(1)
                    
            except KeyboardInterrupt:
                print("\n🛑 Stopping capture session...")
                
                # Save logs
                json_file, log_file = self.save_logs()
                
                print(f"✅ Logs saved:")
                print(f"   📄 JSON: {json_file}")
                print(f"   📄 TXT:  {log_file}")
                print(f"📊 Captured {len(self.console_logs)} console messages")
                print(f"🌐 Captured {len(self.network_requests)} network requests")
                print(f"❌ Captured {len(self.errors)} errors")
            
            finally:
                await browser.close()


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Interactive Browser Log Capture")
    parser.add_argument("--url", default="https://google.com", help="Initial URL to navigate to")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    parser.add_argument("--log-dir", default="browser_logs", help="Directory to save logs")
    
    args = parser.parse_args()
    
    # Create and start log capture
    capture = BrowserLogCapture(headless=args.headless, log_dir=args.log_dir)
    await capture.start_interactive_session(args.url)


if __name__ == "__main__":
    asyncio.run(main())