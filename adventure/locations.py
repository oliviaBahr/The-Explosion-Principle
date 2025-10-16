from adventure.items import Chest, MagicKey, StrangeFeather
from framework.actions import action_arg, action_patterns
from framework.location import Location
from framework.map import Direction


class ForestEntrance(Location):
    description = "You stand at the edge of a dark forest. A mysterious figure in a hooded cloak stands near a large oak tree. The path ahead leads deeper into the woods. You see a sparkling key on the ground."
    npcs = ["mysterious_figure"]
    neighbors: dict[Direction, str] = {"north": "DeeperForest"}
    items = [MagicKey()]

    @action_patterns(["follow", "go with", "accompany"])
    @action_arg(["figure", "mysterious", "cloaked"])
    def follow_figure(self, state, target):
        """Handle following the mysterious figure"""
        if state.current_location == "ForestEntrance":
            return (
                "You follow the mysterious figure deeper into the forest. They lead you to a hidden path you hadn't noticed before. The figure disappears into the shadows, leaving you alone in the deeper woods.\n\n"
                + state.move_to("DeeperForest")
            )
        else:
            return "There's no mysterious figure here to follow."


class DeeperForest(Location):
    description = "You're deep in the forest now. Tall trees block most sunlight. You hear strange sounds in the distance. There's a clearing to the north."
    neighbors: dict[Direction, str] = {"south": "ForestEntrance", "north": "Clearing"}

    @action_patterns(["investigate", "check", "examine"])
    @action_arg(["sounds", "noise"])
    def investigate_sounds(self, state, target):
        """Handle investigating strange sounds"""
        if state.current_location == "DeeperForest":
            if "sounds_investigated" not in state.flags:
                state.flags["sounds_investigated"] = True
                state.inventory.add(StrangeFeather())
                return "You follow the strange sounds to find a wounded bird. You carefully tend to it and it gives you a beautiful feather as thanks before flying away."
            else:
                return "The forest is quiet now. The strange sounds have stopped."
        else:
            return "You don't hear any strange sounds here."


class Clearing(Location):
    description = "A peaceful clearing with a small pond. Sunlight streams down through the canopy. A chest sits near the water's edge."
    items = [Chest()]
    neighbors: dict[Direction, str] = {"south": "DeeperForest"}

    @action_patterns(["swim", "dive", "jump"])
    @action_arg(["pond", "water"])
    def swim(self, state, target):
        """Handle swimming in the pond"""
        if state.current_location == "Clearing":
            if "pond_swum" not in state.flags:
                state.flags["pond_swum"] = True
                state.health = min(100, state.health + 20)
                return "You take a refreshing swim in the cool pond. You feel rejuvenated and your health is restored!"
            else:
                return "The pond is nice, but you don't feel like swimming again right now."
        else:
            return "There's no water here to swim in."
