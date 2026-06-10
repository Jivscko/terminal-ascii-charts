#!/usr/bin/env python3
"""
terminal-ascii-charts: Render charts as ASCII art directly in your terminal.

Supports bar charts, horizontal bar charts, sparklines, and histograms.
No external dependencies — pure Python stdlib.
"""

import sys
import math
import argparse
from typing import List, Tuple, Optional

# Unicode block characters for rendering
BLOCKS = [" ", "▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
HORIZONTAL_BLOCKS = [" ", "▏", "▎", "▍", "▌", "▋", "▊", "▉", "█"]

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
COLORS = [
    "\033[31m",  # red
    "\033[32m",  # green
    "\033[33m",  # yellow
    "\033[34m",  # blue
    "\033[35m",  # magenta
    "\033[36m",  # cyan
]


def bar_chart(
    data: List[float],
    labels: Optional[List[str]] = None,
    width: int = 60,
    title: str = "",
    color: bool = True,
) -> str:
    """Render a vertical bar chart."""
    if not data:
        return "(no data)"

    max_val = max(abs(v) for v in data)
    if max_val == 0:
        max_val = 1

    if labels is None:
        labels = [str(i) for i in range(len(data))]

    max_label_len = max(len(str(l)) for l in labels)
    chart_height = 20
    lines = []

    if title:
        lines.append(f"{BOLD}{title}{RESET}" if color else title)
        lines.append("")

    # Build rows top to bottom
    for row in range(chart_height, 0, -1):
        threshold = (row / chart_height) * max_val
        line = ""
        for val in data:
            if val >= threshold:
                c = COLORS[0] if color else ""
                r = RESET if color else ""
                line += f" {c}██{r}"
            else:
                line += "   "
        # Add Y-axis label on the left
        if row == chart_height:
            label = f"{max_val:>8.1f} │"
        elif row == chart_height // 2:
            label = f"{max_val/2:>8.1f} │"
        elif row == 1:
            label = f"{'0':>8s} │"
        else:
            label = "         │"
        lines.append(f"{label}{line}")

    # X-axis
    lines.append("         └" + "───" * len(data))

    # Labels
    label_line = "          "
    for lbl in labels:
        label_line += f"{str(lbl)[:3]:>3s}"
    lines.append(label_line)

    return "\n".join(lines)


def horizontal_bar(
    data: List[float],
    labels: Optional[List[str]] = None,
    width: int = 50,
    title: str = "",
    color: bool = True,
) -> str:
    """Render a horizontal bar chart."""
    if not data:
        return "(no data)"

    max_val = max(abs(v) for v in data)
    if max_val == 0:
        max_val = 1

    if labels is None:
        labels = [str(i) for i in range(len(data))]

    max_label_len = max(len(str(l)) for l in labels)
    lines = []

    if title:
        lines.append(f"{BOLD}{title}{RESET}" if color else title)
        lines.append("")

    for i, (val, label) in enumerate(zip(data, labels)):
        bar_len = (val / max_val) * width
        full_blocks = int(bar_len)
        partial = int((bar_len - full_blocks) * 8)

        color_code = COLORS[i % len(COLORS)] if color else ""
        reset = RESET if color else ""

        bar = f"{color_code}{'█' * full_blocks}{BLOCKS[partial]}{reset}"
        padding = " " * (width - full_blocks - (1 if partial > 0 else 0))
        lbl = f"{str(label):>{max_label_len}}"
        lines.append(f"  {lbl} │{bar}{padding}│ {val:.1f}")

    lines.append(f"  {'':>{max_label_len}} └{'─' * width}┘")

    return "\n".join(lines)


def sparkline(data: List[float], width: Optional[int] = None, color: bool = True) -> str:
    """Render a sparkline using Unicode block characters."""
    if not data:
        return ""

    min_val = min(data)
    max_val = max(data)
    val_range = max_val - min_val if max_val != min_val else 1

    result = ""
    for val in data:
        normalized = (val - min_val) / val_range
        idx = int(normalized * (len(BLOCKS) - 1))
        c = COLORS[2] if color else ""
        r = RESET if color else ""
        result += f"{c}{BLOCKS[idx]}{r}"

    # Add min/max labels
    if color:
        result += f" {DIM}(min:{min_val:.1f} max:{max_val:.1f}){RESET}"
    else:
        result += f" (min:{min_val:.1f} max:{max_val:.1f})"

    return result


def histogram(
    data: List[float],
    bins: int = 10,
    width: int = 50,
    title: str = "",
    color: bool = True,
) -> str:
    """Render a histogram of the data distribution."""
    if not data:
        return "(no data)"

    min_val = min(data)
    max_val = max(data)
    bin_width = (max_val - min_val) / bins if max_val != min_val else 1

    counts = [0] * bins
    for val in data:
        idx = min(int((val - min_val) / bin_width), bins - 1)
        counts[idx] += 1

    max_count = max(counts) if max(counts) > 0 else 1
    lines = []

    if title:
        lines.append(f"{BOLD}{title}{RESET}" if color else title)
        lines.append("")

    for i in range(bins):
        lo = min_val + i * bin_width
        hi = lo + bin_width
        bar_len = int((counts[i] / max_count) * width)
        c = COLORS[4] if color else ""
        r = RESET if color else ""
        bar = f"{c}{'█' * bar_len}{r}"
        label = f"[{lo:6.1f}-{hi:6.1f})"
        lines.append(f"  {label} │{bar} {counts[i]}")

    lines.append(f"  {'':>16} └{'─' * width}")
    lines.append(f"  {'':>16} {'0':>{width // 2}}{str(max_count):>{width // 2}}")

    return "\n".join(lines)


def read_data_from_stdin() -> List[float]:
    """Read numeric data from stdin (one value per line or CSV)."""
    data = []
    for line in sys.stdin:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for part in line.replace(",", " ").split():
            try:
                data.append(float(part))
            except ValueError:
                continue
    return data


def main():
    parser = argparse.ArgumentParser(
        description="Render ASCII charts in the terminal.",
        epilog="Examples:\n"
        "  echo '3 7 2 8 5 9 1 6 4' | python ascii_charts.py bar\n"
        "  seq 0 20 | python ascii_charts.py spark\n"
        "  python ascii_charts.py hist --bins 5 < random_numbers.txt\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "chart_type",
        choices=["bar", "hbar", "spark", "hist"],
        help="Chart type: bar (vertical), hbar (horizontal), spark (sparkline), hist (histogram)",
    )
    parser.add_argument("--title", "-t", default="", help="Chart title")
    parser.add_argument("--width", "-w", type=int, default=50, help="Chart width")
    parser.add_argument("--bins", "-b", type=int, default=10, help="Number of histogram bins")
    parser.add_argument(
        "--label", "-l", action="append", help="Data labels (repeat for each)"
    )
    parser.add_argument(
        "--no-color", action="store_true", help="Disable ANSI color codes"
    )
    parser.add_argument(
        "data", nargs="*", type=float, help="Data values (or read from stdin)"
    )

    args = parser.parse_args()

    # Get data from args or stdin
    if args.data:
        data = list(args.data)
    elif not sys.stdin.isatty():
        data = read_data_from_stdin()
    else:
        parser.print_help()
        sys.exit(1)

    if not data:
        print("Error: no data provided.", file=sys.stderr)
        sys.exit(1)

    color = not args.no_color

    if args.chart_type == "bar":
        print(bar_chart(data, labels=args.label, width=args.width, title=args.title, color=color))
    elif args.chart_type == "hbar":
        print(horizontal_bar(data, labels=args.label, width=args.width, title=args.title, color=color))
    elif args.chart_type == "spark":
        print(sparkline(data, color=color))
    elif args.chart_type == "hist":
        print(histogram(data, bins=args.bins, width=args.width, title=args.title, color=color))


if __name__ == "__main__":
    main()
