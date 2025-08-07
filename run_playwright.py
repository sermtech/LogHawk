#!/usr/bin/env python3
"""
Interactive Browser Log Capture with Playwright
Captures console logs, network requests, and errors while user interacts with websites
Saves logs to browser_logs/ folder for analysis with log_server.py
"""

import asyncio
import json
import os
import signal
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

from playwright.async_api import async_playwright, Page, BrowserContext


class BrowserLogCapture:
    def __init__(self, headless: bool = False, log_dir: str = "browser_logs", dry_run: bool = False):
        self.headless = headless
        self.log_dir = Path(log_dir)
        self.dry_run = dry_run
        
        # Only create directory if not in dry-run mode
        if not dry_run:
            self.log_dir.mkdir(exist_ok=True)
        
        # Storage for captured logs
        self.console_logs: List[Dict[str, Any]] = []
        self.network_requests: List[Dict[str, Any]] = []
        self.errors: List[Dict[str, Any]] = []
        
        # Session info
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.start_time = datetime.now()
        self.logs_saved = False
        self.should_exit = False
        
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
    
    def save_logs(self, force_save: bool = False) -> Tuple[Optional[str], Optional[str], Dict[str, int]]:
        """Save captured logs to files or return statistics if dry-run mode
        
        Args:
            force_save: Save even in dry-run mode if True
            
        Returns:
            Tuple of (json_file_path, log_file_path, statistics)
            File paths are None in dry-run mode unless force_save=True
        """
        if self.logs_saved and not force_save:
            return None, None, {}
            
        timestamp_suffix = self.session_id
        
        # Prepare statistics
        stats = {
            "total_console_messages": len(self.console_logs),
            "total_network_requests": len(self.network_requests),
            "total_errors": len(self.errors),
            "javascript_errors": len([e for e in self.errors if e['type'] == 'javascript_error']),
            "network_errors": len([e for e in self.errors if e['type'] == 'network_error'])
        }
        
        # If dry-run mode and not forcing save, just return statistics
        if self.dry_run and not force_save:
            return None, None, stats
        
        # Prepare combined log data
        log_data = {
            "session_info": {
                "session_id": self.session_id,
                "start_time": self.start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                **stats
            },
            "console_logs": self.console_logs,
            "network_requests": self.network_requests,
            "errors": self.errors
        }
        
        # Ensure log directory exists
        self.log_dir.mkdir(exist_ok=True)
        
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
                f.write(f"\n# Network Errors ({stats['network_errors']})\n")
                for error in self.errors:
                    if error['type'] == 'network_error':
                        f.write(f"{error['timestamp']} [ERROR] {error['method']} {error['url']} - {error['status']} {error['status_text']}\n")
            
            # Write JavaScript errors
            if stats['javascript_errors'] > 0:
                f.write(f"\n# JavaScript Errors ({stats['javascript_errors']})\n")
                for error in self.errors:
                    if error['type'] == 'javascript_error':
                        f.write(f"{error['timestamp']} [ERROR] {error['message']}\n")
        
        self.logs_saved = True
        return str(json_file), str(log_file), stats
    
    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            print(f"\n[STOP] Received signal {signum}, initiating graceful shutdown...")
            self.should_exit = True
        
        # Handle common termination signals
        signal.signal(signal.SIGINT, signal_handler)  # Ctrl+C
        if hasattr(signal, 'SIGTERM'):
            signal.signal(signal.SIGTERM, signal_handler)  # Termination
    
    def _get_user_choice(self) -> str:
        """Get user choice for saving logs when exiting
        
        Returns:
            'y' for yes, 'n' for no, 'd' for dry-run stats only
        """
        if self.dry_run:
            return 'd'  # Always show stats in dry-run mode
            
        while True:
            try:
                choice = input("\n[SAVE] Save captured logs? (y)es/(n)o/(d)ry-run stats: ").lower().strip()
                if choice in ['y', 'yes', '']:
                    return 'y'
                elif choice in ['n', 'no']:
                    return 'n'
                elif choice in ['d', 'dry', 'dry-run', 'stats']:
                    return 'd'
                else:
                    print("Please enter 'y', 'n', or 'd'")
            except (EOFError, KeyboardInterrupt):
                print("\nDefaulting to save logs...")
                return 'y'
    
    def _display_session_stats(self, stats: Dict[str, int]):
        """Display session statistics"""
        print(f"\n[STATS] Session Statistics:")
        print(f"   Console messages: {stats['total_console_messages']}")
        print(f"   Network requests: {stats['total_network_requests']}")
        print(f"   JavaScript errors: {stats['javascript_errors']}")
        print(f"   Network errors: {stats['network_errors']}")
        print(f"   Total errors: {stats['total_errors']}")
    
    async def start_interactive_session(self, url: str = "https://google.com") -> None:
        """Start interactive browser session with log capture"""
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        async with async_playwright() as p:
            print(f"[START] Browser log capture session: {self.session_id}")
            if self.dry_run:
                print(f"[DRY-RUN] Logs will NOT be saved to disk")
            else:
                print(f"[LOGS] Will be saved to: {self.log_dir}")
            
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
            print(f"[NAV] Navigating to: {url}")
            await page.goto(url)
            
            print("\n" + "="*60)
            print("[SESSION] INTERACTIVE BROWSER SESSION STARTED")
            print("="*60)
            print("• Browser window is open - interact with the website")
            print("• All console logs, network requests, and errors are being captured")
            print("• Press Ctrl+C to stop capture")
            if self.dry_run:
                print("• DRY-RUN: Statistics will be shown but no files saved")
            else:
                print("• You'll be prompted whether to save logs when exiting")
            print("="*60 + "\n")
            
            try:
                # Keep the session alive - user can interact with browser
                while not self.should_exit:
                    await asyncio.sleep(0.5)  # More responsive to signals
                    
            except KeyboardInterrupt:
                print("\n[STOP] Stopping capture session...")
            except Exception as e:
                print(f"\n[WARN] Session ended unexpectedly: {e}")
                print("[STOP] Stopping capture session...")
            
            finally:
                # Always handle log saving here to ensure it happens
                print(f"\n[SUMMARY] Session Summary (ID: {self.session_id}):")
                
                # Get user choice for saving (unless already saved or dry-run)
                choice = self._get_user_choice() if not self.logs_saved else 'y'
                
                if choice == 'n':
                    print("[SKIP] Logs not saved (user choice)")
                    _, _, stats = self.save_logs()  # Get stats without saving
                    self._display_session_stats(stats)
                elif choice == 'd' or self.dry_run:
                    print("[DRY-RUN] Showing statistics without saving logs")
                    _, _, stats = self.save_logs()  # Get stats without saving
                    self._display_session_stats(stats)
                else:
                    # Save logs
                    json_file, log_file, stats = self.save_logs(force_save=True)
                    
                    if json_file and log_file:
                        print(f"[SAVED] Logs saved:")
                        print(f"   JSON: {json_file}")
                        print(f"   TXT:  {log_file}")
                        self._display_session_stats(stats)
                    else:
                        print("[WARN] No new logs to save")
                        self._display_session_stats(stats)
                
                await browser.close()
                print("[CLOSED] Browser session closed")


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Interactive Browser Log Capture with LogHawk")
    parser.add_argument("--url", default="https://google.com", help="Initial URL to navigate to")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    parser.add_argument("--log-dir", default="browser_logs", help="Directory to save logs")
    parser.add_argument("--dry-run", action="store_true", help="Run without saving logs (show stats only)")
    
    args = parser.parse_args()
    
    # Create and start log capture
    capture = BrowserLogCapture(
        headless=args.headless, 
        log_dir=args.log_dir,
        dry_run=args.dry_run
    )
    await capture.start_interactive_session(args.url)


if __name__ == "__main__":
    asyncio.run(main())