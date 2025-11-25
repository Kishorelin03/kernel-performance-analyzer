"""
GPU Monitor Module

This module provides functionality to monitor GPU metrics including
utilization, memory usage, and temperature using nvidia-smi.
"""

import subprocess
import json
import re
from typing import Dict, Optional


class GPUMonitor:
    """
    Monitor GPU performance metrics.
    
    Collects GPU statistics using nvidia-smi:
    - GPU utilization percentage
    - GPU memory usage (MB)
    - GPU temperature (°C)
    """
    
    def __init__(self):
        """Initialize the GPU monitor."""
        self._gpu_available = self._check_gpu_availability()
    
    def _check_gpu_availability(self) -> bool:
        """
        Check if NVIDIA GPU is available.
        
        Returns:
            True if nvidia-smi is available and GPU is detected
        """
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=2
            )
            return result.returncode == 0 and result.stdout.strip() != ""
        except (subprocess.TimeoutExpired, FileNotFoundError, subprocess.SubprocessError):
            return False
    
    def get_metrics(self) -> Dict[str, float]:
        """
        Get current GPU metrics.
        
        Returns:
            Dictionary containing GPU metrics:
            - gpu_available: Boolean indicating GPU availability
            - gpu_util: GPU utilization percentage (0 if unavailable)
            - gpu_mem_used: GPU memory used in MB (0 if unavailable)
            - gpu_temp: GPU temperature in Celsius (0 if unavailable)
        """
        if not self._gpu_available:
            return {
                "gpu_available": False,
                "gpu_util": 0.0,
                "gpu_mem_used": 0.0,
                "gpu_temp": 0.0
            }
        
        try:
            # Query GPU metrics using nvidia-smi
            result = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=utilization.gpu,memory.used,temperature.gpu",
                    "--format=csv,noheader,nounits"
                ],
                capture_output=True,
                text=True,
                timeout=2
            )
            
            if result.returncode != 0:
                return {
                    "gpu_available": False,
                    "gpu_util": 0.0,
                    "gpu_mem_used": 0.0,
                    "gpu_temp": 0.0
                }
            
            # Parse output: "util, mem_used, temp"
            parts = result.stdout.strip().split(", ")
            if len(parts) >= 3:
                gpu_util = float(parts[0].strip())
                gpu_mem_used = float(parts[1].strip())
                gpu_temp = float(parts[2].strip())
                
                return {
                    "gpu_available": True,
                    "gpu_util": gpu_util,
                    "gpu_mem_used": gpu_mem_used,
                    "gpu_temp": gpu_temp
                }
            else:
                return {
                    "gpu_available": False,
                    "gpu_util": 0.0,
                    "gpu_mem_used": 0.0,
                    "gpu_temp": 0.0
                }
                
        except (subprocess.TimeoutExpired, ValueError, subprocess.SubprocessError) as e:
            # If nvidia-smi fails, mark GPU as unavailable
            self._gpu_available = False
            return {
                "gpu_available": False,
                "gpu_util": 0.0,
                "gpu_mem_used": 0.0,
                "gpu_temp": 0.0
            }

