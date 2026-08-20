#!/usr/bin/env python3
"""
Uptime monitoring script.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import requests


class UptimeMonitor:
    """Monitor application uptime."""
    
    def __init__(self, url: str, interval: int = 60):
        self.url = url.rstrip('/')
        self.interval = interval
        self.results: List[Dict[str, Any]] = []
        self.status_file = Path("logs/uptime.json")
        self.status_file.parent.mkdir(exist_ok=True)
    
    def check(self) -> Dict[str, Any]:
        """Check if the application is up."""
        start_time = time.time()
        timestamp = datetime.utcnow().isoformat()
        
        try:
            response = requests.get(f"{self.url}/health", timeout=10)
            response_time = (time.time() - start_time) * 1000
            
            is_up = response.status_code == 200
            status = "up" if is_up else "down"
            
            result = {
                "timestamp": timestamp,
                "status": status,
                "status_code": response.status_code,
                "response_time_ms": response_time,
                "url": self.url,
            }
            
            if is_up:
                try:
                    data = response.json()
                    result["services"] = data.get("services", {})
                except:
                    pass
            
            return result
            
        except Exception as e:
            return {
                "timestamp": timestamp,
                "status": "down",
                "error": str(e),
                "response_time_ms": (time.time() - start_time) * 1000,
                "url": self.url,
            }
    
    def save_result(self, result: Dict[str, Any]):
        """Save result to file."""
        self.results.append(result)
        
        # Keep only last 24 hours of results
        self.results = self.results[-1440:]
        
        with open(self.status_file, "w") as f:
            json.dump(self.results, f, indent=2)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get uptime summary."""
        if not self.results:
            return {"status": "unknown", "uptime_percent": 0}
        
        total = len(self.results)
        up = sum(1 for r in self.results if r.get("status") == "up")
        down = total - up
        
        uptime_percent = (up / total * 100) if total > 0 else 0
        
        return {
            "total_checks": total,
            "up": up,
            "down": down,
            "uptime_percent": round(uptime_percent, 2),
            "last_check": self.results[-1],
            "status": "up" if uptime_percent > 95 else "degraded",
        }
    
    def run(self, duration: int = None):
        """Run uptime monitoring."""
        print(f"🔄 Starting uptime monitoring for: {self.url}")
        print(f"📊 Interval: {self.interval} seconds")
        print("Press Ctrl+C to stop")
        print()
        
        start_time = time.time()
        
        try:
            while True:
                # Check duration limit
                if duration and (time.time() - start_time) > duration:
                    break
                
                # Run check
                result = self.check()
                self.save_result(result)
                
                # Show status
                status_symbol = "✅" if result["status"] == "up" else "❌"
                print(
                    f"{status_symbol} {result['timestamp']} - "
                    f"{result['status'].upper()} - "
                    f"{result.get('response_time_ms', 0):.0f}ms"
                )
                
                # Show summary every 10 checks
                if len(self.results) % 10 == 0:
                    summary = self.get_summary()
                    print(f"📊 Uptime: {summary['uptime_percent']}% "
                          f"({summary['up']}/{summary['total_checks']})")
                
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            print("\n\n⏹️ Monitoring stopped")
            summary = self.get_summary()
            print("\n📊 Final Summary:")
            print(f"   Total Checks: {summary['total_checks']}")
            print(f"   Up: {summary['up']}")
            print(f"   Down: {summary['down']}")
            print(f"   Uptime: {summary['uptime_percent']}%")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Uptime Monitor")
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="URL to monitor"
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Check interval in seconds"
    )
    parser.add_argument(
        "--duration",
        type=int,
        help="Duration to run in seconds"
    )
    
    args = parser.parse_args()
    
    monitor = UptimeMonitor(url=args.url, interval=args.interval)
    monitor.run(duration=args.duration)