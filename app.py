#!/usr/bin/env python3
"""
Kernel Performance Analyzer - Web Application

Flask-based web interface for monitoring system performance.
"""

from flask import Flask, render_template, jsonify, send_file, request
from flask_cors import CORS
import json
import time
from pathlib import Path
from datetime import datetime

from monitor.cpu_monitor import CPUMonitor
from monitor.gpu_monitor import GPUMonitor
from monitor.memory_monitor import MemoryMonitor
from monitor.io_monitor import IOMonitor
from analyzer.log_parser import LogParser
from analyzer.bottleneck_detector import BottleneckDetector
from utils.file_utils import ensure_log_directory, export_to_csv, export_to_json

app = Flask(__name__)
CORS(app)

# Initialize monitors
cpu_monitor = CPUMonitor()
gpu_monitor = GPUMonitor()
memory_monitor = MemoryMonitor()
io_monitor = IOMonitor()

# Ensure log directory exists
log_dir = Path("logs")
ensure_log_directory(log_dir)
log_file = log_dir / "perf_log.jsonl"


@app.route('/')
def index():
    """Render the main dashboard page."""
    return render_template('index.html')


@app.route('/api/metrics')
def get_metrics():
    """Get current system metrics."""
    try:
        timestamp = time.time()
        
        # Collect metrics
        cpu_metrics = cpu_monitor.get_metrics()
        gpu_metrics = gpu_monitor.get_metrics()
        memory_metrics = memory_monitor.get_metrics()
        io_metrics = io_monitor.get_metrics()
        
        # Combine all metrics
        metrics = {
            "timestamp": timestamp,
            "datetime": datetime.fromtimestamp(timestamp).isoformat(),
            **cpu_metrics,
            **gpu_metrics,
            **memory_metrics,
            **io_metrics
        }
        
        # Log to file
        with open(log_file, "a") as f:
            f.write(json.dumps(metrics) + "\n")
        
        return jsonify(metrics)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/logs')
def get_logs():
    """Get recent log entries."""
    try:
        limit = int(request.args.get('limit', 100))
        
        if not log_file.exists():
            return jsonify([])
        
        logs = []
        with open(log_file, 'r') as f:
            lines = f.readlines()
            for line in lines[-limit:]:
                try:
                    logs.append(json.loads(line.strip()))
                except json.JSONDecodeError:
                    continue
        
        return jsonify(logs)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/analyze')
def analyze_logs():
    """Analyze log file and return insights."""
    try:
        if not log_file.exists():
            return jsonify({"error": "No log file found"}), 404
        
        parser = LogParser()
        data = parser.parse(str(log_file))
        
        if not data:
            return jsonify({"error": "No data in log file"}), 404
        
        detector = BottleneckDetector()
        insights = detector.analyze(data)
        
        # Calculate summary statistics
        summary = {}
        if data:
            cpu_user_values = [d.get('cpu_user', 0) for d in data]
            gpu_util_values = [d.get('gpu_util', 0) for d in data if d.get('gpu_available')]
            mem_percent_values = [d.get('mem_percent', 0) for d in data]
            
            summary = {
                "total_entries": len(data),
                "cpu_user_avg": sum(cpu_user_values) / len(cpu_user_values) if cpu_user_values else 0,
                "cpu_user_max": max(cpu_user_values) if cpu_user_values else 0,
                "gpu_util_avg": sum(gpu_util_values) / len(gpu_util_values) if gpu_util_values else 0,
                "gpu_util_max": max(gpu_util_values) if gpu_util_values else 0,
                "mem_percent_avg": sum(mem_percent_values) / len(mem_percent_values) if mem_percent_values else 0,
                "mem_percent_max": max(mem_percent_values) if mem_percent_values else 0,
            }
        
        return jsonify({
            "summary": summary,
            "insights": insights
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/export/<format>')
def export_logs(format):
    """Export logs in specified format (csv or json)."""
    try:
        if not log_file.exists():
            return jsonify({"error": "No log file found"}), 404
        
        parser = LogParser()
        data = parser.parse(str(log_file))
        
        if format == 'csv':
            output_path = log_dir / "export.csv"
            export_to_csv(data, output_path)
            return send_file(str(output_path), as_attachment=True, download_name='performance_log.csv')
        elif format == 'json':
            output_path = log_dir / "export.json"
            export_to_json(data, output_path)
            return send_file(str(output_path), as_attachment=True, download_name='performance_log.json')
        else:
            return jsonify({"error": "Invalid format. Use 'csv' or 'json'"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

