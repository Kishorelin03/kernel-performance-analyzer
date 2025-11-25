"""
Log Parser Module

This module provides functionality to parse performance log files.
"""

import json
from pathlib import Path
from typing import List, Dict


class LogParser:
    """
    Parse performance log files.
    
    Supports JSONL (JSON Lines) format where each line is a JSON object.
    """
    
    def __init__(self):
        """Initialize the log parser."""
        pass
    
    def parse(self, logfile: str) -> List[Dict]:
        """
        Parse a log file and return list of log entries.
        
        Args:
            logfile: Path to the log file (JSONL format)
        
        Returns:
            List of dictionaries, each representing a log entry
        """
        log_path = Path(logfile)
        
        if not log_path.exists():
            raise FileNotFoundError(f"Log file not found: {logfile}")
        
        entries = []
        
        try:
            with open(log_path, 'r') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        entry = json.loads(line)
                        entries.append(entry)
                    except json.JSONDecodeError as e:
                        print(f"Warning: Skipping invalid JSON on line {line_num}: {e}")
                        continue
        
        except Exception as e:
            raise RuntimeError(f"Error parsing log file: {e}")
        
        return entries
    
    def parse_stream(self, logfile: str):
        """
        Parse a log file as a generator (for large files).
        
        Args:
            logfile: Path to the log file (JSONL format)
        
        Yields:
            Dictionary representing each log entry
        """
        log_path = Path(logfile)
        
        if not log_path.exists():
            raise FileNotFoundError(f"Log file not found: {logfile}")
        
        with open(log_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    entry = json.loads(line)
                    yield entry
                except json.JSONDecodeError as e:
                    print(f"Warning: Skipping invalid JSON on line {line_num}: {e}")
                    continue

