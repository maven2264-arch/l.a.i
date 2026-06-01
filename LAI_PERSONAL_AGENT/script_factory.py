"""Windows-oriented script generation helpers for the LAI personal-agent shell."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _safe_name(value: str) -> str:
    return "".join(character if character.isalnum() else "_" for character in value.lower()).strip("_") or "task"


@dataclass(slots=True)
class ScriptFactory:
    """Generates and persists Python and PowerShell task scripts."""

    workspace_root: Path
    scripts_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        self.scripts_dir = self.workspace_root / "scripts"
        self.scripts_dir.mkdir(parents=True, exist_ok=True)

    def build_python_script(
        self,
        function_name: str,
        goal: str,
        steps: list[str],
        file_hint: str | None = None,
    ) -> dict[str, Any]:
        """Generate a commented Python automation skeleton."""
        function_name = _safe_name(function_name)
        file_name = file_hint or "{0}.py".format(function_name)
        lines = [
            '"""Generated Python task script for LAI personal-agent automation."""',
            "",
            "from __future__ import annotations",
            "",
            "from pathlib import Path",
            "",
            "",
            "def {0}() -> list[str]:".format(function_name),
            '    """Execute the generated task flow and return step results."""',
            "    results: list[str] = []",
            "    # Track the high-level goal so later execution phases can inspect it.",
            '    goal = "{0}"'.format(goal.replace('"', "'")),
            "    _ = goal",
        ]
        for step in steps:
            lines.extend(
                [
                    "    # Execute the next planned step in a deterministic order.",
                    '    results.append("{0}")'.format(step.replace('"', "'")),
                ]
            )
        lines.extend(
            [
                "    # Return the collected execution markers for verification.",
                "    return results",
                "",
                "",
                'if __name__ == "__main__":',
                "    output = {0}()".format(function_name),
                "    print(output)",
            ]
        )
        return {
            "language": "python",
            "file_name": file_name,
            "function_name": function_name,
            "content": "\n".join(lines) + "\n",
        }

    def build_powershell_script(
        self,
        function_name: str,
        goal: str,
        steps: list[str],
        file_hint: str | None = None,
    ) -> dict[str, Any]:
        """Generate a commented PowerShell automation skeleton."""
        function_name = _safe_name(function_name)
        file_name = file_hint or "{0}.ps1".format(function_name)
        lines = [
            "# Generated PowerShell task script for LAI personal-agent automation.",
            "",
            "function {0} {{".format(function_name),
            "    # Store the high-level goal for traceability during execution.",
            '    $goal = "{0}"'.format(goal.replace('"', "'")),
            "    $results = @()",
        ]
        for step in steps:
            lines.extend(
                [
                    "    # Execute the next planned step in sequence.",
                    '    $results += "{0}"'.format(step.replace('"', "'")),
                ]
            )
        lines.extend(
            [
                "    # Return the collected execution markers for later verification.",
                "    return $results",
                "}",
                "",
                "{0}".format(function_name),
            ]
        )
        return {
            "language": "powershell",
            "file_name": file_name,
            "function_name": function_name,
            "content": "\n".join(lines) + "\n",
        }

    def write_script(self, script: dict[str, Any]) -> Path:
        """Persist a generated script in the workspace scripts directory."""
        target = self.scripts_dir / script["file_name"]
        target.write_text(script["content"], encoding="utf-8")
        return target
