# terminal-ascii-charts

Render beautiful charts directly in your terminal. Zero dependencies — pure Python stdlib.

## Features

- **Vertical bar charts** — classic bar chart with labels
- **Horizontal bar charts** — great for comparing named categories
- **Sparklines** — inline mini charts for dashboards
- **Histograms** — data distribution visualization
- ANSI color support with auto-detection
- Reads from stdin, arguments, or piped data

## Installation

```bash
# Clone and use directly (no install needed)
git clone https://github.com/Jivscko/terminal-ascii-charts.git
cd terminal-ascii-charts

# Or just copy ascii_charts.py into your project
curl -O https://raw.githubusercontent.com/Jivscko/terminal-ascii-charts/main/ascii_charts.py
chmod +x ascii_charts.py
```

No dependencies. Python 3.7+ only.

## Usage

### Vertical Bar Chart

```bash
echo "3 7 2 8 5 9 1 6 4" | python3 ascii_charts.py bar --title "Sales by Month"
```

### Horizontal Bar Chart

```bash
echo "45 72 88 31 60" | python3 ascii_charts.py hbar --label Python --label JS --label Go --label Rust --label "C++" --title "Popularity"
```

### Sparkline (inline)

```bash
python3 -c "import random; [print(random.randint(10,90)) for _ in range(30)]" | python3 ascii_charts.py spark
```

### Histogram

```bash
echo "12 45 23 67 34 89 23 45 56 78 12 34 45 56 67" | python3 ascii_charts.py hist --bins 8 --title "CPU Usage Distribution"
```

### Pipe from other tools

```bash
# Disk usage by directory
du -s ~/projects/* 2>/dev/null | awk '{print $1}' | python3 ascii_charts.py bar --title "Disk Usage (KB)"

# Git commits per day (last 30 days)
git log --format='%ad' --date=format:'%Y-%m-%d' --since='30 days ago' | sort | uniq -c | awk '{print $1}' | python3 ascii_charts.py spark

# Response times from logs
grep 'response_time' app.log | awk '{print $NF}' | python3 ascii_charts.py hist --bins 15 --title "API Latency (ms)"
```

## Command Reference

```
usage: ascii_charts.py [-h] [--title TITLE] [--width WIDTH] [--bins BINS]
                       [--label LABEL] [--no-color]
                       {bar,hbar,spark,hist} [data ...]

positional arguments:
  {bar,hbar,spark,hist}  Chart type
  data                   Data values (or read from stdin)

optional arguments:
  --title, -t            Chart title
  --width, -w WIDTH      Chart width (default: 50)
  --bins, -b BINS        Histogram bins (default: 10)
  --label, -l LABEL      Data labels (repeat for each)
  --no-color             Disable ANSI colors
```

## License

MIT
