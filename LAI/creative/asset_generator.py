"""Generate actual files from creative zone output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class AssetGenerator:
    """Converts creative zone concepts into actual files on disk."""

    def __init__(self, output_dir: str | Path | None = None) -> None:
        self.output_dir = Path(output_dir or Path.cwd() / "creative_output")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_3d_model(self, model_data: dict[str, Any]) -> str:
        """Generate a 3D model file (OBJ format)."""
        name = model_data.get("name", "model").replace(" ", "_")
        filepath = self.output_dir / f"{name}.obj"
        
        lines = ["# Generated 3D Model\n"]
        vertices = model_data.get("vertices", [])
        faces = model_data.get("faces", [])
        
        for v in vertices:
            lines.append(f"v {v[0]} {v[1]} {v[2]}\n")
        for f in faces:
            lines.append(f"f {f[0]} {f[1]} {f[2]}\n")
        
        filepath.write_text("".join(lines))
        return str(filepath)

    def generate_svg_sketch(self, sketch_data: dict[str, Any]) -> str:
        """Generate a 2D SVG sketch."""
        name = sketch_data.get("name", "sketch").replace(" ", "_")
        filepath = self.output_dir / f"{name}.svg"
        
        width = sketch_data.get("width", 800)
        height = sketch_data.get("height", 600)
        strokes = sketch_data.get("strokes", [])
        
        svg_lines = [
            f'<svg width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg">\n',
            '<style>path{stroke:#1f2a34;stroke-width:2;fill:none}</style>\n',
        ]
        
        for stroke in strokes:
            points = stroke.get("points", [])
            if points:
                path = "M " + " L ".join([f"{p[0]},{p[1]}" for p in points])
                svg_lines.append(f'<path d="{path}"/>\n')
        
        svg_lines.append("</svg>")
        filepath.write_text("".join(svg_lines))
        return str(filepath)

    def generate_document(self, doc_data: dict[str, Any]) -> str:
        """Generate a structured document (JSON format for now, extensible to PDF/XLSX)."""
        name = doc_data.get("name", "document").replace(" ", "_")
        filepath = self.output_dir / f"{name}.json"
        
        doc = {
            "title": doc_data.get("title", name),
            "format": doc_data.get("format", "json"),
            "content": doc_data.get("content", []),
            "metadata": {
                "created": doc_data.get("timestamp"),
                "creator": "LAI Creative Zone",
            },
        }
        
        filepath.write_text(json.dumps(doc, indent=2))
        return str(filepath)

    def list_outputs(self) -> list[dict[str, str]]:
        """List all generated creative outputs."""
        outputs = []
        for file in sorted(self.output_dir.glob("*")):
            if file.is_file():
                outputs.append({
                    "name": file.name,
                    "path": str(file),
                    "type": file.suffix.lstrip("."),
                    "size": f"{file.stat().st_size} bytes",
                })
        return outputs
