# Kernel Performance Analyzer

A comprehensive Python-based CLI tool for analyzing Linux system performance during AI/ML workloads. Monitor CPU, GPU, memory, and I/O metrics in real-time, analyze historical logs, and get intelligent insights to optimize your workloads.

## 🚀 Features

- **Real-time Monitoring**: Live dashboard showing CPU, GPU, memory, and I/O metrics
- **Web Dashboard**: Beautiful web interface accessible from any browser
- **CLI Tool**: Command-line interface for terminal-based monitoring
- **Background Logging**: Automatic logging of performance metrics to JSONL format
- **Intelligent Analysis**: Detect bottlenecks, under-utilization, and performance issues
- **Export Capabilities**: Convert logs to CSV or JSON for further analysis
- **No Root Required**: Works without elevated privileges
- **GPU Support**: Automatic detection and monitoring of NVIDIA GPUs via nvidia-smi
- **Beautiful UI**: Rich terminal UI and modern web dashboard with charts

## 📋 Requirements

- Python 3.10 or higher
- Linux operating system (tested on Ubuntu, Debian, CentOS)
- Optional: NVIDIA GPU with nvidia-smi installed (for GPU monitoring)

## 🔧 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd kernel-performance-analyzer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Install as a package:
```bash
pip install -e .
```

After installation, you can use the `kpa` command directly:
```bash
kpa monitor
```

## 📖 Usage

### Web Dashboard (Recommended)

Start the web application for a browser-based dashboard:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the web app
python app.py
```

Then open your browser to: `http://localhost:5000`

**Features:**
- Real-time metrics updates every 2 seconds
- Interactive charts showing performance trends
- One-click log analysis
- Export logs directly from the browser
- Mobile-responsive design

**Deploy Online**: See [DEPLOYMENT.md](DEPLOYMENT.md) for instructions on deploying to Render, Railway, Heroku, and other platforms.

### Monitor System Performance (CLI)

Start live monitoring with a real-time dashboard:

```bash
python kpa_cli.py monitor
```

Or with custom interval and output file:

```bash
python kpa_cli.py monitor --interval 1.0 --output logs/custom_log.jsonl
```

**Options:**
- `--interval, -i`: Monitoring interval in seconds (default: 2.0)
- `--output, -o`: Custom output log file path (default: logs/perf_log.jsonl)

**Example Output:**
```
┌─────────────────────────────────────────────────────────┐
│ Kernel Performance Analyzer | Time: 2024-01-15 10:30:45 │
└─────────────────────────────────────────────────────────┘

┌──────────────┐  ┌──────────────┐
│ CPU Metrics  │  │ GPU Metrics  │
├──────────────┤  ├──────────────┤
│ User %: 45.2 │  │ Util: 78.5%  │
│ System: 8.3  │  │ Memory: 5400 │
│ Idle: 46.5   │  │ Temp: 72°C   │
└──────────────┘  └──────────────┘
```

### Analyze Log Files

Analyze a performance log file and get insights:

```bash
python kpa_cli.py analyze logs/perf_log.jsonl
```

Or with verbose output:

```bash
python kpa_cli.py analyze logs/perf_log.jsonl --verbose
```

**Example Output:**
```
┌─────────────────────────────────────┐
│ Performance Analysis Results        │
└─────────────────────────────────────┘

Summary Statistics
┌─────────────┬─────────┬───────┬───────┐
│ Metric      │ Average │ Max   │ Min   │
├─────────────┼─────────┼───────┼───────┤
│ CPU User %  │ 45.2    │ 89.3  │ 12.1  │
│ GPU Util %  │ 78.5    │ 95.2  │ 45.3  │
│ Memory %    │ 65.3    │ 82.1  │ 45.2  │
└─────────────┴─────────┴───────┴───────┘

🟡 CPU Bottleneck: High CPU usage detected (max: 89.3%, avg: 45.2%)
   → Consider pinning processes to fewer cores or reducing workload parallelism

🟡 GPU Under-utilization: GPU is under-utilized (avg: 25.3%, max: 45.2%)
   → Increase batch size, use data prefetching, or check for CPU-bound preprocessing
```

### Export Logs

Export log files to CSV or JSON format:

```bash
python kpa_cli.py export logs/perf_log.jsonl --format csv
python kpa_cli.py export logs/perf_log.jsonl --format json --output custom_output.json
```

**Options:**
- `--format, -f`: Export format: `csv` or `json` (default: csv)
- `--output, -o`: Custom output file path (default: same name with new extension)

## 📊 Metrics Collected

The tool collects the following metrics every monitoring interval:

### CPU Metrics
- **cpu_user**: User CPU usage percentage
- **cpu_sys**: System CPU usage percentage
- **cpu_idle**: Idle CPU percentage
- **ctx_switches**: Context switches per second

### GPU Metrics (if available)
- **gpu_util**: GPU utilization percentage
- **gpu_mem_used**: GPU memory used (MB)
- **gpu_temp**: GPU temperature (°C)
- **gpu_available**: Boolean indicating GPU availability

### Memory Metrics
- **mem_total**: Total system memory (MB)
- **mem_used**: Used memory (MB)
- **mem_available**: Available memory (MB)
- **mem_percent**: Memory usage percentage

### I/O Metrics
- **io_read_mb**: Disk read rate (MB/s)
- **io_write_mb**: Disk write rate (MB/s)
- **io_read_count**: Read operations per second
- **io_write_count**: Write operations per second

### Timestamp
- **timestamp**: Unix timestamp for each log entry

## 🔍 Insight Detection

The analyzer detects the following issues:

1. **CPU Bottlenecks**: High CPU usage (>85%)
2. **GPU Under-utilization**: Low GPU usage (<30%) when available
3. **Memory Pressure**: High memory usage (>85%)
4. **High Context Switching**: Excessive context switches (>10,000/sec)
5. **I/O Bottlenecks**: High disk I/O activity
6. **CPU-GPU Imbalance**: CPU busy while GPU idle or vice versa

Each insight includes:
- **Type**: Category of the issue
- **Message**: Description with metrics
- **Severity**: Critical, Warning, or Info
- **Suggestion**: Actionable optimization recommendation

## 🏗️ Architecture

```
kernel-performance-analyzer/
├── kpa_cli.py                 # Main CLI entry point
├── monitor/                   # Monitoring modules
│   ├── cpu_monitor.py        # CPU metrics collection
│   ├── gpu_monitor.py        # GPU metrics collection
│   ├── memory_monitor.py     # Memory metrics collection
│   └── io_monitor.py         # I/O metrics collection
├── analyzer/                  # Analysis modules
│   ├── log_parser.py         # Log file parsing
│   └── bottleneck_detector.py # Bottleneck detection logic
├── utils/                     # Utility modules
│   ├── system_info.py        # System information
│   └── file_utils.py         # File operations
├── logs/                      # Log directory (created automatically)
├── README.md                  # This file
├── requirements.txt           # Python dependencies
└── setup.py                   # Package setup
```

### Module Responsibilities

- **kpa_cli.py**: Command-line interface using Typer, orchestrates monitoring and analysis
- **monitor/**: Collects real-time system metrics using psutil and nvidia-smi
- **analyzer/**: Parses logs and detects performance bottlenecks
- **utils/**: Helper functions for file operations and system info

## 📝 Log File Format

Logs are stored in JSONL (JSON Lines) format, where each line is a JSON object:

```json
{"timestamp": 1705312245.123, "cpu_user": 45.2, "cpu_sys": 8.3, "cpu_idle": 46.5, "ctx_switches": 5023, "mem_used": 3400, "mem_available": 12000, "mem_percent": 22.1, "gpu_available": true, "gpu_util": 76.5, "gpu_mem_used": 5400, "gpu_temp": 72, "io_read_mb": 12.5, "io_write_mb": 3.2}
```

## 🎯 Example Workflow

1. **Start monitoring during training:**
   ```bash
   python kpa_cli.py monitor --interval 2.0
   ```

2. **Let it run during your ML workload** (press Ctrl+C to stop)

3. **Analyze the collected data:**
   ```bash
   python kpa_cli.py analyze logs/perf_log.jsonl
   ```

4. **Export for further analysis:**
   ```bash
   python kpa_cli.py export logs/perf_log.jsonl --format csv
   ```

5. **Review insights and optimize** based on recommendations

## 🌐 Web Deployment

Deploy the web dashboard online for remote monitoring:

- **Render** (Free tier available) - See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Railway** ($5 free credit/month) - See [DEPLOYMENT.md](DEPLOYMENT.md)
- **Heroku** - See [DEPLOYMENT.md](DEPLOYMENT.md)
- **PythonAnywhere** - See [DEPLOYMENT.md](DEPLOYMENT.md)
- **DigitalOcean App Platform** - See [DEPLOYMENT.md](DEPLOYMENT.md)

Quick deploy to Render:
1. Sign up at [render.com](https://render.com)
2. Connect your GitHub repo
3. Use build command: `pip install -r requirements.txt`
4. Use start command: `gunicorn app:app --bind 0.0.0.0:$PORT`
5. Deploy!

## 🚧 Future Improvements

- [ ] Support for multiple GPUs
- [ ] Network I/O monitoring
- [ ] Process-specific monitoring
- [ ] Real-time alerting
- [ ] User authentication for web dashboard
- [ ] Integration with ML frameworks (TensorFlow, PyTorch)
- [ ] Performance regression detection
- [ ] Automated optimization suggestions
- [ ] Historical trend analysis
- [ ] Export to Prometheus/Grafana format
- [ ] WebSocket support for real-time updates

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [Typer](https://typer.tiangolo.com/) for CLI
- Uses [psutil](https://github.com/giampaolo/psutil) for system metrics
- Uses [Rich](https://github.com/Textualize/rich) for beautiful terminal output
- GPU monitoring via nvidia-smi

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Note**: This tool is designed for Linux systems. GPU monitoring requires nvidia-smi to be installed and accessible. The tool gracefully handles systems without GPU support.

