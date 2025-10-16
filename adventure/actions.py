from adventure.items import AncientSword
from framework.actions import GameActions, action_arg, action_patterns


class Actions(GameActions):
    """Collection of all game actions"""

    @action_patterns(["help", "commands", "what"])
    def help_action(self, state):
        """Get help text including location-specific actions"""
        base_actions = "look, talk, move (north/south/east/west), take, use, inventory, attack, yes/no, map"

        current_location = state.get_current_location()
        location_actions = []

        if current_location.name == "ForestEntrance":
            location_actions.append("follow figure")
        elif current_location.name == "DeeperForest":
            location_actions.append("investigate sounds")
        elif current_location.name == "Clearing":
            location_actions.append("swim")

        if location_actions:
            return f"Available actions: {base_actions}\nLocation-specific: {', '.join(location_actions)}"
        else:
            return f"Available actions: {base_actions}"

    @action_patterns(["look", "examine", "inspect", "check"])
    def look_action(self, state):
        """Look at current location"""
        return state.get_current_location().description

    @action_patterns(["talk", "speak", "say", "tell", "ask"])
    def talk_action(self, state):
        """Handle talking to NPCs"""
        if state.current_location == "ForestEntrance":
            if "sword_given" not in state.flags:
                return "The mysterious figure says: 'Welcome, traveler. Do you seek adventure?'"
            else:
                return (
                    "The figure nods approvingly. 'You're ready for the journey ahead.'"
                )
        else:
            return "There's no one here to talk to."

    @action_patterns(["go", "move", "walk", "run", "travel"])
    @action_arg(
        [
            "north",
            "south",
            "east",
            "west",
            "northeast",
            "northwest",
            "southeast",
            "southwest",
        ]
    )
    def move_action(self, state, direction):
        """Handle movement between locations using the map system"""
        return state.move_direction(direction)

    @action_patterns(["take", "grab", "pick", "get", "collect"])
    @action_arg()
    def take_action(self, state, target):
        """Handle taking items"""
        location = state.get_current_location()
        target = target.lower()

        # Find matching item by name
        item = state.item_lookup.get(target)
        if item:
            location.items.remove(item)
            state.inventory.add(item)
            return f"You take the {item.name}."

        return f"There's no {target} here to take."

    @action_patterns(["use"])
    @action_arg()
    def use_action(self, state, target):
        """Handle using items"""
        target = target.lower()

        # Find matching item in inventory by name
        item = state.inventory.get(target)
        if item:
            return item.examine(state)

        return f"You don't have a {target} to use."

    @action_patterns(["inventory", "items", "bag", "backpack"])
    def inventory_action(self, state):
        """Show inventory"""
        if state.inventory:
            return f"Inventory: {', '.join(item.name for item in state.inventory)}"
        else:
            return "Your inventory is empty."

    @action_patterns(["attack", "fight", "hit", "strike", "punch", "kick"])
    def attack_action(self, state):
        """Handle combat"""
        target = state.get("target", "").lower()

        if target in ["enemy", "monster"]:
            return "You attack! The enemy staggers back."
        else:
            return "You swing at the air. Nothing happens."

    @action_patterns(["yes", "yeah", "yep", "sure", "ok", "okay"])
    def yes_action(self, state):
        """Handle yes responses"""
        if (
            state.current_location == "ForestEntrance"
            and "sword_given" not in state.flags
        ):
            state.flags["sword_given"] = True
            state.inventory.add(AncientSword())
            return "The figure smiles: 'Then take this ancient sword. It will serve you well.' You receive a sword!"
        else:
            return "Yes to what?"

    @action_patterns(["no", "nope", "nah", "never"])
    def no_action(self, state):
        """Handle no responses"""
        if state.current_location == "ForestEntrance":
            return "The figure nods: 'Perhaps another time. Safe travels.'"
        else:
            return "No to what?"

    @action_patterns(["map", "show map", "display map"])
    def map_action(self, state):
        """Show map"""
        return state.map.render_map(state.current_location)


# Create a global actions instance
actions = Actions()
