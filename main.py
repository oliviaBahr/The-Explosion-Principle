from adventure.forest_adventure import create_forest_adventure
from framework import TRPGGame


def main():
    """Run the forest adventure game"""
    locations, actions = create_forest_adventure()

    welcome_messages = [
        "Welcome to the Forest Adventure!",
        "You stand at the edge of a mysterious forest.",
        "Type 'look' to examine your surroundings.",
        "Type 'help' to see available commands.",
    ]

    game = TRPGGame(locations, actions, welcome_messages)
    game.run()


if __name__ == "__main__":
    main()
