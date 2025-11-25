"""
Bottleneck Detector Module

This module provides functionality to detect performance bottlenecks
and generate optimization suggestions.
"""

from typing import List, Dict, Optional


class BottleneckDetector:
    """
    Detect performance bottlenecks in log data.
    
    Analyzes performance metrics and identifies:
    - CPU bottlenecks
    - GPU under-utilization
    - Memory pressure
    - High context switching
    - I/O stalls
    """
    
    def __init__(self):
        """Initialize the bottleneck detector."""
        # Thresholds for detection
        self.CPU_HIGH_THRESHOLD = 85.0  # CPU usage > 85% is high
        self.CPU_LOW_THRESHOLD = 20.0   # CPU usage < 20% is low
        self.GPU_LOW_THRESHOLD = 30.0   # GPU usage < 30% is under-utilized
        self.MEM_HIGH_THRESHOLD = 85.0  # Memory usage > 85% is high
        self.CTX_SWITCHES_HIGH = 10000  # Context switches > 10000/sec is high
        self.IO_HIGH_THRESHOLD = 100.0  # I/O > 100 MB/s sustained is high
    
    def analyze(self, data: List[Dict]) -> List[Dict]:
        """
        Analyze log data and detect bottlenecks.
        
        Args:
            data: List of log entries (dictionaries)
        
        Returns:
            List of insight dictionaries with type, message, severity, and suggestion
        """
        if not data:
            return []
        
        insights = []
        
        # Calculate averages and maximums
        cpu_user_values = [d.get('cpu_user', 0) for d in data]
        cpu_sys_values = [d.get('cpu_sys', 0) for d in data]
        gpu_util_values = [d.get('gpu_util', 0) for d in data if d.get('gpu_available')]
        mem_percent_values = [d.get('mem_percent', 0) for d in data]
        ctx_switches_values = [d.get('ctx_switches', 0) for d in data]
        io_read_values = [d.get('io_read_mb', 0) for d in data]
        io_write_values = [d.get('io_write_mb', 0) for d in data]
        
        avg_cpu_user = sum(cpu_user_values) / len(cpu_user_values) if cpu_user_values else 0
        avg_cpu_sys = sum(cpu_sys_values) / len(cpu_sys_values) if cpu_sys_values else 0
        max_cpu_user = max(cpu_user_values) if cpu_user_values else 0
        avg_gpu_util = sum(gpu_util_values) / len(gpu_util_values) if gpu_util_values else 0
        max_gpu_util = max(gpu_util_values) if gpu_util_values else 0
        avg_mem = sum(mem_percent_values) / len(mem_percent_values) if mem_percent_values else 0
        max_mem = max(mem_percent_values) if mem_percent_values else 0
        avg_ctx_switches = sum(ctx_switches_values) / len(ctx_switches_values) if ctx_switches_values else 0
        max_ctx_switches = max(ctx_switches_values) if ctx_switches_values else 0
        avg_io_read = sum(io_read_values) / len(io_read_values) if io_read_values else 0
        max_io_read = max(io_read_values) if io_read_values else 0
        avg_io_write = sum(io_write_values) / len(io_write_values) if io_write_values else 0
        
        # Detect CPU bottlenecks
        if max_cpu_user > self.CPU_HIGH_THRESHOLD:
            insights.append({
                "type": "CPU Bottleneck",
                "message": f"High CPU usage detected (max: {max_cpu_user:.1f}%, avg: {avg_cpu_user:.1f}%)",
                "severity": "warning" if max_cpu_user < 95 else "critical",
                "suggestion": "Consider pinning processes to fewer cores or reducing workload parallelism"
            })
        elif avg_cpu_user < self.CPU_LOW_THRESHOLD and avg_gpu_util > 50:
            insights.append({
                "type": "CPU Under-utilization",
                "message": f"Low CPU usage (avg: {avg_cpu_user:.1f}%) while GPU is active",
                "severity": "info",
                "suggestion": "CPU may be waiting for GPU - consider increasing batch size or using mixed precision"
            })
        
        # Detect high system CPU usage
        if avg_cpu_sys > 20:
            insights.append({
                "type": "High System CPU Usage",
                "message": f"High system CPU usage (avg: {avg_cpu_sys:.1f}%)",
                "severity": "warning",
                "suggestion": "High kernel overhead - check for I/O wait, context switching, or system calls"
            })
        
        # Detect GPU under-utilization
        if gpu_util_values and avg_gpu_util < self.GPU_LOW_THRESHOLD and max_gpu_util < 50:
            insights.append({
                "type": "GPU Under-utilization",
                "message": f"GPU is under-utilized (avg: {avg_gpu_util:.1f}%, max: {max_gpu_util:.1f}%)",
                "severity": "warning",
                "suggestion": "Increase batch size, use data prefetching, or check for CPU-bound preprocessing"
            })
        elif gpu_util_values and avg_gpu_util > 90:
            insights.append({
                "type": "GPU Saturation",
                "message": f"GPU is highly utilized (avg: {avg_gpu_util:.1f}%)",
                "severity": "info",
                "suggestion": "GPU is working at capacity - consider using multiple GPUs or optimizing model"
            })
        
        # Detect memory pressure
        if max_mem > self.MEM_HIGH_THRESHOLD:
            insights.append({
                "type": "Memory Pressure",
                "message": f"High memory usage detected (max: {max_mem:.1f}%, avg: {avg_mem:.1f}%)",
                "severity": "critical" if max_mem > 95 else "warning",
                "suggestion": "Reduce batch size, clear unused variables, or add more RAM"
            })
        
        # Detect high context switching
        if max_ctx_switches > self.CTX_SWITCHES_HIGH:
            insights.append({
                "type": "High Context Switching",
                "message": f"High context switching detected (max: {max_ctx_switches:.0f}/s, avg: {avg_ctx_switches:.0f}/s)",
                "severity": "warning",
                "suggestion": "Too many threads/processes - reduce parallelism or use thread pools"
            })
        
        # Detect I/O bottlenecks
        if max_io_read > self.IO_HIGH_THRESHOLD or avg_io_read > self.IO_HIGH_THRESHOLD * 0.5:
            insights.append({
                "type": "I/O Bottleneck (Read)",
                "message": f"High disk read activity (max: {max_io_read:.2f} MB/s, avg: {avg_io_read:.2f} MB/s)",
                "severity": "warning",
                "suggestion": "Model loading causing I/O stalls - preload data globally or use faster storage (SSD/NVMe)"
            })
        
        if avg_io_write > self.IO_HIGH_THRESHOLD * 0.5:
            insights.append({
                "type": "I/O Bottleneck (Write)",
                "message": f"High disk write activity (avg: {avg_io_write:.2f} MB/s)",
                "severity": "info",
                "suggestion": "Consider reducing checkpoint frequency or using async writes"
            })
        
        # Detect CPU-GPU imbalance
        if gpu_util_values and avg_gpu_util < 50 and avg_cpu_user > 70:
            insights.append({
                "type": "CPU-GPU Imbalance",
                "message": f"CPU busy ({avg_cpu_user:.1f}%) while GPU idle ({avg_gpu_util:.1f}%)",
                "severity": "warning",
                "suggestion": "Move data preprocessing to GPU or use CPU-GPU pipeline parallelism"
            })
        
        return insights

