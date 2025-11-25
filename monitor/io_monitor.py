"""
I/O Monitor Module

This module provides functionality to monitor disk I/O metrics.
"""

import psutil
import time
from typing import Dict


class IOMonitor:
    """
    Monitor disk I/O performance.
    
    Collects I/O statistics including:
    - Read operations per second
    - Write operations per second
    - Read bytes per second (MB/s)
    - Write bytes per second (MB/s)
    """
    
    def __init__(self):
        """Initialize the I/O monitor."""
        self._prev_io_counters = None
        self._prev_time = None
    
    def get_metrics(self) -> Dict[str, float]:
        """
        Get current I/O metrics.
        
        Returns:
            Dictionary containing I/O metrics:
            - io_read_mb: Read rate in MB/s
            - io_write_mb: Write rate in MB/s
            - io_read_count: Read operations per second
            - io_write_count: Write operations per second
        """
        current_time = time.time()
        io_counters = psutil.disk_io_counters()
        
        if io_counters is None:
            return {
                "io_read_mb": 0.0,
                "io_write_mb": 0.0,
                "io_read_count": 0.0,
                "io_write_count": 0.0
            }
        
        # Calculate rates if we have previous data
        if self._prev_io_counters is not None and self._prev_time is not None:
            time_diff = current_time - self._prev_time
            if time_diff > 0:
                read_bytes_rate = (io_counters.read_bytes - self._prev_io_counters.read_bytes) / time_diff
                write_bytes_rate = (io_counters.write_bytes - self._prev_io_counters.write_bytes) / time_diff
                read_count_rate = (io_counters.read_count - self._prev_io_counters.read_count) / time_diff
                write_count_rate = (io_counters.write_count - self._prev_io_counters.write_count) / time_diff
                
                # Convert bytes to MB
                read_mb_rate = read_bytes_rate / (1024 * 1024)
                write_mb_rate = write_bytes_rate / (1024 * 1024)
            else:
                read_mb_rate = write_mb_rate = read_count_rate = write_count_rate = 0.0
        else:
            read_mb_rate = write_mb_rate = read_count_rate = write_count_rate = 0.0
        
        # Update previous values
        self._prev_io_counters = io_counters
        self._prev_time = current_time
        
        return {
            "io_read_mb": read_mb_rate,
            "io_write_mb": write_mb_rate,
            "io_read_count": read_count_rate,
            "io_write_count": write_count_rate
        }

