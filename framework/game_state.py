from typing import TYPE_CHECKING, Any, List, Optional, Union

from .action_result import ActionResult
from .inventory import Inventory
from .location import Location
from .map import Direction, Map

if TYPE_CHECKING:
    from .actions import Action
    from .item import Item


class GameState:
    def __init__(
        self,
        locations: List[Location],
        actions: List[Union["Action", Any]],
        starting_inventory: List["Item"] = [],
    ):
        # Convert list of locations to dictionary for internal use
        self.locations = {loc.name: loc for loc in locations}
        self.map = Map(self.locations)
        self.global_actions = {action.name: action for action in actions}
        self.item_actions = {}
        # Set current location to first location if available, otherwise "start"
        self.current_location = locations[0].name if locations else "start"
        self.inventory = Inventory(starting_inventory)
        self.health = 100
        self.flags = {}  # For tracking game state flags

        # Initialize lookup dictionaries
        self.item_lookup = {}
        self.location_lookup = {}
        self.all_game_objects = {}

        # Build lookup dictionaries
        self._build_item_lookup()
        self._build_location_lookup()
        self._build_all_game_objects_lookup()

        # Auto-discover item actions from item methods
        self._discover_item_actions()

    def get_current_location(self) -> Location:
        # Get current location, or first available location if current doesn't exist
        if self.current_location in self.locations:
            return self.locations[self.current_location]
        elif self.locations:
            # Return first available location
            first_location = next(iter(self.locations.values()))
            self.current_location = first_location.name
            return first_location
        else:
            # Fallback - create a default location if none exist
            return Location()

    def get_action(self, action_name: str) -> Optional["Action"]:
        """Get action from global actions, item actions, or current location actions"""
        # Check global actions first
        if action_name in self.global_actions:
            return self.global_actions[action_name]

        # Check item actions
        if action_name in self.item_actions:
            return self.item_actions[action_name]

        # Check current location actions
        current_location = self.get_current_location()
        for action in current_location.actions:
            if action.name == action_name:
                return action

        return None

    def move_to(self, location_name: str) -> str:
        """Move to a specific location and return description"""
        if location_name in self.locations:
            self.current_location = location_name
            return self.get_current_location().description
        else:
            return f"Location '{location_name}' not found."

    def move_direction(self, direction: Direction) -> str:
        """Move in a specific direction using the map system"""
        adjacent_location = self.map.get_adjacent_location(
            self.current_location, direction
        )
        if adjacent_location:
            return self.move_to(adjacent_location)
        else:
            available_directions = self.map.get_available_directions(
                self.current_location
            )
            if available_directions:
                return f"You can't go {direction} from here. Available directions: {', '.join(available_directions)}"
            else:
                return f"You can't go {direction} from here."

    def update(self, action_result: ActionResult) -> str:
        """Update game state based on parsed action and return response"""
        if not action_result.has_action:
            return f"I don't understand '{action_result.original}'. Try typing 'help' for available commands."

        # Handle item command actions specially
        if (
            action_result.is_item_command
            and action_result.item
            and action_result.command
        ):
            return action_result.item.execute_command(action_result.command, self)

        # Handle item examine actions specially
        if action_result.is_examine and action_result.item:
            return action_result.item.examine(self)

        # Handle normal actions
        if action_result.action:
            action = self.get_action(action_result.action)
            if action:
                return action.execute(action_result, self)

        return f"I don't understand '{action_result.original}'. Try typing 'help' for available commands."

    def _build_item_lookup(self):
        """Build lookup dictionary for items with aliases"""
        self.item_lookup = {}
        all_items = set()

        # Add items from all locations
        for location in self.locations.values():
            all_items.update(location.items)

        all_items.update(self.inventory)

        for item in all_items:
            self.item_lookup[item.name.lower()] = item
            for alias in item.aliases:
                self.item_lookup[alias.lower()] = item

    def _build_location_lookup(self):
        """Build lookup dictionary for locations"""
        self.location_lookup = {}

        for location in self.locations.values():
            self.location_lookup[location.name.lower()] = location
            aliases = getattr(location, "aliases", [])
            for alias in aliases:
                self.location_lookup[alias.lower()] = location

    def _build_all_game_objects_lookup(self):
        """Build combined lookup dictionary for all game objects"""
        self.all_game_objects = self.item_lookup | self.location_lookup

    def _discover_item_actions(self):
        """Auto-discover item actions from item method names"""
        from .actions import Action

        # Get all items from locations and inventory
        all_items = set()
        for location in self.locations.values():
            all_items.update(location.items)
        all_items.update(self.inventory)

        # Discover actions from item methods
        discovered_actions = set()
        for item in all_items:
            # Get all methods from the item's class
            for method_name in dir(item.__class__):
                if not method_name.startswith("_") and callable(
                    getattr(item.__class__, method_name)
                ):
                    # Skip special methods that aren't actions
                    if method_name not in [
                        "examine",
                        "action",
                    ]:  # These are handled specially
                        discovered_actions.add(method_name)

        # Create Action objects for discovered item actions
        for action_name in discovered_actions:
            if action_name not in self.item_actions:
                # Create patterns for the action name
                patterns = [rf"\b{action_name}\b"]

                # Create a generic item action handler
                def create_handler(action_name):
                    def handler(parsed_input, game_state):
                        # This will be handled by the existing item command logic
                        return f"Item action '{action_name}' executed"

                    return handler

                self.item_actions[action_name] = Action(
                    name=action_name,
                    patterns=patterns,
                    handler=create_handler(action_name),
                )
