"""
CPU Monitor Module

This module provides functionality to monitor CPU usage metrics including
user time, system time, idle time, and context switches.
"""

import psutil
from typing import Dict


class CPUMonitor:
    """
    Monitor CPU performance metrics.
    
    Collects CPU usage statistics including:
    - User CPU percentage
    - System CPU percentage
    - Idle CPU percentage
    - Context switches per second
    """
    
    def __init__(self):
        """Initialize the CPU monitor."""
        self._prev_ctx_switches = None
        self._prev_time = None
    
    def get_metrics(self) -> Dict[str, float]:
        """
        Get current CPU metrics.
        
        Returns:
            Dictionary containing CPU metrics:
            - cpu_user: User CPU usage percentage
            - cpu_sys: System CPU usage percentage
            - cpu_idle: Idle CPU percentage
            - ctx_switches: Context switches per second
        """
        # Get CPU times
        cpu_times = psutil.cpu_times_percent(interval=0.1)
        
        # Calculate context switches per second
        ctx_switches = self._get_context_switches_rate()
        
        return {
            "cpu_user": cpu_times.user,
            "cpu_sys": cpu_times.system,
            "cpu_idle": cpu_times.idle,
            "ctx_switches": ctx_switches
        }
    
    def _get_context_switches_rate(self) -> float:
        """
        Calculate context switches per second.
        
        Returns:
            Context switches per second (0 if not enough data)
        """
        import time
        
        # Get current context switches
        cpu_stats = psutil.cpu_stats()
        current_ctx_switches = cpu_stats.ctx_switches
        current_time = time.time()
        
        # Calculate rate if we have previous data
        if self._prev_ctx_switches is not None and self._prev_time is not None:
            time_diff = current_time - self._prev_time
            if time_diff > 0:
                ctx_switches_rate = (current_ctx_switches - self._prev_ctx_switches) / time_diff
            else:
                ctx_switches_rate = 0
        else:
            ctx_switches_rate = 0
        
        # Update previous values
        self._prev_ctx_switches = current_ctx_switches
        self._prev_time = current_time
        
        return ctx_switches_rate

