# Text RPG Game

A simple pygame-based text RPG where players input commands instead of selecting from menus.

## Features

- **Text Input System**: Type commands naturally instead of selecting from lists
- **Smart Parser**: Understands various ways to express the same action
- **Game State Management**: Tracks inventory, location, health, and NPC attitudes
- **Interactive Scenarios**: Example forest adventure with NPC dialogue

## Installation

```bash
pip install -r requirements.txt
```

## Running the Game

```bash
python trpg_game.py
```

## How to Play

- Type commands in the input box at the bottom
- Press Enter to execute your command
- Try commands like:
  - `look` - examine your surroundings
  - `talk` - speak to NPCs
  - `move` - travel to new areas
  - `attack` - fight enemies
  - `inventory` - check your items
  - `help` - see available commands

## Example Commands

The parser understands various phrasings:
- "attack the monster" or "fight enemy" → attack action
- "go north" or "walk forward" → move action
- "examine the chest" or "look at door" → look action
- "yes" or "sure" → affirmative response

## Architecture

- `TextInputBox`: Handles text input with cursor and keyboard navigation
- `TextParser`: Uses regex patterns to understand natural language commands
- `GameState`: Manages game world state and responds to actions
- `TRPGGame`: Main game loop and display management

## Extending the Game

- Add new action patterns in `TextParser.patterns`
- Create new locations and scenarios in `GameState.update()`
- Implement combat system, quests, or character progression
