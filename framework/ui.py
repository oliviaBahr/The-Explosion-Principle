import pygame

from .constants import BLACK, BLUE, FONT_SIZE, LIGHT_GRAY, RED, WHITE


def drawText(surface, text, color, rect, font, aa=False, bkg=None):
    """Draw text with word wrapping and newline support within the given rectangle"""
    rect = pygame.Rect(rect)
    y = rect.top
    lineSpacing = -2

    # get the height of the font
    fontHeight = font.size("Tg")[1]

    # Split text into lines by newlines first
    lines = text.split("\n")

    for line in lines:
        # Skip if we're out of vertical space
        if y + fontHeight > rect.bottom:
            break

        # Handle word wrapping for this line
        while line:
            i = 1

            # determine maximum width of line
            while font.size(line[:i])[0] < rect.width and i < len(line):
                i += 1

            # if we've wrapped the text, then adjust the wrap to the last word
            if i < len(line):
                i = line.rfind(" ", 0, i) + 1

            # render the line and blit it to the surface
            if bkg:
                image = font.render(line[:i], 1, color, bkg)
                image.set_colorkey(bkg)
            else:
                image = font.render(line[:i], aa, color)

            surface.blit(image, (rect.left, y))
            y += fontHeight + lineSpacing

            # Skip if we're out of vertical space after rendering
            if y + fontHeight > rect.bottom:
                break

            # remove the text we just blitted
            line = line[i:]

    return text


class TextInputBox:
    def __init__(self, x, y, width, height, font):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = font
        self.text = ""
        self.active = False
        self.cursor_pos = 0
        self.cursor_visible = True
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                return self.text.strip()
            elif event.key == pygame.K_BACKSPACE:
                if self.cursor_pos > 0:
                    self.text = (
                        self.text[: self.cursor_pos - 1] + self.text[self.cursor_pos :]
                    )
                    self.cursor_pos -= 1
            elif event.key == pygame.K_DELETE:
                if self.cursor_pos < len(self.text):
                    self.text = (
                        self.text[: self.cursor_pos] + self.text[self.cursor_pos + 1 :]
                    )
            elif event.key == pygame.K_LEFT:
                self.cursor_pos = max(0, self.cursor_pos - 1)
            elif event.key == pygame.K_RIGHT:
                self.cursor_pos = min(len(self.text), self.cursor_pos + 1)
            elif event.key == pygame.K_HOME:
                self.cursor_pos = 0
            elif event.key == pygame.K_END:
                self.cursor_pos = len(self.text)
            else:
                # Add character
                char = event.unicode
                if char.isprintable():
                    self.text = (
                        self.text[: self.cursor_pos]
                        + char
                        + self.text[self.cursor_pos :]
                    )
                    self.cursor_pos += 1
        return None

    def update(self, dt):
        self.cursor_timer += dt
        if self.cursor_timer >= 500:  # Blink every 500ms
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0

    def draw(self, screen):
        # Draw input box
        color = BLUE if self.active else LIGHT_GRAY
        pygame.draw.rect(screen, color, self.rect, 2)
        pygame.draw.rect(screen, WHITE, self.rect)

        # DEBUG: Draw red bounding box
        pygame.draw.rect(screen, RED, self.rect, 3)

        # Draw text
        text_surface = self.font.render(self.text, True, BLACK)
        screen.blit(text_surface, (self.rect.x + 5, self.rect.y + 5))

        # Draw cursor
        if self.active and self.cursor_visible:
            cursor_x = self.rect.x + 5 + self.font.size(self.text[: self.cursor_pos])[0]
            cursor_y = self.rect.y + 5
            pygame.draw.line(
                screen, BLACK, (cursor_x, cursor_y), (cursor_x, cursor_y + FONT_SIZE), 2
            )
