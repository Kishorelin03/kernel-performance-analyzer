"""
File Utility Module

This module provides functionality for file operations including
log directory management and data export.
"""

import csv
import json
from pathlib import Path
from typing import List, Dict


def ensure_log_directory(log_dir: Path) -> None:
    """
    Ensure the log directory exists, create if it doesn't.
    
    Args:
        log_dir: Path to the log directory
    """
    log_dir.mkdir(parents=True, exist_ok=True)


def export_to_csv(data: List[Dict], output_path: Path) -> None:
    """
    Export log data to CSV format.
    
    Args:
        data: List of log entry dictionaries
        output_path: Path to the output CSV file
    """
    if not data:
        raise ValueError("No data to export")
    
    # Get all unique keys from all entries
    all_keys = set()
    for entry in data:
        all_keys.update(entry.keys())
    
    # Sort keys for consistent column order
    fieldnames = sorted(all_keys)
    
    with open(output_path, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        
        for entry in data:
            # Convert all values to strings, handle None
            row = {k: (str(v) if v is not None else '') for k, v in entry.items()}
            writer.writerow(row)


def export_to_json(data: List[Dict], output_path: Path) -> None:
    """
    Export log data to JSON format.
    
    Args:
        data: List of log entry dictionaries
        output_path: Path to the output JSON file
    """
    with open(output_path, 'w') as jsonfile:
        json.dump(data, jsonfile, indent=2)

