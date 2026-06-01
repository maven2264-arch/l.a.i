"""Vision-assisted target selection for the LAI personal-agent shell."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from LAI.perception.vision_system import VisionSystem
from LAI_PERSONAL_AGENT.semantic_intelligence import SemanticIntentEngine


DEFAULT_UI_CANDIDATES = [
    {"label": "search bar", "x": 640, "y": 96, "region": "top_center"},
    {"label": "address bar", "x": 620, "y": 52, "region": "top_center"},
    {"label": "submit button", "x": 1120, "y": 700, "region": "bottom_right"},
    {"label": "primary panel", "x": 420, "y": 340, "region": "center_left"},
    {"label": "side menu", "x": 120, "y": 280, "region": "left"},
]


@dataclass(slots=True)
class UIVisionPlanner:
    """Builds target candidates from screenshot metadata and target descriptions."""

    semantic_engine: SemanticIntentEngine = field(default_factory=SemanticIntentEngine)
    vision_system: VisionSystem = field(default_factory=VisionSystem)

    def analyze_target(
        self,
        screenshot_payload: dict[str, Any],
        target_description: str,
    ) -> dict[str, Any]:
        """Return a ranked set of target candidates for a visual description."""
        frame = screenshot_payload.get("frame", {})
        vision = self.vision_system.analyze_frame(frame)
        normalized_target = self.semantic_engine.normalize_text(target_description)
        candidates = []
        for candidate in DEFAULT_UI_CANDIDATES:
            semantic_score = self.semantic_engine.similarity(normalized_target, candidate["label"])
            position_score = self._position_score(candidate["region"])
            candidates.append(
                {
                    "label": candidate["label"],
                    "x": candidate["x"],
                    "y": candidate["y"],
                    "semantic_score": semantic_score,
                    "position_score": position_score,
                    "combined_score": round((semantic_score * 0.75) + (position_score * 0.25), 3),
                }
            )
        candidates.sort(key=lambda item: item["combined_score"], reverse=True)
        return {
            "target_description": target_description,
            "normalized_target": normalized_target,
            "frame_available": vision["frame_available"],
            "clarity": vision["clarity"],
            "best_candidate": candidates[0] if candidates else None,
            "candidates": candidates,
        }

    def save_analysis(self, workspace_root: Path, analysis: dict[str, Any], label: str) -> Path:
        """Persist analysis results inside the screenshots folder."""
        screenshots_dir = workspace_root / "screenshots"
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        safe_label = "".join(character if character.isalnum() else "_" for character in label.lower()).strip("_") or "analysis"
        target = screenshots_dir / "{0}_vision.json".format(safe_label)
        target.write_text(json.dumps(analysis, indent=2), encoding="utf-8")
        return target

    def _position_score(self, region: str) -> float:
        if region == "top_center":
            return 0.9
        if region == "center_left":
            return 0.7
        if region == "left":
            return 0.55
        if region == "bottom_right":
            return 0.45
        return 0.5
