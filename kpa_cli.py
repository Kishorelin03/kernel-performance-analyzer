#!/usr/bin/env python3
"""
Kernel Performance Analyzer - Main CLI Entry Point

This module provides the command-line interface for the kernel performance analyzer.
Supports monitoring, analysis, and export operations.
"""

import typer
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.live import Live
from rich.layout import Layout
import time
import sys

from monitor.cpu_monitor import CPUMonitor
from monitor.gpu_monitor import GPUMonitor
from monitor.memory_monitor import MemoryMonitor
from monitor.io_monitor import IOMonitor
from analyzer.log_parser import LogParser
from analyzer.bottleneck_detector import BottleneckDetector
from utils.file_utils import ensure_log_directory, export_to_csv, export_to_json

app = typer.Typer(help="Kernel Performance Analyzer - Monitor and analyze system performance")
console = Console()


@app.command()
def monitor(
    interval: float = typer.Option(2.0, "--interval", "-i", help="Monitoring interval in seconds"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output log file path")
):
    """
    Start live monitoring of system performance metrics.
    
    Displays real-time CPU, GPU, Memory, and I/O metrics in a live dashboard.
    Logs data to logs/perf_log.jsonl by default.
    """
    # Initialize monitors
    cpu_monitor = CPUMonitor()
    gpu_monitor = GPUMonitor()
    memory_monitor = MemoryMonitor()
    io_monitor = IOMonitor()
    
    # Ensure log directory exists
    log_dir = Path("logs")
    ensure_log_directory(log_dir)
    
    # Determine output file
    if output:
        log_file = Path(output)
    else:
        log_file = log_dir / "perf_log.jsonl"
    
    console.print(f"[bold green]Starting performance monitoring...[/bold green]")
    console.print(f"[dim]Logging to: {log_file}[/dim]")
    console.print(f"[dim]Interval: {interval}s[/dim]\n")
    
    try:
        # Open log file for writing
        with open(log_file, "a") as f:
            # Create live display layout
            def generate_layout() -> Layout:
                layout = Layout()
                layout.split_column(
                    Layout(name="header", size=3),
                    Layout(name="metrics", ratio=3),
                    Layout(name="footer", size=3)
                )
                layout["metrics"].split_row(
                    Layout(name="left"),
                    Layout(name="right")
                )
                layout["left"].split_column(
                    Layout(name="cpu"),
                    Layout(name="memory")
                )
                layout["right"].split_column(
                    Layout(name="gpu"),
                    Layout(name="io")
                )
                return layout
            
            layout = generate_layout()
            
            with Live(layout, refresh_per_second=1/interval, screen=True) as live:
                while True:
                    # Collect metrics
                    timestamp = time.time()
                    
                    cpu_metrics = cpu_monitor.get_metrics()
                    gpu_metrics = gpu_monitor.get_metrics()
                    memory_metrics = memory_monitor.get_metrics()
                    io_metrics = io_monitor.get_metrics()
                    
                    # Combine all metrics
                    log_entry = {
                        "timestamp": timestamp,
                        **cpu_metrics,
                        **gpu_metrics,
                        **memory_metrics,
                        **io_metrics
                    }
                    
                    # Write to log file
                    import json
                    f.write(json.dumps(log_entry) + "\n")
                    f.flush()
                    
                    # Update display
                    layout["header"].update(
                        Panel(f"[bold cyan]Kernel Performance Analyzer[/bold cyan] | "
                              f"Time: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))}",
                              border_style="cyan")
                    )
                    
                    # CPU Table
                    cpu_table = Table(title="CPU Metrics", show_header=True, header_style="bold magenta")
                    cpu_table.add_column("Metric", style="cyan")
                    cpu_table.add_column("Value", style="green")
                    cpu_table.add_row("User %", f"{cpu_metrics.get('cpu_user', 0):.1f}%")
                    cpu_table.add_row("System %", f"{cpu_metrics.get('cpu_sys', 0):.1f}%")
                    cpu_table.add_row("Idle %", f"{cpu_metrics.get('cpu_idle', 0):.1f}%")
                    cpu_table.add_row("Context Switches", f"{cpu_metrics.get('ctx_switches', 0):,}")
                    
                    # GPU Table
                    gpu_table = Table(title="GPU Metrics", show_header=True, header_style="bold yellow")
                    gpu_table.add_column("Metric", style="cyan")
                    gpu_table.add_column("Value", style="green")
                    if gpu_metrics.get('gpu_available'):
                        gpu_table.add_row("Utilization", f"{gpu_metrics.get('gpu_util', 0):.1f}%")
                        gpu_table.add_row("Memory Used", f"{gpu_metrics.get('gpu_mem_used', 0)} MB")
                        gpu_table.add_row("Temperature", f"{gpu_metrics.get('gpu_temp', 0)}°C")
                    else:
                        gpu_table.add_row("Status", "[red]No GPU detected[/red]")
                    
                    # Memory Table
                    mem_table = Table(title="Memory Metrics", show_header=True, header_style="bold blue")
                    mem_table.add_column("Metric", style="cyan")
                    mem_table.add_column("Value", style="green")
                    mem_table.add_row("Used", f"{memory_metrics.get('mem_used', 0):,} MB")
                    mem_table.add_row("Available", f"{memory_metrics.get('mem_available', 0):,} MB")
                    mem_table.add_row("Percent", f"{memory_metrics.get('mem_percent', 0):.1f}%")
                    
                    # I/O Table
                    io_table = Table(title="I/O Metrics", show_header=True, header_style="bold green")
                    io_table.add_column("Metric", style="cyan")
                    io_table.add_column("Value", style="green")
                    io_table.add_row("Read MB/s", f"{io_metrics.get('io_read_mb', 0):.2f}")
                    io_table.add_row("Write MB/s", f"{io_metrics.get('io_write_mb', 0):.2f}")
                    io_table.add_row("Read Ops/s", f"{io_metrics.get('io_read_count', 0):.0f}")
                    io_table.add_row("Write Ops/s", f"{io_metrics.get('io_write_count', 0):.0f}")
                    
                    layout["cpu"].update(cpu_table)
                    layout["memory"].update(mem_table)
                    layout["gpu"].update(gpu_table)
                    layout["io"].update(io_table)
                    layout["footer"].update(
                        Panel(f"[dim]Press Ctrl+C to stop monitoring[/dim]",
                              border_style="dim")
                    )
                    
                    time.sleep(interval)
                    
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Monitoring stopped by user[/bold yellow]")
        console.print(f"[green]Data saved to: {log_file}[/green]")


@app.command()
def analyze(
    logfile: str = typer.Argument(..., help="Path to the log file to analyze"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed analysis")
):
    """
    Analyze a performance log file and generate insights.
    
    Detects bottlenecks, under-utilization, and provides optimization suggestions.
    """
    log_path = Path(logfile)
    
    if not log_path.exists():
        console.print(f"[bold red]Error:[/bold red] Log file not found: {logfile}")
        raise typer.Exit(1)
    
    console.print(f"[bold cyan]Analyzing log file:[/bold cyan] {logfile}\n")
    
    # Parse log file
    parser = LogParser()
    data = parser.parse(logfile)
    
    if not data:
        console.print("[bold red]Error:[/bold red] No data found in log file")
        raise typer.Exit(1)
    
    console.print(f"[green]Loaded {len(data)} log entries[/green]\n")
    
    # Detect bottlenecks
    detector = BottleneckDetector()
    insights = detector.analyze(data)
    
    # Display insights
    console.print(Panel("[bold cyan]Performance Analysis Results[/bold cyan]", border_style="cyan"))
    console.print()
    
    # Summary statistics
    summary_table = Table(title="Summary Statistics", show_header=True, header_style="bold")
    summary_table.add_column("Metric", style="cyan")
    summary_table.add_column("Average", style="green")
    summary_table.add_column("Max", style="yellow")
    summary_table.add_column("Min", style="blue")
    
    if data:
        avg_cpu_user = sum(d.get('cpu_user', 0) for d in data) / len(data)
        max_cpu_user = max(d.get('cpu_user', 0) for d in data)
        min_cpu_user = min(d.get('cpu_user', 0) for d in data)
        
        avg_gpu_util = sum(d.get('gpu_util', 0) for d in data if d.get('gpu_available')) / max(1, sum(1 for d in data if d.get('gpu_available')))
        max_gpu_util = max((d.get('gpu_util', 0) for d in data if d.get('gpu_available')), default=0)
        min_gpu_util = min((d.get('gpu_util', 0) for d in data if d.get('gpu_available')), default=0)
        
        avg_mem = sum(d.get('mem_percent', 0) for d in data) / len(data)
        max_mem = max(d.get('mem_percent', 0) for d in data)
        min_mem = min(d.get('mem_percent', 0) for d in data)
        
        summary_table.add_row("CPU User %", f"{avg_cpu_user:.1f}", f"{max_cpu_user:.1f}", f"{min_cpu_user:.1f}")
        if avg_gpu_util > 0:
            summary_table.add_row("GPU Util %", f"{avg_gpu_util:.1f}", f"{max_gpu_util:.1f}", f"{min_gpu_util:.1f}")
        summary_table.add_row("Memory %", f"{avg_mem:.1f}", f"{max_mem:.1f}", f"{min_mem:.1f}")
    
    console.print(summary_table)
    console.print()
    
    # Display insights
    if insights:
        console.print(Panel("[bold yellow]Detected Issues & Recommendations[/bold yellow]", border_style="yellow"))
        console.print()
        
        for insight in insights:
            severity = insight.get('severity', 'info')
            icon = "🔴" if severity == "critical" else "🟡" if severity == "warning" else "🔵"
            console.print(f"{icon} [bold]{insight['type']}:[/bold] {insight['message']}")
            if insight.get('suggestion'):
                console.print(f"   [dim]→ {insight['suggestion']}[/dim]")
            console.print()
    else:
        console.print("[green]No significant issues detected![/green]\n")
    
    if verbose:
        # Show detailed metrics
        console.print(Panel("[bold cyan]Detailed Metrics[/bold cyan]", border_style="cyan"))
        # Additional verbose output can be added here


@app.command()
def export(
    logfile: str = typer.Argument(..., help="Path to the log file to export"),
    format: str = typer.Option("csv", "--format", "-f", help="Export format: csv or json"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output file path")
):
    """
    Export log file to CSV or JSON format.
    
    Converts the JSONL log file to a more readable format for analysis in other tools.
    """
    log_path = Path(logfile)
    
    if not log_path.exists():
        console.print(f"[bold red]Error:[/bold red] Log file not found: {logfile}")
        raise typer.Exit(1)
    
    # Parse log file
    parser = LogParser()
    data = parser.parse(logfile)
    
    if not data:
        console.print("[bold red]Error:[/bold red] No data found in log file")
        raise typer.Exit(1)
    
    # Determine output file
    if output:
        output_path = Path(output)
    else:
        base_name = log_path.stem
        if format == "csv":
            output_path = log_path.parent / f"{base_name}.csv"
        else:
            output_path = log_path.parent / f"{base_name}.json"
    
    # Export
    if format.lower() == "csv":
        export_to_csv(data, output_path)
        console.print(f"[green]Exported {len(data)} entries to CSV:[/green] {output_path}")
    elif format.lower() == "json":
        export_to_json(data, output_path)
        console.print(f"[green]Exported {len(data)} entries to JSON:[/green] {output_path}")
    else:
        console.print(f"[bold red]Error:[/bold red] Unsupported format: {format}")
        console.print("Supported formats: csv, json")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()

