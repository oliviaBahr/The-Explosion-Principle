from typing import List, Optional

from .action_result import ActionResult
from .actions import Action
from .game_state import GameState


class TextParser:
    def __init__(self, actions: List[Action], game_state: Optional[GameState] = None):
        self.global_actions = actions
        self.game_state = game_state

    def parse(self, text: str) -> ActionResult:
        """Simple parser: find first matching action, extract its arguments"""
        result = ActionResult(original=text)

        # Get all available actions (global + item + current location)
        all_actions = list(self.global_actions)
        if self.game_state:
            # Add item actions from game state
            all_actions.extend(self.game_state.item_actions.values())
            current_location = self.game_state.get_current_location()
            all_actions.extend(current_location.actions)

        # Find first matching action
        for action in all_actions:
            if action.matches_action(text):
                result.action = action.name
                result.args = action.extract_arguments(text)
                break

        # If no action found, check for item-specific commands
        if not result.action and self.game_state:
            current_location = self.game_state.get_current_location()
            text_lower = text.lower().strip()

            # Check for commands like "open chest", "use key", etc.
            words = text_lower.split()
            if len(words) >= 2:
                command = words[0]
                item_name = " ".join(words[1:])

                # Use lookup dictionary to find item
                if item_name in self.game_state.item_lookup:
                    item = self.game_state.item_lookup[item_name]
                    if item.has_command(command):
                        result.action = "item_command"
                        result.args = {"item": item, "command": command}

        # If still no action found, check if text matches an item name (examine)
        if not result.action and self.game_state:
            current_location = self.game_state.get_current_location()
            text_lower = text.lower().strip()

            # Use lookup dictionary to find item
            if text_lower in self.game_state.item_lookup:
                item = self.game_state.item_lookup[text_lower]
                result.action = "examine"
                result.args = {"item": item}

        return result
