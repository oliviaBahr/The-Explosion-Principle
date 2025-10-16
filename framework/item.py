class Item:
    """Base class for game items with optional action method"""

    def __init__(self):
        # Auto-derive name from class name if not provided
        self.name = getattr(self.__class__, "name", self.__class__.__name__)
        self.description = getattr(self.__class__, "description", "")

        # Initialize aliases
        self.aliases = getattr(self.__class__, "aliases", [])

        # Initialize locking attributes
        self.locked_by = getattr(self.__class__, "locked_by", None)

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

        # Handle locked_by if it's a string reference that needs to be resolved
        if self.locked_by is not None and isinstance(self.locked_by, tuple):
            required_item_ref, lock_message = self.locked_by
            if isinstance(required_item_ref, str):
                # Resolve string reference to actual class
                import sys

                current_module = sys.modules[self.__class__.__module__]
                if hasattr(current_module, required_item_ref):
                    self.locked_by = (
                        getattr(current_module, required_item_ref),
                        lock_message,
                    )

    def action(self, game_state) -> str:
        # Check if subclass has overridden the action method
        if self.__class__.action != Item.action:
            return self.__class__.action(self, game_state)
        # Fall back to description if no action method
        return self.description

    def examine(self, game_state) -> str:
        # Check if subclass has overridden the examine method
        if self.__class__.examine != Item.examine:
            return self.__class__.examine(self, game_state)
        # Fall back to description if no examine method
        return self.description

    def has_command(self, command: str) -> bool:
        """Check if this item has a method for the given command"""
        return hasattr(self, command) and callable(getattr(self, command))

    def execute_command(self, command: str, game_state) -> str:
        """Execute a command method on this item if it exists"""
        # Check for locks when trying to open an item
        if command == "open" and self.locked_by is not None:
            required_item_class, lock_message = self.locked_by

            # Check if player has the required item in inventory
            has_required_item = any(
                isinstance(item, required_item_class) for item in game_state.inventory
            )

            if not has_required_item:
                return lock_message

        if self.has_command(command):
            method = getattr(self, command)
            return method(game_state)
        else:
            return f"You can't {command} the {self.name}."
