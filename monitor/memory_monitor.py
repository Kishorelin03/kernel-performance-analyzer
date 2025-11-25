"""
Memory Monitor Module

This module provides functionality to monitor system memory usage.
"""

import psutil
from typing import Dict


class MemoryMonitor:
    """
    Monitor system memory usage.
    
    Collects memory statistics including:
    - Total memory
    - Used memory
    - Available memory
    - Memory usage percentage
    """
    
    def __init__(self):
        """Initialize the memory monitor."""
        pass
    
    def get_metrics(self) -> Dict[str, float]:
        """
        Get current memory metrics.
        
        Returns:
            Dictionary containing memory metrics:
            - mem_total: Total memory in MB
            - mem_used: Used memory in MB
            - mem_available: Available memory in MB
            - mem_percent: Memory usage percentage
        """
        memory = psutil.virtual_memory()
        
        return {
            "mem_total": memory.total / (1024 * 1024),  # Convert to MB
            "mem_used": memory.used / (1024 * 1024),    # Convert to MB
            "mem_available": memory.available / (1024 * 1024),  # Convert to MB
            "mem_percent": memory.percent
        }

