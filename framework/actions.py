import re
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional

from .action_result import ActionResult
from .constants import VALID_DIRECTIONS

if TYPE_CHECKING:
    from .game_state import GameState


def action_patterns(strings: List[str]):
    """Decorator to mark a method as an action with specific regex patterns.

    Args:
        strings: List of strings that will be converted to regex patterns

    Example:
        @action_patterns(["follow", "go", "accompany"])
        def my_action(self, state, args):
            pass
    """

    def decorator(func):
        # Generate patterns from the list of strings
        generated_patterns = _generate_patterns_from_strings(strings)
        func._action_patterns = generated_patterns
        return func

    return decorator


def _generate_patterns_from_strings(strings: List[str]) -> List[str]:
    """Generate regex patterns from a list of strings"""
    patterns = []

    # Create a pattern that matches any of the strings
    # Escape special regex characters and join with |
    escaped_strings = [re.escape(s) for s in strings]
    pattern = r"\b(" + "|".join(escaped_strings) + r")\b"
    patterns.append(pattern)

    # Also create individual patterns for each string
    for string in strings:
        escaped = re.escape(string)
        patterns.append(rf"\b{escaped}\b")

    return patterns


def action_arg(strings: Optional[List[str]] = None):
    """Decorator to define a single argument pattern for action methods.

    Args:
        strings: List of strings that will be converted to regex patterns.
                If None or empty, accepts any argument.

    Example:
        @action_arg(["figure", "mysterious", "cloaked"])
        def follow_figure(self, state, target):
            # target will contain the matched word from the strings list
            pass

        @action_arg()  # Accepts any argument
        def take_anything(self, state, target):
            # target will contain any word/phrase
            pass
    """

    def decorator(func):
        # Get the parameter name from the method signature
        import inspect

        sig = inspect.signature(func)
        params = list(sig.parameters.keys())
        # Skip 'self' and 'state', the first non-self parameter is our argument
        arg_param = None
        for param in params[1:]:  # Skip 'self'
            if param != "state":  # Skip 'state' parameter
                arg_param = param
                break

        if not arg_param:
            arg_param = "target"  # fallback

        if strings and len(strings) > 0:
            # Convert list of strings to regex pattern
            escaped_strings = [re.escape(s) for s in strings]
            pattern = r"\b(" + "|".join(escaped_strings) + r")\b"
        else:
            # Accept any word or phrase (non-empty) - will be handled dynamically in ActionWrapper
            pattern = r"(.+)"

        func._action_argument_patterns = {arg_param: pattern}
        return func

    return decorator


def action_keywords(*keywords: str):
    """Decorator to mark a method as an action with keyword-based pattern generation"""

    def decorator(func):
        func._action_keywords = list(keywords)
        return func

    return decorator


class Action:
    """Base class for defining game actions"""

    def __init__(
        self,
        name: str,
        patterns: List[str],
        handler: Callable[[ActionResult, "GameState"], str],
        argument_patterns: Optional[Dict[str, str]] = None,
        required_args: Optional[List[str]] = None,
    ):
        self.name = name
        self.patterns = patterns
        self.handler = handler
        self.argument_patterns = argument_patterns or {}
        self.required_args = required_args or []

    def matches_action(self, text: str) -> bool:
        """Check if this action matches the text"""
        text_lower = text.lower()
        for pattern in self.patterns:
            if re.search(pattern, text_lower):
                return True
        return False

    def extract_arguments(self, text: str) -> Dict[str, Any]:
        """Extract arguments from text based on argument patterns"""
        text_lower = text.lower()
        args = {}

        for arg_name, pattern in self.argument_patterns.items():
            matches = re.findall(pattern, text_lower)
            if matches:
                # Take the first match, or all matches if it's a list
                args[arg_name] = matches[0] if len(matches) == 1 else matches

        return args

    def validate_arguments(self, args: Dict[str, Any]) -> Optional[str]:
        """Validate that all required arguments are present"""
        missing_args = []
        for required_arg in self.required_args:
            if required_arg not in args or args[required_arg] is None:
                missing_args.append(required_arg)

        if missing_args:
            return f"Missing required arguments: {', '.join(missing_args)}"
        return None

    def execute(self, parsed_input: ActionResult, game_state: "GameState") -> str:
        """Execute this action and return response"""
        # Extract arguments specific to this action
        action_args = self.extract_arguments(parsed_input.original)

        # Validate required arguments
        validation_error = self.validate_arguments(action_args)
        if validation_error:
            return validation_error

        # Merge action-specific arguments with parsed input
        parsed_input.args.update(action_args)

        return self.handler(parsed_input, game_state)


# Handler functions for example actions
def take_item_handler(parsed_input: ActionResult, game_state: "GameState") -> str:
    """Handle taking items"""
    item = parsed_input.args["item"]
    current_location = game_state.get_current_location()

    if item in current_location.items:
        current_location.items.remove(item)
        game_state.inventory.add(item)
        return f"You take the {item}."
    else:
        return f"There is no {item} here to take."


def drop_item_handler(parsed_input: ActionResult, game_state: "GameState") -> str:
    """Handle dropping items"""
    item = parsed_input.args["item"]

    if item in game_state.inventory:
        game_state.inventory.remove(item)
        current_location = game_state.get_current_location()
        current_location.items.append(item)
        return f"You drop the {item}."
    else:
        return f"You don't have a {item} to drop."


def say_handler(parsed_input: ActionResult, game_state: "GameState") -> str:
    """Handle saying messages"""
    message = parsed_input.args["message"]

    # Handle different message formats
    if isinstance(message, tuple):
        # Multiple capture groups - pick the first non-empty one
        message = next(m for m in message if m)

    return f'You say: "{message}"'


def move_direction_handler(
    parsed_input: Dict[str, Any], game_state: "GameState"
) -> str:
    """Handle directional movement using the map system"""
    direction = parsed_input["args"]["direction"]
    if direction not in VALID_DIRECTIONS:
        return f"Invalid direction: {direction}. Valid directions are: {', '.join(VALID_DIRECTIONS)}"
    return game_state.move_direction(direction)


class FunctionAction:
    """Wrapper for function-based actions that mimics the Action class interface"""

    def __init__(self, name: str, patterns: List[str], handler: Callable):
        self.name = name
        self.patterns = patterns
        self.handler = handler
        self.argument_patterns = {}
        self.required_args = []

        # Check if the handler has argument patterns defined
        if hasattr(handler, "_action_argument_patterns"):
            self.argument_patterns = getattr(handler, "_action_argument_patterns", {})
            self.required_args = list(self.argument_patterns.keys())

    def matches_action(self, text: str) -> bool:
        """Check if this action matches the text"""
        text_lower = text.lower()
        for pattern in self.patterns:
            if re.search(pattern, text_lower):
                return True
        return False

    def extract_arguments(self, text: str) -> Dict[str, Any]:
        """Extract arguments from text based on argument patterns"""
        text_lower = text.lower()
        args = {}

        for arg_name, pattern in self.argument_patterns.items():
            matches = re.findall(pattern, text_lower)
            if matches:
                # Take the first match, or all matches if it's a list
                args[arg_name] = matches[0] if len(matches) == 1 else matches

        return args

    def validate_arguments(self, args: Dict[str, Any]) -> Optional[str]:
        """Validate that all required arguments are present"""
        missing_args = []
        for required_arg in self.required_args:
            if required_arg not in args or args[required_arg] is None:
                missing_args.append(required_arg)

        if missing_args:
            return f"Missing required arguments: {', '.join(missing_args)}"
        return None

    def execute(self, parsed_input: ActionResult, game_state) -> str:
        """Execute this action and return response"""
        # Extract arguments specific to this action
        action_args = self.extract_arguments(parsed_input.original)

        # Validate required arguments
        validation_error = self.validate_arguments(action_args)
        if validation_error:
            return validation_error

        # Merge action-specific arguments with parsed input
        parsed_input.args.update(action_args)

        # Call the function with the game state and arguments
        if self.argument_patterns:
            # If we have argument patterns, pass the extracted value directly
            # For single argument, pass the value directly to the parameter
            if len(self.argument_patterns) == 1:
                arg_value = list(action_args.values())[0] if action_args else None
                return self.handler(game_state, arg_value)
            else:
                # Multiple arguments - pass the args dict
                return self.handler(game_state, action_args)
        else:
            # Otherwise just pass the state
            return self.handler(game_state)


class ActionWrapper(Action):
    """Wrapper for action methods that mimics the Action class interface"""

    def __init__(self, name: str, method: Callable):
        self.name = name
        self.method = method
        patterns = getattr(method, "_action_patterns", [])
        argument_patterns = getattr(method, "_action_argument_patterns", {})
        required_args = list(argument_patterns.keys())

        # Initialize parent Action class
        super().__init__(
            name=name,
            patterns=patterns,
            handler=self._handler_wrapper,
            argument_patterns=argument_patterns,
            required_args=required_args,
        )

    def extract_arguments(self, text: str) -> Dict[str, Any]:
        """Extract arguments from text based on argument patterns"""
        text_lower = text.lower()
        args = {}

        # Remove action commands from the text before extracting arguments
        cleaned_text = text_lower
        for action_pattern in self.patterns:
            cleaned_text = re.sub(action_pattern, "", cleaned_text).strip()

        for arg_name, pattern in self.argument_patterns.items():
            # If pattern is the catch-all pattern, use the cleaned text directly
            if pattern == r"(.+)":
                if cleaned_text:
                    args[arg_name] = cleaned_text
            else:
                # Use normal pattern matching on cleaned text
                matches = re.findall(pattern, cleaned_text)
                if matches:
                    # Take the first match, or all matches if it's a list
                    args[arg_name] = matches[0] if len(matches) == 1 else matches

        return args

    def _handler_wrapper(
        self, parsed_input: ActionResult, game_state: "GameState"
    ) -> str:
        """Wrapper to call the method with the correct signature"""
        # Extract arguments specific to this action
        action_args = self.extract_arguments(parsed_input.original)

        # Check if this action has an item argument and if that item has a command method
        if action_args and len(action_args) == 1:
            # Get the argument value (could be an item)
            arg_value = list(action_args.values())[0]
            if hasattr(arg_value, "has_command") and hasattr(
                arg_value, "execute_command"
            ):
                # This looks like an item - check if it has a method for this action
                if arg_value.has_command(self.name):
                    return arg_value.execute_command(self.name, game_state)

        # Call the method with the game state and extracted arguments
        return self.method(self, game_state, **action_args)


class GameActions(dict[str, ActionWrapper]):
    """Container class for game actions that acts as a dictionary.

    Users can subclass this and define actions as class methods with decorators:

    class Actions(GameActions):
        @action_patterns(["help", "commands"])
        def help_action(self, state):
            return "Available commands: help, look, move"

        @action_patterns(["look", "examine"])
        def look_action(self, state):
            return state.get_current_location().description
    """

    def __init__(self):
        super().__init__()
        # Auto-populate from class methods
        self._populate_from_class_methods()

    def _populate_from_class_methods(self):
        """Populate the dictionary from class methods that have action decorators"""
        for attr_name in dir(self.__class__):
            if not attr_name.startswith("_"):
                attr_value = getattr(self.__class__, attr_name)
                if callable(attr_value) and hasattr(attr_value, "_action_patterns"):
                    # Use the attribute name as the key
                    key = attr_name
                    self[key] = ActionWrapper(key, attr_value)

    def __getattr__(self, name: str) -> ActionWrapper:
        """Allow attribute access to actions in the dictionary"""
        if name in self:
            return self[name]
        raise AttributeError(
            f"'{self.__class__.__name__}' object has no attribute '{name}'"
        )
