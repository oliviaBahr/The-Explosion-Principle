from typing import Dict, List, Optional

import pygame

from .constants import Direction
from .location import Location

# Square grid utilities
SQUARE_DIRECTIONS = {
    "north": (0, -1),
    "northeast": (1, -1),
    "east": (1, 0),
    "southeast": (1, 1),
    "south": (0, 1),
    "southwest": (-1, 1),
    "west": (-1, 0),
    "northwest": (-1, -1),
}

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 150, 0)


def square_add(square1: tuple, square2: tuple) -> tuple:
    """Add two square coordinates"""
    return (square1[0] + square2[0], square1[1] + square2[1])


def square_distance(square1: tuple, square2: tuple) -> int:
    """Calculate distance between two square coordinates"""
    return max(abs(square1[0] - square2[0]), abs(square1[1] - square2[1]))


def square_to_pixel(square_coords: tuple, square_size: int) -> tuple:
    """Convert square coordinates to pixel coordinates"""
    x, y = square_coords
    pixel_x = x * square_size
    pixel_y = y * square_size
    return (pixel_x, pixel_y)


def draw_square(
    screen, center: tuple, square_size: int, color: tuple, border_color: tuple = BLACK
):
    """Draw a square at the given center point"""
    half_size = square_size // 2
    rect = pygame.Rect(
        center[0] - half_size, center[1] - half_size, square_size, square_size
    )
    pygame.draw.rect(screen, color, rect)
    pygame.draw.rect(screen, border_color, rect, 2)


class Map:
    """Represents the spatial layout of locations in the game world"""

    def __init__(self, locations: Dict[str, Location]):
        self.locations = locations
        self._build_square_coordinates()

    @classmethod
    def from_locations(cls, locations: List[Location]) -> "Map":
        """Create a Map from a list of Location objects.

        Args:
            locations: List of Location objects with their connections already defined

        Returns:
            Map instance with locations indexed by name
        """
        location_dict = {loc.name: loc for loc in locations}
        return cls(location_dict)

    def _build_square_coordinates(self):
        """Build square coordinates for all locations based on neighbor relationships"""
        if not self.locations:
            return

        # Use BFS to assign coordinates based on neighbor relationships
        visited = set()
        # Start with the first location at (0, 0)
        first_location = next(iter(self.locations.keys()))
        queue = [(first_location, (0, 0))]

        while queue:
            location_name, coords = queue.pop(0)
            if location_name in visited:
                continue

            visited.add(location_name)
            if location_name in self.locations:
                self.locations[location_name].square_coords = coords

                # Assign coordinates to neighbors
                location = self.locations[location_name]
                for direction, neighbor_name in location.neighbors.items():
                    if neighbor_name not in visited and neighbor_name in self.locations:
                        neighbor_coords = square_add(
                            coords, SQUARE_DIRECTIONS[direction]
                        )
                        queue.append((neighbor_name, neighbor_coords))

    def get_location_at(self, x: int, y: int) -> Optional[str]:
        """Get the location name at the given coordinates"""
        # No longer used with neighbors-based system
        return None

    def get_adjacent_location(
        self, current_location: str, direction: Direction
    ) -> Optional[str]:
        """Get the location adjacent to current_location in the given direction"""
        if current_location not in self.locations:
            return None

        current = self.locations[current_location]
        return current.neighbors.get(direction)

    def get_available_directions(self, current_location: str) -> List[Direction]:
        """Get all directions where there are adjacent locations"""
        if current_location not in self.locations:
            return []

        current = self.locations[current_location]
        return list(current.neighbors.keys())

    def render_map(self, current_location: str) -> str:
        """Render a simple text map showing the current location and adjacent areas"""
        if current_location not in self.locations:
            return "Map not available."

        current = self.locations[current_location]

        lines = []
        lines.append("Map:")
        lines.append("")
        lines.append(f"You are at: {current.name}")
        lines.append("")

        # Show available directions and where they lead
        available_directions = self.get_available_directions(current_location)
        if available_directions:
            lines.append("Available directions:")
            for direction in available_directions:
                neighbor_name = current.neighbors[direction]
                lines.append(f"  {direction}: {neighbor_name}")
        else:
            lines.append("No exits available.")

        lines.append("")
        lines.append("Legend: Use 'go <direction>' to move (e.g., 'go north')")

        return "\n".join(lines)


class MapRenderer:
    """Handles rendering the visual hex grid map"""

    def __init__(self, font, map_panel_width: int, text_margin: int, font_size: int):
        self.font = font
        self.map_panel_width = map_panel_width
        self.text_margin = text_margin
        self.font_size = font_size

    def render_map_panel(self, screen, game_state):
        """Render the map panel on the left side of the screen"""
        # Draw map panel background
        map_rect = pygame.Rect(0, 0, self.map_panel_width, screen.get_height())
        pygame.draw.rect(screen, (200, 200, 200), map_rect)  # LIGHT_GRAY
        pygame.draw.rect(screen, BLACK, map_rect, 2)

        # DEBUG: Draw red bounding box around map panel
        pygame.draw.rect(screen, (255, 0, 0), map_rect, 4)

        # Draw map title
        title_surface = self.font.render("MAP", True, BLACK)
        title_rect = title_surface.get_rect(
            topleft=(self.text_margin, self.text_margin)
        )
        screen.blit(title_surface, (self.text_margin, self.text_margin))

        # DEBUG: Draw red bounding box around title
        pygame.draw.rect(screen, (255, 0, 0), title_rect, 2)

        # Render square grid map
        self._render_square_grid(screen, game_state)

    def _render_square_grid(self, screen, game_state):
        """Render the square grid map"""
        square_size = 20
        map_start_x = self.text_margin
        map_start_y = self.text_margin + self.font_size + 20

        # Find bounds of the map
        if not game_state.locations:
            return

        min_x = min(loc.square_coords[0] for loc in game_state.locations.values())
        max_x = max(loc.square_coords[0] for loc in game_state.locations.values())
        min_y = min(loc.square_coords[1] for loc in game_state.locations.values())
        max_y = max(loc.square_coords[1] for loc in game_state.locations.values())

        # Center the map in the panel
        map_width = (max_x - min_x + 1) * square_size
        map_height = (max_y - min_y + 1) * square_size

        offset_x = (self.map_panel_width - map_width) / 2
        offset_y = map_start_y + (180 - map_height) / 2  # Use 180px for map area

        # Draw all squares
        for location in game_state.locations.values():
            x, y = location.square_coords
            pixel_x = (
                map_start_x
                + offset_x
                + square_to_pixel((x - min_x, y - min_y), square_size)[0]
            )
            pixel_y = (
                map_start_y
                + offset_y
                + square_to_pixel((x - min_x, y - min_y), square_size)[1]
            )

            # Choose color based on current location
            if location.name == game_state.current_location:
                color = GREEN
            else:
                color = WHITE

            draw_square(screen, (pixel_x, pixel_y), square_size, color, BLACK)

            # DEBUG: Draw red bounding box around square
            square_rect = pygame.Rect(
                pixel_x - square_size // 2,
                pixel_y - square_size // 2,
                square_size,
                square_size,
            )
            pygame.draw.rect(screen, (255, 0, 0), square_rect, 2)

            # Draw location name (abbreviated)
            name_text = location.name.replace("_", " ")[:6]  # Abbreviate long names
            text_surface = self.font.render(name_text, True, BLACK)
            text_rect = text_surface.get_rect(center=(pixel_x, pixel_y))
            screen.blit(text_surface, text_rect)

        # Draw info below the map
        info_y = map_start_y + 200
        current_location = game_state.get_current_location()

        # Current location info
        current_text = f"Current: {current_location.name}"
        current_surface = self.font.render(current_text, True, BLACK)
        current_rect = current_surface.get_rect(topleft=(self.text_margin, info_y))
        screen.blit(current_surface, (self.text_margin, info_y))

        # DEBUG: Draw red bounding box around current location text
        pygame.draw.rect(screen, (255, 0, 0), current_rect, 2)

        info_y += self.font_size + 5

        # Available directions
        available_directions = game_state.map.get_available_directions(
            game_state.current_location
        )
        if available_directions:
            directions_text = "Exits:"
            directions_surface = self.font.render(directions_text, True, BLACK)
            directions_rect = directions_surface.get_rect(
                topleft=(self.text_margin, info_y)
            )
            screen.blit(directions_surface, (self.text_margin, info_y))

            # DEBUG: Draw red bounding box around exits header
            pygame.draw.rect(screen, (255, 0, 0), directions_rect, 2)

            info_y += self.font_size + 5

            for direction in available_directions:
                neighbor_name = current_location.neighbors[direction]
                direction_text = f"  {direction}: {neighbor_name}"
                direction_surface = self.font.render(direction_text, True, BLACK)
                direction_rect = direction_surface.get_rect(
                    topleft=(self.text_margin, info_y)
                )
                screen.blit(direction_surface, (self.text_margin, info_y))

                # DEBUG: Draw red bounding box around each direction
                pygame.draw.rect(screen, (255, 0, 0), direction_rect, 1)

                info_y += self.font_size + 2

        # Draw items in current location
        if current_location.items:
            items_text = "Items:"
            items_surface = self.font.render(items_text, True, BLACK)
            items_rect = items_surface.get_rect(topleft=(self.text_margin, info_y))
            screen.blit(items_surface, (self.text_margin, info_y))

            # DEBUG: Draw red bounding box around items header
            pygame.draw.rect(screen, (255, 0, 0), items_rect, 2)

            info_y += self.font_size + 5

            for item in current_location.items:
                item_text = f"  • {item.name}"
                item_surface = self.font.render(item_text, True, BLACK)
                item_rect = item_surface.get_rect(topleft=(self.text_margin, info_y))
                screen.blit(item_surface, (self.text_margin, info_y))

                # DEBUG: Draw red bounding box around each item
                pygame.draw.rect(screen, (255, 0, 0), item_rect, 1)

                info_y += self.font_size + 2

        # Draw NPCs in current location
        if current_location.npcs:
            npcs_text = "NPCs:"
            npcs_surface = self.font.render(npcs_text, True, BLACK)
            npcs_rect = npcs_surface.get_rect(topleft=(self.text_margin, info_y))
            screen.blit(npcs_surface, (self.text_margin, info_y))

            # DEBUG: Draw red bounding box around NPCs header
            pygame.draw.rect(screen, (255, 0, 0), npcs_rect, 2)

            info_y += self.font_size + 5

            for npc in current_location.npcs:
                npc_text = f"  • {npc}"
                npc_surface = self.font.render(npc_text, True, BLACK)
                npc_rect = npc_surface.get_rect(topleft=(self.text_margin, info_y))
                screen.blit(npc_surface, (self.text_margin, info_y))

                # DEBUG: Draw red bounding box around each NPC
                pygame.draw.rect(screen, (255, 0, 0), npc_rect, 1)

                info_y += self.font_size + 2
