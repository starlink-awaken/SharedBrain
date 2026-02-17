import os
import time
from typing import Dict, Any, List


class VisualPrism:
    def __init__(self, output_dir: str = "09-output/visuals"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_mermaid(self, chart_type: str, data: Dict[str, Any], filename: str) -> str:
        path = os.path.join(self.output_dir, f"{filename}.mmd")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"graph TD\n")
            for node, target in data.items():
                f.write(f"    {node} --> {target}\n")
        return path

    def generate_consciousness_map(self, stream_data: List[Dict[str, Any]], filename: str) -> str:
        path = os.path.join(self.output_dir, f"{filename}_neural.mmd")
        with open(path, "w", encoding="utf-8") as f:
            f.write("graph LR\n")
            f.write(
                "    classDef impulse fill:#00ff00,stroke:#333,stroke-width:4px,stroke-dasharray: 5 5;\n"
            )
            for item in stream_data:
                f.write(f"    {item['from']} -- {item['intensity']} --> {item['to']}\n")
                if item.get("active"):
                    f.write(f"    class {item['from']} impulse;\n")
        return path

    def generate_evolution_heatmap(self, matrix_data: Dict[str, Any], filename: str) -> str:
        path = os.path.join(self.output_dir, f"{filename}_heat.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# System Evolution Heatmap\n\n")
            f.write("| Pillar | Maturity | Velocity | Status |\n")
            f.write("| :--- | :--- | :--- | :--- |\n")
            for pillar, stats in matrix_data.items():
                heat = "🔥" * (stats["maturity"] // 20)
                f.write(f"| {pillar} | {stats['maturity']}% | {stats['velocity']} | {heat} |\n")
        return path

    def generate_report(self, title: str, content: str) -> str:
        path = os.path.join(self.output_dir, f"report_{int(time.time())}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# {title}\n\n{content}\n")
        return path

    def generate_pulsar_dashboard(self, pulsar_stats: List[Dict[str, Any]], filename: str) -> str:
        path = os.path.join(self.output_dir, f"{filename}_dashboard.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# PAO Neural Pulsar Dashboard\n\n")
            f.write("| Timestamp | Success Rate | CPU | Memory | Status |\n")
            f.write("| :--- | :--- | :--- | :--- | :--- |\n")
            for entry in pulsar_stats:
                status_icon = "🟢" if entry["success_rate"] > 0.9 else "🟡"
                if entry["success_rate"] < 0.7:
                    status_icon = "🔴"
                f.write(
                    f"| {entry['time']} | {entry['success_rate'] * 100}% | {entry['cpu']}% | {entry['mem']}MB | {status_icon} |\n"
                )
        return path

    def generate_neural_stream(self, events: List[Dict[str, Any]], filename: str) -> str:
        path = os.path.join(self.output_dir, f"{filename}_stream.html")

        svg_content = ""
        y_pos = 50
        for event in events:
            color = "#00ff00" if event.get("success", True) else "#ff0000"
            # 2026 Optimization: Stream Intensity
            opacity = event.get("intensity", 1.0)
            svg_content += (
                f'<circle cx="50" cy="{y_pos}" r="10" fill="{color}" fill-opacity="{opacity}" />'
            )
            svg_content += f'<text x="80" y="{y_pos + 5}" fill="white" font-family="monospace" fill-opacity="{opacity}">{event["timestamp"]} - {event["type"]}</text>'
            y_pos += 40

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ background-color: #1a1a1a; color: white; }}
                svg {{ width: 100%; height: {y_pos + 50}px; }}
                /* 2026 Optimization: Pulse Animation */
                @keyframes pulse {{
                    0% {{ opacity: 0.4; }}
                    50% {{ opacity: 1; }}
                    100% {{ opacity: 0.4; }}
                }}
                circle {{ animation: pulse 2s infinite; }}
            </style>
        </head>
        <body>
            <h1>Neural Consciousness Stream (Live)</h1>
            <svg>
                {svg_content}
            </svg>
        </body>
        </html>
        """

        with open(path, "w", encoding="utf-8") as f:
            f.write(html_content)
        return path

    def generate_symbiosis_dashboard(self, data: Dict[str, Any], filename: str) -> str:
        """Generates the Epoch 3 Symbiosis Dashboard."""
        path = os.path.join(self.output_dir, f"{filename}_symbiosis.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write("# SharedBrain Symbiosis Dashboard (Epoch 3)\n\n")

            f.write("## 🔮 Intent Prediction\n")
            prediction = data.get("prediction", "None")
            f.write(f"**Predicted Next Intent**: `{prediction}`\n\n")

            f.write("## 💡 Active Suggestions\n")
            suggestions = data.get("suggestions", [])
            for s in suggestions:
                f.write(f"- [ ] {s}\n")
            if not suggestions:
                f.write("No active suggestions.\n")

            f.write("\n## 🧠 Resonance Score\n")
            score = data.get("resonance_score", 0.0)
            f.write(f"**Current Resonance**: `{score * 100}%` " + ("🔥" * int(score * 5)) + "\n")

        return path


if __name__ == "__main__":
    prism = VisualPrism()
    p = prism.generate_consciousness_map(
        [
            {"from": "Input", "to": "Cortex", "intensity": "0.9", "active": True},
            {"from": "Cortex", "to": "Action", "intensity": "0.7"},
        ],
        "brain_activity",
    )
    print(f"Generated neural map: {p}")

    h = prism.generate_evolution_heatmap(
        {
            "00-Origin": {"maturity": 100, "velocity": "Stable"},
            "08-Infra": {"maturity": 85, "velocity": "Fast"},
        },
        "evolution",
    )
    print(f"Generated heatmap: {h}")

    d = prism.generate_pulsar_dashboard(
        [
            {"time": "18:40", "success_rate": 0.95, "cpu": 5, "mem": 120},
            {"time": "18:45", "success_rate": 0.88, "cpu": 8, "mem": 135},
            {"time": "18:50", "success_rate": 0.65, "cpu": 12, "mem": 180},
        ],
        "pao_status",
    )
    print(f"Generated pulsar dashboard: {d}")
