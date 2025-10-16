from dataclasses import dataclass
from typing import Any, Dict, Optional

from .item import Item


@dataclass
class ActionResult:
    """Result of parsing user input into an actionable command"""

    original: str
    action: Optional[str] = None
    args: Dict[str, Any] = None

    def __post_init__(self):
        if self.args is None:
            self.args = {}

    @property
    def is_item_command(self) -> bool:
        """Check if this is an item command action"""
        return (
            self.action == "item_command"
            and "item" in self.args
            and "command" in self.args
        )

    @property
    def is_examine(self) -> bool:
        """Check if this is an examine action"""
        return self.action == "examine" and "item" in self.args

    @property
    def item(self) -> Optional[Item]:
        """Get the item from args if present"""
        return self.args.get("item")

    @property
    def command(self) -> Optional[str]:
        """Get the command from args if present"""
        return self.args.get("command")

    @property
    def has_action(self) -> bool:
        """Check if this result has a valid action"""
        return self.action is not None

    def get_arg(self, key: str, default: Any = None) -> Any:
        """Get an argument value with optional default"""
        return self.args.get(key, default)

