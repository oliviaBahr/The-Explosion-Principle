# Constants and configuration for the TRPG framework

# Screen dimensions
SCREEN_WIDTH = 1000  # Increased width to accommodate map
SCREEN_HEIGHT = 600
FONT_SIZE = 18
INPUT_HEIGHT = 40
TEXT_MARGIN = 20
MAP_PANEL_WIDTH = 250  # Width of the map panel

# Valid directions for movement
VALID_DIRECTIONS = [
    "north",
    "northeast",
    "east",
    "southeast",
    "south",
    "southwest",
    "west",
    "northwest",
]

# Type definition for directions
from typing import Literal

Direction = Literal[
    "north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"
]

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
BLUE = (0, 100, 200)
GREEN = (0, 150, 0)
RED = (200, 0, 0)
