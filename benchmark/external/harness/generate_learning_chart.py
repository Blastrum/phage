#!/usr/bin/env python3
"""
Generate learning curve chart (SVG) from Stage 4 results.

Usage:
    python generate_learning_chart.py [--input results/stage-4/learning_curve.json]

Outputs:
    results/stage-4/learning_curve.svg
    results/stage-4/learning_curve_summary.md
"""

import json
import sys
from pathlib import Path

if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results" / "stage-4"


def generate_svg(curve: dict) -> str:
    """Generate an SVG learning curve chart."""
    groups = curve.get("groups", {})
    agg = curve.get("aggregate", {})

    frozen_cum = agg.get("frozen", {}).get("cumulative_pass", [])
    learning_cum = agg.get("learning", {}).get("cumulative_pass", [])
    n = len(frozen_cum)

    if n == 0:
        return "<svg><text>No data</text></svg>"

    # Chart dimensions
    W, H = 800, 400
    PAD_L, PAD_R, PAD_T, PAD_B = 60, 30, 40, 50
    plot_w = W - PAD_L - PAD_R
    plot_h = H - PAD_T - PAD_B

    def x(i):
        return PAD_L + (i / max(n - 1, 1)) * plot_w

    def y(val):
        return PAD_T + plot_h - (val / 100) * plot_h

    # Build polyline points
    def polyline(data):
        return " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(data))

    frozen_line = polyline(frozen_cum)
    learning_line = polyline(learning_cum)

    # Y-axis labels (0%, 20%, 40%, 60%, 80%, 100%)
    y_labels = ""
    for pct in range(0, 101, 20):
        yp = y(pct)
        y_labels += (f'<line x1="{PAD_L}" y1="{yp:.0f}" '
                     f'x2="{W - PAD_R}" y2="{yp:.0f}" '
                     f'stroke="#21262d" stroke-width="1"/>\n')
        y_labels += (f'<text x="{PAD_L - 8}" y="{yp + 4:.0f}" '
                     f'text-anchor="end" fill="#8b949e" '
                     f'font-size="12">{pct}%</text>\n')

    # X-axis labels (task numbers)
    x_labels = ""
    for i in range(n):
        xp = x(i)
        x_labels += (f'<text x="{xp:.0f}" y="{H - PAD_B + 20}" '
                     f'text-anchor="middle" fill="#8b949e" '
                     f'font-size="12">T{i+1}</text>\n')

    # Data points
    frozen_dots = ""
    for i, v in enumerate(frozen_cum):
        frozen_dots += (f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="4" '
                        f'fill="#8b949e" stroke="#0d1117" stroke-width="1.5"/>\n')

    learning_dots = ""
    for i, v in enumerate(learning_cum):
        learning_dots += (f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="4" '
                          f'fill="#3fb950" stroke="#0d1117" stroke-width="1.5"/>\n')

    # Delta annotation at last point
    if frozen_cum and learning_cum:
        delta = learning_cum[-1] - frozen_cum[-1]
        delta_color = "#3fb950" if delta > 0 else "#f85149" if delta < 0 else "#8b949e"
        delta_text = f"+{delta:.0f}pp" if delta > 0 else f"{delta:.0f}pp"
        delta_annotation = (
            f'<text x="{x(n-1) + 10:.0f}" y="{y(learning_cum[-1]) - 8:.0f}" '
            f'fill="{delta_color}" font-size="14" font-weight="700">'
            f'{delta_text}</text>')
    else:
        delta_annotation = ""

    f_rate = agg.get("frozen_rate", 0)
    l_rate = agg.get("learning_rate", 0)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"
     style="background:#0d1117; border-radius:8px">
  <style>
    text {{ font-family: -apple-system, 'Segoe UI', sans-serif; }}
  </style>

  <!-- Title -->
  <text x="{W//2}" y="24" text-anchor="middle" fill="#f0f6fc"
        font-size="16" font-weight="700">Learning Accumulation Curve</text>

  <!-- Grid -->
  {y_labels}

  <!-- X axis labels -->
  {x_labels}

  <!-- Axis labels -->
  <text x="{PAD_L - 45}" y="{PAD_T + plot_h//2}" fill="#8b949e"
        font-size="12" transform="rotate(-90,{PAD_L - 45},{PAD_T + plot_h//2})"
        text-anchor="middle">Cumulative Solve Rate</text>
  <text x="{PAD_L + plot_w//2}" y="{H - 5}" fill="#8b949e"
        font-size="12" text-anchor="middle">Task Order</text>

  <!-- Frozen line -->
  <polyline points="{frozen_line}" fill="none"
            stroke="#8b949e" stroke-width="2.5" stroke-linecap="round"/>
  {frozen_dots}

  <!-- Learning line -->
  <polyline points="{learning_line}" fill="none"
            stroke="#3fb950" stroke-width="2.5" stroke-linecap="round"/>
  {learning_dots}

  <!-- Delta annotation -->
  {delta_annotation}

  <!-- Legend -->
  <rect x="{W - 220}" y="{PAD_T + 5}" width="12" height="12" rx="2" fill="#8b949e"/>
  <text x="{W - 204}" y="{PAD_T + 15}" fill="#c9d1d9" font-size="12">
    Frozen ({f_rate:.0f}%)</text>
  <rect x="{W - 220}" y="{PAD_T + 25}" width="12" height="12" rx="2" fill="#3fb950"/>
  <text x="{W - 204}" y="{PAD_T + 35}" fill="#c9d1d9" font-size="12">
    Learning ({l_rate:.0f}%)</text>
</svg>"""
    return svg


def generate_summary(curve: dict) -> str:
    """Generate markdown summary."""
    agg = curve.get("aggregate", {})
    groups = curve.get("groups", {})
    mode = curve.get("mode", "unknown")

    lines = [
        "# Stage 4: Learning Accumulation Results",
        "",
        f"**Mode**: {mode}",
        f"**Time cap**: {curve.get('time_cap_min', 'N/A')} min/task",
        "",
        "## Aggregate",
        "",
        f"| Lane | Solve Rate | Total |",
        f"|------|-----------|-------|",
        f"| Frozen | {agg.get('frozen_rate', 0):.1f}% | "
        f"{agg.get('frozen', {}).get('total', 0)} |",
        f"| Learning | {agg.get('learning_rate', 0):.1f}% | "
        f"{agg.get('learning', {}).get('total', 0)} |",
        f"| **Delta** | **{agg.get('delta_pp', 0):+.1f}pp** | |",
        "",
        "## Per-Group",
        "",
        "| Group | Frozen | Learning | Delta |",
        "|-------|--------|----------|-------|",
    ]

    for gname, gdata in groups.items():
        f_pass = gdata["frozen"]["total_pass"]
        l_pass = gdata["learning"]["total_pass"]
        n = gdata["task_count"]
        delta = (l_pass - f_pass) / n * 100 if n else 0
        lines.append(
            f"| {gname} | {f_pass}/{n} ({f_pass/n*100:.0f}%) | "
            f"{l_pass}/{n} ({l_pass/n*100:.0f}%) | {delta:+.0f}pp |"
        )

    lines.extend([
        "",
        "## Learning Curve",
        "",
        "See `learning_curve.svg` for the visual chart.",
    ])

    return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(RESULTS_DIR / "learning_curve.json"))
    args = parser.parse_args()

    with open(args.input) as f:
        curve = json.load(f)

    svg = generate_svg(curve)
    svg_path = RESULTS_DIR / "learning_curve.svg"
    svg_path.write_text(svg, encoding="utf-8")
    print(f"SVG chart: {svg_path}")

    summary = generate_summary(curve)
    summary_path = RESULTS_DIR / "learning_curve_summary.md"
    summary_path.write_text(summary, encoding="utf-8")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
