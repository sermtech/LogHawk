#!/usr/bin/env python3
"""
Port Management Utility for LogHawk
Kills processes on ports used by LogHawk and optionally restarts services
"""

import subprocess
import sys
import time
import platform
from typing import List, Dict, Optional


class PortManager:
    def __init__(self):
        self.is_windows = platform.system().lower() == "windows"
        self.app_ports = [8765]  # Default port for LogHawk server
        
    def find_process_on_port(self, port: int) -> Optional[Dict[str, str]]:
        """Find process using specified port"""
        try:
            if self.is_windows:
                # Windows: use netstat
                cmd = f"netstat -ano | findstr :{port}"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode == 0 and result.stdout.strip():
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        parts = line.split()
                        if len(parts) >= 5 and f":{port}" in parts[1]:
                            pid = parts[-1]
                            # Get process name
                            name_cmd = f'tasklist /FI "PID eq {pid}" /FO CSV /NH'
                            name_result = subprocess.run(name_cmd, shell=True, capture_output=True, text=True)
                            process_name = "Unknown"
                            if name_result.returncode == 0 and name_result.stdout.strip():
                                # Parse CSV output: "process.exe","PID","Session Name","Session#","Mem Usage"
                                csv_line = name_result.stdout.strip().replace('"', '')
                                if csv_line:
                                    process_name = csv_line.split(',')[0]
                            
                            return {
                                "pid": pid,
                                "name": process_name,
                                "port": str(port),
                                "address": parts[1]
                            }
            else:
                # Unix/Linux/macOS: use lsof
                cmd = f"lsof -ti tcp:{port}"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                
                if result.returncode == 0 and result.stdout.strip():
                    pid = result.stdout.strip().split('\n')[0]
                    # Get process name
                    name_cmd = f"ps -p {pid} -o comm="
                    name_result = subprocess.run(name_cmd, shell=True, capture_output=True, text=True)
                    process_name = name_result.stdout.strip() if name_result.returncode == 0 else "Unknown"
                    
                    return {
                        "pid": pid,
                        "name": process_name,
                        "port": str(port),
                        "address": f"*:{port}"
                    }
                    
        except Exception as e:
            print(f"Error finding process on port {port}: {e}")
        
        return None
    
    def kill_process_by_pid(self, pid: str) -> bool:
        """Kill process by PID"""
        try:
            if self.is_windows:
                cmd = f"taskkill /F /PID {pid}"
            else:
                cmd = f"kill -9 {pid}"
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return result.returncode == 0
            
        except Exception as e:
            print(f"Error killing process {pid}: {e}")
            return False
    
    def is_port_free(self, port: int) -> bool:
        """Check if port is free"""
        return self.find_process_on_port(port) is None
    
    def kill_ports(self, ports: List[int] = None, force: bool = False) -> Dict[int, bool]:
        """Kill processes on specified ports"""
        if ports is None:
            ports = self.app_ports
            
        results = {}
        
        for port in ports:
            print(f"[INFO] Checking port {port}...")
            process = self.find_process_on_port(port)
            
            if process is None:
                print(f"[OK] Port {port} is already free")
                results[port] = True
                continue
            
            print(f"[FOUND] Process on port {port}: {process['name']} (PID: {process['pid']})")
            
            if not force:
                # Ask for confirmation unless force flag is used
                response = input(f"Kill process {process['name']} (PID: {process['pid']}) on port {port}? [y/N]: ")
                if response.lower() not in ['y', 'yes']:
                    print(f"[SKIP] Skipping port {port}")
                    results[port] = False
                    continue
            
            print(f"[KILL] Killing process {process['pid']}...")
            if self.kill_process_by_pid(process['pid']):
                # Wait a moment and verify
                time.sleep(1)
                if self.is_port_free(port):
                    print(f"[OK] Successfully killed process on port {port}")
                    results[port] = True
                else:
                    print(f"[WARN] Process may still be running on port {port}")
                    results[port] = False
            else:
                print(f"[ERROR] Failed to kill process on port {port}")
                results[port] = False
        
        return results
    
    def start_log_server(self, background: bool = True):
        """Start the LogHawk server"""
        print("[START] Starting LogHawk server...")
        
        try:
            if background:
                if self.is_windows:
                    # Windows: start in new window
                    subprocess.Popen(
                        ["python", "run_loghawk.py"], 
                        creationflags=subprocess.CREATE_NEW_CONSOLE
                    )
                else:
                    # Unix: start in background
                    subprocess.Popen(
                        ["python", "run_loghawk.py"], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL
                    )
                print("[OK] LogHawk server started in background")
                print("[INFO] Access at: http://127.0.0.1:8765")
            else:
                # Foreground - this will block
                subprocess.run(["python", "run_loghawk.py"])
                
        except Exception as e:
            print(f"[ERROR] Failed to start LogHawk server: {e}")
    
    def status(self, ports: List[int] = None):
        """Show status of ports"""
        if ports is None:
            ports = self.app_ports
            
        print("[STATUS] Port Status Report")
        print("=" * 50)
        
        for port in ports:
            process = self.find_process_on_port(port)
            if process:
                print(f"Port {port}: [BUSY] - {process['name']} (PID: {process['pid']})")
            else:
                print(f"Port {port}: [FREE]")


def main():
    """Main CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Port Management Utility for LogHawk",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python kill_ports.py status              # Check port status
  python kill_ports.py kill               # Kill processes on default ports (interactive)
  python kill_ports.py kill --force       # Kill processes without confirmation
  python kill_ports.py kill -p 8765 3000  # Kill specific ports
  python kill_ports.py restart            # Kill and restart LogHawk server
  python kill_ports.py start              # Start LogHawk server only
        """
    )
    
    parser.add_argument(
        "action", 
        choices=["status", "kill", "start", "restart"],
        help="Action to perform"
    )
    
    parser.add_argument(
        "-p", "--ports", 
        type=int, 
        nargs="+",
        help="Specific ports to target (default: 8765)"
    )
    
    parser.add_argument(
        "-f", "--force", 
        action="store_true",
        help="Kill processes without confirmation"
    )
    
    parser.add_argument(
        "--foreground", 
        action="store_true",
        help="Start server in foreground (blocks terminal)"
    )
    
    args = parser.parse_args()
    
    manager = PortManager()
    ports = args.ports or manager.app_ports
    
    if args.action == "status":
        manager.status(ports)
        
    elif args.action == "kill":
        results = manager.kill_ports(ports, args.force)
        killed_count = sum(results.values())
        print(f"\n[SUMMARY] {killed_count}/{len(ports)} ports cleared")
        
    elif args.action == "start":
        # Check if port is free first
        if not manager.is_port_free(8765):
            print("⚠️  Port 8765 is busy. Use 'kill' or 'restart' action first.")
            sys.exit(1)
        manager.start_log_server(background=not args.foreground)
        
    elif args.action == "restart":
        print("[RESTART] Restarting LogHawk server...")
        # Kill existing processes
        results = manager.kill_ports([8765], force=True)
        if results.get(8765, False):
            time.sleep(2)  # Wait for cleanup
            manager.start_log_server(background=not args.foreground)
        else:
            print("[ERROR] Could not clear port 8765 for restart")
            sys.exit(1)


if __name__ == "__main__":
    main()