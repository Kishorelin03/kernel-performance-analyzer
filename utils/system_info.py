"""
System Information Utility Module

This module provides functionality to gather system information.
"""

import platform
import psutil
from typing import Dict


def get_system_info() -> Dict[str, str]:
    """
    Get basic system information.
    
    Returns:
        Dictionary containing system information:
        - os: Operating system name
        - os_version: OS version
        - cpu_count: Number of CPU cores
        - cpu_freq: CPU frequency
        - total_memory: Total system memory in GB
    """
    return {
        "os": platform.system(),
        "os_version": platform.version(),
        "cpu_count": psutil.cpu_count(),
        "cpu_freq": f"{psutil.cpu_freq().current:.0f} MHz" if psutil.cpu_freq() else "Unknown",
        "total_memory": f"{psutil.virtual_memory().total / (1024**3):.2f} GB"
    }

