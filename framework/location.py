from typing import Dict, List, Optional

from .actions import FunctionAction
from .constants import Direction
from .item import Item


class Location:
    """Base class for game locations with description and available actions"""

    def __init__(
        self,
        name: str = "",
        description: str = "",
        items: Optional[List[Item]] = None,
        npcs: Optional[List[str]] = None,
        actions: Optional[List] = None,
    ):
        # Auto-derive name from class name if not provided
        self.name = name if name else self.__class__.__name__
        self.description = description
        self.neighbors: Dict[Direction, str] = {}
        self.items = items.copy() if items else []
        self.npcs = npcs.copy() if npcs else []
        self.actions = actions.copy() if actions else []
        self.square_coords: tuple[int, int] = (0, 0)  # Will be calculated automatically

        # Copy class attributes to instance attributes
        for attr_name in dir(self.__class__):
            if not attr_name.startswith("_") and not callable(
                getattr(self.__class__, attr_name)
            ):
                attr_value = getattr(self.__class__, attr_name)
                if isinstance(attr_value, (list, dict)):
                    # Create copies to avoid shared references
                    setattr(
                        self,
                        attr_name,
                        attr_value.copy()
                        if hasattr(attr_value, "copy")
                        else attr_value,
                    )
                else:
                    setattr(self, attr_name, attr_value)

        # Auto-discover function-based actions
        self._discover_function_actions()

    def _discover_function_actions(self):
        """Auto-discover function-based actions from methods on this class"""
        for method_name in dir(self):
            method = getattr(self, method_name)
            if (
                callable(method)
                and not method_name.startswith("_")
                and method_name not in ["connect"]
                and hasattr(method, "__func__")
            ):  # Only instance methods, not class methods
                # Check if this method has action metadata
                if hasattr(method, "_action_patterns"):
                    # Create a FunctionAction wrapper
                    patterns = getattr(method, "_action_patterns", [])
                    func_action = FunctionAction(method_name, patterns, method)
                    self.actions.append(func_action)
                elif hasattr(method, "_action_keywords"):
                    # Generate patterns from keywords
                    keywords = getattr(method, "_action_keywords", [])
                    patterns = self._generate_patterns_from_keywords(keywords)
                    func_action = FunctionAction(method_name, patterns, method)
                    self.actions.append(func_action)

    def _generate_patterns_from_keywords(self, keywords: List[str]) -> List[str]:
        """Generate regex patterns from keywords"""
        patterns = []
        for keyword in keywords:
            # Create a pattern that matches the keyword and common variations
            pattern = rf"\b({keyword}|{keyword}s?)\b"
            patterns.append(pattern)
        return patterns

    def connect(self, direction: Direction, other_location_name: str) -> "Location":
        """Connect this location to another location in the given direction.

        Args:
            direction: The direction to connect (north, south, east, west, etc.)
            other_location_name: The name of the location to connect to

        Returns:
            self for method chaining
        """
        self.neighbors[direction] = other_location_name
        return self
