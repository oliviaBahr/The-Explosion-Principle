from framework.item import Item


# Example of how to define locked items:
# locked_by = ("ClassName", "Custom lock message")
class Chest(Item):
    name = "Chest"
    description = "A wooden chest with intricate carvings. It looks like it might contain something valuable."
    locked_by = ("MagicKey", "The chest is locked! You need a magic key to open it.")

    def examine(self, game_state):
        return "A wooden chest with intricate carvings. It looks like it might contain something valuable."

    def open(self, game_state):
        if "chest_opened" not in game_state.flags:
            game_state.flags.update({"chest_opened": True})
            game_state.inventory.add(StrangeFeather())
            return "You open the chest and find a strange feather inside!"
        else:
            return "There's nothing inside the chest."


class StrangeFeather(Item):
    name = "Strange Feather"
    description = "A beautiful, iridescent feather that seems to shimmer with an otherworldly light."

    def examine(self, game_state):
        return "As you examine the feather closely, you notice it pulses with a gentle warmth. It seems to be imbued with some kind of magical energy."


class AncientSword(Item):
    name = "Ancient Sword"
    description = (
        "An ancient sword with runes carved along its blade. It radiates power."
    )

    def examine(self, game_state):
        return "The sword feels warm to the touch. The runes glow faintly as you hold it, and you feel a surge of confidence."


class MagicKey(Item):
    name = "Magic Key"
    description = "A small, ornate key that glows with a soft blue light."
    aliases = ["key", "magic key"]

    def examine(self, game_state):
        return "The key hums softly in your hand. You sense it might unlock something important."

    def use(self, game_state, target: Item):
        if isinstance(target, Chest):
            return target.open(game_state)
        else:
            return "You can't use the key on that."
