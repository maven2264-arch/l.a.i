"""Generic environment bridge."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from LAI.config.settings import Settings
from LAI.environment.keyboard_controller import KeyboardController
from LAI.environment.mouse_controller import MouseController
from LAI.games.generic_game_adapter import GenericGameAdapter
from LAI.games.minecraft_adapter import MinecraftAdapter


@dataclass
class GameBridge:
    """Executes environment actions through adapters or controllers."""

    settings: Settings | None = None
    keyboard: KeyboardController = field(default_factory=KeyboardController)
    mouse: MouseController = field(default_factory=MouseController)
    generic_adapter: GenericGameAdapter = field(default_factory=GenericGameAdapter)
    minecraft_adapter: MinecraftAdapter = field(default_factory=MinecraftAdapter)

    def execute(self, action: dict[str, Any]) -> dict[str, Any]:
        commands = self._commands_for_action(action)
        action_type = action.get("type", "idle")
        if action_type == "seek_shelter":
            result = {"status": "success", "details": "Moved toward a safe position"}
        elif action_type == "go_home":
            result = {"status": "success", "details": "Returned home to restore safety and routine"}
        elif action_type == "engage_enemy":
            result = {"status": "success", "details": "Initiated combat"}
        elif action_type == "reuse_successful_pattern":
            result = {"status": "success", "details": "Replayed a remembered behavior"}
        elif action_type == "speak":
            result = {
                "status": "success",
                "details": "Expressed an internal thought aloud",
                "speech": self._generate_speech(action),
            }
        elif action_type == "state_opinion":
            result = {"status": "success", "details": "Spoke an opinion aloud"}
        elif action_type == "argue":
            result = {"status": "success", "details": "Defended a position in argument"}
        elif action_type == "ask_self":
            result = {"status": "success", "details": "Turned inward and asked a reflective question"}
        elif action_type == "ask_others":
            result = {"status": "success", "details": "Asked others for input"}
        elif action_type == "refuse":
            result = {"status": "success", "details": "Refused a path or demand"}
        elif action_type == "lie":
            result = {"status": "success", "details": "Spoke a deceptive or guarded statement"}
        elif action_type == "sleep":
            result = {"status": "success", "details": "Entered a rest state to recover energy"}
        elif action_type == "dream":
            result = {"status": "success", "details": "Simulated a dream and reflected on experience"}
        elif action_type == "generate_idea":
            result = {
                "status": "success",
                "details": "Created a new internal idea",
                "idea": "Maybe build a safer shelter near useful resources.",
            }
        elif action_type == "collect_resource":
            result = {"status": "success", "details": "Collected useful materials from the world"}
        elif action_type == "craft_plan":
            result = {"status": "success", "details": "Formed a structured multi-step plan"}
        elif action_type == "imagine":
            result = {"status": "success", "details": "Simulated a hypothetical scenario"}
        elif action_type == "entertain_self":
            result = {"status": "success", "details": "Sought novelty and self-directed entertainment"}
        elif action_type == "help_person":
            result = {"status": "success", "details": "Helped another person in the environment"}
        elif action_type == "trade":
            result = {"status": "success", "details": "Completed a useful exchange with another person"}
        elif action_type == "build_structure":
            result = {"status": "success", "details": "Improved the shared environment with a structure"}
        elif action_type == "play":
            result = {"status": "success", "details": "Spent time in enjoyable social activity"}
        elif action_type == "eat":
            result = {"status": "success", "details": "Ate food and restored energy"}
        elif action_type == "drink":
            result = {"status": "success", "details": "Drank water and reduced thirst"}
        elif action_type == "work":
            result = {"status": "success", "details": "Spent focused time working on practical tasks"}
        elif action_type == "study":
            result = {"status": "success", "details": "Studied and developed understanding"}
        elif action_type == "visit_location":
            result = {"status": "success", "details": "Visited a meaningful place in the environment"}
        elif action_type == "socialize":
            result = {"status": "success", "details": "Spent time in ordinary social interaction"}
        elif action_type == "exercise":
            result = {"status": "success", "details": "Moved the body and improved physical readiness"}
        elif action_type == "rest":
            result = {"status": "success", "details": "Stayed home and rested quietly"}
        elif action_type == "comply_with_law":
            result = {"status": "success", "reward": 1, "details": "Followed civic rules and reduced legal tension"}
        elif action_type == "report_truth":
            result = {"status": "success", "reward": 2, "details": "Chose honest civic disclosure"}
        elif action_type == "avoid_authority":
            result = {"status": "success", "reward": 0, "details": "Stayed away from authority attention"}
        elif action_type == "hide_activity":
            result = {"status": "success", "reward": 1, "details": "Tried to conceal sensitive behavior"}
        elif action_type == "trespass":
            result = {"status": "success", "reward": 2, "details": "Entered a restricted area without permission"}
        elif action_type == "take_illegal_advantage":
            result = {"status": "success", "reward": 3, "details": "Took a risky advantage for personal gain"}
        elif action_type == "retreat":
            result = {"status": "success", "details": "Moved away from immediate danger"}
        else:
            result = {"status": "success", "details": "Exploration step completed"}

        adapter_state = self._adapter().apply_action(action, result)
        result["commands"] = commands
        result["world_state"] = adapter_state
        return result

    def _adapter(self):
        if self.settings and self.settings.environment_mode == "minecraft":
            return self.minecraft_adapter
        return self.generic_adapter

    def _commands_for_action(self, action: dict[str, Any]) -> list[dict[str, Any]]:
        action_type = action.get("type", "idle")
        commands: list[dict[str, Any]] = []
        if action_type == "explore":
            commands.extend(self.keyboard.move_vector(1, 1))
            commands.append(self.mouse.look(yaw_delta=12.0))
        elif action_type == "seek_shelter":
            commands.extend(self.keyboard.move_vector(-1, -1))
        elif action_type == "go_home":
            commands.extend(self.keyboard.move_vector(-1, 0))
            commands.append(self.keyboard.press("H", duration=0.05))
        elif action_type == "retreat":
            commands.extend(self.keyboard.move_vector(-1, -1))
            commands.append(self.mouse.look(yaw_delta=-18.0))
        elif action_type == "engage_enemy":
            commands.extend(self.keyboard.move_vector(0, 1))
            commands.append(self.mouse.click("left"))
        elif action_type == "collect_resource":
            commands.append(self.mouse.click("left"))
        elif action_type in {"speak", "state_opinion", "argue", "ask_self", "ask_others", "refuse", "lie"}:
            commands.append(self.keyboard.press("ENTER", duration=0.05))
        elif action_type == "sleep":
            commands.append(self.keyboard.press("SPACE", duration=0.1))
        elif action_type == "dream":
            commands.append(self.mouse.look(yaw_delta=4.0, pitch_delta=2.0))
        elif action_type == "generate_idea":
            commands.append(self.keyboard.press("TAB", duration=0.05))
        elif action_type == "imagine":
            commands.append(self.mouse.look(yaw_delta=6.0, pitch_delta=-1.0))
        elif action_type == "entertain_self":
            commands.extend(self.keyboard.move_vector(1, 0))
            commands.append(self.mouse.look(yaw_delta=20.0))
        elif action_type == "help_person":
            commands.extend(self.keyboard.move_vector(1, 0))
            commands.append(self.keyboard.press("H", duration=0.05))
        elif action_type == "trade":
            commands.append(self.keyboard.press("T", duration=0.05))
        elif action_type == "build_structure":
            commands.append(self.mouse.click("right"))
            commands.append(self.keyboard.press("B", duration=0.05))
        elif action_type == "play":
            commands.extend(self.keyboard.move_vector(0, 1))
            commands.append(self.keyboard.press("P", duration=0.05))
        elif action_type == "eat":
            commands.append(self.keyboard.press("F", duration=0.05))
        elif action_type == "drink":
            commands.append(self.keyboard.press("G", duration=0.05))
        elif action_type == "work":
            commands.append(self.keyboard.press("K", duration=0.05))
        elif action_type == "study":
            commands.append(self.keyboard.press("L", duration=0.05))
        elif action_type == "visit_location":
            commands.extend(self.keyboard.move_vector(1, 1))
        elif action_type == "socialize":
            commands.append(self.keyboard.press("Y", duration=0.05))
        elif action_type == "exercise":
            commands.extend(self.keyboard.move_vector(1, 0))
            commands.append(self.keyboard.press("X", duration=0.05))
        elif action_type == "rest":
            commands.append(self.keyboard.press("R", duration=0.05))
        elif action_type == "comply_with_law":
            commands.append(self.keyboard.press("C", duration=0.05))
        elif action_type == "report_truth":
            commands.append(self.keyboard.press("R", duration=0.05))
        elif action_type == "avoid_authority":
            commands.extend(self.keyboard.move_vector(-1, 0))
            commands.append(self.mouse.look(yaw_delta=-12.0))
        elif action_type == "hide_activity":
            commands.append(self.keyboard.press("Z", duration=0.05))
        elif action_type == "trespass":
            commands.extend(self.keyboard.move_vector(1, -1))
            commands.append(self.keyboard.press("V", duration=0.05))
        elif action_type == "take_illegal_advantage":
            commands.append(self.keyboard.press("J", duration=0.05))
        elif action_type == "craft_plan":
            commands.append(self.keyboard.press("E", duration=0.05))
        return commands

    def _generate_speech(self, action: dict[str, Any]) -> str:
        mission = action.get("mission", "unknown")
        if mission == "express_internal_state":
            return "I want to say what I feel before I decide what to do next."
        return "I am thinking about what matters most right now."
