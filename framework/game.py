import sys
from typing import Any, List, Optional, Union

import pygame

from .actions import Action
from .constants import (
    BLACK,
    FONT_SIZE,
    INPUT_HEIGHT,
    MAP_PANEL_WIDTH,
    RED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TEXT_MARGIN,
    WHITE,
)
from .game_state import GameState
from .map import Location, MapRenderer
from .parser import TextParser
from .ui import TextInputBox, drawText


class TRPGGame:
    def __init__(
        self,
        locations: List[Location],
        actions: List[Union[Action, Any]],
        welcome_messages: Optional[List[str]] = None,
    ):
        pygame.init()  # Initialize pygame before creating display and fonts
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Text RPG")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, FONT_SIZE)

        # Game components
        self.text_input = TextInputBox(
            MAP_PANEL_WIDTH + TEXT_MARGIN,
            SCREEN_HEIGHT - INPUT_HEIGHT - TEXT_MARGIN,
            SCREEN_WIDTH - MAP_PANEL_WIDTH - 2 * TEXT_MARGIN,
            INPUT_HEIGHT,
            self.font,
        )
        self.game_state = GameState(locations, actions)
        self.parser = TextParser(actions, self.game_state)
        self.map_renderer = MapRenderer(
            self.font, MAP_PANEL_WIDTH, TEXT_MARGIN, FONT_SIZE
        )

        # Display
        self.messages = welcome_messages or [
            "Welcome to the Text RPG!",
            "Type your actions and press Enter.",
            "Try typing 'look' to start.",
        ]
        self.max_messages = 15

    def add_message(self, message: str):
        self.messages.append(message)
        if len(self.messages) > self.max_messages:
            self.messages.pop(0)

    def handle_input(self, user_input: str):
        if not user_input:
            return

        # Parse the input
        parsed = self.parser.parse(user_input)

        # Get game response
        response = self.game_state.update(parsed)

        # Add messages to display
        self.add_message(f"> {user_input}")
        self.add_message(response)

        # Clear input
        self.text_input.text = ""
        self.text_input.cursor_pos = 0

    def run(self):
        running = True

        while running:
            dt = self.clock.tick(60)

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # Handle text input
                result = self.text_input.handle_event(event)
                if result is not None:
                    self.handle_input(result)

            # Update
            self.text_input.update(dt)

            # Draw
            self.screen.fill(WHITE)

            # Draw map panel on the left
            self.map_renderer.render_map_panel(self.screen, self.game_state)

            # Draw messages in the main area
            message_area_rect = pygame.Rect(
                MAP_PANEL_WIDTH + TEXT_MARGIN,
                TEXT_MARGIN,
                SCREEN_WIDTH - MAP_PANEL_WIDTH - 2 * TEXT_MARGIN,
                SCREEN_HEIGHT - INPUT_HEIGHT - 2 * TEXT_MARGIN - 25,
            )
            # DEBUG: Draw red bounding box around message area
            pygame.draw.rect(self.screen, RED, message_area_rect, 3)

            # Render each message separately to preserve formatting
            current_y = message_area_rect.top
            font_height = self.font.size("Tg")[1]
            line_spacing = font_height + 2

            for message in self.messages[-self.max_messages :]:
                # Create a rect for this message
                message_rect = pygame.Rect(
                    message_area_rect.left,
                    current_y,
                    message_area_rect.width,
                    message_area_rect.bottom - current_y,
                )

                # Draw the message with wrapping
                drawText(self.screen, message, BLACK, message_rect, self.font, True)

                # Calculate how many lines this message took
                lines = message.split("\n")
                total_lines = 0
                for line in lines:
                    if not line:  # Empty line
                        total_lines += 1
                        continue
                    # Calculate wrapped lines for this line
                    wrapped_lines = 0
                    while line:
                        i = 1
                        while self.font.size(line[:i])[
                            0
                        ] < message_rect.width and i < len(line):
                            i += 1
                        if i < len(line):
                            i = line.rfind(" ", 0, i) + 1
                        wrapped_lines += 1
                        line = line[i:]
                    total_lines += wrapped_lines

                # Move to next message position
                current_y += total_lines * line_spacing

                # Stop if we're out of space
                if current_y >= message_area_rect.bottom:
                    break

            # Draw input box
            self.text_input.draw(self.screen)

            # Draw prompt
            prompt_text = "Enter command:"
            prompt_surface = self.font.render(prompt_text, True, BLACK)
            prompt_rect = prompt_surface.get_rect(
                topleft=(
                    MAP_PANEL_WIDTH + TEXT_MARGIN,
                    SCREEN_HEIGHT - INPUT_HEIGHT - TEXT_MARGIN - 25,
                )
            )
            self.screen.blit(
                prompt_surface,
                (
                    MAP_PANEL_WIDTH + TEXT_MARGIN,
                    SCREEN_HEIGHT - INPUT_HEIGHT - TEXT_MARGIN - 25,
                ),
            )

            # DEBUG: Draw red bounding box around prompt
            pygame.draw.rect(self.screen, RED, prompt_rect, 2)

            pygame.display.flip()

        pygame.quit()
        sys.exit()
