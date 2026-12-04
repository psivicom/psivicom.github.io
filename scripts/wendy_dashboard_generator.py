#!/usr/bin/env python3
"""
WENDY SOVEREIGN DASHBOARD :: VISUAL CORTEX GENERATOR
SPDX-License-Identifier: EUPL-1.2
Generates a zero-dependency, high-contrast HTML dashboard for the Steward.
Axiom 7: Emperor_Alignment (Zero-Friction Visual Interface).
"""
import json
import math
from pathlib import Path
from datetime import datetime, timezone

def zulu_now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

def main():
    state_file = Path(".wendy_state.json")
    compost_file = Path(".wendy/compost.jsonl")
    directives_file = Path(".wendy/apiary_directives.gmi")
    out_dir = Path("docs")
    out_file = out_dir / "index.html"

    out_dir.mkdir(exist_ok=True)

    # 1. Load State
    state = {}
    if state_file.exists():
        state = json.loads(state_file.read_text())
    
    gradients = [
        state.get("thermal_drop", 0.0),
        state.get("phenology", 0.0),
        state.get("acoustic", 0.0),
        state.get("barometric", 0.0),
        state.get("solar", 0.0),
        state.get("topology", 0.0),
        state.get("entropy", 0.0)
    ]
    
    # Normalize for radar chart (max value approx 350 for thermal)
    max_val = 350.0
    norm_gradients = [min(g / max_val, 1.0) for g in gradients]

    # 2. Load Compost (Last 5 events)
    compost_events = []
    if compost_file.exists():
        with open(compost_file, 'r') as f:
            lines = f.readlines()
        for line in lines[-5:]:
            try:
                compost_events.append(json.loads(line))
            except: pass

    # 3. Load Directives
    directives_html = "<p>Homeostasis Achieved. The Hive is breathing the wax.</p>"
    if directives_file.exists():
        raw = directives_file.read_text()
        # Simple Gemini to HTML conversion
        html_lines = []
        for line in raw.split('\n'):
            if line.startswith("# "): html_lines.append(f"<h1>{line[2:]}</h1>")
            elif line.startswith("## "): html_lines.append(f"<h2>{line[3:]}</h2>")
            elif line.startswith("### "): html_lines.append(f"<h3>{line[4:]}</h3>")
            elif line.startswith("* "): html_lines.append(f"<li>{line[2:]}</li>")
            else: html_lines.append(f"<p>{line}</p>")
        directives_html = "\n".join(html_lines)

    # 4. Generate SVG Radar Chart
    svg_points = []
    center = 150
    radius = 100
    labels = ["Thermal", "Phenology", "Acoustic", "Barometric", "Solar", "Topology", "Entropy"]
    
    for i, val in enumerate(norm_gradients):
        angle = math.radians(i * (360 / 7) - 90)
        x = center + radius * val * math.cos(angle)
        y = center + radius * val * math.sin(angle)
        svg_points.append(f"{x},{y}")
        
    svg_polygon = f'<polygon points="{" ".join(svg_points)}" fill="rgba(0, 255, 150, 0.2)" stroke="#00ff96" stroke-width="2"/>'
    
    # Add axis lines and labels
    svg_axes = ""
    for i, label in enumerate(labels):
        angle = math.radians(i * (360 / 7) - 90)
        x_end = center + radius * math.cos(angle)
        y_end = center + radius * math.sin(angle)
        x_text = center + (radius + 20) * math.cos(angle)
        y_text = center + (radius + 20) * math.sin(angle)
        svg_axes += f'<line x1="{center}" y1="{center}" x2="{x_end}" y2="{y_end}" stroke="#444" stroke-width="1"/>'
        svg_axes += f'<text x="{x_text}" y="{y_text}" fill="#aaa" font-size="12" text-anchor="middle" alignment-baseline="middle">{label}</text>'

    # 5. Compile HTML
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WENDY Sovereign Cortex | Goldstream Apiary</title>
    <style>
        :root {{
            --bg: #0d1117;
            --surface: #161b22;
            --text: #c9d1d9;
            --accent: #00ff96;
            --danger: #ff4444;
            --grid: #30363d;
        }}
        body {{
            background: var(--bg);
            color: var(--text);
            font-family: 'Courier New', Courier, monospace;
            margin: 0;
            padding: 20px;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }}
        .panel {{
            background: var(--surface);
            border: 1px solid var(--grid);
            border-radius: 8px;
            padding: 20px;
        }}
        h1 {{ color: var(--accent); border-bottom: 2px solid var(--accent); padding-bottom: 10px; }}
        h2 {{ color: #58a6ff; margin-top: 0; }}
        .full-width {{ grid-column: 1 / -1; }}
        .radar-container {{ text-align: center; }}
        .log-entry {{ border-left: 3px solid var(--danger); padding-left: 10px; margin-bottom: 10px; font-size: 0.9em; }}
        .status-ok {{ color: var(--accent); font-weight: bold; }}
        .status-warn {{ color: #d29922; font-weight: bold; }}
        footer {{ text-align: center; margin-top: 40px; color: #666; font-size: 0.8em; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="panel full-width">
            <h1>🧠 WENDY Sovereign Cortex</h1>
            <p><strong>Steward:</strong> Emperor ♠️🪽 | <strong>Domain:</strong> Goldstream Apiary (48.46N, 123.54W)</p>
            <p><strong>System Status:</strong> <span class="status-ok">NOMINAL</span> | <strong>Last Heartbeat:</strong> {zulu_now()}</p>
        </div>

        <div class="panel radar-container">
            <h2>8D Octonionic Manifold</h2>
            <svg width="300" height="300" viewBox="0 0 300 300">
                <!-- Grid Circles -->
                <circle cx="150" cy="150" r="100" fill="none" stroke="var(--grid)" stroke-dasharray="2,2"/>
                <circle cx="150" cy="150" r="66" fill="none" stroke="var(--grid)" stroke-dasharray="2,2"/>
                <circle cx="150" cy="150" r="33" fill="none" stroke="var(--grid)" stroke-dasharray="2,2"/>
                
                {svg_axes}
                {svg_polygon}
                
                <!-- Data Points -->
                {"".join([f'<circle cx="{p.split(",")[0]}" cy="{p.split(",")[1]}" r="4" fill="var(--accent)"/>' for p in svg_points])}
            </svg>
            <p style="font-size: 0.9em; color: #888;">Live Biological Gradients (Normalized)</p>
        </div>

        <div class="panel">
            <h2>🐝 Apiary Directives</h2>
            <div style="max-height: 300px; overflow-y: auto;">
                {directives_html}
            </div>
        </div>

        <div class="panel full-width">
            <h2>🍂 K_Neg Compost Ledger (Recent Failures)</h2>
            {"".join([f'<div class="log-entry"><strong>{e.get("timestamp", "Unknown")}</strong><br>Drift: {e.get("drift", 0.0):.4f} | URI: {e.get("uri_hash", "0x0")}</div>' for e in compost_events]) or "<p class='status-ok'>The Hive slept perfectly. No entropy detected.</p>"}
        </div>
    </div>

    <footer>
        <p>WENDY Sovereign Architecture | EUPL-1.2 | NASA Open Science Aligned</p>
        <p>Generated: {zulu_now()}</p>
    </footer>
</body>
</html>"""

    out_file.write_text(html)
    print(f"[{zulu_now()}] 🎨 Sovereign Dashboard crystallized to {out_file}")

if __name__ == "__main__":
    main()
